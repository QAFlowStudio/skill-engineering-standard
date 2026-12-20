#!/usr/bin/env python3
"""Maintain an explicit, append-only capability boundary register."""
from __future__ import annotations
import argparse, json, sys
from datetime import datetime, timezone
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas/capability-boundary.schema.json"

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def _reject_symlink_components(path):
    absolute = Path(path).absolute()
    cursor = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        cursor = cursor / part
        if cursor.is_symlink():
            raise ValueError(f"capability boundary path must not traverse symlinks: {cursor}")

def load(path):
    path = Path(path)
    _reject_symlink_components(path)
    resolved = path.resolve(strict=True)
    if not resolved.is_file():
        raise ValueError("capability boundary register must be a regular file")
    data = json.loads(resolved.read_text(encoding="utf-8"))
    validate(data)
    return data

def validate(data):
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(data))
    if errors:
        raise ValueError("invalid capability boundary register: " + "; ".join(e.message for e in errors))
    ids = [item["boundary_id"] for item in data["items"]]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate capability boundary ID")
    return True

def save(path, data):
    validate(data)
    path = Path(path)
    _reject_symlink_components(path.parent)
    path.parent.mkdir(parents=True, exist_ok=True)
    _reject_symlink_components(path)
    temporary = path.with_suffix(path.suffix + ".tmp")
    register_content = json.dumps(data, ensure_ascii=False, indent=2) + "\n"

    sheet = path.parent / "TASK.md"
    temp_sheet = None
    sheet_content = None
    if path.name == "boundary-register.json" and (sheet.exists() or sheet.is_symlink()):
        _reject_symlink_components(sheet)
        if not sheet.is_file():
            raise ValueError("TASK.md must be a regular file when present")
        content = sheet.read_text(encoding="utf-8")
        start = content.find("## Capability boundaries\n")
        end = content.find("\n## Production stages", start)
        if start < 0 or end < 0:
            raise ValueError("TASK.md is missing the capability-boundary section markers; refusing an unsynchronized update")
        lines = ["## Capability boundaries", ""]
        lines.extend(
            "- [{status}] {boundary_id} ({category}): {statement}".format(**item)
            for item in data["items"]
        )
        sheet_content = content[:start] + "\n".join(lines) + content[end:]
        temp_sheet = sheet.with_suffix(".md.tmp")
        _reject_symlink_components(temp_sheet)

    # Stage every output before replacing either canonical file.
    temporary_created = False
    temp_sheet_created = False
    try:
        with temporary.open("x", encoding="utf-8") as handle:
            temporary_created = True
            handle.write(register_content)
        if temp_sheet is not None:
            handle = temp_sheet.open("x", encoding="utf-8")
            temp_sheet_created = True
            with handle:
                handle.write(sheet_content)
        temporary.replace(path)
        if temp_sheet is not None:
            temp_sheet.replace(sheet)
    finally:
        if temporary_created:
            temporary.unlink(missing_ok=True)
        if temp_sheet_created:
            temp_sheet.unlink(missing_ok=True)

def from_request(request):
    items = []
    for category, key in (
        ("must_do", "in_scope"),
        ("must_not_do", "out_of_scope"),
        ("quality_improvement", "quality_improvements"),
    ):
        for statement in request.get(key, []):
            items.append({"boundary_id": f"B{len(items)+1:03d}", "category": category,
                "statement": statement, "status": "proposed",
                "criticality": "critical" if category == "must_not_do" else "important",
                "affected_scope": [key], "source": f"factory_request.{key}",
                "proposal_source": f"factory_request.{key}", "proposed_at": now(),
                "status_history": [{"status": "proposed", "actor": "factory", "source": f"factory_request.{key}", "occurred_at": now()}]})
    defaults = {
        "must_do": "Confirm the Skill's core responsibilities and primary deliverable(s).",
        "must_not_do": "Confirm explicit exclusions, adjacent-domain tasks and prohibited actions; do not infer blanket permission.",
        "quality_improvement": "Quality improvements may improve clarity, consistency, completeness, efficiency and usability only within confirmed scope."
    }
    for category, statement in defaults.items():
        if not any(item["category"] == category for item in items):
            items.append({"boundary_id": f"B{len(items)+1:03d}", "category": category,
                "statement": statement, "status": "proposed",
                "criticality": "important" if category == "quality_improvement" else "critical",
                "affected_scope": ["capability boundary confirmation"], "source": "factory_default",
                "proposal_source": "factory_default", "proposed_at": now(),
                "status_history": [{"status": "proposed", "actor": "factory", "source": "factory_default", "occurred_at": now()}]})
    return {"schema_version":"1.0","review_policy":{
        "review_every_user_turn":True,"require_explicit_confirmation":True,
        "never_repeat_confirmed_boundaries":True,"never_expand_scope_silently":True},
        "items":items}

def add(path, category, statement, criticality, affected_scope, source, supersedes=None):
    data = load(path)
    if not statement.strip() or not source.strip():
        raise ValueError("boundary statement and source must not be empty")
    prior = next((x for x in data["items"] if x["boundary_id"] == supersedes), None) if supersedes else None
    if supersedes and (prior is None or prior["status"] != "confirmed"):
        raise ValueError("a superseded boundary must reference an existing confirmed boundary")
    number = max([int(x["boundary_id"][1:]) for x in data["items"]] or [0]) + 1
    item = {"boundary_id":f"B{number:03d}","category":category,"statement":statement,
        "status":"proposed","criticality":criticality,"affected_scope":affected_scope,"source":source,
        "proposal_source":source,"proposed_at":now(),
        "status_history":[{"status":"proposed","actor":"factory","source":source,"occurred_at":now()}]}
    if supersedes:
        item["supersedes"] = supersedes
    data["items"].append(item)
    save(path,data)
    return item

def decide(path, boundary_id, status, actor, source, rationale=""):
    data = load(path)
    item = next((x for x in data["items"] if x["boundary_id"] == boundary_id), None)
    if item is None:
        raise ValueError(f"unknown boundary ID: {boundary_id}")
    if item["status"] != "proposed":
        raise ValueError(f"only proposed boundaries can be decided: {boundary_id} is {item['status']}")
    if not actor.strip() or not source.strip():
        raise ValueError("decision actor and source must not be empty")
    if status == "confirmed" and item.get("supersedes"):
        prior = next(x for x in data["items"] if x["boundary_id"] == item["supersedes"])
        if prior["status"] != "confirmed":
            raise ValueError("the boundary being superseded is no longer confirmed")
        prior["status"] = "superseded"
        prior["superseded_by"] = boundary_id
        prior["superseded_at"] = now()
        prior["decision_actor"] = actor
        prior["decision_source"] = source
        prior["decided_at"] = prior["superseded_at"]
        prior.setdefault("status_history", []).append({
            "status": "superseded", "actor": actor, "source": source,
            "occurred_at": prior["superseded_at"], "rationale": rationale
        })
    if status == "deferred":
        if item["criticality"] != "low" or not rationale.strip():
            raise ValueError("only low-criticality boundaries may be deferred, with a rationale")
        item["rationale"] = rationale
    item["status"] = status
    item["actor"] = actor
    item["decided_at"] = now()
    item["decision_actor"] = actor
    item["decision_source"] = source
    item.setdefault("proposal_source", item.get("source", "legacy_unknown"))
    item.setdefault("proposed_at", item.get("decided_at"))
    if status == "confirmed":
        item["confirmed_at"] = item["decided_at"]
    history = item.setdefault("status_history", [{
        "status": "proposed", "actor": "legacy_import",
        "source": item["proposal_source"], "occurred_at": item["proposed_at"]
    }])
    history.append({
        "status": status, "actor": actor, "source": source,
        "occurred_at": item["decided_at"], "rationale": rationale
    })
    save(path,data)
    return item

def unresolved(data):
    return [x for x in data["items"] if x["status"] == "proposed"]

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    p=sub.add_parser("init"); p.add_argument("--request",required=True); p.add_argument("--output",required=True)
    p=sub.add_parser("add"); p.add_argument("--register",required=True); p.add_argument("--category",choices=["must_do","must_not_do","quality_improvement"],required=True); p.add_argument("--statement",required=True); p.add_argument("--criticality",choices=["critical","important","low"],required=True); p.add_argument("--affected-scope",action="append",default=[]); p.add_argument("--source",required=True); p.add_argument("--supersedes")
    for command,status in (("confirm","confirmed"),("reject","rejected"),("defer","deferred")):
        p=sub.add_parser(command); p.add_argument("--register",required=True); p.add_argument("--boundary-id",required=True); p.add_argument("--actor",required=True); p.add_argument("--source",required=True); p.add_argument("--rationale",default="")
    p=sub.add_parser("list"); p.add_argument("--register",required=True)
    args=parser.parse_args(argv)
    try:
        if args.command=="init":
            request=json.loads(Path(args.request).read_text(encoding="utf-8"))
            save(args.output,from_request(request)); print(args.output); return 0
        if args.command=="add":
            item=add(args.register,args.category,args.statement,args.criticality,args.affected_scope,args.source,args.supersedes)
            print("PROPOSED: "+item["boundary_id"]); return 0
        if args.command in ("confirm","reject","defer"):
            status={"confirm":"confirmed","reject":"rejected","defer":"deferred"}[args.command]
            item=decide(args.register,args.boundary_id,status,args.actor,args.source,args.rationale)
            print(status.upper()+": "+item["boundary_id"]); return 0
        data=load(args.register)
        for item in data["items"]:
            print(f'{item["boundary_id"]} [{item["status"]}] {item["category"]}: {item["statement"]}')
        print(f"UNCONFIRMED: {len(unresolved(data))}")
        return 0
    except (OSError,ValueError,KeyError,json.JSONDecodeError) as exc:
        print(str(exc),file=sys.stderr); return 2

if __name__=="__main__":
    raise SystemExit(main())
