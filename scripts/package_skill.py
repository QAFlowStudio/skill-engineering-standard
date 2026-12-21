#!/usr/bin/env python3
"""Build or explicitly install a host-specific package from a canonical Skill directory."""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, re, shutil, sys, tempfile
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit
import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_SCHEMA = ROOT / "schemas/skill-manifest.schema.json"
PACKAGE_SCHEMA = ROOT / "schemas/host-package.schema.json"
VALIDATOR_PATH = ROOT / "scripts/validate_skill.py"
HOSTS = {
    "codex-cli": {"label":"Codex CLI","project":".agents/skills","user":".agents/skills"},
    "claude-code-cli": {"label":"Claude Code CLI","project":".claude/skills","user":".claude/skills"},
}
ALIASES = {
    "codex-cli":{"codex","codex cli","codex-cli"},
    "claude-code-cli":{"claude code","claude code cli","claude-code-cli"},
}
RUNTIME_DIRS = ("references","scripts","assets","schemas","templates")
LOCAL_LINK_RE = re.compile(r"\]\((<[^>]+>|[^)]+)\)")

def sha256(path: Path) -> str:
    digest=hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def validate_schema(data, schema_path, label):
    schema=read_json(schema_path)
    errors=list(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(data))
    if errors:
        raise ValueError(label+": "+"; ".join(e.message for e in errors))

def load_skill_validator():
    spec=importlib.util.spec_from_file_location("validate_skill",VALIDATOR_PATH)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def reject_symlinks(root: Path):
    if root.is_symlink():
        raise ValueError("source directory must not be a symlink")
    for item in root.rglob("*"):
        if item.is_symlink():
            raise ValueError(f"symlinks are not allowed in a Skill source package: {item.relative_to(root)}")

def read_frontmatter(entry: Path):
    content=entry.read_text(encoding="utf-8")
    if not content.startswith("---\n") or "\n---" not in content[4:]:
        raise ValueError("SKILL.md must start with closed YAML frontmatter")
    front=content[4:].split("\n---",1)[0]
    try:
        data=yaml.safe_load(front)
    except yaml.YAMLError as exc:
        raise ValueError(f"invalid SKILL.md YAML frontmatter: {exc}")
    if not isinstance(data,dict):
        raise ValueError("SKILL.md frontmatter must be a YAML mapping")
    for field in ("name","description"):
        if not isinstance(data.get(field),str) or not data[field].strip():
            raise ValueError(f"SKILL.md frontmatter requires non-empty {field}")
    return data

def host_is_declared(manifest, host):
    entries=[x for x in manifest["supported_hosts"] if x["name"].strip().lower() in ALIASES[host]]
    if len(entries)!=1:
        raise ValueError(f"manifest must declare exactly one {HOSTS[host]['label']} compatibility entry")
    if entries[0]["status"]=="unsupported":
        raise ValueError(f"Skill manifest explicitly marks {HOSTS[host]['label']} unsupported")
    return entries[0]

def validate_portable_local_references(source: Path):
    content=(source/"SKILL.md").read_text(encoding="utf-8")
    for raw in LOCAL_LINK_RE.findall(content):
        target=raw.strip()
        if target.startswith("<") and target.endswith(">"):
            target=target[1:-1]
        parsed=urlsplit(target)
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue
        decoded=unquote(parsed.path)
        normalized=decoded.replace(chr(92),"/")
        parts=PurePosixPath(normalized).parts
        if normalized.startswith("/") or re.match(r"^[A-Za-z]:",normalized) or ".." in parts:
            raise ValueError(f"unsafe cross-platform Skill reference: {target}")
        resolved=(source/Path(*parts)).resolve()
        try:
            resolved.relative_to(source.resolve())
        except ValueError:
            raise ValueError(f"Skill reference escapes source directory: {target}")

def validate_codex_metadata(source: Path):
    path=source/"agents/openai.yaml"
    if not path.exists():
        return
    try:
        data=yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ValueError(f"invalid agents/openai.yaml: {exc}")
    if not isinstance(data,dict) or not isinstance(data.get("interface"),dict):
        raise ValueError("agents/openai.yaml requires an interface mapping")
    interface=data["interface"]
    for field in ("display_name","short_description"):
        if not isinstance(interface.get(field),str) or not interface[field].strip():
            raise ValueError(f"agents/openai.yaml interface.{field} must be non-empty")
    for field in ("icon_small","icon_large"):
        value=interface.get(field)
        if value is not None:
            if not isinstance(value,str) or not value.strip() or value.replace(chr(92),"/").startswith("/") or re.match(r"^[A-Za-z]:",value.replace(chr(92),"/")) or ".." in PurePosixPath(value.replace(chr(92),"/")).parts:
                raise ValueError(f"agents/openai.yaml interface.{field} must be a safe relative path")
            target=(source/value).resolve()
            try: target.relative_to(source.resolve())
            except ValueError: raise ValueError(f"agents/openai.yaml {field} escapes source directory")
            if not target.is_file():
                raise ValueError(f"agents/openai.yaml {field} does not exist: {value}")

def validate_source(source: Path, host: str):
    if not source.is_dir():
        raise ValueError(f"source is not a directory: {source}")
    reject_symlinks(source)
    validate_portable_local_references(source)
    errors=load_skill_validator().validate(source)
    if errors:
        raise ValueError("invalid canonical Skill: "+"; ".join(errors))
    manifest=read_json(source/"skill-manifest.json")
    validate_schema(manifest,MANIFEST_SCHEMA,"skill manifest")
    front=read_frontmatter(source/"SKILL.md")
    if manifest["entrypoint"]!="SKILL.md" or manifest["name"]!=front["name"]:
        raise ValueError("manifest name/entrypoint must match SKILL.md")
    host_is_declared(manifest,host)
    if host=="codex-cli":
        validate_codex_metadata(source)
    return manifest

def package_files(source: Path, staging: Path, host: str):
    shutil.copy2(source/"SKILL.md",staging/"SKILL.md")
    shutil.copy2(source/"skill-manifest.json",staging/"skill-manifest.json")
    # Preserve user-facing documentation in the delivered Skill package.
    for readme_name in ("README.md", "README.zh-CN.md"):
        readme = source / readme_name
        if readme.is_file():
            shutil.copy2(readme, staging / readme_name)
    runtime_requirements=source/"requirements.txt"
    if runtime_requirements.is_file():
        shutil.copy2(runtime_requirements,staging/"requirements.txt")
    for name in RUNTIME_DIRS:
        folder=source/name
        if folder.is_dir():
            shutil.copytree(folder,staging/name,ignore=shutil.ignore_patterns("__pycache__","*.pyc",".DS_Store"))
    agents=source/"agents"
    if host=="codex-cli" and agents.is_dir():
        shutil.copytree(agents,staging/"agents",ignore=shutil.ignore_patterns("__pycache__","*.pyc",".DS_Store"))
    elif host=="claude-code-cli" and agents.is_dir():
        for item in agents.rglob("*"):
            if item.is_file() and item.name!="openai.yaml":
                relative=item.relative_to(agents)
                target=staging/"agents"/relative
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(item,target)

def package(source: Path, host: str, output: Path | None=None, install=False, scope=None, workspace=None, home=None):
    if host not in HOSTS:
        raise ValueError(f"unsupported host surface: {host}")
    if install:
        if scope not in {"project","user"}:
            raise ValueError("installation requires --scope project or --scope user")
        if output is not None:
            raise ValueError("use --output for a package or --install for installation, not both")
    elif output is None or scope is not None:
        raise ValueError("package mode requires --output and does not accept --scope")
    source_arg=source.expanduser()
    if source_arg.is_symlink():
        raise ValueError("source directory must not be a symlink")
    source=source_arg.resolve(strict=True)
    manifest=validate_source(source,host)
    name=manifest["name"]
    if install:
        if scope=="project":
            if workspace is None:
                raise ValueError("project installation requires --workspace")
            base=workspace.expanduser().resolve(strict=True)
            if not base.is_dir():
                raise ValueError("workspace must be an existing directory")
        else:
            base=(home or Path.home()).expanduser().resolve(strict=True)
            if not base.is_dir():
                raise ValueError("home directory must exist")
        destination=base/HOSTS[host][scope]/name
    else:
        output=output.expanduser()
        if not output.is_absolute():
            output=Path.cwd()/output
        destination=output
    parent=destination.parent.resolve(strict=False)
    parent.mkdir(parents=True,exist_ok=True)
    parent=parent.resolve(strict=True)
    destination=parent/destination.name
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(f"refusing to overwrite existing destination: {destination}")
    if destination == source or source in destination.parents:
        raise ValueError("package destination must not be inside the source Skill directory")
    staging=Path(tempfile.mkdtemp(prefix=f".{name}.package-",dir=parent))
    try:
        package_files(source,staging,host)
        errors=load_skill_validator().validate(staging)
        if errors:
            raise ValueError("packaged Skill validation failed: "+"; ".join(errors))
        packaged_manifest=read_json(staging/"skill-manifest.json")
        validate_schema(packaged_manifest,MANIFEST_SCHEMA,"packaged skill manifest")
        files=[]
        for item in sorted(staging.rglob("*")):
            if item.is_file():
                files.append({"path":item.relative_to(staging).as_posix(),"sha256":sha256(item)})
        inventory_bytes=json.dumps(files,sort_keys=True,separators=(",",":")).encode("utf-8")
        package_digest=hashlib.sha256(inventory_bytes).hexdigest()
        record={
            "schema_version":"1.0","skill_name":name,"skill_version":packaged_manifest["version"],"host_surface":host,
            "package_sha256":package_digest,
            "scope":scope or "package",
            "installation_state":"installed_not_invoked" if install else "package_only",
            "destination":str(destination),
            "source_manifest_sha256":sha256(source/"skill-manifest.json"),
            "files":files,
        }
        validate_schema(record,PACKAGE_SCHEMA,"host package record")
        (staging/"adapter-manifest.json").write_text(json.dumps(record,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(f"refusing to overwrite existing destination: {destination}")
        staging.rename(destination)
        return destination,record
    except Exception:
        shutil.rmtree(staging,ignore_errors=True)
        raise

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",required=True,type=Path)
    parser.add_argument("--host",required=True,choices=sorted(HOSTS))
    parser.add_argument("--output",type=Path)
    parser.add_argument("--install",action="store_true",help="Explicitly install into the selected host discovery directory")
    parser.add_argument("--scope",choices=["project","user"])
    parser.add_argument("--workspace",type=Path)
    parser.add_argument("--home",type=Path,help="Override user home for controlled testing")
    args=parser.parse_args(argv)
    try:
        path,record=package(args.source,args.host,args.output,args.install,args.scope,args.workspace,args.home)
        print(f"PACKAGE: {path}")
        print(f"HOST: {record['host_surface']}")
        print(f"STATE: {record['installation_state']}")
        if args.install:
            print("NOTE: copied to the host discovery directory; discovery and invocation remain unverified")
        return 0
    except (OSError,ValueError,KeyError,json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
