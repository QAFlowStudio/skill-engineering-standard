# Local Skill generation, packaging and installation

This guide covers the complete **local filesystem workflow** supported by this repository:

1. Prepare the factory and validate its development environment.
2. Generate a reviewable Skill candidate.
3. Package the candidate for a specific Agent host.
4. Optionally install it into a project or user Skill directory.
5. Verify the installed files, then verify discovery and invocation inside the actual host.

> **Important:** Installing files is not proof that an Agent host discovered or invoked the Skill. The packager reports `installed_not_invoked`. Real-host discovery, invocation, reference loading and runtime permissions must be checked separately.

## 1. Supported host surfaces

| Host surface | Project scope | User scope |
|---|---|---|
| Codex CLI | `.agents/skills/<skill-name>/` under the selected workspace | `~/.agents/skills/<skill-name>/` |
| Claude Code CLI | `.claude/skills/<skill-name>/` under the selected workspace | `~/.claude/skills/<skill-name>/` |

These are filesystem locations for the named CLI products only. Do not infer compatibility with Codex IDE, ChatGPT web, claude.ai uploads, Claude API Skills or other host surfaces.

## 2. Prepare the repository

Requirements: Python 3.10 or later, Git, and a supported host CLI if you intend to perform real-host verification.

### Windows PowerShell

```powershell
git clone https://github.com/QAFlowStudio/skill-engineering-standard.git
cd skill-engineering-standard

py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt

python scripts/validate_schemas.py
python -m pytest -q
```

If PowerShell blocks virtual-environment activation, use the Python executable directly instead:

```powershell
py -3 -m pip install -r requirements-dev.txt
py -3 scripts/validate_schemas.py
py -3 -m pytest -q
```

### macOS / Linux

```bash
git clone https://github.com/QAFlowStudio/skill-engineering-standard.git
cd skill-engineering-standard

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt

python scripts/validate_schemas.py
python -m pytest -q
```

## 3. Generate a Skill candidate

The checked-in request is an example input. Replace it with your own validated factory request when creating a real project.

```bash
python scripts/generate_skill.py \
  --request templates/factory-request.json \
  --output ./generated/example-skill
```

For a task-driven workflow, use a factory task that has reached the implementation stage and whose capability boundaries have been confirmed:

```bash
python scripts/generate_skill.py \
  --task-dir ./tasks/<task-id> \
  --output ./generated/example-skill
```

Generation produces a **candidate**, not a completed domain Skill. Review its instructions, scope, boundaries, references, scripts and evaluation scenarios before installation. The generator does not invent missing business rules or perform domain-specific implementation.

## 3A. Install the Skill Engineering Factory itself

The repository root is the factory's development workspace, not a Skill entrypoint. Build a separate, self-contained Meta-Skill bundle first:

```powershell
python scripts/build_factory_skill.py --output .\dist\skill-engineering-factory
python scripts/validate_skill.py .\dist\skill-engineering-factory
python scripts/package_skill.py --source .\dist\skill-engineering-factory --host codex-cli --output .\dist\skill-engineering-factory-codex
```

After reviewing the package, install it explicitly for the current user:

```powershell
python scripts/package_skill.py --source .\dist\skill-engineering-factory --host codex-cli --install --scope user
```

Or install it for an existing project workspace:

```powershell
python scripts/package_skill.py --source .\dist\skill-engineering-factory --host codex-cli --install --scope project --workspace "C:\\path\\to\\existing\\workspace"
```

The bundle contains its own `SKILL.md`, manifest, runtime scripts, schemas, templates, asset registry/manifests, reference contracts, maturity rubric, evaluation runbook, and Python runtime requirements. The runtime scripts resolve their root relative to their own installed location; they do not depend on the source repository checkout. Install its dependencies in the Python environment used for execution:

```powershell
python -m pip install -r "$HOME\\.agents\\skills\\skill-engineering-factory\\requirements.txt"
```

For project scope, replace the user-scope path with the installed project Skill path. The package/install result still means `installed_not_invoked`; run the [Codex real-host smoke test](../evals/factory-skill-codex-smoke-test.md) before claiming discovery or invocation.

## 4. Package without installing

Package-only mode is the safe default. It creates a host-specific package and does not modify host discovery directories.

Codex CLI:

```bash
python scripts/package_skill.py \
  --source ./generated/example-skill \
  --host codex-cli \
  --output ./dist/example-skill-codex
```

Claude Code CLI:

```bash
python scripts/package_skill.py \
  --source ./generated/example-skill \
  --host claude-code-cli \
  --output ./dist/example-skill-claude
```

Inspect the generated package and `adapter-manifest.json` before installation. The package manifest records its file inventory, SHA-256 digests and installation state.

## 5. Explicitly install into a host directory

Installation requires both `--install` and an explicit `--scope`. Project installation also requires an existing workspace directory. Existing destinations are never overwritten.

### Windows PowerShell

Install for the current project:

```powershell
# Codex CLI
python scripts/package_skill.py --source .\generated\example-skill --host codex-cli --install --scope project --workspace .

# Claude Code CLI
python scripts/package_skill.py --source .\generated\example-skill --host claude-code-cli --install --scope project --workspace .
```

Install for the current user:

```powershell
# Codex CLI
python scripts/package_skill.py --source .\generated\example-skill --host codex-cli --install --scope user

# Claude Code CLI
python scripts/package_skill.py --source .\generated\example-skill --host claude-code-cli --install --scope user
```

### macOS / Linux

The same CLI arguments work in a POSIX shell:

```bash
# Project scope (run from the intended workspace)
python scripts/package_skill.py --source ./generated/example-skill --host codex-cli --install --scope project --workspace .
python scripts/package_skill.py --source ./generated/example-skill --host claude-code-cli --install --scope project --workspace .

# User scope
python scripts/package_skill.py --source ./generated/example-skill --host codex-cli --install --scope user
python scripts/package_skill.py --source ./generated/example-skill --host claude-code-cli --install --scope user
```

The installer copies files only. It does not install the host application or Python runtime dependencies declared by the Skill's optional `requirements.txt`. Review and install runtime dependencies separately when the Skill actually requires them.

## 6. Verify the result

### Verify the filesystem installation

For project scope, confirm the expected directory exists under the workspace:

- Codex CLI: `.agents/skills/<skill-name>/SKILL.md`
- Claude Code CLI: `.claude/skills/<skill-name>/SKILL.md`

For user scope, confirm the corresponding directory under your home directory:

- Windows: `$HOME\.agents\skills\<skill-name>\SKILL.md` or `$HOME\.claude\skills\<skill-name>\SKILL.md`
- macOS / Linux: `$HOME/.agents/skills/<skill-name>/SKILL.md` or `$HOME/.claude/skills/<skill-name>/SKILL.md`

Check that referenced files and scripts are present. The command output should say `STATE: installed_not_invoked`; this is an accurate statement of what the installer has done.

### Verify inside the actual host

1. Open or restart the target CLI in the intended workspace, following that host's documented discovery behavior.
2. Ask the host to list or identify the available Skill by its exact name.
3. Invoke it with a small, safe task that clearly matches its declared description.
4. Confirm that the host follows the Skill instructions and can load a referenced file.
5. If scripts are included, test only a harmless, reviewed script and confirm the required runtime dependencies and permissions.
6. Save the host name and version, Skill commit, package digest, invocation transcript, observed result and any permission prompts as verification evidence.

If discovery or invocation fails, report it as a failure or unverified result. Do not relabel a successful file copy as host compatibility.

## 7. Reinstalling or removing a Skill

The installer intentionally refuses to overwrite an existing destination. To update a Skill, review and back up the current installed directory, then remove or move it yourself before running the installer again. Do not delete a directory until you have confirmed its exact path and contents.

To uninstall, remove only the specific Skill directory you intend to remove:

- Codex project: `.agents/skills/<skill-name>/`
- Claude Code project: `.claude/skills/<skill-name>/`
- Codex user: `~/.agents/skills/<skill-name>/`
- Claude Code user: `~/.claude/skills/<skill-name>/`

## 8. What this workflow does not claim

- A generated scaffold is not a finished domain implementation.
- A valid package is not proof of host discovery or invocation.
- `installed_not_invoked` is not a successful host test.
- Passing repository CI does not establish L3, L4 or production readiness.
- The current adapter scope is Codex CLI and Claude Code CLI only.

See the [host adapter contract](../standard/host-adapter-contract.md) for the normative packaging and verification requirements.
