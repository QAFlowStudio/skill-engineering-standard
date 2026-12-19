import json
from pathlib import Path
import pytest
from scripts.factory import create_task, resolve_question, advance_task, validate_request
ROOT=Path(__file__).resolve().parents[1]
def request_copy(tmp_path,questions=None):
 data=json.loads((ROOT/"templates/factory-request.json").read_text(encoding="utf-8"))
 data["open_questions"]=questions or []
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


@pytest.mark.parametrize("snapshot_name", ["request.json","task.json","decision-ledger.json"])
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
