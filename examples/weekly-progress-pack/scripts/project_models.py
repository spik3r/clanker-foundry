#!/usr/bin/env python3
"""Project reviewed fictional facts into existing Foundry profile models."""

import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def verify_source(facts_path, pin_path):
    facts_bytes = facts_path.read_bytes()
    pin = load_json(pin_path)
    digest = hashlib.sha256(facts_bytes).hexdigest()
    if pin.get("sourcePath") != "source/facts.json" or pin.get("sha256") != digest:
        raise ValueError("reviewed source digest mismatch; refuse projection")
    return json.loads(facts_bytes)


def report_model(template, period, previous=None):
    model = deepcopy(template)
    progress = model["progress"]
    ci = period["ci"]
    deployments = period["deployments"]
    alerts = period["alerts"]
    progress["period"] = f"Week ending {period['ending']} UTC"
    progress["status"] = (
        f"{deployments['successful']} of {deployments['planned']} planned deployments completed successfully"
    )
    rollback_verb = "was" if deployments["rolledBack"] == 1 else "were"
    window_verb = "remains" if deployments["inWindow"] == 1 else "remain"
    late_verb = "was" if alerts["late"] == 1 else "were"
    progress["summary"] = (
        f"{ci['passed']} of {ci['total']} CI runs passed; {ci['blocked']} were blocked and "
        f"{ci['awaitingEvidence']} awaited evidence. {deployments['successful']} of "
        f"{deployments['planned']} deployments completed successfully; {deployments['rolledBack']} "
        f"{rollback_verb} rolled back and {deployments['inWindow']} {window_verb} in-window. "
        f"{alerts['acknowledgedWithin15Minutes']} of {alerts['paged']} alerts were acknowledged "
        f"within 15 minutes; {alerts['late']} {late_verb} late."
    )
    measures = [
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
    prior_by_name = dict(measures_from_period(previous)) if previous else {}
    progress["measures"] = [
        {"name": name, "current": count, **(
            {"previous": prior_by_name[name], "comparable": True} if previous else {}
        )}
        for name, count in measures
    ]
    progress["priorities"] = [
        {"item": work["label"], "status": work["status"], "owner": "Not provided", "due": "Not provided"}
        for work in period["work"]
    ]
    if previous:
        progress["previousPeriod"] = f"Week ending {previous['ending']} UTC"
        progress["snapshotNote"] = "The same fictional queues and counting rules are used in both periods."
    else:
        progress.pop("previousPeriod", None)
        progress.pop("snapshotNote", None)
    canary = next(work for work in period["work"] if work["id"] == "canary-expansion")
    progress["risksAndDecisions"] = [canary.get("note", "Canary expansion remains in progress.")]
    progress["sources"] = [f"Fictional reviewed facts: source/facts.json, period {period['id']}"]
    return model


def measures_from_period(period):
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


def dashboard_data(period, template_sha256):
    ci = period["ci"]
    deployments = period["deployments"]
    alerts = period["alerts"]
    return {
        "dataVersion": "dashboard-data/v1",
        "templateSHA256": template_sha256,
        "datasets": [
            {"id": "CI", "rows": [["Passed", ci["passed"]], ["Blocked", ci["blocked"]], ["Awaiting evidence", ci["awaitingEvidence"]]]},
            {"id": "Deployments", "rows": [["Successful", deployments["successful"]], ["Rolled back", deployments["rolledBack"]], ["In window", deployments["inWindow"]]]},
            {"id": "Work", "rows": [[work["label"], work["status"], work.get("note", "")] for work in period["work"]]},
        ],
        "stats": [
            {"id": "Period", "value": period["ending"]},
            {"id": "CIRuns", "value": str(ci["total"])},
            {"id": "DeploymentsDone", "value": f"{deployments['successful']} / {deployments['planned']}"},
            {"id": "AlertsPaged", "value": str(alerts["paged"])},
            {"id": "AlertsWithin15m", "value": str(alerts["acknowledgedWithin15Minutes"])},
            {"id": "LateAlerts", "value": str(alerts["late"])},
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", type=Path, required=True)
    parser.add_argument("--project", type=Path, required=True)
    args = parser.parse_args()
    facts = verify_source(args.pack / "source/facts.json", args.pack / "source/source-pin.json")
    models = args.project / "models"
    models.mkdir(parents=True, exist_ok=True)
    for name in ("architecture.json", "process.json", "dashboard-template.json", "report-template.json"):
        (models / name).write_bytes((args.pack / "models" / name).read_bytes())
    template = load_json(models / "dashboard-template.json")
    template_sha256 = hashlib.sha256((models / "dashboard-template.json").read_bytes()).hexdigest()
    report_template = load_json(models / "report-template.json")
    periods = facts["periods"]
    for index, period in enumerate(periods):
        previous = periods[index - 1] if index else None
        write_json(args.project / "data" / f"{period['id']}.json", dashboard_data(period, template_sha256))
        write_json(models / f"report-{period['id']}.json", report_model(report_template, period, previous))
    (models / "traceability.json").write_bytes((args.pack / "models/traceability.json").read_bytes())
    print(f"projected {len(periods)} periods from pinned source SHA-256 {hashlib.sha256((args.pack / 'source/facts.json').read_bytes()).hexdigest()}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(f"project_models: {error}") from error
