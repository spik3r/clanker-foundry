#!/usr/bin/env python3
"""Prepare and check one local Tesserae bar or line chart and its exact report table."""

import argparse
from decimal import Decimal, InvalidOperation
import hashlib
import importlib.metadata
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
import zlib

sys.dont_write_bytecode = True
import docgen

VERSION = "foundry-chart-handoff/v1"
LINE_VERSION = "foundry-chart-line-handoff/v1"
MAX_BYTES = 64 * 1024 * 1024
MAX_TOOL_BYTES = 512 * 1024 * 1024
HASH = re.compile(r"[0-9a-f]{64}")
REVISION = re.compile(r"[0-9a-f]{40}")
CATEGORY = re.compile(r"[A-Za-z0-9][A-Za-z0-9 ._/-]{0,10}")
LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9 ._/-]{0,23}")
NATIVE_FILES = {"dashboard.html", "model.json", "foundry-manifest.json"}
RECIPE = {"theme": "foundry", "mode": "light", "media": "print",
          "viewport": {"width": 1024, "height": 1200}, "deviceScaleFactor": 2,
          "locale": "en-US", "timezone": "UTC",
          "clip": "card x+2,width-4; title y-4 to legend bottom+4, rounded outward",
          "arguments": ["--no-sandbox", "--disable-background-networking"]}


class ChartError(ValueError):
    """A refused handoff or difference from fresh regeneration."""


def digest(data):
    return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


def file_bytes(path, label):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES:
        raise ChartError(f"{label}: expected regular file within 64 MiB")
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ChartError(f"{label}: exceeds 64 MiB")
    return data


def directory(path, label):
    if not stat.S_ISDIR(path.lstat().st_mode):
        raise ChartError(f"{label}: expected real directory")
    return path.resolve(strict=True)


def json_bytes(data):
    def bad_constant(value):
        raise ChartError("unexpected nonfinite JSON number")
    return json.loads(data.decode("utf-8"), object_pairs_hook=docgen.unique_keys,
                      parse_constant=bad_constant)


def json_file(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True,
                       allow_nan=False) + "\n").encode("utf-8")


def executable(path, expected, label):
    if not HASH.fullmatch(expected):
        raise ChartError(f"{label}: expected lowercase SHA-256")
    path = path.resolve(strict=True)
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or not os.access(path, os.X_OK):
        raise ChartError(f"{label}: expected executable regular file")
    hasher = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            size += len(chunk)
            if size > MAX_TOOL_BYTES:
                raise ChartError(f"{label}: executable exceeds 512 MiB")
            hasher.update(chunk)
    if hasher.hexdigest() != expected:
        raise ChartError(f"{label}: executable identity mismatch")
    return path


def command_env():
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("NODE_", "PLAYWRIGHT_", "GIT_"))}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1",
               GIT_ALLOW_PROTOCOL="", GIT_TERMINAL_PROMPT="0",
               GIT_OPTIONAL_LOCKS="0")
    return env


def run(command, cwd, label):
    result = subprocess.run([str(arg) for arg in command], cwd=cwd,
                            env=command_env(), capture_output=True,
                            check=False, timeout=120)
    if result.returncode or len(result.stdout) > MAX_BYTES:
        raise ChartError(f"{label}: command failed or output exceeded limit")
    return result.stdout


def chart_data(model):
    if (model.get("formatVersion") != "diagram-json/v1"
            or model.get("profileVersion") != "dashboard/v1"
            or model.get("target", "html") != "html"):
        raise ChartError("source: expected dashboard/v1 HTML model")
    widgets = model.get("widgets", [])
    datasets = model.get("datasets", [])
    if len(widgets) != 1 or len(datasets) != 1:
        raise ChartError("source: expected one widget and one dataset")
    widget, dataset = widgets[0], datasets[0]
    kind = widget["kind"]
    if (kind not in ("bar", "line") or widget["dataset"] != dataset["id"]
            or model["layout"] != [[widget["id"]]]
            or not 1 <= len(widget["series"]) <= 2):
        raise ChartError("source: expected one bar or line widget with one or two series")
    columns = {c["id"]: (i, c) for i, c in enumerate(dataset["columns"])}
    ids = [widget["category"], *widget["series"]]
    selected = [columns[i] for i in ids]
    labels = [c["label"] for _, c in selected]
    if (len(set(labels)) != len(labels)
            or any(not LABEL.fullmatch(label) or label != label.strip() or "  " in label
                   for label in labels)):
        raise ChartError("source: expected unique short column labels")
    rows = [[row[index] for index, _ in selected] for row in dataset["rows"]]
    if not (2 if kind == "line" else 1) <= len(rows) <= 7:
        raise ChartError("source: expected two to seven line categories" if kind == "line"
                         else "source: expected one to seven categories")
    categories = [r[0] for r in rows]
    if (len(set(categories)) != len(categories) or any(
            not isinstance(c, str) or not CATEGORY.fullmatch(c)
            or c != c.strip() or "  " in c for c in categories)):
        raise ChartError("source: expected short unique categories")
    if any(type(v) is not int or not 0 <= v <= 999999
           for row in rows for v in row[1:]):
        raise ChartError("source: expected whole counts 0..999999")
    result = {"id": widget["id"], "title": widget["title"], "categories": categories,
            "labels": labels, "rows": rows,
            "series": [{"label": label, "values": [r[i] for r in rows]}
                       for i, label in enumerate(labels[1:], 1)]}
    if kind == "line":
        result["kind"] = kind
    return result


def report_figure(report, chart):
    docgen.fields(report, "model", ("profileVersion", "audience", "readerTasks", "pages"), ("language",))
    if report["profileVersion"] != "documentation/v1":
        raise ChartError("report: expected documentation/v1")
    figures = []
    for i, page in enumerate(docgen.array(report["pages"], "pages")):
        docgen.fields(page, f"pages[{i}]", ("id", "title", "summary", "sections"), ("parent",))
        for j, section in enumerate(docgen.array(page["sections"], "sections")):
            docgen.fields(section, "section", ("heading", "blocks"))
            blocks = docgen.array(section["blocks"], "blocks")
            for k, block in enumerate(blocks):
                if not isinstance(block, dict):
                    raise ChartError("report: expected block object")
                if block.get("type") == "figure":
                    figures.append((i, j, k, block, blocks))
    if len(figures) != 1:
        raise ChartError("report: expected exactly one chart figure")
    i, j, k, block, blocks = figures[0]
    loc = f"pages[{i}].sections[{j}].blocks"
    docgen.fields(block, loc, ("type", "kind", "path", "alt", "caption"))
    for name in ("kind", "path", "alt", "caption"):
        docgen.string(block[name], f"{loc}.{name}")
    if (block["kind"] != "chart" or not block["path"].endswith(".png")
            or not docgen.IMAGE_PATH.fullmatch(block["path"])):
        raise ChartError("report: expected a relative lowercase chart PNG path")
    expected = {"type": "table", "columns": chart["labels"],
                "rows": [[str(v) for v in row] for row in chart["rows"]]}
    if k + 1 >= len(blocks) or blocks[k + 1] != expected:
        raise ChartError("report: adjacent exact values table differs from source")
    return {"figure": {"location": f"{loc}[{k}]", **block},
            "table": {"location": f"{loc}[{k + 1}]", **expected}}


def checked_native(args, stage, generator):
    source = file_bytes(args.source, "source model")
    src = stage / "source.json"
    src.write_bytes(source)
    original = directory(args.native, "native bundle")
    if {p.name for p in original.iterdir()} != NATIVE_FILES:
        raise ChartError("native bundle: expected intact HTML dashboard bundle")
    native = stage / "native"
    native.mkdir()
    contents = {name: file_bytes(original / name, name) for name in sorted(NATIVE_FILES)}
    for name, data in contents.items():
        (native / name).write_bytes(data)
    validated = run([generator, "validate", src], stage, "diagramgen validate")
    checked = run([generator, "check", src, native], stage, "diagramgen check")
    identity = json_bytes(checked)
    docgen.fields(identity, "native identity", ("contract", "profile", "sourceSHA256", "canonicalSHA256"))
    if (validated != checked or identity["contract"] != "foundry-generator/v1"
            or identity["profile"] != "dashboard/v1"
            or identity["sourceSHA256"] != digest(source)["sha256"]
            or not HASH.fullmatch(identity["canonicalSHA256"])):
        raise ChartError("native identity: unexpected checker result")
    manifest = json_bytes(contents["foundry-manifest.json"])
    docgen.fields(manifest, "native manifest", ("manifestVersion", "profile", "generator", "model", "files"))
    docgen.fields(manifest["generator"], "native generator", ("id", "version", "toolchain"))
    docgen.fields(manifest["model"], "native manifest model", ("canonicalSHA256",))
    if (manifest["manifestVersion"] != "foundry-generator-manifest/v1"
            or manifest["profile"] != identity["profile"]
            or manifest["generator"]["id"] != "diagramgen"
            or manifest["model"]["canonicalSHA256"] != identity["canonicalSHA256"]):
        raise ChartError("native manifest: identity mismatch")
    listed = {}
    for item in docgen.array(manifest["files"], "native manifest files"):
        docgen.fields(item, "native file", ("path", "sha256", "bytes"))
        name = item["path"]
        if name not in NATIVE_FILES - {"foundry-manifest.json"} or name in listed or type(item["bytes"]) is not int:
            raise ChartError("native manifest: invalid file entry")
        listed[name] = {"bytes": item["bytes"], "sha256": item["sha256"]}
    expected = {name: digest(data) for name, data in contents.items() if name != "foundry-manifest.json"}
    if listed != expected:
        raise ChartError("native manifest: inventory or digest mismatch")
    chart = chart_data(json_bytes(contents["model.json"]))
    return src, chart, {"source": digest(source), "canonicalSHA256": identity["canonicalSHA256"],
                        "profile": identity["profile"], "manifest": digest(contents["foundry-manifest.json"]),
                        "files": expected, "generator": manifest["generator"],
                        "diagramgenSHA256": args.diagramgen_sha256}


def renderer_snapshot(checkout, revision, stage):
    if not REVISION.fullmatch(revision):
        raise ChartError("Tesserae: expected full reviewed commit")
    checkout = directory(checkout, "Tesserae checkout")
    if (run(["git", "-C", checkout, "rev-parse", "HEAD"], stage, "Tesserae revision").decode().strip() != revision
            or run(["git", "-C", checkout, "status", "--porcelain", "--untracked-files=all"], stage, "Tesserae status")):
        raise ChartError("Tesserae: expected clean reviewed revision")
    # Git archive can obey export-ignore/export-subst in local attributes.
    # Independently bind every staged file to the regular blob/mode in the
    # actual reviewed Git tree, rather than accepting an archive hash alone.
    tree = run(["git", "-C", checkout, "ls-tree", "-r", "-z", "--full-tree", revision],
               stage, "Tesserae tree")
    expected = {}
    for record in tree.split(b"\0"):
        if not record:
            continue
        metadata, raw_path = record.split(b"\t", 1)
        mode, kind, oid = metadata.decode("ascii").split()
        name = raw_path.decode("utf-8")
        path = PurePosixPath(name)
        if (kind != "blob" or mode not in ("100644", "100755")
                or not REVISION.fullmatch(oid) or not path.parts or path.is_absolute()
                or ".." in path.parts or path.as_posix() != name or path in expected):
            raise ChartError("Tesserae tree: expected exact regular tracked files")
        expected[path] = (mode, oid)
    archive = run(["git", "-C", checkout, "archive", "--format=tar", revision], stage, "Tesserae snapshot")
    root = stage / "tesserae"
    root.mkdir()
    seen = set()
    staged = set()
    total = 0
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as tar:
        for member in tar:
            path = PurePosixPath(member.name)
            if (not path.parts or path.is_absolute() or ".." in path.parts
                    or path in seen or len(seen) >= 2000
                    or not (member.isfile() or member.isdir())):
                raise ChartError("Tesserae snapshot: unexpected archive member")
            seen.add(path)
            target = root.joinpath(*path.parts)
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                total += member.size
                if total > MAX_BYTES:
                    raise ChartError("Tesserae snapshot: exceeds size limit")
                if path not in expected:
                    raise ChartError("Tesserae snapshot: file absent from reviewed tree")
                mode, oid = expected[path]
                with tar.extractfile(member) as stream:
                    data = stream.read(MAX_BYTES + 1)
                blob = hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()
                if (len(data) != member.size or blob != oid
                        or bool(member.mode & 0o111) != (mode == "100755")):
                    raise ChartError("Tesserae snapshot: tracked blob or mode differs")
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                target.chmod(0o755 if mode == "100755" else 0o644)
                staged.add(path)
    if staged != set(expected):
        raise ChartError("Tesserae snapshot: reviewed file inventory differs")
    return root, digest(archive)


def export_view(generator, src, chart, node, tesserae, stage):
    raw = run([generator, "tesserae-view", src], stage, "diagramgen tesserae-view")
    view = json_bytes(raw)
    expected = {"type": chart.get("kind", "bar"), "title": chart["title"], "categories": chart["categories"],
                "series": chart["series"]}
    if (view.get("version") != "tesserae/view/v1" or view.get("components") != [expected]
            or view.get("rowSizes") != [1]):
        raise ChartError("view: projected chart differs from checked source")
    view.update(theme=RECIPE["theme"], mode=RECIPE["mode"])
    styled = json_file(view)
    path = stage / "view.json"
    path.write_bytes(styled)
    html = run([node, tesserae / "bin/tesserae.js", path], stage, "Tesserae render")
    result = stage / "chart.html"
    result.write_bytes(html)
    return result, {"raw": digest(raw), "styled": digest(styled), "html": digest(html)}


def close(a, b):
    return math.isfinite(a) and math.isfinite(b) and math.isclose(a, b, rel_tol=0, abs_tol=1e-6)


def validate_geometry(chart, categories, centers, ticks, baseline, marks):
    if categories != chart["categories"] or len(centers) != len(categories) or not ticks or ticks[0][0] != 0:
        raise ChartError("capture: missing or ambiguous exact category/axis labels")
    if not close(ticks[0][1], baseline) or any(
            not (a[0] < b[0] and a[1] > b[1]) for a, b in zip(ticks, ticks[1:])):
        raise ChartError("capture: invalid zero baseline or scale")
    limit = ticks[-1][0]
    slope = (baseline - ticks[-1][1]) / limit if limit else 0
    if (limit < max(v for series in chart["series"] for v in series["values"])
            or any(not close(y, baseline - value * slope) for value, y in ticks)
            or len(marks) != len(chart["series"])):
        raise ChartError("capture: scale does not cover source values")
    for group, series in zip(marks, chart["series"]):
        if len(group) != len(series["values"]):
            raise ChartError("capture: mark inventory differs")
        previous = -math.inf
        for (x, y, width, height), value in zip(group, series["values"]):
            if (not all(map(math.isfinite, (x, y, width, height)))
                    or x <= previous or width <= 0 or height < 0
                    or not close(height, value * slope) or not close(y + height, baseline)):
                raise ChartError("capture: source bar geometry differs")
            previous = x
    for i, center in enumerate(centers):
        # The grouped bar span is centred on its independently rendered category.
        # Series must be left-to-right and adjacent, not merely have correct heights.
        pair = [group[i] for group in marks]
        if (not close((pair[0][0] + pair[-1][0] + pair[-1][2]) / 2, center)
                or any(not close(a[0] + a[2], b[0]) for a, b in zip(pair, pair[1:]))):
            raise ChartError("capture: category and series positions differ")


def validate_line_geometry(chart, categories, centers, ticks, baseline, lines, circles):
    """Compare ordered actual points against the *observed* exact Decimal axis."""
    if (categories != chart["categories"] or len(centers) != len(categories)
            or not all(map(math.isfinite, centers)) or not ticks
            or any(a >= b for a, b in zip(centers, centers[1:]))):
        raise ChartError("capture: missing or ambiguous exact line categories")
    try:
        numeric = [(Decimal(label), y) for label, y in ticks]
    except InvalidOperation as error:
        raise ChartError("capture: invalid decimal axis label") from error
    if (any(not value.is_finite() or not math.isfinite(y) for value, y in numeric)
            or any(not (a[0] < b[0] and a[1] > b[1]) for a, b in zip(numeric, numeric[1:]))):
        raise ChartError("capture: invalid line axis order")
    low, bottom = numeric[0]
    high, top = numeric[-1]
    values = [v for series in chart["series"] for v in series["values"]]
    if low > min(values) or high < max(values):
        raise ChartError("capture: line axis does not cover source values")
    if low == high:
        if low != 0 or any(values):
            raise ChartError("capture: singleton axis requires all-zero values")
        def mapped(value):
            return bottom
    else:
        def mapped(value):
            return bottom + float((Decimal(value) - low) / (high - low)) * (top - bottom)
    if any(not close(y, mapped(value)) for value, y in numeric):
        raise ChartError("capture: nonuniform line axis")
    if (low <= 0 <= high):
        if baseline is None or not close(baseline, mapped(0)):
            raise ChartError("capture: line zero axis differs")
    elif baseline is not None:
        raise ChartError("capture: unexpected line zero axis")
    if len(lines) != len(chart["series"]) or len(circles) != len(lines):
        raise ChartError("capture: line series inventory differs")
    for vertices, points, series in zip(lines, circles, chart["series"]):
        if len(vertices) != len(categories) or len(points) != len(categories):
            raise ChartError("capture: line point inventory differs")
        for center, value, vertex, marker in zip(centers, series["values"], vertices, points):
            if (not close(vertex[0], center) or not close(marker[0], center)
                    or not close(vertex[1], mapped(value)) or not close(marker[1], mapped(value))
                    or not math.isfinite(marker[2]) or marker[2] <= 0):
                raise ChartError("capture: source line geometry differs")
    return {"ticks": [[label, y] for label, y in ticks], "zeroAxis": baseline}


def opaque_rgb(value):
    # The reviewed Tesserae palette uses computed opaque rgb() colors.
    # Explicit opacity is separate; a matching alpha-zero rgba() line,
    # marker and legend is not evidence of a visible series.
    match = re.fullmatch(r"rgb\(([0-9]{1,3}), ([0-9]{1,3}), ([0-9]{1,3})\)", value)
    return match is not None and all(int(channel) <= 255 for channel in match.groups())


def positive_px(value):
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?px", value):
        return False
    width = float(value[:-2])
    return math.isfinite(width) and width > 0


def visible_axis_style(style):
    return (style["visibility"] == "visible" and style["display"] != "none"
            and style["ancestorOpacity"] == 1
            and 0 < float(style["opacity"]) <= 1
            and 0 < float(style["strokeOpacity"]) <= 1
            and opaque_rgb(style["stroke"]) and positive_px(style["strokeWidth"]))


def validate_line_styles(styles, markers, samples, swatches):
    def visible(style):
        return (style["display"] != "none" and style["visibility"] == "visible"
                and style["opacity"] == "1" and style["ancestorOpacity"] == 1)
    def line_visible(style):
        return (visible(style) and opaque_rgb(style["stroke"])
                and style["strokeOpacity"] == "1" and style["fill"] == "none"
                and positive_px(style["strokeWidth"]))
    if (not styles or len(markers) != len(styles) or any(not line_visible(s) for s in styles)
            or any(not visible(m) or m["fillOpacity"] != "1" or m["fill"] != s["stroke"]
                   for s, group in zip(styles, markers) for m in group)):
        raise ChartError("capture: line or marker style differs")
    if len(styles) == 1:
        if samples or len(swatches) != 1 or not visible(swatches[0]) or swatches[0]["backgroundColor"] != styles[0]["stroke"]:
            raise ChartError("capture: line legend swatch differs")
    elif (swatches or len(samples) != len(styles) or samples != styles
          or len({s["strokeDasharray"] for s in styles}) != len(styles)
          or len({s["stroke"] for s in styles}) != len(styles)):
        raise ChartError("capture: line legend stroke differs")
    return [{key: s[key] for key in ("stroke", "strokeWidth", "strokeDasharray")} for s in styles]


def line_capture_facts(chart, card, svg, category_nodes):
    axis = svg.locator(".ts-view-axis")
    grid = svg.locator(".ts-view-gridline").all()
    labels = svg.locator('text[text-anchor="end"]').all()
    if axis.count() > 1 or len(grid) != len(labels) or not grid:
        raise ChartError("capture: unexpected line chart axis")
    if (svg.locator("line").count() != len(grid) + axis.count()
            or svg.locator("text").count() != len(labels) + category_nodes.count()
            or svg.locator(":scope > :not(line,text,polyline,circle)").count()):
        raise ChartError("capture: unexpected line plot shapes")
    def attr(node, name):
        return float(node.get_attribute(name))
    def style(node):
        return node.evaluate("""el => {
          const s = getComputedStyle(el);
          let ancestorOpacity = 1;
          for (let parent = el.parentElement; parent; parent = parent.parentElement) {
            ancestorOpacity *= Number(getComputedStyle(parent).opacity);
          }
          return {...Object.fromEntries([
            'stroke','strokeWidth','strokeDasharray','strokeOpacity','fill','fillOpacity',
            'visibility','display','opacity','backgroundColor'].map(k => [k,s[k]])), ancestorOpacity};
        }""")
    left, right = attr(grid[0], "x1"), attr(grid[0], "x2")
    viewport = svg.evaluate("el => { const b=el.viewBox.baseVal; return [b.x,b.y,b.width,b.height]; }")
    def horizontal(node):
        y = attr(node, "y1")
        mark_style = style(node)
        if (not close(y, attr(node, "y2")) or not left < right
                or not close(attr(node, "x1"), left) or not close(attr(node, "x2"), right)
                or not viewport[0] <= left < right <= viewport[0] + viewport[2]
                or not viewport[1] <= y <= viewport[1] + viewport[3]
                or not visible_axis_style(mark_style)):
            raise ChartError("capture: unexpected line axis geometry")
        return y
    tick_rows = [(t.text_content(), horizontal(g)) for g, t in zip(grid, labels)]
    centers = [attr(t, "x") for t in category_nodes.all()]
    if (any(not close(center, left + (right-left)*(i+0.5)/len(centers))
            for i, center in enumerate(centers))
            or any(not attr(t, "x") < left or not close(attr(t, "y"), y+4)
                   for t, (_, y) in zip(labels, tick_rows))):
        raise ChartError("capture: line axis labels differ from plot positions")
    lines, circles, styles, markers = [], [], [], []
    legend = card.locator(".ts-view-legend li").all()
    samples, swatches = [], []
    for index in range(len(chart["series"])):
        name = f".ts-view-series-{index}"
        line = svg.locator(f"polyline{name}")
        points = svg.locator(f"circle{name}").all()
        if line.count() != 1 or not all(p.is_visible() for p in points):
            raise ChartError("capture: expected visible line and markers")
        vertices = line.evaluate("el => Array.from(el.points, p => [p.x,p.y])")
        # SVGPointList stores float32; parse serialized coordinates to avoid
        # introducing quantization not present in renderer's source geometry.
        pairs = [tuple(map(float, pair.split(","))) for pair in line.get_attribute("points").split()]
        if (len(vertices) != len(pairs) or any(len(pair) != 2 for pair in pairs)
                or any(not math.isclose(a, b, rel_tol=0, abs_tol=1e-4)
                       for pair, vertex in zip(pairs, vertices) for a, b in zip(pair, vertex))):
            raise ChartError("capture: invalid line vertex list")
        lines.append(pairs)
        circles.append([tuple(attr(point, key) for key in ("cx", "cy", "r")) for point in points])
        styles.append(style(line)); markers.append([style(point) for point in points])
        item = legend[index]
        if len(chart["series"]) == 1:
            sample = item.locator(f"span{name}[aria-hidden=true]")
            if sample.count() != 1 or item.locator("svg").count() or not sample.is_visible():
                raise ChartError("capture: expected one visible legend swatch")
            swatches.append(style(sample))
        else:
            sample = item.locator("svg.ts-view-legend-sample[aria-hidden=true][focusable=false]")
            stroke = sample.locator(f"polyline{name}")
            if (sample.count() != 1 or stroke.count() != 1 or sample.locator("*").count() != 1
                    or not sample.is_visible()):
                raise ChartError("capture: expected separate visible legend line sample")
            sample_points = stroke.evaluate("el => Array.from(el.points, p => [p.x,p.y])")
            sample_box = sample.evaluate("el => {const b=el.viewBox.baseVal;return [b.x,b.y,b.width,b.height];}")
            if (len(sample_points) != 2 or not close(sample_points[0][1], sample_points[1][1])
                    or not sample_box[0] <= sample_points[0][0] < sample_points[1][0] <= sample_box[0]+sample_box[2]
                    or not sample_box[1] < sample_points[0][1] < sample_box[1]+sample_box[3]):
                raise ChartError("capture: unexpected legend sample geometry")
            samples.append(style(stroke))
    if (svg.locator("polyline").count() != len(lines)
            or svg.locator("circle").count() != sum(map(len, circles))):
        raise ChartError("capture: unexpected line marks")
    geometry = validate_line_geometry(chart, category_nodes.all_text_contents(),
        centers, tick_rows,
        horizontal(axis) if axis.count() else None, lines, circles)
    geometry["seriesStyles"] = validate_line_styles(styles, markers, samples, swatches)
    return geometry


def validate_text_bounds(boxes, categories, plot, clip):
    # CSS bounding boxes must fit the actual SVG and capture; a complete
    # textContent string alone does not prove the glyphs are displayed.
    def inside(box, boundary):
        return (box is not None and all(math.isfinite(box[k]) for k in ("x", "y", "width", "height"))
                and box["width"] > 0 and box["height"] > 0
                and box["x"] >= boundary["x"] - 0.1 and box["y"] >= boundary["y"] - 0.1
                and box["x"] + box["width"] <= boundary["x"] + boundary["width"] + 0.1
                and box["y"] + box["height"] <= boundary["y"] + boundary["height"] + 0.1)
    if not boxes or any(not inside(box, plot) or not inside(box, clip) for box in boxes):
        raise ChartError("capture: chart text extends outside plot or clip")
    if any(a["x"] + a["width"] > b["x"] + 0.1 for a, b in zip(categories, categories[1:])):
        raise ChartError("capture: category labels overlap")


def capture(html, chart, chromium, expected_version, playwright_version):
    # Playwright is optional for ordinary docgen; only this command needs it.
    if importlib.metadata.version("playwright") != playwright_version:
        raise ChartError("Playwright: version mismatch")
    if any(k.startswith(("PLAYWRIGHT_", "NODE_")) for k in os.environ):
        raise ChartError("capture: unset Playwright/Node environment overrides")
    from playwright.sync_api import sync_playwright, Error as PlaywrightError
    try:
        return browser_capture(html, chart, chromium, expected_version, sync_playwright)
    except PlaywrightError as error:
        raise ChartError("capture: browser command failed") from error


def browser_capture(html, chart, chromium, expected_version, sync_playwright):
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(chromium), args=RECIPE["arguments"])
        try:
            if browser.version != expected_version:
                raise ChartError("Chromium: version mismatch")
            context = browser.new_context(viewport=RECIPE["viewport"],
                                          device_scale_factor=RECIPE["deviceScaleFactor"],
                                          color_scheme=RECIPE["mode"], offline=True,
                                          locale=RECIPE["locale"], timezone_id=RECIPE["timezone"],
                                          service_workers="block")
            url = html.as_uri()
            unexpected = []
            def route(request_route):
                if request_route.request.url == url:
                    request_route.continue_()
                else:
                    unexpected.append(request_route.request.url)
                    request_route.abort()
            context.route("**/*", route)
            page = context.new_page()
            page.set_default_timeout(10000)
            page.goto(url)
            page.emulate_media(media=RECIPE["media"], color_scheme=RECIPE["mode"])
            page.evaluate("document.fonts.ready")
            card = page.locator(".ts-view-chart")
            if card.count() != 1 or page.url != url:
                raise ChartError("capture: expected only the model-derived chart")
            is_line = chart.get("kind") == "line"
            plot_selector = "svg.ts-view-plot" if is_line else "svg"
            title, svg, legend, table = (card.locator(s) for s in ("h2", plot_selector, ".ts-view-legend", "table"))
            if is_line and card.locator("svg").count() != (3 if len(chart["series"]) == 2 else 1):
                raise ChartError("capture: unexpected plot or legend SVG inventory")
            if (any(x.count() != 1 or not x.is_visible() for x in (title, svg, legend, table))
                    or title.inner_text() != chart["title"]
                    or card.locator(".ts-view-legend li").all_inner_texts() != chart["labels"][1:]
                    or card.locator("thead th").all_text_contents() != ["Category", *chart["labels"][1:]]
                    or card.locator("[id^=ts-chart-axis-note-]").count()
                    or not card.locator(".ts-view-chart-size").is_hidden()):
                raise ChartError("capture: unexpected title/legend/table or label fallback")
            actual = [r.locator("th,td").all_text_contents() for r in card.locator("tbody tr").all()]
            if actual != [[str(v) for v in row] for row in chart["rows"]]:
                raise ChartError("capture: exact values table differs")
            category_nodes = svg.locator('text[y="254"]')
            if is_line:
                facts = line_capture_facts(chart, card, svg, category_nodes)
            else:
                axis = svg.locator(".ts-view-axis")
                grid = svg.locator(".ts-view-gridline").all()
                labels = svg.locator('text[text-anchor="end"]').all()
                if axis.count() != 1 or len(grid) != len(labels):
                    raise ChartError("capture: unexpected chart axis")
                ticks = [(int(t.text_content()), float(g.get_attribute("y1"))) for g, t in zip(grid, labels)]
                groups = [[tuple(float(mark.get_attribute(name)) for name in ("x", "y", "width", "height"))
                           for mark in svg.locator(f"rect.ts-view-series-{i}").all()]
                          for i in range(len(chart["series"]))]
                if svg.locator("rect").count() != sum(map(len, groups)):
                    raise ChartError("capture: unexpected bar marks")
                validate_geometry(chart, category_nodes.all_text_contents(),
                                  [float(t.get_attribute("x")) for t in category_nodes.all()], ticks,
                                  float(axis.get_attribute("y1")), groups)
            box, head, plot, leg, tab = [x.bounding_box() for x in (card, title, svg, legend, table)]
            top, bottom = math.floor(head["y"] - 4), math.ceil(leg["y"] + leg["height"] + 4)
            clip = {"x": math.floor(box["x"] + 2), "y": top,
                    "width": math.floor(box["width"] - 4), "height": bottom - top}
            if (top < 0 or bottom > min(tab["y"], RECIPE["viewport"]["height"])
                    or clip["x"] < 0 or clip["x"] + clip["width"] > RECIPE["viewport"]["width"]
                    or clip["width"] <= 0 or clip["height"] <= 0
                    or any(top > b["y"] or bottom < b["y"] + b["height"]
                           or clip["x"] > b["x"] or clip["x"] + clip["width"] < b["x"] + b["width"]
                           for b in (head, plot, leg))):
                raise ChartError("capture: chart is clipped or layout differs")
            validate_text_bounds([t.bounding_box() for t in svg.locator("text").all()],
                                 [t.bounding_box() for t in category_nodes.all()], plot, clip)
            png = page.screenshot(clip=clip, animations="disabled", timeout=10000)
            if unexpected:
                raise ChartError("capture: unexpected resource request")
            return (png, clip, facts) if is_line else (png, clip)
        finally:
            browser.close()


def png_dimensions(data, clip):
    if len(data) > MAX_BYTES or not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ChartError("capture: expected bounded PNG")
    pos, dims, idat = 8, None, False
    while pos + 12 <= len(data):
        size, tag = struct.unpack_from(">I4s", data, pos)
        end = pos + size + 12
        if end > len(data):
            break
        payload = data[pos+8:end-4]
        if zlib.crc32(tag + payload) != struct.unpack_from(">I", data, end-4)[0]:
            break
        if tag == b"IHDR" and pos == 8 and size == 13:
            dims = list(struct.unpack_from(">II", payload))
        elif dims is None or tag == b"IHDR":
            break
        elif tag == b"IDAT":
            idat = idat or bool(size)
        elif tag == b"IEND":
            expected = [clip[k] * RECIPE["deviceScaleFactor"] for k in ("width", "height")]
            if size == 0 and end == len(data) and idat and dims == expected and all(dims):
                return dims
            break
        pos = end
    raise ChartError("capture: PNG framing or dimensions differ")


def derive(args, stage, bundle):
    generator = executable(args.diagramgen, args.diagramgen_sha256, "diagramgen")
    node = executable(args.node, args.node_sha256, "Node")
    chromium = executable(args.chromium, args.chromium_sha256, "Chromium")
    if run([node, "--version"], stage, "Node version").decode().strip() != args.node_version:
        raise ChartError("Node: version mismatch")
    src, chart, native = checked_native(args, stage, generator)
    report = file_bytes(args.report, "report model")
    binding = report_figure(json_bytes(report), chart)
    tesserae, snapshot = renderer_snapshot(args.tesserae, args.tesserae_revision, stage)
    html, projection = export_view(generator, src, chart, node, tesserae, stage)
    capture_result = capture(html, chart, chromium, args.chromium_version, args.playwright_version)
    png, clip = capture_result[:2]
    is_line = chart.get("kind") == "line"
    pixels = png_dimensions(png, clip)
    bundle.mkdir()
    figure = bundle / binding["figure"]["path"]
    figure.parent.mkdir(parents=True, exist_ok=True)
    figure.write_bytes(png)
    (bundle / "report.json").write_bytes(report)
    docgen.load_model(bundle / "report.json")
    receipt = {"receiptVersion": LINE_VERSION if is_line else VERSION, "native": native, "chart": chart,
               "projection": projection, "report": digest(report), "binding": binding,
               "tools": {"tesseraeRevision": args.tesserae_revision, "snapshot": snapshot,
                         "nodeVersion": args.node_version, "nodeSHA256": args.node_sha256,
                         "chromiumVersion": args.chromium_version, "chromiumSHA256": args.chromium_sha256,
                         "playwrightVersion": args.playwright_version},
               "capture": {"recipe": RECIPE, "clip": clip, "pixels": pixels,
                           "png": digest(png)}}
    if is_line:
        receipt["capture"]["line"] = capture_result[2]
    (bundle / "receipt.json").write_bytes(json_file(receipt))


def target_path(args):
    raw = args.target.absolute()
    target = directory(raw.parent, "output parent") / raw.name
    paths = [args.source, args.native, args.report, args.tesserae, args.diagramgen, args.node, args.chromium]
    for item in paths:
        path = item.resolve(strict=True)
        if target == path or target.is_relative_to(path) or path.is_relative_to(target):
            raise ChartError("handoff: overlaps input")
    return target


def inventory(root):
    entries = {}
    def fail(error):
        raise error
    for current, dirs, files in os.walk(root, followlinks=False, onerror=fail):
        for name in dirs:
            entry = Path(current) / name
            directory(entry, "handoff directory")
            entries[entry.relative_to(root).as_posix()] = "directory"
        for name in files:
            entry = Path(current) / name
            if not stat.S_ISREG(entry.lstat().st_mode):
                raise ChartError("handoff: expected regular file")
            entries[entry.relative_to(root).as_posix()] = "file"
    return entries


def prepare(args):
    target = target_path(args)
    if target.exists() or target.is_symlink():
        raise ChartError("handoff: output already exists")
    with TemporaryDirectory(prefix=".chart-handoff-", dir=target.parent) as tmp:
        stage = Path(tmp)
        bundle = stage / "handoff"
        derive(args, stage, bundle)
        if target.exists() or target.is_symlink():
            raise ChartError("handoff: output already exists")
        bundle.rename(target)


def check(args):
    target = directory(target_path(args), "handoff")
    with TemporaryDirectory(prefix=".chart-check-") as tmp:
        stage = Path(tmp)
        fresh = stage / "handoff"
        derive(args, stage, fresh)
        expected = inventory(fresh)
        if inventory(target) != expected:
            raise ChartError("handoff drift: inventory differs")
        for name, kind in expected.items():
            if kind == "file" and file_bytes(target / name, "handoff file") != file_bytes(fresh / name, "fresh file"):
                raise ChartError(f"handoff drift: {name} differs from fresh regeneration")
        docgen.load_model(target / "report.json")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("prepare", "check"):
        sub = commands.add_parser(command)
        for name in ("source", "native", "report", "diagramgen", "tesserae", "node", "chromium"):
            sub.add_argument(f"--{name}", type=Path, required=True)
        for name in ("diagramgen-sha256", "tesserae-revision", "node-sha256", "node-version",
                     "chromium-sha256", "chromium-version", "playwright-version"):
            sub.add_argument(f"--{name}", required=True)
        sub.add_argument("--out" if command == "prepare" else "--handoff", dest="target", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        (prepare if args.command == "prepare" else check)(args)
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError,
            importlib.metadata.PackageNotFoundError, tarfile.TarError) as error:
        print(f"chart_handoff: {error}", file=sys.stderr)
        return 2
    print(f"{'Prepared' if args.command == 'prepare' else 'Checked'} {args.target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
