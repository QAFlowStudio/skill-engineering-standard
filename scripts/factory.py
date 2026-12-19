#!/usr/bin/env python3
"""Create and track evidence-gated Skill Factory tasks."""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, re, sys
from datetime import datetime, timezone
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
ROOT=Path(__file__).resolve().parents[1]
REQUEST_SCHEMA=ROOT/"schemas/factory-request.schema.json"
TASK_SCHEMA=ROOT/"schemas/factory-task.schema.json"
LEDGER_SCHEMA=ROOT/"schemas/decision-ledger.schema.json"
BOUNDARY_SCHEMA=ROOT/"schemas/capability-boundary.schema.json"
def boundary_module():
 spec=importlib.util.spec_from_file_location("capability_boundaries",ROOT/"scripts/capability_boundaries.py")
 module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module
STAGES=("intake","clarification","architecture","implementation","verification","evaluation","delivery")
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def read_json(path): return json.loads(Path(path).read_text(encoding="utf-8"))
def validate_document(data,schema_path):
 schema=read_json(schema_path); Draft202012Validator.check_schema(schema)
 errors=list(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(data))
 if errors: raise ValueError("invalid {}: {}".format(Path(schema_path).name,"; ".join(e.message for e in errors)))
def write_json(path,data):
 path=Path(path)
 schema_path={"task.json":TASK_SCHEMA,"decision-ledger.json":LEDGER_SCHEMA,"boundary-register.json":BOUNDARY_SCHEMA}.get(path.name)
 if schema_path:
  validate_document(data,schema_path)
  if path.name=="task.json": validate_task_progress(data,path.parent)
 path.parent.mkdir(parents=True,exist_ok=True)
 temporary=path.with_suffix(path.suffix+".tmp")
 temporary.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 temporary.replace(path)
def validate_request(data):
 schema=read_json(REQUEST_SCHEMA)
 Draft202012Validator.check_schema(schema)
 return sorted(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(data),key=lambda e:str(list(e.absolute_path)))
def task_id_for(request):
 digest=hashlib.sha256(json.dumps(request,ensure_ascii=False,sort_keys=True).encode("utf-8")).hexdigest()[:10]
 words=re.findall(r"[a-z0-9]+",request["idea"].lower())
 slug="-".join(words[:5]) or "skill-task"
 return f"{slug}-{digest}"
def create_task(request_path,workspace):
 request_path=Path(request_path).resolve(); request=read_json(request_path)
 errors=validate_request(request)
 if errors: raise ValueError("invalid factory request: "+"; ".join(e.message for e in errors))
 task_id=task_id_for(request); task_dir=Path(workspace).resolve()/"tasks"/task_id
 if task_dir.exists(): raise FileExistsError(f"task already exists: {task_dir}")
 task_dir.mkdir(parents=True)
 request_snapshot=json.dumps(request,ensure_ascii=False,indent=2)+"\n"
 (task_dir/"request.json").write_text(request_snapshot,encoding="utf-8")
 questions=[{"question_id":f"Q{i:03d}","question":q,"status":"open"} for i,q in enumerate(request.get("open_questions",[]),1)]
 ledger={"schema_version":"1.0","open_questions":questions,"decisions":[]}
 write_json(task_dir/"decision-ledger.json",ledger)
 write_json(task_dir/"boundary-register.json",boundary_module().from_request(request))
 task={"schema_version":"1.0","task_id":task_id,"status":"in_progress","current_stage":"intake","created_at":now(),"updated_at":now(),"request_sha256":hashlib.sha256(request_snapshot.encode("utf-8")).hexdigest(),"stage_history":[{"stage":"intake","entered_at":now(),"evidence":[]}],"completed_stages":[]}
 write_json(task_dir/"task.json",task)
 lines=["# Skill Factory Task", "",f"- Task ID: `{task_id}`","- Status: `{}`".format(task["status"]),"- Current stage: `{}`".format(task["current_stage"]),"", "## Idea", "",request["idea"],"", "## Open questions",""]
 lines += ["- [ ] {question_id}: {question}".format(question_id=q["question_id"],question=q["question"]) for q in questions] or ["- No open questions were supplied."]
 boundary_register=read_json(task_dir/"boundary-register.json")
 lines += ["","## Capability boundaries",""]
 lines += ["- [{status}] {boundary_id} ({category}): {statement}".format(**item) for item in boundary_register["items"]]
 lines += ["","## Production stages",""]+[f"- [ ] {stage}" for stage in STAGES]
 lines += ["","This task record tracks progress; stage completion requires evidence and does not by itself certify quality or maturity.",""]
 (task_dir/"TASK.md").write_text("\n".join(lines),encoding="utf-8")
 return task_dir
def validate_task_progress(task,task_dir=None):
 current=task["current_stage"]
 if task["status"]=="completed":
  if current!="delivery": raise ValueError("completed task must retain delivery as its final stage")
  expected_history=list(STAGES)+["completed"]
  expected_completed=list(STAGES)
 else:
  index=STAGES.index(current)
  expected_history=list(STAGES[:index+1])
  expected_completed=list(STAGES[:index])
 history=task["stage_history"]
 names=[entry["stage"] for entry in history]
 if names!=expected_history:
  raise ValueError("task stage history does not match the current stage progression")
 if task["completed_stages"]!=expected_completed:
  raise ValueError("completed stages do not match the task stage history")
 for index,stage in enumerate(expected_completed):
  if not history[index]["evidence"]:
   raise ValueError(f"completed stage has no evidence: {stage}")
 if task["status"]=="completed" and not history[-2]["evidence"]:
  raise ValueError("delivery stage has no completion evidence")
 if task_dir is not None:
  task_dir=Path(task_dir).resolve()
  for entry in history:
   for evidence in entry["evidence"]:
    validate_evidence(task_dir,evidence)
 return True

def task_file(task_dir,name):
 task_dir=Path(task_dir).resolve(strict=True)
 candidate=task_dir/name
 if candidate.is_symlink():
  raise ValueError(f"task snapshot must not be a symlink: {name}")
 resolved=candidate.resolve(strict=True)
 if resolved.parent!=task_dir or not resolved.is_file():
  raise ValueError(f"task snapshot must be a regular file inside the task directory: {name}")
 return resolved

def load_task(task_dir):
 task_dir=Path(task_dir).resolve(strict=True)
 task=read_json(task_file(task_dir,"task.json"))
 ledger=read_json(task_file(task_dir,"decision-ledger.json"))
 boundaries=read_json(task_file(task_dir,"boundary-register.json"))
 request_path=task_file(task_dir,"request.json")
 validate_document(task,TASK_SCHEMA); validate_document(ledger,LEDGER_SCHEMA); boundary_module().validate(boundaries)
 if task["request_sha256"]!=hashlib.sha256(request_path.read_bytes()).hexdigest():
  raise ValueError("task request digest does not match the immutable request snapshot")
 validate_task_progress(task,task_dir)
 return task_dir,task,ledger,boundaries
def resolve_question(task_dir,question_id,answer,source):
 if not answer.strip(): raise ValueError("decision answer must not be empty")
 if not source.strip(): raise ValueError("decision source must not be empty")
 task_dir,task,ledger,boundaries=load_task(task_dir)
 question=next((q for q in ledger["open_questions"] if q["question_id"]==question_id and q["status"]=="open"),None)
 if question is None: raise ValueError(f"no open question found: {question_id}")
 question["status"]="resolved"; question["answer"]=answer; question["source"]=source; question["resolved_at"]=now()
 ledger["decisions"].append({"question_id":question_id,"question":question["question"],"decision":answer,"source":source,"recorded_at":now()})
 task["updated_at"]=now(); write_json(task_dir/"decision-ledger.json",ledger); write_json(task_dir/"task.json",task)
 return question
def validate_evidence(task_dir,evidence_path):
 evidence=Path(evidence_path)
 if evidence.is_absolute(): raise ValueError("evidence path must be relative to the task directory")
 resolved=(task_dir/evidence).resolve()
 if task_dir not in resolved.parents or not resolved.is_file(): raise ValueError("evidence file must exist inside the task directory")
 return str(evidence)
def advance_task(task_dir,evidence_path):
 task_dir,task,ledger,boundaries=load_task(task_dir)
 current=task["current_stage"]; index=STAGES.index(current)
 if index==len(STAGES)-1: raise ValueError("task is already at the final stage")
 next_stage=STAGES[index+1]
 if next_stage=="architecture" and any(q["status"]=="open" for q in ledger["open_questions"]):
  raise ValueError("cannot enter architecture while clarification questions remain open")
 if next_stage=="architecture" and boundary_module().unresolved(boundaries):
  raise ValueError("cannot enter architecture while capability boundaries remain unconfirmed")
 if current in STAGES[2:] and boundary_module().unresolved(boundaries):
  raise ValueError("cannot advance while capability boundaries remain unconfirmed")
 evidence=validate_evidence(task_dir,evidence_path)
 task["stage_history"][-1]["evidence"].append(evidence)
 task["completed_stages"].append(current)
 task["current_stage"]=next_stage; task["updated_at"]=now()
 task["stage_history"].append({"stage":next_stage,"entered_at":now(),"evidence":[]})
 write_json(task_dir/"task.json",task)
 return task
def complete_task(task_dir,evidence_path):
 task_dir,task,ledger,boundaries=load_task(task_dir)
 if task["current_stage"]!="delivery": raise ValueError("task can only be completed from the delivery stage")
 if any(q["status"]=="open" for q in ledger["open_questions"]): raise ValueError("cannot complete task while clarification questions remain open")
 if boundary_module().unresolved(boundaries): raise ValueError("cannot complete task while capability boundaries remain unconfirmed")
 evidence=validate_evidence(task_dir,evidence_path)
 task["stage_history"][-1]["evidence"].append(evidence)
 task["completed_stages"].append("delivery")
 task["status"]="completed"; task["updated_at"]=now()
 task["stage_history"].append({"stage":"completed","entered_at":now(),"evidence":[]})
 write_json(task_dir/"task.json",task)
 return task
def main(argv=None):
 parser=argparse.ArgumentParser(description=__doc__); sub=parser.add_subparsers(dest="command",required=True)
 p=sub.add_parser("validate-request"); p.add_argument("--request",required=True)
 p=sub.add_parser("create-task"); p.add_argument("--request",required=True); p.add_argument("--workspace",required=True)
 p=sub.add_parser("resolve-question"); p.add_argument("--task-dir",required=True); p.add_argument("--question-id",required=True); p.add_argument("--answer",required=True); p.add_argument("--source",default="user_feedback")
 p=sub.add_parser("advance-task"); p.add_argument("--task-dir",required=True); p.add_argument("--evidence",required=True)
 p=sub.add_parser("complete-task"); p.add_argument("--task-dir",required=True); p.add_argument("--evidence",required=True)
 args=parser.parse_args(argv)
 try:
  if args.command=="validate-request":
   errors=validate_request(read_json(args.request))
   if errors: print("\n".join(e.message for e in errors),file=sys.stderr); return 2
   print("PASS: factory request is schema-valid"); return 0
  if args.command=="create-task":
   task_dir=create_task(args.request,args.workspace); print(task_dir); return 0
  if args.command=="resolve-question":
   item=resolve_question(args.task_dir,args.question_id,args.answer,args.source); print("RESOLVED: {}".format(item["question_id"])); return 0
  if args.command=="advance-task":
   task=advance_task(args.task_dir,args.evidence); print("STAGE: {}".format(task["current_stage"])); return 0
  if args.command=="complete-task":
   task=complete_task(args.task_dir,args.evidence); print("STATUS: {}".format(task["status"])); return 0
 except (OSError,ValueError,KeyError,json.JSONDecodeError) as exc:
  print(str(exc),file=sys.stderr); return 2
 return 0
if __name__=="__main__": raise SystemExit(main())
