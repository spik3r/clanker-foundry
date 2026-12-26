#!/usr/bin/env python3
"""Check generated pack models and artifacts against frozen acceptance literals."""

import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import zipfile
import zlib
from xml.etree import ElementTree as ET


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        if data.strip():
            self.parts.append(data.strip())


class Refusal(Exception):
    pass


def require(condition, message):
    if not condition:
        raise Refusal(message)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def html_text(path):
    parser = VisibleText()
    parser.feed(path.read_text(encoding="utf-8"))
    return " ".join(parser.parts)


def docx_text(path):
    with zipfile.ZipFile(path) as archive:
        xml = ET.fromstring(archive.read("word/document.xml"))
    namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    texts = [element.text or "" for element in xml.findall(".//w:t", namespace)]
    tables = len(xml.findall(".//w:tbl", namespace))
    headings = len(xml.findall(".//w:pStyle[@w:val='Heading1']/..", namespace))
    return " ".join(texts), tables, headings


def pdf_text(path):
    raw = path.read_bytes()
    size = re.search(rb"/MediaBox\s*\[\s*0\s+0\s+([0-9.]+)\s+([0-9.]+)\s*\]", raw)
    require(size is not None, "PDF is missing a page MediaBox")
    width, height = map(float, size.groups())
    require((width, height) == (612.0, 792.0), "PDF page geometry is not Letter")
    page_count = raw.count(b"/Type /Page\n")
    require(page_count >= 1, "PDF has no page objects")
    streams = re.findall(rb"\nstream\n(.*?)\nendstream", raw, re.S)
    bodies = []
    for stream in streams:
        try:
            bodies.append(zlib.decompress(stream))
        except zlib.error:
            continue
        if len(bodies) == page_count:
            break
    require(len(bodies) == page_count, "PDF page text streams could not be inspected")
    strings = []
    for body in bodies:
        for match in re.finditer(rb"\(((?:\\.|[^\\)])*)\)Tj", body):
            encoded = match.group(1)
            encoded = re.sub(rb"\\([\\()])", rb"\1", encoded)
            if len(encoded) % 2 == 0 and encoded[::2].count(0) >= len(encoded) // 2 * 0.9:
                strings.append(encoded.decode("utf-16-be", errors="replace"))
            else:
                strings.append(encoded.decode("latin-1", errors="replace"))
    return " ".join(strings), page_count


def assert_visible(text, tokens, label):
    normalized = " ".join(text.split())
    for token in tokens:
        require(token in normalized, f"{label} is missing visible text {token!r}")


def accepted_measure_items(period):
    ci = period["ci"]
    deployments = period["deployments"]
    alerts = period["alerts"]
    return [
        ("CI runs", ci["total"]),
        ("CI passed", ci["passed"]),
        ("CI blocked", ci["blocked"]),
        ("CI awaiting evidence", ci["awaitingEvidence"]),
        ("Deployments planned", deployments["planned"]),
        ("Deployments successful", deployments["successful"]),
        ("Deployments rolled back", deployments["rolledBack"]),
        ("Deployments in window", deployments["inWindow"]),
        ("Alerts paged", alerts["paged"]),
        ("Alerts acknowledged within 15 minutes", alerts["acknowledgedWithin15Minutes"]),
        ("Alerts acknowledged after 15 minutes", alerts["late"]),
    ]


def accepted_summary(period):
    ci, deployments, alerts = period["ci"], period["deployments"], period["alerts"]
    rollback_verb = "was" if deployments["rolledBack"] == 1 else "were"
    window_verb = "remains" if deployments["inWindow"] == 1 else "remain"
    late_verb = "was" if alerts["late"] == 1 else "were"
    return (
        f"{ci['passed']} of {ci['total']} CI runs passed; {ci['blocked']} were blocked and "
        f"{ci['awaitingEvidence']} awaited evidence. {deployments['successful']} of "
        f"{deployments['planned']} deployments completed successfully; {deployments['rolledBack']} "
        f"{rollback_verb} rolled back and {deployments['inWindow']} {window_verb} in-window. "
        f"{alerts['acknowledgedWithin15Minutes']} of {alerts['paged']} alerts were acknowledged "
        f"within 15 minutes; {alerts['late']} {late_verb} late."
    )


def check_source_and_models(pack, project, expected):
    from project_models import verify_source

    facts = verify_source(pack / "source/facts.json", pack / "source/source-pin.json")
    trace = load(pack / "models/traceability.json")
    require(facts["sourceVersion"] == "weekly-progress-source/v1", "unknown source version")
    require(facts["periods"] == expected["periods"], "source facts differ from independent acceptance literals")

    architecture = load(project / "models/architecture.json")
    actual_nodes = sorted(
        ({"id": node["id"], "label": node["label"], "kind": node["kind"]} for node in architecture["nodes"]),
        key=lambda node: node["id"],
    )
    expected_nodes = sorted(expected["architecture"]["nodes"], key=lambda node: node["id"])
    require(actual_nodes == expected_nodes, "architecture nodes differ from independent acceptance")
    kind_map = {
        source_kind: projection["modelKind"]
        for source_kind, projection in trace["architectureKindProjection"].items()
    }
    mapped_nodes = sorted(
        ({"id": trace["architectureIds"][component["id"]], "label": component["name"], "kind": kind_map[component["kind"]]}
         for component in facts["system"]["components"]),
        key=lambda node: node["id"],
    )
    require(mapped_nodes == actual_nodes, "architecture nodes do not bind back to source components")
    actual_edges = {(link["from"], link["to"]) for link in architecture["links"]}
    expected_edges = {tuple(edge) for edge in expected["architecture"]["edges"]}
    require(actual_edges == expected_edges, "architecture relationships differ from independent acceptance")
    links_by_id = {link["id"]: (link["from"], link["to"]) for link in architecture["links"]}
    mapped_edges = set()
    for binding in trace["architectureLinks"]:
        source_edge = tuple(binding["source"])
        mapped_edges.add((trace["architectureIds"][source_edge[0]], trace["architectureIds"][source_edge[1]]))
        require(links_by_id[binding["modelId"]] == (trace["architectureIds"][source_edge[0]], trace["architectureIds"][source_edge[1]]), "architecture link binding endpoint mismatch")
    source_edges = {
        (trace["architectureIds"][source_edge[0]], trace["architectureIds"][source_edge[1]])
        for source_edge in facts["system"]["dependencies"]
    }
    require(mapped_edges == source_edges == actual_edges, "architecture links do not bind back to source dependencies")

    process = load(project / "models/process.json")
    actual_flows = {(flow["from"], flow["to"], flow.get("label", "")) for flow in process["flows"]}
    expected_flows = {
        tuple(flow) for flow in expected["processFlows"] + expected["structuralProcessFlows"]
    }
    require(actual_flows == expected_flows, "process relationships differ from independent acceptance")
    process_nodes = {node["id"]: node for node in process["nodes"]}
    for source_step in facts["process"]["steps"]:
        model_id = trace["processIds"][source_step["id"]]
        node = process_nodes[model_id]
        require(node["label"] == source_step["label"] and node["lane"] == trace["processLaneIds"][source_step["lane"]], "process step binding mismatch")
    model_flows = {flow["id"]: (flow["from"], flow["to"], flow.get("label", "")) for flow in process["flows"]}
    mapped_process_flows = set()
    for binding in trace["processFlows"]:
        source_from, source_to, label = binding["source"]
        projected = (trace["processIds"][source_from], trace["processIds"][source_to], label)
        require(model_flows[binding["modelId"]] == projected, "process flow binding mismatch")
        mapped_process_flows.add(projected)
    source_process_flows = {
        (trace["processIds"][source_from], trace["processIds"][source_to], label)
        for source_from, source_to, label in facts["process"]["flows"]
    }
    require(mapped_process_flows == source_process_flows, "process model has missing or extra source-backed flows")

    expected_ids = [period["id"] for period in expected["periods"]]
    for period in expected["periods"]:
        dashboard = load(project / f"models/dashboard-{period['id']}.json")
        report = load(project / f"models/report-{period['id']}.json")["progress"]
        dashboard_data = load(project / f"data/{period['id']}.json")
        template_bytes = (pack / "models/dashboard-template.json").read_bytes()
        template_sha = hashlib.sha256(template_bytes).hexdigest()
        require(dashboard_data["templateSHA256"] == template_sha, f"{period['id']} dashboard template pin mismatch")
        widgets = {widget["id"]: widget for widget in dashboard["widgets"]}
        require(widgets["Period"]["value"] == period["ending"], f"{period['id']} dashboard period mismatch")
        require(widgets["CIRuns"]["value"] == str(period["ci"]["total"]), f"{period['id']} CI total mismatch")
        require(widgets["DeploymentsDone"]["value"] == f"{period['deployments']['successful']} / {period['deployments']['planned']}", f"{period['id']} deployment stat mismatch")
        require(widgets["AlertsPaged"]["value"] == str(period["alerts"]["paged"]), f"{period['id']} paged alert stat mismatch")
        require(widgets["AlertsWithin15m"]["value"] == str(period["alerts"]["acknowledgedWithin15Minutes"]), f"{period['id']} timely alert stat mismatch")
        require(widgets["LateAlerts"]["value"] == str(period["alerts"]["late"]), f"{period['id']} late alert stat mismatch")
        data = {dataset["id"]: dataset["rows"] for dataset in dashboard["datasets"]}
        require(data["CI"] == [["Passed", period["ci"]["passed"]], ["Blocked", period["ci"]["blocked"]], ["Awaiting evidence", period["ci"]["awaitingEvidence"]]], f"{period['id']} CI chart rows mismatch")
        require(data["Deployments"] == [["Successful", period["deployments"]["successful"]], ["Rolled back", period["deployments"]["rolledBack"]], ["In window", period["deployments"]["inWindow"]]], f"{period['id']} deployment rows mismatch")
        actual_work = [tuple(row) for row in data["Work"]]
        expected_work = [(work["label"], work["status"], work.get("note", "")) for work in period["work"]]
        require(actual_work == expected_work, f"{period['id']} dashboard work table mismatch")
        require(report["period"] == f"Week ending {period['ending']} UTC", f"{period['id']} report period mismatch")
        measures = {measure["name"]: measure["current"] for measure in report["measures"]}
        for key in ("ci", "deployments", "alerts"):
            for name, value in period[key].items():
                label = {
                    ("ci", "total"): "CI runs",
                    ("ci", "passed"): "CI passed",
                    ("ci", "blocked"): "CI blocked",
                    ("ci", "awaitingEvidence"): "CI awaiting evidence",
                    ("deployments", "planned"): "Deployments planned",
                    ("deployments", "successful"): "Deployments successful",
                    ("deployments", "rolledBack"): "Deployments rolled back",
                    ("deployments", "inWindow"): "Deployments in window",
                    ("alerts", "paged"): "Alerts paged",
                    ("alerts", "acknowledgedWithin15Minutes"): "Alerts acknowledged within 15 minutes",
                    ("alerts", "late"): "Alerts acknowledged after 15 minutes",
                }[(key, name)]
                require(measures.get(label) == value, f"{period['id']} report measure {label!r} mismatch")
        actual_priorities = [(item["item"], item["status"]) for item in report["priorities"]]
        require(actual_priorities == [(work["label"], work["status"]) for work in period["work"]], f"{period['id']} report priorities mismatch")
        canary = next(work for work in period["work"] if work["id"] == "canary-expansion")
        canary_binding = next((binding for binding in trace["periodBindings"] if binding["source"] == "work[id=canary-expansion].note"), None)
        require(canary_binding is not None and canary_binding["report"] == "progress.risksAndDecisions[0]", "canary note traceability binding is missing")
        require(report["risksAndDecisions"] == [canary.get("note", "Canary expansion remains in progress.")], f"{period['id']} report decision binding mismatch")
        require("previousPeriod" not in report and "snapshotNote" not in report, f"{period['id']} makes an unreviewed cross-period comparison")
    require(expected_ids == ["week-2026-12-20", "week-2026-12-27"], "acceptance period IDs changed")


def check_outputs(project, expected):
    architecture_svg = project / "generated/architecture/diagram.svg"
    process_svg = project / "generated/process/diagram.svg"
    process_bpmn = project / "generated/process/diagram.bpmn"
    arch_root = ET.parse(architecture_svg).getroot()
    arch_edges = {
        (element.attrib["data-from"], element.attrib["data-to"])
        for element in arch_root.iter()
        if "data-from" in element.attrib and "data-to" in element.attrib
    }
    expected_edges = {tuple(edge) for edge in expected["architecture"]["edges"]}
    require(arch_edges == expected_edges, "architecture SVG relationship attributes mismatch")
    process_root = ET.parse(process_svg).getroot()
    svg_flows = {
        (element.attrib["data-from"], element.attrib["data-to"], element.attrib.get("aria-label", ""))
        for element in process_root.iter()
        if "data-from" in element.attrib and "data-to" in element.attrib
    }
    require({(source, target) for source, target, _ in svg_flows} == {
        (flow[0], flow[1]) for flow in expected["processFlows"] + expected["structuralProcessFlows"]
    }, "process SVG relationship attributes mismatch")
    with process_bpmn.open("rb") as stream:
        bpmn_root = ET.parse(stream).getroot()
    sequence_flows = {
        (element.attrib["sourceRef"], element.attrib["targetRef"], element.attrib.get("name", ""))
        for element in bpmn_root.iter()
        if element.tag.endswith("sequenceFlow")
    }
    expected_flows = {tuple(flow) for flow in expected["processFlows"] + expected["structuralProcessFlows"]}
    require(sequence_flows == expected_flows, "BPMN relationship output mismatch")

    for period in expected["periods"]:
        ident = period["id"]
        dashboard = project / f"generated/dashboard-{ident}/dashboard.html"
        tesserae = project / f"views/{ident}.html"
        report_dir = project / f"generated/report-{ident}"
        html = html_text(dashboard)
        tesserae_html = html_text(tesserae)
        report_md = (report_dir / "report.md").read_text(encoding="utf-8")
        report_docx, table_count, heading_count = docx_text(report_dir / "report.docx")
        pdf_body, pages = pdf_text(report_dir / "report.pdf")
        dashboard_tokens = [
            period["ending"], str(period["ci"]["total"]),
            str(period["deployments"]["successful"]), str(period["deployments"]["planned"]),
            str(period["alerts"]["paged"]), str(period["alerts"]["acknowledgedWithin15Minutes"]),
            str(period["alerts"]["late"]),
        ]
        for outcome, value in (("Passed", period["ci"]["passed"]), ("Blocked", period["ci"]["blocked"]), ("Awaiting evidence", period["ci"]["awaitingEvidence"])):
            dashboard_tokens.extend((outcome, str(value)))
        for outcome, value in (("Successful", period["deployments"]["successful"]), ("Rolled back", period["deployments"]["rolledBack"]), ("In window", period["deployments"]["inWindow"])):
            dashboard_tokens.extend((outcome, str(value)))
        assert_visible(html, dashboard_tokens, f"{ident} dashboard")
        assert_visible(tesserae_html, dashboard_tokens, f"{ident} Tesserae view")
        for work in period["work"]:
            assert_visible(html, [work["label"], work["status"], work.get("note", "")], f"{ident} dashboard")
            assert_visible(tesserae_html, [work["label"], work["status"], work.get("note", "")], f"{ident} Tesserae view")
        canary = next(work for work in period["work"] if work["id"] == "canary-expansion")
        report_tokens = [
            "Northstar Telemetry weekly progress",
            f"Week ending {period['ending']} UTC",
            f"{period['deployments']['successful']} of {period['deployments']['planned']} planned deployments completed successfully",
            accepted_summary(period),
            "Fictional Northstar Telemetry release engineering",
            "Not provided",
            "Fictional reviewed facts: source/facts.json, period " + ident,
        ]
        for measure, value in accepted_measure_items(period):
            report_tokens.extend((measure, str(value)))
        for work in period["work"]:
            report_tokens.extend((work["label"], work["status"]))
        report_tokens.append(canary.get("note", "Canary expansion remains in progress."))
        assert_visible(report_md, report_tokens, f"{ident} Markdown report")
        assert_visible(report_docx, report_tokens, f"{ident} Word report")
        assert_visible(pdf_body, report_tokens, f"{ident} PDF")
        require(table_count >= 1, f"{ident} Word report has no native table")
        require(heading_count >= 2, f"{ident} Word report has no native section headings")
        require(pages >= 1, f"{ident} PDF has no pages")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", type=Path, required=True)
    parser.add_argument("--project", type=Path, required=True)
    args = parser.parse_args()
    expected = load(args.pack / "acceptance/expected.json")
    check_source_and_models(args.pack, args.project, expected)
    check_outputs(args.project, expected)
    print("PASS: independent source, relationship, dashboard, report and consumer checks")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, ValueError, zipfile.BadZipFile, ET.ParseError, zlib.error, Refusal) as error:
        raise SystemExit(f"check_pack: {error}") from error
