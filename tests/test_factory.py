import json, importlib.util
from pathlib import Path
import pytest
from scripts.factory import create_task as _create_task, resolve_question, advance_task, validate_request
ROOT=Path(__file__).resolve().parents[1]
def create_task(request_path, workspace):
 task_dir=_create_task(request_path,workspace)
 spec=importlib.util.spec_from_file_location("capability_boundaries",ROOT/"scripts/capability_boundaries.py")
 module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
 register=module.load(task_dir/"boundary-register.json")
 for item in register["items"]:
  module.decide(task_dir/"boundary-register.json",item["boundary_id"],"confirmed","test fixture","explicit test setup")
 return task_dir

def request_copy(tmp_path,questions=None):
 data=json.loads((ROOT/"templates/factory-request.json").read_text(encoding="utf-8"))
 data["open_questions"]=questions or []
 data["in_scope"]=[]
 data["out_of_scope"]=[]
 path=tmp_path/"request.json"; path.write_text(json.dumps(data,ensure_ascii=False),encoding="utf-8"); return path
def test_create_task_persists_request_and_question_ledger(tmp_path):
 task_dir=create_task(request_copy(tmp_path,["Which system owns the source data?"]),tmp_path/"workspace")
 task=json.loads((task_dir/"task.json").read_text(encoding="utf-8"))
 ledger=json.loads((task_dir/"decision-ledger.json").read_text(encoding="utf-8"))
 assert task["current_stage"]=="intake" and task["status"]=="in_progress"
 assert ledger["open_questions"][0]["question_id"]=="Q001"
 assert (task_dir/"TASK.md").is_file()
def test_create_task_rejects_invalid_request(tmp_path):
 path=request_copy(tmp_path); data=json.loads(path.read_text()); data["risk_level"]="invalid"; path.write_text(json.dumps(data))
 with pytest.raises(ValueError): create_task(path,tmp_path/"workspace")
def test_open_questions_block_architecture_transition(tmp_path):
 task_dir=create_task(request_copy(tmp_path,["Confirm data owner"]),tmp_path/"workspace")
 (task_dir/"intake.md").write_text("Intake evidence")
 advance_task(task_dir,"intake.md")
 (task_dir/"clarification.md").write_text("Clarification review")
 with pytest.raises(ValueError,match="questions remain open"): advance_task(task_dir,"clarification.md")
def test_resolved_questions_allow_progress_with_local_evidence(tmp_path):
 task_dir=create_task(request_copy(tmp_path,["Confirm data owner"]),tmp_path/"workspace")
 resolve_question(task_dir,"Q001","The product owner is the data owner.","user_feedback")
 (task_dir/"intake.md").write_text("Validated intake")
 task=advance_task(task_dir,"intake.md")
 assert task["current_stage"]=="clarification"
 assert task["stage_history"][0]["stage"]=="intake"
 assert task["stage_history"][0]["evidence"]==["intake.md"]
 assert task["stage_history"][1]["stage"]=="clarification"
 assert task["stage_history"][1]["evidence"]==[]
def test_evidence_cannot_escape_task_directory(tmp_path):
 task_dir=create_task(request_copy(tmp_path),tmp_path/"workspace")
 outside=tmp_path/"outside.md"; outside.write_text("evidence")
 with pytest.raises(ValueError,match="inside the task directory"): advance_task(task_dir,"../outside.md")

def test_empty_decision_is_rejected(tmp_path):
 task_dir=create_task(request_copy(tmp_path,["Confirm owner"]),tmp_path/"workspace")
 with pytest.raises(ValueError,match="must not be empty"): resolve_question(task_dir,"Q001"," ","user_feedback")

def test_task_completion_requires_delivery_stage_and_evidence(tmp_path):
 task_dir=create_task(request_copy(tmp_path),tmp_path/"workspace")
 from scripts.factory import complete_task
 from scripts.factory import STAGES
 for stage in STAGES[:-1]:
  evidence=stage+"-evidence.md"
  (task_dir/evidence).write_text("Evidence for "+stage,encoding="utf-8")
  advance_task(task_dir,evidence)
 with pytest.raises(ValueError,match="evidence file must exist"):
  complete_task(task_dir,"delivery-evidence.md")
 (task_dir/"delivery-evidence.md").write_text("Release handoff evidence",encoding="utf-8")
 result=complete_task(task_dir,"delivery-evidence.md")
 assert result["status"]=="completed"
 assert result["completed_stages"]==list(STAGES)
 assert result["stage_history"][-2]["stage"]=="delivery"
 assert result["stage_history"][-2]["evidence"]==["delivery-evidence.md"]
def test_corrupt_task_record_is_rejected_on_load(tmp_path):
 from scripts.factory import load_task
 task_dir=create_task(request_copy(tmp_path),tmp_path/"workspace")
 task=json.loads((task_dir/"task.json").read_text(encoding="utf-8"))
 task["request_sha256"]="not-a-digest"
 (task_dir/"task.json").write_text(json.dumps(task),encoding="utf-8")
 with pytest.raises(ValueError,match="invalid factory-task.schema.json"): load_task(task_dir)

def test_task_history_rejects_stage_skip_or_forged_completion(tmp_path):
 from scripts.factory import load_task
 task_dir=create_task(request_copy(tmp_path),tmp_path/"workspace")
 task=json.loads((task_dir/"task.json").read_text(encoding="utf-8"))
 task["current_stage"]="implementation"
 (task_dir/"task.json").write_text(json.dumps(task),encoding="utf-8")
 with pytest.raises(ValueError,match="stage history"):
  load_task(task_dir)

def test_task_history_rejects_deleted_evidence(tmp_path):
 from scripts.factory import load_task
 task_dir=create_task(request_copy(tmp_path),tmp_path/"workspace")
 evidence=task_dir/"intake.md"
 evidence.write_text("intake proof",encoding="utf-8")
 advance_task(task_dir,"intake.md")
 evidence.unlink()
 with pytest.raises(ValueError,match="evidence file must exist"):
  load_task(task_dir)


@pytest.mark.parametrize("snapshot_name", ["request.json","task.json","decision-ledger.json","boundary-register.json"])
def test_task_snapshots_must_not_be_symlinks(tmp_path,snapshot_name):
 from scripts.factory import load_task
 task_dir=create_task(request_copy(tmp_path),tmp_path/"workspace")
 original=task_dir/snapshot_name
 external=tmp_path/("external-"+snapshot_name)
 external.write_bytes(original.read_bytes())
 original.unlink()
 original.symlink_to(external)
 with pytest.raises(ValueError,match="symlink"):
  load_task(task_dir)


def test_task_requires_explicit_boundary_confirmation_before_architecture(tmp_path):
 from scripts.factory import advance_task
 spec=importlib.util.spec_from_file_location("capability_boundaries",ROOT/"scripts/capability_boundaries.py")
 module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
 data=json.loads((ROOT/"templates/factory-request.json").read_text(encoding="utf-8"))
 data["open_questions"]=[]
 path=tmp_path/"request-with-boundaries.json"
 path.write_text(json.dumps(data,ensure_ascii=False),encoding="utf-8")
 task_dir=_create_task(path,tmp_path/"workspace")
 (task_dir/"intake.md").write_text("intake evidence",encoding="utf-8")
 advance_task(task_dir,"intake.md")
 (task_dir/"clarification.md").write_text("clarification evidence",encoding="utf-8")
 with pytest.raises(ValueError,match="capability boundaries remain unconfirmed"):
  advance_task(task_dir,"clarification.md")
 register=module.load(task_dir/"boundary-register.json")
 for item in register["items"]:
  module.decide(task_dir/"boundary-register.json",item["boundary_id"],"confirmed","requester","explicit user confirmation")
 task=advance_task(task_dir,"clarification.md")
 assert task["current_stage"]=="architecture"

def test_boundary_register_preserves_confirmed_items_when_new_scope_is_proposed(tmp_path):
 spec=importlib.util.spec_from_file_location("capability_boundaries",ROOT/"scripts/capability_boundaries.py")
 module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
 path=tmp_path/"boundaries.json"
 module.save(path,module.from_request({"in_scope":["Create requirements documents"],"out_of_scope":["Create visual UI designs"]}))
 original=module.decide(path,"B001","confirmed","requester","turn 1 explicit confirmation")
 proposal=module.add(path,"must_do","Create detailed product wireframes","critical",["product design"],"turn 3 new request")
 data=module.load(path)
 assert data["items"][0]["status"]=="confirmed"
 assert data["items"][0]["confirmed_at"]==original["confirmed_at"]
 assert data["items"][0]["source"]=="factory_request.in_scope"
 assert data["items"][0]["proposal_source"]=="factory_request.in_scope"
 assert data["items"][0]["decision_source"]=="turn 1 explicit confirmation"
 assert [event["status"] for event in data["items"][0]["status_history"]]==["proposed","confirmed"]
 assert proposal["status"]=="proposed"
 assert [x["boundary_id"] for x in module.unresolved(data)]==["B002","B003","B004"]
 with pytest.raises(ValueError,match="only proposed"):
  module.decide(path,"B001","rejected","requester","turn 4")


def test_new_boundary_proposal_blocks_dependent_lifecycle_progress(tmp_path):
 spec=importlib.util.spec_from_file_location("capability_boundaries",ROOT/"scripts/capability_boundaries.py")
 module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
 task_dir=create_task(request_copy(tmp_path),tmp_path/"workspace")
 (task_dir/"evidence.md").write_text("reviewed evidence",encoding="utf-8")
 advance_task(task_dir,"evidence.md")
 advance_task(task_dir,"evidence.md")
 module.add(task_dir/"boundary-register.json","must_not_do","Do not access personal data outside the approved corpus","critical",["data access"],"new request in turn 4")
 with pytest.raises(ValueError,match="cannot advance while capability boundaries remain unconfirmed"):
  advance_task(task_dir,"evidence.md")


def test_confirmed_boundary_can_be_superseded_without_losing_history(tmp_path):
 spec=importlib.util.spec_from_file_location("capability_boundaries",ROOT/"scripts/capability_boundaries.py")
 module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
 path=tmp_path/"boundaries.json"
 module.save(path,module.from_request({"in_scope":["Create requirements documents"],"out_of_scope":["Create visual UI designs"]}))
 module.decide(path,"B001","confirmed","requester","turn 1")
 replacement=module.add(path,"must_do","Create requirements documents and trace acceptance criteria","critical",["requirements"],"changed instruction in turn 4",supersedes="B001")
 module.decide(path,replacement["boundary_id"],"confirmed","requester","explicit confirmation in turn 4")
 data=module.load(path)
 old=next(x for x in data["items"] if x["boundary_id"]=="B001")
 new=next(x for x in data["items"] if x["boundary_id"]==replacement["boundary_id"])
 assert old["status"]=="superseded"
 assert old["superseded_by"]==new["boundary_id"]
 assert old["statement"]=="Create requirements documents"
 assert new["status"]=="confirmed" and new["supersedes"]=="B001"
 assert old["proposal_source"]=="factory_request.in_scope"
 assert old["source"]=="factory_request.in_scope"
 assert old["decision_source"]=="explicit confirmation in turn 4"
 assert [event["status"] for event in old["status_history"]]==["proposed","confirmed","superseded"]
 assert [event["status"] for event in new["status_history"]]==["proposed","confirmed"]


def test_boundary_register_refuses_symlinked_records(tmp_path):
 spec=importlib.util.spec_from_file_location("capability_boundaries",ROOT/"scripts/capability_boundaries.py")
 module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
 original=tmp_path/"original.json"
 module.save(original,module.from_request({"in_scope":["Create requirements documents"]}))
 link=tmp_path/"boundary-register.json"
 link.symlink_to(original)
 with pytest.raises(ValueError,match="must not traverse symlinks"):
  module.load(link)

def test_critical_boundary_cannot_be_deferred(tmp_path):
 spec=importlib.util.spec_from_file_location("capability_boundaries",ROOT/"scripts/capability_boundaries.py")
 module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
 path=tmp_path/"boundaries.json"
 module.save(path,module.from_request({"out_of_scope":["Publish externally"]}))
 with pytest.raises(ValueError,match="only low-criticality"):
  module.decide(path,"B001","deferred","requester","turn 2","Not decided yet")

def test_boundary_register_rejects_symlinked_parent_directory(tmp_path):
 spec=importlib.util.spec_from_file_location("capability_boundaries",ROOT/"scripts/capability_boundaries.py")
 module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
 real=tmp_path/"real"; real.mkdir()
 register=real/"boundary-register.json"
 module.save(register,module.from_request({"in_scope":["Create requirements documents"]}))
 link=tmp_path/"linked"
 try:
  link.symlink_to(real,target_is_directory=True)
 except OSError:
  return
 with pytest.raises(ValueError,match="must not traverse symlinks"):
  module.load(link/"boundary-register.json")

def test_factory_request_preserves_quality_improvements_as_separate_proposed_boundaries():
 spec=importlib.util.spec_from_file_location("capability_boundaries",ROOT/"scripts/capability_boundaries.py")
 module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
 register=module.from_request({
  "in_scope":["Create requirements documents"],
  "out_of_scope":["Create visual UI designs"],
  "quality_improvements":["Improve readability without adding deliverables"]
 })
 items=register["items"]
 assert [(item["category"],item["statement"],item["status"]) for item in items[:3]]==[
  ("must_do","Create requirements documents","proposed"),
  ("must_not_do","Create visual UI designs","proposed"),
  ("quality_improvement","Improve readability without adding deliverables","proposed")
 ]
 assert len({item["boundary_id"] for item in items})==len(items)
 assert module.unresolved(register)==items

def test_create_task_persists_quality_improvement_as_proposed_boundary(tmp_path):
 spec=importlib.util.spec_from_file_location("capability_boundaries",ROOT/"scripts/capability_boundaries.py")
 module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
 path=request_copy(tmp_path)
 data=json.loads(path.read_text(encoding="utf-8"))
 data["quality_improvements"]=["Improve readability without adding deliverables"]
 path.write_text(json.dumps(data,ensure_ascii=False),encoding="utf-8")
 assert validate_request(data)==[]
 task_dir=_create_task(path,tmp_path/"workspace")
 register=module.load(task_dir/"boundary-register.json")
 quality=[item for item in register["items"] if item["category"]=="quality_improvement"]
 assert len(quality)==1
 assert quality[0]["statement"]=="Improve readability without adding deliverables"
 assert quality[0]["status"]=="proposed"
 assert quality[0]["source"]=="factory_request.quality_improvements"

def test_boundary_register_refuses_preexisting_temp_symlink_without_deleting_it(tmp_path):
 spec=importlib.util.spec_from_file_location("capability_boundaries",ROOT/"scripts/capability_boundaries.py")
 module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
 register=tmp_path/"boundary-register.json"
 outside=tmp_path/"outside.json"; outside.write_text("keep",encoding="utf-8")
 temp=register.with_suffix(".json.tmp")
 try:
  temp.symlink_to(outside)
 except OSError:
  return
 with pytest.raises(FileExistsError):
  module.save(register,module.from_request({"in_scope":["Create requirements documents"]}))
 assert temp.is_symlink()
 assert outside.read_text(encoding="utf-8")=="keep"
 assert not register.exists()

def test_boundary_register_does_not_update_when_task_section_is_malformed(tmp_path):
 spec=importlib.util.spec_from_file_location("capability_boundaries",ROOT/"scripts/capability_boundaries.py")
 module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
 register=tmp_path/"boundary-register.json"
 initial=module.from_request({"in_scope":["Create requirements documents"]})
 module.save(register,initial)
 (tmp_path/"TASK.md").write_text("# Task without boundary section markers\\n",encoding="utf-8")
 changed=module.from_request({"in_scope":["Changed responsibility"]})
 with pytest.raises(ValueError,match="missing the capability-boundary section markers"):
  module.save(register,changed)
 assert json.loads(register.read_text(encoding="utf-8"))==initial

def test_starter_request_uses_explicit_boundary_prompts_not_placeholder_claims(tmp_path):
 from scripts.factory import create_task
 spec=importlib.util.spec_from_file_location("capability_boundaries",ROOT/"scripts/capability_boundaries.py")
 module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
 template=json.loads((ROOT/"templates/factory-request.json").read_text(encoding="utf-8"))
 assert template["in_scope"]==[]
 assert template["out_of_scope"]==[]
 assert template["quality_improvements"]==[]
 path=tmp_path/"starter.json"; path.write_text(json.dumps(template),encoding="utf-8")
 task_dir=create_task(path,tmp_path/"workspace")
 register=module.load(task_dir/"boundary-register.json")
 assert {item["category"] for item in register["items"]}=={"must_do","must_not_do","quality_improvement"}
 assert not any("Explicitly supported task" in item["statement"] or "Explicitly excluded task" in item["statement"] for item in register["items"])
 assert all(item["status"]=="proposed" for item in register["items"])

@pytest.mark.parametrize("field",["in_scope","out_of_scope"])
def test_factory_request_rejects_empty_boundary_statements(tmp_path,field):
 data=json.loads((ROOT/"templates/factory-request.json").read_text(encoding="utf-8"))
 data[field]=[""]
 assert any(list(error.absolute_path)==[field,0] for error in validate_request(data))
