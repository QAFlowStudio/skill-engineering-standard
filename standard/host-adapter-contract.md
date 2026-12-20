# Host adapter contract: Codex CLI and Claude Code CLI

## 1. Goal

Generated Skills share one canonical capability definition and one SKILL.md entrypoint. Host-specific packaging, installation and optional metadata are handled by adapters. Do not fork business logic merely because the host differs.

This contract targets two precise filesystem-based surfaces:

- **Codex CLI**: repository Skills are discovered from .agents/skills directories from the current working directory up to the repository root; user Skills are stored under $HOME/.agents/skills. Codex also documents an admin-level /etc/codex/skills location, which is outside the initial installer scope.
- **Claude Code CLI**: project Skills live under .claude/skills; personal Skills live under ~/.claude/skills.

Do not generalize these paths to Codex IDE, ChatGPT web, claude.ai uploads, Claude API Skills or other product surfaces without separate verification.

Official references:
- [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills) — Skill structure, Codex discovery and repository/user scopes.
- [Anthropic: Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) — Claude Code filesystem-based custom Skills and project/personal locations.

## 2. Canonical package contract

Every generated Skill package MUST include:

- SKILL.md with valid YAML frontmatter (name, description) and complete activation, workflow, input/output, boundaries and failure instructions;
- skill-manifest.json with package identity, version, declared hosts and maturity claim;
- an optional root-level `requirements.txt` declaring runtime Python dependencies used by packaged scripts (never copy development-only requirements by default);
- runtime resources from the allowlisted references/, scripts/, schemas/ and assets/ directories;
- no absolute paths, machine-specific assumptions, development-only files or dependencies on the factory workspace;
- a package record with host surface, scope, sorted file inventory, per-file SHA-256 digests and a deterministic package SHA-256 derived from the canonical JSON encoding of that inventory (excluding `adapter-manifest.json` itself to avoid a self-referential digest);
- installation and verification instructions for each target host;
- tests proving all referenced files exist and package paths are safe.

Host metadata MUST NOT become the sole source of core behavior. Codex's optional agents/openai.yaml is presentation/dependency metadata, not the canonical instruction source. When present, its interface mapping requires non-empty display_name and short_description; optional icon paths must be safe, relative and packaged. Claude Code does not require this Codex-specific file.

## 3. Adapter responsibilities

| Concern | Canonical package | Codex CLI adapter | Claude Code CLI adapter |
|---|---|---|---|
| Instructions | SKILL.md | Preserve | Preserve |
| Local resources | references/, scripts/, schemas/, assets/ | Preserve relative paths | Preserve relative paths |
| Optional metadata | Host-neutral manifest | agents/openai.yaml when useful | No required parallel metadata file |
| Project install | N/A | .agents/skills/<name>/ | .claude/skills/<name>/ |
| User install | N/A | $HOME/.agents/skills/<name>/ | ~/.claude/skills/<name>/ |
| Admin install | N/A | /etc/codex/skills/<name>/ (not implemented) | Not in initial scope |
| Validation | Shared contract tests | Codex package/discovery checks | Claude Code package/discovery checks |

Adapters MUST NOT:

- rewrite core business instructions differently for each host without a documented capability reason;
- claim a host is tested merely because files were copied into its discovery directory;
- assume slash-command behavior, tool permissions, model availability or filesystem access is identical across hosts;
- install or modify user-level files without an explicit install action;
- claim support for Claude web/claude.ai uploads, Claude API Skills, ChatGPT web or other surfaces merely from CLI filesystem compatibility.

## 4. Capability negotiation

Before packaging, record the host surface precisely (Codex CLI or Claude Code CLI). Do not use broad labels such as Codex or Claude as a substitute for a concrete target during verification.

Each adapter reports:

- host surface and tested version, if an actual host run occurred;
- required directory and package layout;
- supported frontmatter/metadata fields;
- available tools and permission assumptions;
- known unsupported features;
- installation scope (package-only, project or user);
- package validation, discovery and invocation evidence as separate states.

An adapter marked declared is planned but untested. A copied package may be marked installed_not_invoked in its adapter record, but this is not host compatibility evidence. tested requires an actual installation, discovery and invocation run. supported requires repeated successful runs over the declared version range.

## 5. Current deterministic packager

scripts/package_skill.py provides the initial deterministic packaging layer:

- validates the canonical Skill entrypoint, manifest and declared host compatibility;
- rejects source symlinks and unsafe Codex metadata paths;
- packages SKILL.md, the manifest, an optional runtime `requirements.txt` and runtime resource directories while excluding README, tests, evals, CI and other development-only content;
- records a package file inventory, per-file SHA-256 digests and a deterministic `package_sha256` over the sorted inventory (excluding `adapter-manifest.json` itself);
- creates a package-only output by default;
- installs only when the caller explicitly passes --install and chooses --scope project or --scope user;
- refuses to overwrite existing destinations;
- reports installed_not_invoked rather than claiming host discovery or execution.

Examples:

    python scripts/package_skill.py --source ./generated/example-skill --host codex-cli --output ./dist/example-skill-codex
    python scripts/package_skill.py --source ./generated/example-skill --host claude-code-cli --output ./dist/example-skill-claude
    python scripts/package_skill.py --source ./generated/example-skill --host codex-cli --install --scope project --workspace .

The packager records the declared runtime dependency file but does not install Python dependencies on the user's behalf; host installation and dependency setup remain explicit. The initial packager copies the allowlisted runtime directories as a unit; it does not yet calculate a minimal transitive file closure, so those directories should contain only runtime dependencies. It does not install host software, inspect a running host, prove discovery, invoke the Skill or verify runtime permission behavior.

## 6. Packaging and host-validation pipeline

1. Validate the canonical Skill manifest and SKILL.md frontmatter.
2. Resolve all local references and scripts; fail on missing or escaping paths.
3. Build a clean canonical package with no development-only files or secrets.
4. Produce host-specific packages from the canonical package without changing business behavior.
5. Install into an isolated project-level test location for each target host, with explicit authorization.
6. Verify discovery, explicit invocation, reference loading and script execution under declared permissions.
7. Record exact host version, package digest, invocation transcript and results.
8. Release only adapters that pass their declared host-specific gates.

## 7. Scope boundary

This contract initially targets Codex CLI and Claude Code CLI. Other agent hosts may be added as adapters after their official packaging and runtime behavior are inspected and tested. Compatibility with a shared SKILL.md format is a useful baseline, not proof of complete cross-host equivalence.
