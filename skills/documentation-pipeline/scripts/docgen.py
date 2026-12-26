#!/usr/bin/env python3
"""Validate a documentation model and render a local publication bundle."""

import argparse
from base64 import b64encode
import json
import os
from pathlib import Path
import re
import shutil
from string import Template
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

ASSETS = Path(__file__).resolve().parents[1] / "assets"
FORMATS = ("markdown", "html", "docx", "pdf")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
IMAGE_PATH = re.compile(r"(?:[a-z0-9_-]+/)*[a-z0-9_-]+\.(?:png|jpe?g)")
BLOCK_FIELDS = {
    "text": ("text",),
    "steps": ("items",),
    "bullets": ("items",),
    "table": ("columns", "rows"),
    "code": ("language", "code"),
    "figure": ("kind", "path", "alt", "caption"),
    "links": ("items",),
}


class ModelError(ValueError):
    """The input does not match the publication model."""


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ModelError(f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def fields(obj, path, required, optional=()):
    if not isinstance(obj, dict):
        raise ModelError(f"{path}: expected an object")
    missing = sorted(set(required) - obj.keys())
    unknown = sorted(obj.keys() - set(required) - set(optional))
    if missing:
        raise ModelError(f"{path}: missing {', '.join(missing)}")
    if unknown:
        raise ModelError(f"{path}: unknown field {', '.join(unknown)}")


def string(value, path, multiline=False):
    if not isinstance(value, str) or not value.strip():
        raise ModelError(f"{path}: expected nonempty text")
    for char in value:
        point = ord(char)
        if multiline and char in "\n\t":
            continue
        if point < 32 or 127 <= point <= 159 or 0xD800 <= point <= 0xDFFF:
            raise ModelError(f"{path}: unexpected control character or surrogate")
    if not multiline and value != value.strip():
        raise ModelError(f"{path}: remove leading or trailing whitespace")
    return value


def array(value, path):
    if not isinstance(value, list) or not value:
        raise ModelError(f"{path}: expected a nonempty array")
    return value


def strings(value, path):
    for index, item in enumerate(array(value, path)):
        string(item, f"{path}[{index}]")


def slug(value, path):
    if not SLUG.fullmatch(string(value, path)):
        raise ModelError(f"{path}: use lowercase letters, digits and single hyphens")
    return value


def media_bytes(root, source, path):
    if not IMAGE_PATH.fullmatch(source):
        raise ModelError(f"{path}: use a relative lowercase PNG or JPEG path")
    try:
        file = (root / source).resolve(strict=True)
        if not file.is_relative_to(root) or not file.is_file():
            raise ModelError(f"{path}: image must be a file inside the model directory")
        data = file.read_bytes()
    except (OSError, RuntimeError) as error:
        raise ModelError(f"{path}: cannot read image {source!r}: {error}") from error
    signature = b"\x89PNG\r\n\x1a\n" if source.endswith(".png") else b"\xff\xd8\xff"
    if not data.startswith(signature):
        raise ModelError(f"{path}: image signature does not match its extension")
    return data


def validate_block(block, path, root, media):
    if not isinstance(block, dict):
        raise ModelError(f"{path}: expected an object")
    kind = string(block.get("type"), f"{path}.type")
    if kind not in BLOCK_FIELDS:
        raise ModelError(f"{path}.type: unknown block type {kind!r}")
    fields(block, path, ("type", *BLOCK_FIELDS[kind]))

    if kind == "text":
        string(block["text"], f"{path}.text")
    elif kind in ("steps", "bullets"):
        strings(block["items"], f"{path}.items")
    elif kind == "code":
        slug(block["language"], f"{path}.language")
        string(block["code"], f"{path}.code", multiline=True)
    elif kind == "table":
        strings(block["columns"], f"{path}.columns")
        for index, row in enumerate(array(block["rows"], f"{path}.rows")):
            cell_path = f"{path}.rows[{index}]"
            strings(row, cell_path)
            if len(row) != len(block["columns"]):
                raise ModelError(f"{cell_path}: expected {len(block['columns'])} cells")
    elif kind == "figure":
        for name in BLOCK_FIELDS[kind]:
            string(block[name], f"{path}.{name}")
        if block["kind"] not in ("diagram", "chart", "image"):
            raise ModelError(f"{path}.kind: expected diagram, chart or image")
        source = block["path"]
        if source not in media:
            media[source] = media_bytes(root, source, f"{path}.path")
    elif kind == "links":
        for index, link in enumerate(array(block["items"], f"{path}.items")):
            item_path = f"{path}.items[{index}]"
            fields(link, item_path, ("label", "url"))
            string(link["label"], f"{item_path}.label")
            url = string(link["url"], f"{item_path}.url")
            try:
                parsed = urlsplit(url)
                valid = parsed.scheme in ("http", "https") and parsed.hostname
            except ValueError:
                valid = False
            if not valid or re.search(r'[\s<>"\\]', url):
                raise ModelError(f"{item_path}.url: expected an absolute HTTP(S) URL")


def load_model(model_path):
    model_path = model_path.resolve(strict=True)
    model = json.loads(model_path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    fields(model, "model", ("profileVersion", "audience", "readerTasks", "pages"), ("language",))
    if model["profileVersion"] != "documentation/v1":
        raise ModelError("profileVersion: expected documentation/v1")
    string(model["audience"], "audience")
    strings(model["readerTasks"], "readerTasks")
    language = string(model.get("language", "en"), "language")
    if not re.fullmatch(r"[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8})*", language):
        raise ModelError("language: expected a language tag such as en or en-AU")

    pages, children, media = {}, {}, {}
    root = model_path.parent
    for index, page in enumerate(array(model["pages"], "pages")):
        path = f"pages[{index}]"
        fields(page, path, ("id", "title", "summary", "sections"), ("parent",))
        page_id = slug(page["id"], f"{path}.id")
        if page_id in pages:
            raise ModelError(f"{path}.id: duplicate ID {page_id!r}")
        pages[page_id] = page
        parent = slug(page["parent"], f"{path}.parent") if "parent" in page else None
        children.setdefault(parent, []).append(page_id)
        string(page["title"], f"{path}.title")
        string(page["summary"], f"{path}.summary")

        headings = set()
        for section_index, section in enumerate(array(page["sections"], f"{path}.sections")):
            section_path = f"{path}.sections[{section_index}]"
            fields(section, section_path, ("heading", "blocks"))
            heading = string(section["heading"], f"{section_path}.heading").casefold()
            if heading in headings or heading == "related pages":
                raise ModelError(f"{section_path}.heading: duplicate or reserved heading")
            headings.add(heading)
            for block_index, block in enumerate(array(section["blocks"], f"{section_path}.blocks")):
                validate_block(block, f"{section_path}.blocks[{block_index}]", root, media)

    roots = children.get(None, [])
    if len(roots) != 1:
        raise ModelError("pages: exactly one page must omit parent")
    for parent in children.keys() - {None}:
        if parent not in pages:
            raise ModelError(f"pages: unknown parent {parent!r}")

    # Each page has one parent, so pages unreachable from the root form or
    # descend from a cycle. Siblings keep their declared order.
    order, pending = [], roots.copy()
    while pending:
        page_id = pending.pop()
        order.append(page_id)
        pending.extend(reversed(children.get(page_id, [])))
    if len(order) != len(pages):
        raise ModelError("pages: parent cycle leaves pages unreachable from the root")
    return pages, children, order, media, language


def inline(text):
    escaped = re.sub(r'([\\*_#`\[\]{}<>|~$^@&])', r'\\\1', text)
    return re.sub(r'^(?:[-+:.=]|[0-9]+[.)](?=\s|$))',
                  lambda match: match[0][:-1] + "\\" + match[0][-1], escaped)


def link(label, destination, image=False):
    marker = "!" if image else ""
    return f"{marker}[{inline(label)}]({destination})"


def diagram_download(block, media):
    source = block["path"]
    subtype = "png" if source.endswith(".png") else "jpeg"
    payload = b64encode(media[source]).decode("ascii")
    target = f"data:image/{subtype};base64,{payload}"
    label = "Download full-size diagram: " + block["alt"]
    filename = Path(source).name
    return f'::: {{.diagram-download}}\n{link(label, target)}{{download="{filename}"}}\n:::'


def render_block(block, download_media=None):
    kind = block["type"]
    if kind == "text":
        return inline(block["text"])
    if kind == "steps":
        return "\n".join(f"{index}. {inline(item)}" for index, item in enumerate(block["items"], 1))
    if kind == "bullets":
        return "\n".join(f"- {inline(item)}" for item in block["items"])
    if kind == "table":
        rows = [block["columns"], [":---"] * len(block["columns"]), *block["rows"]]
        return "\n".join(
            "| " + " | ".join(row if index == 1 else map(inline, row)) + " |"
            for index, row in enumerate(rows)
        )
    if kind == "code":
        code = block["code"]
        longest_run = max(map(len, re.findall(r"`+", code)), default=0)
        fence = "`" * max(3, longest_run + 1)
        if not code.endswith("\n"):
            code += "\n"
        return f"{fence}{block['language']}\n{code}{fence}"
    if kind == "figure":
        picture = link(block["alt"], "assets/" + block["path"], image=True)
        figure = f"{picture}\n\n*{inline(block['caption'])}*"
        if download_media is not None and block["kind"] == "diagram":
            figure += "\n\n" + diagram_download(block, download_media)
        return figure
    if kind == "links":
        return "\n".join("- " + link(item["label"], f"<{item['url']}>") for item in block["items"])
    raise AssertionError(f"Unvalidated block type: {kind}")


def render_page(page, pages, children, template, target, *, download_media=None):
    page_id = page["id"]
    is_book = target == "book"
    related = children.get(page_id, [])
    if not is_book and "parent" in page:
        related = [page["parent"], *related]

    links = []
    for related_id in related:
        label = pages[related_id]["title"]
        if related_id == page.get("parent"):
            label = "Back to " + label
        destination = "#page-" + related_id if is_book else related_id + target
        links.append("- " + link(label, destination))

    sections = []
    for index, section in enumerate(page["sections"], 1):
        heading = "## " + inline(section["heading"])
        if is_book:
            heading += f" {{#section-{page_id}-{index}}}"
        parts = [heading]
        previous_list = None
        for block in section["blocks"]:
            list_type = {"steps": "ordered", "bullets": "unordered", "links": "unordered"}.get(block["type"])
            if list_type and list_type == previous_list:
                parts.append("---")
            parts.append(render_block(block, download_media))
            previous_list = list_type
        sections.append("\n\n".join(parts))

    related_heading = "## Related pages"
    title = "# " + inline(page["title"])
    if is_book:
        title += f" {{#page-{page_id}}}"
        related_heading += f" {{#navigation-{page_id}}}"
    navigation = related_heading + "\n\n" + "\n".join(links) if links else ""
    return template.substitute(
        title=title, summary=inline(page["summary"]), sections="\n\n".join(sections),
        navigation=navigation,
    ).rstrip() + "\n"


def copy_media(media, directory):
    for source, data in media.items():
        target = directory / "assets" / source
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)


def convert(workdir, source, *arguments):
    # All images are local, and the model cannot supply command options or raw HTML.
    data_dir = Path(workdir) / ".pandoc-data"
    home_dir = Path(workdir) / ".pandoc-home"
    config_dir = Path(workdir) / ".pandoc-config"
    for directory in (data_dir, home_dir, config_dir):
        directory.mkdir(exist_ok=True)
    env = os.environ.copy()
    env.update({
        "HOME": str(home_dir),
        "USERPROFILE": str(home_dir),
        "APPDATA": str(config_dir),
        "XDG_CONFIG_HOME": str(config_dir),
        "PANDOC_DATA_DIR": str(data_dir),
    })
    env.pop("PANDOC_DATA_DIRS", None)
    command = ["pandoc", f"--data-dir={data_dir}",
               "--from=markdown-raw_html-raw_tex-smart-citations-implicit_figures",
               "--resource-path=.", "--fail-if-warnings", str(source), *arguments]
    result = subprocess.run(command, cwd=workdir, env=env, capture_output=True, text=True, check=False)
    if result.returncode:
        raise ModelError(f"export failed: {result.stderr.strip() or result.returncode}")


def build(data, destination, formats, *, html_diagram_downloads=False):
    if html_diagram_downloads and "html" not in formats:
        raise ModelError("--html-diagram-downloads requires HTML output")
    if destination.exists() or destination.is_symlink():
        raise ModelError(f"output already exists: {destination}")
    required = []
    if formats - {"markdown"}:
        required.append("pandoc")
    if "pdf" in formats:
        required.append("typst")
    for executable in required:
        if not shutil.which(executable):
            raise ModelError(f"{executable} is required for the requested formats")

    pages, children, order, media, language = data
    lang = ("--metadata", f"lang={language}")
    template = Template((ASSETS / "page.md.tmpl").read_text(encoding="utf-8"))
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".docgen-", dir=destination.parent) as staging:
        workdir = Path(staging)
        bundle = workdir / "bundle"
        bundle.mkdir()
        if formats - {"markdown"}:
            copy_media(media, workdir)

        if "markdown" in formats:
            markdown = bundle / "markdown"
            markdown.mkdir()
            copy_media(media, markdown)
            for page_id in order:
                body = render_page(pages[page_id], pages, children, template, ".md")
                (markdown / f"{page_id}.md").write_text(body, encoding="utf-8")
        if "html" in formats:
            html = bundle / "html"
            html.mkdir()
            for page_id in order:
                page = pages[page_id]
                source = workdir / "page.md"
                print_options = ()
                downloads = None
                if html_diagram_downloads and any(
                    block["type"] == "figure" and block["kind"] == "diagram"
                    for section in page["sections"] for block in section["blocks"]
                ):
                    downloads = media
                    header = workdir / "diagram-download-print.html"
                    header.write_text(
                        "<style>@media print { .diagram-download { display: none !important; } }</style>\n",
                        encoding="utf-8",
                    )
                    print_options = ("--include-in-header", str(header))
                source.write_text(
                    render_page(page, pages, children, template, ".html", download_media=downloads),
                    encoding="utf-8",
                )
                convert(workdir, source, "--standalone", "--embed-resources", "--to=html5",
                        *lang, "--metadata", f"pagetitle={page['title']}",
                        "--css", str(ASSETS / "blog.css"), *print_options,
                        "--output", str(html / f"{page_id}.html"))
        if formats & {"docx", "pdf"}:
            book = workdir / "book.md"
            book.write_text("\n".join(
                render_page(pages[page_id], pages, children, template, "book") for page_id in order
            ), encoding="utf-8")
            if "docx" in formats:
                convert(workdir, book, *lang, "--output", str(bundle / "publication.docx"))
            if "pdf" in formats:
                # Set PDF metadata only; keep model text out of Typst source.
                pdf_metadata = workdir / "title.typ"
                pdf_metadata.write_text('#set document(title: sys.inputs.at("foundry-title"))\n', encoding="utf-8")
                convert(workdir, book, *lang, "--pdf-engine=typst",
                        "--include-before-body", str(pdf_metadata),
                        f"--pdf-engine-opt=--input=foundry-title={pages[order[0]]['title']}",
                        "--variable=papersize:a4", "--variable=fontsize:12pt",
                        "--variable=linkcolor:185686", "--output", str(bundle / "publication.pdf"))

        if destination.exists() or destination.is_symlink():
            raise ModelError(f"output already exists: {destination}")
        bundle.rename(destination)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="check a model and its local media")
    validate.add_argument("model", type=Path)
    generate = commands.add_parser("build", help="render a bundle into a new directory")
    generate.add_argument("model", type=Path)
    generate.add_argument("--out", type=Path, required=True)
    generate.add_argument("--format", action="append", choices=FORMATS,
                          help="repeat to select formats (default: all)")
    generate.add_argument("--html-diagram-downloads", action="store_true",
                          help="add offline original-image downloads for diagrams in HTML")
    args = parser.parse_args(argv)

    try:
        data = load_model(args.model)
        if args.command == "build":
            build(data, args.out.absolute(), set(args.format or FORMATS),
                  html_diagram_downloads=args.html_diagram_downloads)
            print(f"Built {args.out}")
        else:
            print(f"Valid {args.model}")
    except (OSError, ValueError) as error:
        print(f"docgen: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
