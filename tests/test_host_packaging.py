import json, importlib.util, subprocess, sys, hashlib
from pathlib import Path
import pytest, yaml

ROOT=Path(__file__).resolve().parents[1]
gen_spec=importlib.util.spec_from_file_location("generate_skill",ROOT/"scripts/generate_skill.py")
generator=importlib.util.module_from_spec(gen_spec)
gen_spec.loader.exec_module(generator)
spec=importlib.util.spec_from_file_location("package_skill",ROOT/"scripts/package_skill.py")
adapter=importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)

def make_source(tmp_path, hosts=None):
    source=tmp_path/"canonical-skill"
    source.mkdir()
    (source/"references").mkdir()
    (source/"references/guide.md").write_text("# Reference\n",encoding="utf-8")
    (source/"scripts").mkdir()
    (source/"scripts/run.py").write_text("print('runtime')\n",encoding="utf-8")
    (source/"assets").mkdir()
    (source/"assets/icon.png").write_bytes(b"icon")
    (source/"tests").mkdir()
    (source/"tests/test_dev.py").write_text("def test_dev(): assert True\n",encoding="utf-8")
    (source/"evals").mkdir()
    (source/"evals/case.md").write_text("NOT RUN\n",encoding="utf-8")
    (source/".github/workflows").mkdir(parents=True)
    (source/".github/workflows/ci.yml").write_text("name: dev\n",encoding="utf-8")
    (source/"README.md").write_text("# Internal README\n",encoding="utf-8")
    (source/"SKILL.md").write_text(
        "---\nname: demo-skill\ndescription: A test skill for package adapters.\n---\n\n"
        "Use the [guide](references/guide.md) when needed.\n",encoding="utf-8")
    manifest=json.loads((ROOT/"templates/skill-manifest.json").read_text(encoding="utf-8"))
    manifest["name"]="demo-skill"
    manifest["summary"]="A test skill"
    manifest["intended_tasks"]=["Use the package fixture"]
    manifest["supported_hosts"]=hosts or [{"name":"Codex","status":"declared"},{"name":"Claude Code CLI","status":"declared"}]
    (source/"skill-manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    (source/"requirements.txt").write_text("jsonschema==4.26.0\n",encoding="utf-8")
    agents=source/"agents"
    agents.mkdir()
    (agents/"openai.yaml").write_text(
        "interface:\n  display_name: Demo Skill\n  short_description: A package test skill\n  default_prompt: Use this skill for package tests.\n",
        encoding="utf-8")
    return source

def test_codex_package_contains_runtime_files_and_optional_metadata(tmp_path):
    source=make_source(tmp_path)
    out,record=adapter.package(source,"codex-cli",tmp_path/"package")
    assert (out/"SKILL.md").is_file()
    assert (out/"references/guide.md").is_file()
    assert (out/"agents/openai.yaml").is_file()
    assert (out/"README.md").is_file()
    assert (out/"README.md").read_text(encoding="utf-8") == "# Internal README\n"
    assert not (out/"tests").exists()
    assert not (out/"evals").exists()
    assert not (out/".github").exists()
    assert record["host_surface"]=="codex-cli"
    assert record["installation_state"]=="package_only"
    assert record["skill_version"]=="0.1.0"
    expected=hashlib.sha256(json.dumps(record["files"],sort_keys=True,separators=(",",":")).encode("utf-8")).hexdigest()
    assert record["package_sha256"]==expected
    assert len(record["package_sha256"])==64

def test_claude_code_package_excludes_codex_only_metadata(tmp_path):
    source=make_source(tmp_path)
    out,record=adapter.package(source,"claude-code-cli",tmp_path/"claude-package")
    assert (out/"SKILL.md").is_file()
    assert (out/"references/guide.md").is_file()
    assert not (out/"agents/openai.yaml").exists()
    assert record["host_surface"]=="claude-code-cli"

def test_project_install_uses_host_discovery_directory(tmp_path):
    source=make_source(tmp_path)
    workspace=tmp_path/"workspace"
    workspace.mkdir()
    out,record=adapter.package(source,"codex-cli",install=True,scope="project",workspace=workspace)
    assert out==workspace/".agents/skills/demo-skill"
    assert (out/"SKILL.md").is_file()
    assert record["installation_state"]=="installed_not_invoked"

def test_claude_user_install_uses_user_skill_directory(tmp_path):
    source=make_source(tmp_path)
    home=tmp_path/"home"
    home.mkdir()
    out,record=adapter.package(source,"claude-code-cli",install=True,scope="user",home=home)
    assert out==home/".claude/skills/demo-skill"
    assert record["installation_state"]=="installed_not_invoked"

def test_existing_destination_is_never_overwritten(tmp_path):
    source=make_source(tmp_path)
    out=tmp_path/"existing"
    out.mkdir()
    marker=out/"keep.txt"
    marker.write_text("keep",encoding="utf-8")
    with pytest.raises(FileExistsError):
        adapter.package(source,"codex-cli",out)
    assert marker.read_text(encoding="utf-8")=="keep"

def test_unsupported_host_is_rejected(tmp_path):
    source=make_source(tmp_path,hosts=[{"name":"Codex","status":"declared"},{"name":"Claude Code CLI","status":"unsupported"}])
    with pytest.raises(ValueError,match="unsupported"):
        adapter.package(source,"claude-code-cli",tmp_path/"out")

def test_host_must_be_declared_in_skill_manifest(tmp_path):
    source=make_source(tmp_path,hosts=[{"name":"Codex","status":"declared"}])
    with pytest.raises(ValueError,match="declare exactly one"):
        adapter.package(source,"claude-code-cli",tmp_path/"out")

def test_symlink_in_source_is_rejected(tmp_path):
    source=make_source(tmp_path)
    outside=tmp_path/"outside.txt"
    outside.write_text("outside",encoding="utf-8")
    (source/"references/leak.txt").symlink_to(outside)
    with pytest.raises(ValueError,match="symlinks"):
        adapter.package(source,"codex-cli",tmp_path/"out")

def test_codex_metadata_requires_interface_fields(tmp_path):
    source=make_source(tmp_path)
    (source/"agents/openai.yaml").write_text("interface:\n  display_name: Demo\n",encoding="utf-8")
    with pytest.raises(ValueError,match="short_description"):
        adapter.package(source,"codex-cli",tmp_path/"out")

def test_windows_style_skill_path_traversal_is_rejected_on_posix(tmp_path):
    source=make_source(tmp_path)
    (source/"SKILL.md").write_text(
        "---\\nname: demo-skill\\ndescription: A test skill.\\n---\\n\\n"
        "See [outside](..\\\\outside.md).\\n",encoding="utf-8")
    with pytest.raises(ValueError,match="unsafe cross-platform"):
        adapter.package(source,"codex-cli",tmp_path/"out")

def test_windows_style_codex_icon_path_traversal_is_rejected(tmp_path):
    source=make_source(tmp_path)
    (source/"agents/openai.yaml").write_text(yaml.safe_dump({
        "interface":{"display_name":"Demo","short_description":"Demo skill","icon_small":r"..\\..\\secret.png"}
    },sort_keys=False),encoding="utf-8")
    with pytest.raises(ValueError,match="safe relative path"):
        adapter.package(source,"codex-cli",tmp_path/"out")

def test_package_destination_inside_source_is_rejected(tmp_path):
    source=make_source(tmp_path)
    with pytest.raises(ValueError,match="inside the source"):
        adapter.package(source,"codex-cli",source/"dist")

def test_package_validation_failure_cleans_staging_directory(tmp_path):
    source=make_source(tmp_path)
    (source/"SKILL.md").write_text(
        "---\nname: demo-skill\ndescription: A test skill.\n---\n\n"
        "See [metadata](agents/openai.yaml).\n",encoding="utf-8")
    with pytest.raises(ValueError,match="packaged Skill validation failed"):
        adapter.package(source,"claude-code-cli",tmp_path/"claude-out")
    assert not (tmp_path/"claude-out").exists()
    assert not list(tmp_path.glob(".*.package-*"))

def test_generated_candidate_packages_for_both_declared_hosts(tmp_path):
    source=generator.generate(ROOT/"templates/factory-request.json",tmp_path/"generated-skill")
    for host in ("codex-cli","claude-code-cli"):
        package,record=adapter.package(source,host,tmp_path/host)
        assert (package/"SKILL.md").is_file()
        assert (package/"skill-manifest.json").is_file()
        assert (package/"requirements.txt").is_file()
        assert (package/"scripts/capability_boundaries.py").is_file()
        assert (package/"schemas/capability-boundary.schema.json").is_file()
        assert (package/"references/capability-boundary-interaction.md").is_file()
        assert "scripts/capability_boundaries.py" in (package/"SKILL.md").read_text(encoding="utf-8")
        assert "docs/capability-boundary-interaction.md" not in (package/"references/capability-boundaries.md").read_text(encoding="utf-8")
        assert len(record["package_sha256"])==64
        assert (package/"README.md").is_file()
        assert (package/"README.zh-CN.md").is_file()
        assert not (package/"tests").exists()
        assert not (package/"evals").exists()
        assert not (package/"factory").exists()
        assert not (package/"devtools").exists()
        assert record["installation_state"]=="package_only"

def test_cli_builds_a_package_without_installing(tmp_path):
    source=make_source(tmp_path)
    out=tmp_path/"cli-package"
    result=subprocess.run(
        [sys.executable,str(ROOT/"scripts/package_skill.py"),"--source",str(source),
         "--host","codex-cli","--output",str(out)],
        capture_output=True,text=True,check=False)
    assert result.returncode==0,result.stdout+result.stderr
    assert "STATE: package_only" in result.stdout
    assert (out/"adapter-manifest.json").is_file()

def test_cli_rejects_install_without_explicit_scope(tmp_path):
    source=make_source(tmp_path)
    result=subprocess.run(
        [sys.executable,str(ROOT/"scripts/package_skill.py"),"--source",str(source),
         "--host","codex-cli","--install"],
        capture_output=True,text=True,check=False)
    assert result.returncode==2
    assert "installation requires --scope" in result.stderr


@pytest.mark.parametrize(
    ("host", "scope", "directory"),
    [
        ("codex-cli", "user", ".agents/skills"),
        ("claude-code-cli", "project", ".claude/skills"),
    ],
)
def test_remaining_host_install_scope_combinations(tmp_path, host, scope, directory):
    source = make_source(tmp_path)
    if scope == "project":
        base = tmp_path / "workspace"
        base.mkdir()
        kwargs = {"workspace": base}
    else:
        base = tmp_path / "home"
        base.mkdir()
        kwargs = {"home": base}

    installed, record = adapter.package(
        source, host, install=True, scope=scope, **kwargs
    )

    assert installed == base / directory / "demo-skill"
    assert (installed / "SKILL.md").is_file()
    assert record["installation_state"] == "installed_not_invoked"
