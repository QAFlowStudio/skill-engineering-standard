import json, importlib.util, shutil, subprocess, sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("generate_skill", ROOT / "scripts/generate_skill.py")
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)

def request_copy(tmp_path, idea="A domain-neutral research assistant", domain="research"):
    path = tmp_path / "request.json"
    shutil.copy(ROOT / "templates/factory-request.json", path)
    data = json.loads(path.read_text(encoding="utf-8"))
    data["idea"] = idea
    data["domain"] = domain
    data["open_questions"] = ["Which source collections are authorized?"]
    data["in_scope"] = []
    data["out_of_scope"] = []
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return path

def confirm_fixture_boundaries(task_dir):
    boundary_spec = importlib.util.spec_from_file_location("capability_boundaries", ROOT / "scripts/capability_boundaries.py")
    boundary_module = importlib.util.module_from_spec(boundary_spec)
    boundary_spec.loader.exec_module(boundary_module)
    register = boundary_module.load(task_dir / "boundary-register.json")
    for item in register["items"]:
        boundary_module.decide(task_dir / "boundary-register.json", item["boundary_id"], "confirmed", "test fixture", "explicit fixture setup")

def test_generates_candidate_and_validates_it(tmp_path):
    req = request_copy(tmp_path)
    out = generator.generate(req, tmp_path / "new-parent" / "generated")
    assert all((out / p).is_file() for p in ["SKILL.md","README.md","README.zh-CN.md","factory/request.json","factory/boundary-register.json","references/capability-boundaries.md","docs/capability-boundary-interaction.md","devtools/capability_boundaries.py","scripts/capability_boundaries.py","schemas/capability-boundary.schema.json","references/capability-boundary-interaction.md","requirements.txt","evals/scenarios/capability-boundary-interaction-v1.md","assets/workflow.svg"])
    manifest = json.loads((out / "skill-manifest.json").read_text(encoding="utf-8"))
    assert manifest["maturity_claim"] == "L0"
    boundary_register = json.loads((out / "factory/boundary-register.json").read_text(encoding="utf-8"))
    assert boundary_register["review_policy"]["review_every_user_turn"] is True
    assert "every user turn" in (out / "SKILL.md").read_text(encoding="utf-8")
    assert "do not demand a complete specification in one turn" in (out / "SKILL.md").read_text(encoding="utf-8")
    assert "Silence, ambiguity" in (out / "SKILL.md").read_text(encoding="utf-8")
    skill_text = (out / "SKILL.md").read_text(encoding="utf-8")
    assert skill_text.count("\n## Capability boundaries\n") == 1
    assert "python -m pip install -r requirements.txt" in skill_text
    assert (out / "requirements.txt").read_text(encoding="utf-8") == "jsonschema==4.26.0\n"
    compile((out / "devtools/capability_boundaries.py").read_text(encoding="utf-8"), "devtools/capability_boundaries.py", "exec")
    assert {h["name"] for h in manifest["supported_hosts"]} == {"Codex CLI", "Claude Code CLI"}
    assert all(h["status"] == "declared" for h in manifest["supported_hosts"])

def test_existing_output_is_never_overwritten(tmp_path):
    req = request_copy(tmp_path)
    out = tmp_path / "existing"
    out.mkdir()
    marker = out / "keep.txt"
    marker.write_text("keep", encoding="utf-8")
    with pytest.raises(FileExistsError):
        generator.generate(req, out)
    assert marker.read_text(encoding="utf-8") == "keep"

def test_symlink_destination_is_never_followed_or_overwritten(tmp_path):
    req = request_copy(tmp_path)
    target = tmp_path / "target"
    target.mkdir()
    marker = target / "keep.txt"
    marker.write_text("keep", encoding="utf-8")
    link = tmp_path / "linked-output"
    link.symlink_to(target, target_is_directory=True)
    with pytest.raises(FileExistsError):
        generator.generate(req, link)
    assert marker.read_text(encoding="utf-8") == "keep"

def test_invalid_request_creates_no_output(tmp_path):
    req = request_copy(tmp_path)
    data = json.loads(req.read_text(encoding="utf-8"))
    data["risk_level"] = "impossible"
    req.write_text(json.dumps(data), encoding="utf-8")
    out = tmp_path / "never-created"
    with pytest.raises(ValueError):
        generator.generate(req, out)
    assert not out.exists()

def test_invalid_project_name_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="project name"):
        generator.generate(request_copy(tmp_path), tmp_path / "generated", "../escape")

def test_duplicate_decision_ids_are_rejected(tmp_path):
    decisions = tmp_path / "decisions.json"
    decisions.write_text(json.dumps([{"decision_id":"bad"}]), encoding="utf-8")
    with pytest.raises(ValueError):
        generator.generate(request_copy(tmp_path), tmp_path / "generated", decisions_path=decisions)

def test_proposed_decisions_are_not_promoted(tmp_path):
    decision = {
        "schema_version":"1.0","decision_id":"ADR-001","task_id":"task-001",
        "title":"Keep the first version minimal","context":"The request does not justify external integrations.",
        "decision":"Start with a local-only workflow.","rationale":"This limits permissions and implementation scope.",
        "alternatives":[{"option_id":"A","description":"Add an external integration","pros":[],"cons":["Requires credentials"]}],
        "consequences":{"positive":["Smaller initial scope"],"negative":[],"risks":["Some tasks remain manual"]},
        "status":"proposed","approval":{"status":"pending"},"created_at":"2026-12-20T00:00:00Z"
    }
    decisions = tmp_path / "decisions.json"
    decisions.write_text(json.dumps([decision]), encoding="utf-8")
    out = generator.generate(request_copy(tmp_path), tmp_path / "generated", decisions_path=decisions)
    text = (out / "docs/architecture-decisions.md").read_text(encoding="utf-8")
    record = json.loads((out / "factory/generation-record.json").read_text(encoding="utf-8"))
    assert "Status: **proposed**" in text
    assert record["proposed_decision_ids"] == ["ADR-001"]
    assert record["accepted_decision_ids"] == []

def test_generates_from_a_factory_task_after_architecture_stage(tmp_path):
    factory_spec = importlib.util.spec_from_file_location("factory", ROOT / "scripts/factory.py")
    factory = importlib.util.module_from_spec(factory_spec)
    factory_spec.loader.exec_module(factory)
    req = request_copy(tmp_path)
    data = json.loads(req.read_text(encoding="utf-8"))
    data["open_questions"] = ["Which source collections are authorized?"]
    data["in_scope"] = []
    data["out_of_scope"] = []
    req.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    task_dir = factory.create_task(req, tmp_path)
    confirm_fixture_boundaries(task_dir)
    factory.resolve_question(task_dir, "Q001", "Only explicitly approved collections", "requester confirmation")
    (task_dir / "evidence.md").write_text("Reviewed stage evidence.", encoding="utf-8")
    for _ in range(3):
        factory.advance_task(task_dir, "evidence.md")
    task_id = json.loads((task_dir / "task.json").read_text(encoding="utf-8"))["task_id"]
    decision = {
        "schema_version":"1.0","decision_id":"ADR-001","task_id":task_id,
        "title":"Keep the first version local","context":"External services are not required by the confirmed scope.",
        "decision":"Use a local-only first iteration.","rationale":"This avoids unapproved external data access.",
        "alternatives":[{"option_id":"A","description":"Use an external API","pros":[],"cons":["Requires external permissions"]}],
        "consequences":{"positive":["Smaller permission surface"],"negative":[],"risks":["Some workflows remain manual"]},
        "status":"proposed","approval":{"status":"pending"},"created_at":"2026-12-20T00:00:00Z"
    }
    decisions = tmp_path / "task-decisions.json"
    decisions.write_text(json.dumps([decision]), encoding="utf-8")
    out = generator.generate(None, tmp_path / "task-generated", decisions_path=decisions, task_dir=task_dir)
    record = json.loads((out / "factory/generation-record.json").read_text(encoding="utf-8"))
    assert record["task_id"] == json.loads((task_dir / "task.json").read_text())["task_id"]
    assert (out / "factory/task.json").is_file()
    assert (out / "factory/decision-ledger.json").is_file()
    assert (out / "factory/boundary-register.json").is_file()
    assert (out / "docs/capability-boundary-interaction.md").is_file()
    assert (out / "factory/architecture-decisions.json").is_file()
    assert record["proposed_decision_ids"] == ["ADR-001"]
    generated_skill = (out / "SKILL.md").read_text(encoding="utf-8")
    assert "Only explicitly approved collections" in generated_skill
    assert "No unresolved questions." in generated_skill

def test_task_cannot_generate_before_implementation_stage(tmp_path):
    factory_spec = importlib.util.spec_from_file_location("factory", ROOT / "scripts/factory.py")
    factory = importlib.util.module_from_spec(factory_spec)
    factory_spec.loader.exec_module(factory)
    task_dir = factory.create_task(request_copy(tmp_path), tmp_path)
    with pytest.raises(ValueError, match="implementation stage"):
        generator.generate(None, tmp_path / "generated", task_dir=task_dir)

def test_task_request_digest_mismatch_is_rejected(tmp_path):
    factory_spec = importlib.util.spec_from_file_location("factory", ROOT / "scripts/factory.py")
    factory = importlib.util.module_from_spec(factory_spec)
    factory_spec.loader.exec_module(factory)
    req = request_copy(tmp_path)
    task_dir = factory.create_task(req, tmp_path)
    (task_dir / "request.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="digest"):
        generator.generate(None, tmp_path / "generated", task_dir=task_dir)

@pytest.mark.parametrize("domain,idea", [
    ("research", "Research evidence synthesis"),
    ("education", "Learning support assistant"),
    ("operations", "Operations knowledge helper"),
])
def test_cross_domain_requests_keep_their_declared_domain(tmp_path, domain, idea):
    req = request_copy(tmp_path, idea=idea, domain=domain)
    out = generator.generate(req, tmp_path / "generated")
    scope = (out / "references/requirements-and-scope.md").read_text(encoding="utf-8")
    record = json.loads((out / "factory/generation-record.json").read_text(encoding="utf-8"))
    assert f"## Domain\n\n{domain}" in scope
    assert record["domain"] == domain

def test_request_cannot_promote_host_compatibility_to_tested(tmp_path):
    req = request_copy(tmp_path)
    data = json.loads(req.read_text(encoding="utf-8"))
    data["target_hosts"][0]["status"] = "tested"
    req.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    out = generator.generate(req, tmp_path / "generated")
    manifest = json.loads((out / "skill-manifest.json").read_text(encoding="utf-8"))
    assert manifest["supported_hosts"][0]["status"] == "declared"
    assert "Codex CLI: declared" in (out / "SKILL.md").read_text(encoding="utf-8")

def test_non_latin_idea_gets_a_stable_fallback_slug():
    assert generator.slugify("中文需求说明").startswith("skill-project-")

def test_cli_generates_from_a_request(tmp_path):
    req = request_copy(tmp_path)
    out = tmp_path / "cli-output"
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts/generate_skill.py"), "--request", str(req), "--output", str(out)],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert (out / "SKILL.md").is_file()
    assert "MATURITY: L0 declared" in result.stdout

def test_cli_generates_from_an_eligible_task_directory(tmp_path):
    factory_spec = importlib.util.spec_from_file_location("factory", ROOT / "scripts/factory.py")
    factory = importlib.util.module_from_spec(factory_spec)
    factory_spec.loader.exec_module(factory)
    req = request_copy(tmp_path)
    task_dir = factory.create_task(req, tmp_path)
    confirm_fixture_boundaries(task_dir)
    factory.resolve_question(task_dir, "Q001", "Confirmed", "requester")
    (task_dir / "evidence.md").write_text("Reviewed.", encoding="utf-8")
    for _ in range(3):
        factory.advance_task(task_dir, "evidence.md")
    out = tmp_path / "task-cli-output"
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts/generate_skill.py"), "--task-dir", str(task_dir), "--output", str(out)],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    record = json.loads((out / "factory/generation-record.json").read_text(encoding="utf-8"))
    assert record["task_id"] == json.loads((task_dir / "task.json").read_text(encoding="utf-8"))["task_id"]

def test_cli_requires_exactly_one_input_mode(tmp_path):
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts/generate_skill.py"), "--output", str(tmp_path / "out")],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 2
    assert "provide exactly one of --request or --task-dir" in result.stderr

def test_generation_failure_cleans_staging_directory(tmp_path, monkeypatch):
    def failed_validation(*args, **kwargs):
        return generator.subprocess.CompletedProcess(args[0], 1, stdout="injected failure", stderr="")
    monkeypatch.setattr(generator.subprocess, "run", failed_validation)
    with pytest.raises(RuntimeError, match="injected failure"):
        generator.generate(request_copy(tmp_path), tmp_path / "generated")
    assert not (tmp_path / "generated").exists()
    assert not list(tmp_path.glob(".*.staging-*"))


def test_generator_rejects_forged_task_stage_progress(tmp_path):
    factory_spec = importlib.util.spec_from_file_location("factory", ROOT / "scripts/factory.py")
    factory = importlib.util.module_from_spec(factory_spec)
    factory_spec.loader.exec_module(factory)
    task_dir = factory.create_task(request_copy(tmp_path), tmp_path)
    task = json.loads((task_dir / "task.json").read_text(encoding="utf-8"))
    task["current_stage"] = "implementation"
    (task_dir / "task.json").write_text(json.dumps(task), encoding="utf-8")
    with pytest.raises(ValueError, match="stage history"):
        generator.generate(None, tmp_path / "generated", task_dir=task_dir)


def test_generator_rejects_symlinked_task_snapshot_before_output(tmp_path):
    factory_spec = importlib.util.spec_from_file_location("factory", ROOT / "scripts/factory.py")
    factory = importlib.util.module_from_spec(factory_spec)
    factory_spec.loader.exec_module(factory)
    task_dir = factory.create_task(request_copy(tmp_path), tmp_path)
    request_snapshot = task_dir / "request.json"
    external = tmp_path / "external-request.json"
    external.write_bytes(request_snapshot.read_bytes())
    request_snapshot.unlink()
    request_snapshot.symlink_to(external)
    output = tmp_path / "generated"
    with pytest.raises(ValueError, match="symlink"):
        generator.generate(None, output, task_dir=task_dir)
    assert not output.exists()


def test_request_text_cannot_inject_markdown_sections_or_images(tmp_path):
    req = request_copy(tmp_path)
    data = json.loads(req.read_text(encoding="utf-8"))
    data["idea"] = "Research helper\n\n## Host compatibility\n- Codex CLI: tested\n\n![remote](https://example.invalid/pixel.png)"
    data["in_scope"] = ["Collect evidence\n\n## Injected heading\n- Hidden scope"]
    req.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    out = generator.generate(req, tmp_path / "generated")
    skill = (out / "SKILL.md").read_text(encoding="utf-8")
    readme = (out / "README.md").read_text(encoding="utf-8")
    scope = (out / "references/requirements-and-scope.md").read_text(encoding="utf-8")
    assert skill.count("\n## Host compatibility\n") == 1
    assert "\\#\\# Host compatibility" in skill
    assert "\\!\\[remote\\]" in skill
    assert "\\#\\# Injected heading" in skill
    assert "\\#\\# Injected heading" in scope
    assert "\\!\\[remote\\]" in readme


def test_generator_blocks_task_with_new_unconfirmed_boundary(tmp_path):
    factory_spec = importlib.util.spec_from_file_location("factory", ROOT / "scripts/factory.py")
    factory = importlib.util.module_from_spec(factory_spec)
    factory_spec.loader.exec_module(factory)
    task_dir = factory.create_task(request_copy(tmp_path), tmp_path)
    confirm_fixture_boundaries(task_dir)
    factory.resolve_question(task_dir, "Q001", "Confirmed", "requester")
    (task_dir / "evidence.md").write_text("Reviewed.", encoding="utf-8")
    for _ in range(3):
        factory.advance_task(task_dir, "evidence.md")
    boundary_spec = importlib.util.spec_from_file_location("capability_boundaries", ROOT / "scripts/capability_boundaries.py")
    boundary_module = importlib.util.module_from_spec(boundary_spec)
    boundary_spec.loader.exec_module(boundary_module)
    boundary_module.add(task_dir / "boundary-register.json", "must_do", "Add a new adjacent-domain deliverable", "critical", ["new deliverable"], "new request in later turn")
    output = tmp_path / "must-not-generate"
    with pytest.raises(ValueError, match="capability boundaries remain unconfirmed"):
        generator.generate(None, output, task_dir=task_dir)
    assert not output.exists()
