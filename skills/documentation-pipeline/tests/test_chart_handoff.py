"""Narrow chart checks; real browser and native formats are qualified separately."""
import copy
import json
import os
import subprocess
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import zlib

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import chart_handoff as handoff


def model():
    return {"formatVersion": "diagram-json/v1", "profileVersion": "dashboard/v1",
            "id": "Demo", "title": "Demo", "datasets": [{"id": "D", "columns": [
                {"id": "Cat", "label": "Day", "type": "text"},
                {"id": "A", "label": "Placed", "type": "number"},
                {"id": "B", "label": "Shipped", "type": "number"}],
                "rows": [["Mon", 120, 96], ["Tue", 135, 130]]}],
            "widgets": [{"id": "ByDay", "kind": "bar", "title": "Orders",
                         "dataset": "D", "category": "Cat", "series": ["A", "B"]}],
            "layout": [["ByDay"]]}


def report(chart):
    return {"profileVersion": "documentation/v1", "audience": "Readers",
            "readerTasks": ["Read chart"], "pages": [{"id": "report", "title": "Report",
            "summary": "Example", "sections": [{"heading": "Results", "blocks": [
                {"type": "figure", "kind": "chart", "path": "assets/chart.png",
                 "alt": "Data chart", "caption": "Reviewed counts"},
                {"type": "table", "columns": chart["labels"],
                 "rows": [[str(v) for v in row] for row in chart["rows"]]}]}]}]}


def png(width, height):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress((b"\0" * (width * 3 + 1)) * height))
            + chunk(b"IEND", b""))


class ChartTests(unittest.TestCase):
    def setUp(self):
        self.chart = handoff.chart_data(model())

    def test_exact_source_label_and_order(self):
        self.assertEqual(self.chart["rows"], [["Mon",120,96],["Tue",135,130]])
        self.assertEqual(self.chart["labels"], ["Day","Placed","Shipped"])
        self.assertEqual(self.chart["series"][1]["values"], [96,130])

    def test_admitted_zero_and_max(self):
        m = model()
        m["datasets"][0]["rows"] = [["One",0,999999]]
        self.assertEqual(handoff.chart_data(m)["rows"], [["One",0,999999]])
        m["widgets"][0]["series"] = ["A"]
        self.assertEqual(handoff.chart_data(m)["series"], [{"label":"Placed","values":[0]}])

    def test_unsupported_model_variants(self):
        for key, value in [("profileVersion","process-diagram/v1"),("target","solid"),
                           ("layout",[["ByDay","ByDay"]]),("widgets",[]),("datasets",[])]:
            with self.subTest(key=key):
                m = model();m[key] = value
                with self.assertRaises(handoff.ChartError): handoff.chart_data(m)
        for v in [-1, 1.1, 1000000, True, "1", None]:
            with self.subTest(v=v):
                m = model();m["datasets"][0]["rows"][0][1] = v
                with self.assertRaises(handoff.ChartError): handoff.chart_data(m)
        for category in ["Mon","ABCDEFGHIJKL"," Mon","","A  B"]:
            with self.subTest(category=category):
                m = model();m["datasets"][0]["rows"][1][0] = category
                with self.assertRaises(handoff.ChartError): handoff.chart_data(m)

    def test_source_rejects_collapsed_labels(self):
        m=model();m["datasets"][0]["columns"][1]["label"]="A  B"
        with self.assertRaises(handoff.ChartError): handoff.chart_data(m)

    def test_visible_text_bounds_and_collision(self):
        plot={"x":10,"y":20,"width":100,"height":100};clip={"x":0,"y":0,"width":120,"height":140}
        a={"x":20,"y":40,"width":12,"height":10};b={"x":40,"y":40,"width":12,"height":10}
        handoff.validate_text_bounds([a,b],[a,b],plot,clip)
        for bad in [{**a,"x":5},{**a,"width":100},{**a,"height":0},None]:
            with self.assertRaises(handoff.ChartError):
                handoff.validate_text_bounds([bad,b],[bad,b],plot,clip)
        c={**b,"x":30}
        with self.assertRaises(handoff.ChartError): handoff.validate_text_bounds([a,c],[a,c],plot,clip)

    def test_report_exact_table(self):
        r = report(self.chart); binding = handoff.report_figure(r,self.chart)
        self.assertEqual(binding["table"]["location"],"pages[0].sections[0].blocks[1]")
        self.assertEqual(binding["figure"]["alt"],"Data chart")
        for operation in ("swapped", "order", "header", "missing", "extra_figure", "path", "kind"):
            with self.subTest(operation=operation):
                changed=copy.deepcopy(r); blocks=changed["pages"][0]["sections"][0]["blocks"]
                if operation=="swapped": blocks[1]["rows"][0][2],blocks[1]["rows"][1][2]=blocks[1]["rows"][1][2],blocks[1]["rows"][0][2]
                elif operation=="order": blocks[1]["rows"].reverse()
                elif operation=="header": blocks[1]["columns"][0]="Category"
                elif operation=="missing": blocks.pop()
                elif operation=="extra_figure": blocks.append(copy.deepcopy(blocks[0]))
                elif operation=="path": blocks[0]["path"]="../chart.png"
                else: blocks[0]["kind"]="diagram"
                with self.assertRaises(ValueError): handoff.report_figure(changed,self.chart)

    def test_geometry_detects_value_and_category_swaps(self):
        ticks=[(0,200),(200,0)]; categories=["Mon","Tue"]; centers=[20,80]
        groups=[[(10,80,10,120),(70,65,10,135)],
                [(20,104,10,96),(80,70,10,130)]]
        handoff.validate_geometry(self.chart,categories,centers,ticks,200,groups)
        for changed in [list(reversed(categories)),["1","2"]]:
            with self.assertRaises(handoff.ChartError):
                handoff.validate_geometry(self.chart,changed,centers,ticks,200,groups)
        bad=copy.deepcopy(groups);bad[1][0]=(20,70,10,130);bad[1][1]=(80,104,10,96)
        with self.assertRaises(handoff.ChartError):
            handoff.validate_geometry(self.chart,categories,centers,ticks,200,bad)
        bad=copy.deepcopy(groups);bad[1][0]=(21,104,10,96)
        with self.assertRaises(handoff.ChartError):
            handoff.validate_geometry(self.chart,categories,centers,ticks,200,bad)

    def test_png_framing_and_size(self):
        data=png(8,4);clip={"width":4,"height":2}
        self.assertEqual(handoff.png_dimensions(data,clip),[8,4])
        for bad in [data[:-1],data+b"x",b"x"+data[1:],data[:30]+b"\0"+data[31:],png(8,2)]:
            with self.assertRaises(handoff.ChartError): handoff.png_dimensions(bad,clip)

    def test_json_strict_and_regular_file(self):
        for bad in [b'{"a":1,"a":2}',b'{"a":NaN}']:
            with self.assertRaises(ValueError): handoff.json_bytes(bad)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/"a").write_bytes(b"abc");(root/"b").symlink_to(root/"a")
            self.assertEqual(handoff.file_bytes(root/"a","file"),b"abc")
            with self.assertRaises(handoff.ChartError): handoff.file_bytes(root/"b","file")


class LineTests(unittest.TestCase):
    def setUp(self):
        self.model = model()
        self.model["widgets"][0]["kind"] = "line"
        self.chart = handoff.chart_data(self.model)
        self.categories = ["Mon", "Tue"]
        self.centers = [40, 80]
        self.ticks = [("80", 220), ("100", 170), ("120", 120), ("140", 70), ("160", 20)]
        self.lines = [[(40, 120), (80, 82.5)], [(40, 180), (80, 95)]]
        self.circles = [[(x, y, 4) for x, y in line] for line in self.lines]

    def geometry(self, **changes):
        args = dict(chart=self.chart, categories=self.categories, centers=self.centers,
                    ticks=self.ticks, baseline=None, lines=self.lines, circles=self.circles)
        return handoff.validate_line_geometry(**(args | changes))

    def test_line_admission_and_bar_payload_compatibility(self):
        self.assertEqual(self.chart["kind"], "line")
        self.assertEqual({k:v for k,v in self.chart.items() if k != "kind"}, handoff.chart_data(model()))
        self.assertNotEqual(handoff.LINE_VERSION, handoff.VERSION)
        for operation in ("one", "extra", "collapsed", "duplicate", "fraction", "negative", "large"):
            m = copy.deepcopy(self.model); rows = m["datasets"][0]["rows"]
            if operation == "one": rows.pop()
            elif operation == "extra": rows.extend([[f"D{i}", 0, 1] for i in range(6)])
            elif operation == "collapsed": rows[0][0] = "A  B"
            elif operation == "duplicate": rows[0][0] = rows[1][0]
            elif operation == "fraction": rows[0][1] = 0.5
            elif operation == "negative": rows[0][1] = -1
            else: rows[0][1] = 1000000
            with self.subTest(operation=operation), self.assertRaises(handoff.ChartError):
                handoff.chart_data(m)
        self.assertEqual(handoff.report_figure(report(self.chart), self.chart)["table"]["rows"],
                         [["Mon", "120", "96"], ["Tue", "135", "130"]])

    def test_source_order_and_nonzero_axis(self):
        self.assertEqual(self.geometry()["zeroAxis"], None)
        bad = copy.deepcopy(self.circles); bad[1][0] = (40, 95, 4)
        vertices = copy.deepcopy(self.lines); vertices[0].reverse()
        for changed in (dict(circles=bad), dict(lines=vertices), dict(baseline=300),
                        dict(categories=["Tue", "Mon"]), dict(centers=[40, 40]),
                        dict(ticks=[("80",220),("100",160),("160",20)]),
                        dict(ticks=[("100",220),("160",20)]),
                        dict(ticks=[("80",220),("NaN",20)]),
                        dict(ticks=[("80",220),("bad",20)]),
                        dict(lines=self.lines[:1])):
            with self.subTest(changed=changed), self.assertRaises(handoff.ChartError):
                self.geometry(**changed)

    def test_decimal_and_singleton_zero_geometry(self):
        chart = copy.deepcopy(self.chart)
        chart["series"][0]["values"] = [999998, 999999]
        chart["series"][1]["values"] = [999999, 999998]
        lines = [[(40,220),(80,20)],[(40,20),(80,220)]]
        circles = [[(x,y,4) for x,y in line] for line in lines]
        ticks = [("999998",220),("999998.2",180),("999998.4",140),
                 ("999998.6",100),("999998.8",60),("999999",20)]
        self.assertEqual(self.geometry(chart=chart, ticks=ticks, lines=lines, circles=circles)["ticks"][1], ["999998.2",180])
        for series in chart["series"]: series["values"] = [0,0]
        lines = [[(40,125),(80,125)]]*2
        circles = [[(40,125,4),(80,125,4)]]*2
        self.geometry(chart=chart,ticks=[("0",125)],baseline=125,lines=lines,circles=circles)
        for baseline in (None,220):
            with self.assertRaises(handoff.ChartError):
                self.geometry(chart=chart,ticks=[("0",125)],baseline=baseline,lines=lines,circles=circles)
        chart["series"][0]["values"][0]=1
        with self.assertRaises(handoff.ChartError):
            self.geometry(chart=chart,ticks=[("0",125)],baseline=125,lines=lines,circles=circles)

    def test_observed_line_legend_and_marker_styles(self):
        style = dict(stroke="rgb(7, 107, 115)", strokeWidth="2.5px", strokeDasharray="none",
                     strokeOpacity="1", fill="none", fillOpacity="1", visibility="visible",
                     display="inline", opacity="1", ancestorOpacity=1, backgroundColor="rgba(0, 0, 0, 0)")
        other = dict(style, stroke="rgb(120, 70, 0)", strokeDasharray="6px, 4px")
        styles = [style, other]
        marks = [[dict(s,fill=s["stroke"]) for _ in range(2)] for s in styles]
        self.assertEqual(handoff.validate_line_styles(styles, marks, styles, [])[1]["strokeDasharray"],"6px, 4px")
        swatch = dict(style, backgroundColor=style["stroke"])
        handoff.validate_line_styles([style], marks[:1], [], [swatch])
        for sample in (dict(other,strokeDasharray="none"),dict(other,strokeWidth="1px"),dict(other,visibility="hidden"),dict(other,ancestorOpacity=0)):
            with self.assertRaises(handoff.ChartError):
                handoff.validate_line_styles(styles, marks, [style,sample], [])
        with self.assertRaises(handoff.ChartError):
            handoff.validate_line_styles(styles, [marks[0], [dict(marks[1][0],ancestorOpacity=0),marks[1][1]]], styles, [])
        with self.assertRaises(handoff.ChartError):
            handoff.validate_line_styles([style], marks[:1], [], [dict(swatch,backgroundColor="red")])
        with self.assertRaises(handoff.ChartError):
            handoff.validate_line_styles([style], marks[:1], [], [dict(swatch,ancestorOpacity=0)])


    def test_matching_transparent_plot_markers_and_legend_are_refused(self):
        invisible = dict(stroke="rgba(0, 0, 0, 0)", strokeWidth="2.5px",
                         strokeDasharray="none", strokeOpacity="1", fill="none",
                         fillOpacity="1", visibility="visible", display="inline", opacity="1", ancestorOpacity=1,
                         backgroundColor="rgba(0, 0, 0, 0)")
        visible = dict(invisible, stroke="rgb(120, 70, 0)", strokeDasharray="6px, 4px")
        for hidden in (invisible, dict(invisible,stroke="rgb(7, 107, 115)",strokeWidth="0px")):
            markers = [[dict(s,fill=s["stroke"])]*2 for s in (hidden,visible)]
            with self.assertRaises(handoff.ChartError):
                handoff.validate_line_styles([hidden,visible],markers,[hidden,visible],[])
            with self.assertRaises(handoff.ChartError):
                handoff.validate_line_styles([hidden],markers[:1],[],[dict(hidden,backgroundColor=hidden["stroke"])])

    def test_axis_requires_visible_color_and_positive_stroke_width(self):
        grid = dict(stroke="rgb(128, 148, 158)",strokeWidth="1px",strokeOpacity="0.45",
                    opacity="1",ancestorOpacity=1,visibility="visible",display="inline")
        self.assertTrue(handoff.visible_axis_style(grid))
        for update in [dict(stroke="rgba(0, 0, 0, 0)"),dict(stroke="none"),
                       dict(strokeWidth="0px"),dict(strokeWidth="infinite"),
                       dict(strokeOpacity="0"),dict(opacity="0"),dict(visibility="hidden"),
                       dict(display="none"),dict(ancestorOpacity=0),dict(ancestorOpacity=0.5),dict(stroke="rgb(256, 0, 0)")]:
            with self.subTest(update=update):
                self.assertFalse(handoff.visible_axis_style(dict(grid,**update)))


class IdentityTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        # executable() resolves paths; the temporary directory may be reached
        # through a symlink, such as /var on macOS.
        self.root=Path(self.tmp.name).resolve()

    def test_executable_identity(self):
        p=self.root/"tool";p.write_bytes(b"public-fixture");p.chmod(0o700)
        self.assertEqual(handoff.executable(p,handoff.digest(p.read_bytes())["sha256"],"tool"),p)
        with self.assertRaises(handoff.ChartError): handoff.executable(p,"0"*64,"tool")
        p.chmod(0o600)
        with self.assertRaises(handoff.ChartError):
            handoff.executable(p,handoff.digest(p.read_bytes())["sha256"],"tool")

    def test_native_manifest_and_inventory_are_checked_after_checker(self):
        src=self.root/"source.json";src.write_bytes(handoff.json_file(model()))
        native=self.root/"native";native.mkdir()
        (native/"model.json").write_bytes(src.read_bytes())
        (native/"dashboard.html").write_bytes(b"fake checked bundle")
        identity={"contract":"foundry-generator/v1","profile":"dashboard/v1",
                  "sourceSHA256":handoff.digest(src.read_bytes())["sha256"],"canonicalSHA256":"a"*64}
        manifest={"manifestVersion":"foundry-generator-manifest/v1","profile":"dashboard/v1",
                  "generator":{"id":"diagramgen","version":"fixture","toolchain":"fixture"},
                  "model":{"canonicalSHA256":"a"*64},
                  "files":[{"path":name,**handoff.digest((native/name).read_bytes())}
                           for name in ("model.json","dashboard.html")]}
        mf=native/"foundry-manifest.json";mf.write_bytes(handoff.json_file(manifest))
        args=SimpleNamespace(source=src,native=native,diagramgen_sha256="b"*64)
        with patch.object(handoff,"run",return_value=handoff.json_file(identity)):
            stage=self.root/"valid";stage.mkdir()
            _,chart,receipt=handoff.checked_native(args,stage,"fake")
            self.assertEqual(chart["rows"],handoff.chart_data(model())["rows"])
            self.assertEqual(receipt["source"],handoff.digest(src.read_bytes()))
            for i,modified in enumerate([
                {**manifest,"profile":"wrong"},
                {**manifest,"files":manifest["files"]+[manifest["files"][0]]},
                {**manifest,"files":[{**manifest["files"][0],"sha256":"c"*64},manifest["files"][1]]},
            ]):
                mf.write_bytes(handoff.json_file(modified));stage=self.root/f"invalid-{i}";stage.mkdir()
                with self.assertRaises(handoff.ChartError): handoff.checked_native(args,stage,"fake")
            mf.write_bytes(handoff.json_file(manifest))
            (native/"extra").write_text("extra");stage=self.root/"extra";stage.mkdir()
            with self.assertRaises(handoff.ChartError): handoff.checked_native(args,stage,"fake")

    def test_projection_rejects_mutation_before_render(self):
        chart=handoff.chart_data(model())
        view={"version":"tesserae/view/v1","rowSizes":[1],"components":[{
            "type":"bar","title":chart["title"],"categories":chart["categories"],"series":chart["series"]}]}
        with patch.object(handoff,"run",side_effect=[handoff.json_file(view),b"generated HTML"]) as run:
            html,receipt=handoff.export_view("fake",self.root/"src",chart,"fake",self.root,self.root)
            self.assertEqual(html.read_bytes(),b"generated HTML")
            self.assertEqual(receipt["raw"],handoff.digest(handoff.json_file(view)))
            self.assertEqual(run.call_count,2)
        for change in ("series","categories","extra","layout"):
            bad=copy.deepcopy(view)
            if change=="series": bad["components"][0]["series"][0]["values"].reverse()
            elif change=="categories": bad["components"][0]["categories"].reverse()
            elif change=="extra": bad["components"].append(copy.deepcopy(bad["components"][0]))
            else: bad["rowSizes"]=[2]
            with patch.object(handoff,"run",return_value=handoff.json_file(bad)) as run:
                with self.assertRaises(handoff.ChartError):
                    handoff.export_view("fake",self.root/"source",chart,"fake",self.root,self.root)
                self.assertEqual(run.call_count,1)

    def test_renderer_snapshot_clean_pin_and_dirty_refusal(self):
        repo=self.root/"renderer";repo.mkdir()
        def git(*args):
            return subprocess.check_output(["git","-C",str(repo),*args],stderr=subprocess.DEVNULL).decode().strip()
        git("init","-q");(repo/"bin").mkdir();(repo/"bin"/"tesserae.js").write_text("fixture")
        git("add",".");git("-c","user.name=Fixture","-c","user.email=fixture@example.invalid","commit","-qm","fixture")
        rev=git("rev-parse","HEAD")
        stage=self.root/"stage";stage.mkdir()
        snapshot,receipt=handoff.renderer_snapshot(repo,rev,stage)
        self.assertEqual((snapshot/"bin/tesserae.js").read_text(),"fixture")
        self.assertIn("sha256",receipt)
        with self.assertRaises(handoff.ChartError): handoff.renderer_snapshot(repo,"0"*40,stage)
        (repo/"untracked").write_text("unexpected")
        with self.assertRaises(handoff.ChartError): handoff.renderer_snapshot(repo,rev,stage)
        (repo/"untracked").unlink()
        # Local Git attributes are not a tracked modification, but can omit
        # a reviewed file from git archive or substitute its exact bytes.
        attr=repo/".git/info/attributes";attr.write_text("bin/tesserae.js export-ignore\n")
        self.assertEqual(git("status","--porcelain"),"")
        omitted=self.root/"omitted";omitted.mkdir()
        with self.assertRaisesRegex(handoff.ChartError,"inventory differs"):
            handoff.renderer_snapshot(repo,rev,omitted)
        attr.unlink()
        sub=repo/"bin/tesserae.js";sub.write_text("$Format:%H$")
        git("add",".");git("-c","user.name=Fixture","-c","user.email=fixture@example.invalid","commit","-qm","format")
        revision=git("rev-parse","HEAD");attr.write_text("bin/tesserae.js export-subst\n")
        self.assertEqual(git("status","--porcelain"),"")
        transformed=self.root/"transformed";transformed.mkdir()
        with self.assertRaisesRegex(handoff.ChartError,"blob or mode differs"):
            handoff.renderer_snapshot(repo,revision,transformed)
        attr.unlink();(repo/"bin/tesserae.js").write_text("changed")
        with self.assertRaises(handoff.ChartError): handoff.renderer_snapshot(repo,rev,stage)

    def test_capture_tool_and_env_refusal_without_browser(self):
        with patch.object(handoff.importlib.metadata,"version",return_value="1.0"):
            with self.assertRaises(handoff.ChartError):
                handoff.capture(self.root/"html",{},"fake","fake","different")
            with patch.dict(os.environ,{"PLAYWRIGHT_NODEJS_PATH":"foreign"}):
                with self.assertRaises(handoff.ChartError):
                    handoff.capture(self.root/"html",{},"fake","fake","1.0")


class StagingTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        for name in ("source","report","diagramgen","node","chromium"):
            (self.root/name).write_text(name)
        for name in ("native","tesserae"):
            (self.root/name).mkdir()
        self.args=SimpleNamespace(**{name:self.root/name for name in (
            "source","report","diagramgen","node","chromium","native","tesserae")},target=self.root/"handoff")

    def derive(self,args,stage,bundle):
        bundle.mkdir();(bundle/"report.json").write_text("{}");(bundle/"chart.png").write_bytes(b"actual")
        (bundle/"receipt.json").write_bytes(handoff.json_file({"png":handoff.digest(b"actual")}))

    def test_prepare_and_check_refuse_stale_self_consistent_receipt(self):
        with patch.object(handoff,"derive",side_effect=self.derive), patch.object(handoff.docgen,"load_model"):
            handoff.prepare(self.args);handoff.check(self.args)
            (self.args.target/"chart.png").write_bytes(b"stale")
            (self.args.target/"receipt.json").write_bytes(handoff.json_file({"png":handoff.digest(b"stale")}))
            before={p.name:p.read_bytes() for p in self.args.target.iterdir()}
            with self.assertRaises(handoff.ChartError): handoff.check(self.args)
            self.assertEqual(before,{p.name:p.read_bytes() for p in self.args.target.iterdir()})
            with self.assertRaises(handoff.ChartError): handoff.prepare(self.args)

    def test_failed_stage_no_publication(self):
        def fail(args,stage,bundle):
            bundle.mkdir();(bundle/"partial").write_bytes(b"partial")
            raise handoff.ChartError("failure")
        with patch.object(handoff,"derive",side_effect=fail):
            with self.assertRaises(handoff.ChartError): handoff.prepare(self.args)
        self.assertFalse(self.args.target.exists())
        self.assertFalse(list(self.root.glob(".chart-handoff-*")))

    def test_overlap_link_and_inventory(self):
        self.args.target=self.args.native/"new"
        with self.assertRaises(handoff.ChartError): handoff.prepare(self.args)
        self.args.target=self.root/"handoff";self.args.target.symlink_to(self.root/"missing")
        with self.assertRaises(handoff.ChartError): handoff.prepare(self.args)
        self.args.target.unlink()
        with patch.object(handoff,"derive",side_effect=self.derive), patch.object(handoff.docgen,"load_model"):
            handoff.prepare(self.args)
            (self.args.target/"extra").symlink_to(self.args.source)
            with self.assertRaises(handoff.ChartError): handoff.check(self.args)


if __name__ == "__main__":
    unittest.main()
