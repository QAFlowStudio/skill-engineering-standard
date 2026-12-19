# Host adapter contract: Codex and Claude Code

## 1. Goal

Generated Skills share one canonical capability definition and one `SKILL.md` entrypoint. Host-specific installation, discovery and optional metadata are handled by adapters. Do not fork business logic merely because the host differs.

Initial supported targets:

- **Codex**: repository skills under `.agents/skills/<skill-name>/`; user-level skills under `$HOME/.agents/skills/<skill-name>/`.
- **Claude Code**: project skills under `.claude/skills/<skill-name>/`; personal skills under `~/.claude/skills/<skill-name>/`.

Both hosts use a directory containing `SKILL.md` and can load supporting references/scripts. The canonical Skill must keep its `name` and `description` frontmatter accurate and its references local to the package.

Official host references:

- [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills): Codex skill format, repository/user locations and optional `agents/openai.yaml` metadata.
- [Anthropic: Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview): Claude Code filesystem-based custom Skills and installation locations.

## 2. Canonical package contract

Every generated Skill package MUST include:

- `SKILL.md` with valid frontmatter (`name`, `description`) and complete activation, workflow, input/output, boundaries and failure instructions;
- only the references, scripts and assets actually used by the Skill;
- no absolute paths, machine-specific assumptions, or dependencies on the factory workspace;
- a manifest with package version, capability version, minimum host expectations and file inventory;
- installation and verification instructions for each target host;
- tests proving all referenced files exist and package paths are valid.

Host metadata MUST NOT become the sole source of core behavior. `agents/openai.yaml` is optional Codex-specific presentation/dependency metadata; Claude Code must still receive the canonical `SKILL.md` and referenced package resources.

## 3. Adapter responsibilities

| Concern | Canonical package | Codex adapter | Claude Code adapter |
|---|---|---|---|
| Instructions | `SKILL.md` | Preserve; validate discovery metadata | Preserve; validate discovery metadata |
| Local resources | `references/`, `scripts/`, `assets/` | Preserve relative paths | Preserve relative paths |
| Optional host metadata | Host-neutral manifest | `agents/openai.yaml` when useful | No required parallel metadata file assumed |
| Project install | N/A | `.agents/skills/<name>/` | `.claude/skills/<name>/` |
| User install | N/A | `$HOME/.agents/skills/<name>/` | `~/.claude/skills/<name>/` |
| Validation | Shared contract tests | Codex package/discovery checks | Claude Code package/discovery checks |

Adapters MUST NOT:

- rewrite core business instructions differently for each host without a documented capability reason;
- claim a host is tested merely because the package was copied into its discovery directory;
- assume slash-command behavior, tool permissions, model availability or filesystem access is identical across hosts;
- install or modify user-level files without explicit user authorization;
- claim support for Claude web/claude.ai uploads, Claude API Skills, or other surfaces merely from Claude Code filesystem compatibility.

## 4. Capability negotiation

Before generation, record the host surface precisely (for example, Codex CLI, Codex IDE extension, Claude Code CLI). Do not use the broad labels `Codex` or `Claude` as a substitute for a concrete target during verification.

Each adapter reports:

- host name and tested version;
- required directory and package layout;
- supported frontmatter/metadata fields;
- available tools and permission assumptions;
- known unsupported features;
- installation scope (project or user);
- package validation and invocation evidence.

An adapter marked `target` is planned but untested. `tested` requires an actual installation/discovery/invocation run. `supported` requires repeated successful runs over the declared version range.

## 5. Packaging and validation pipeline

1. Validate the canonical Skill manifest and `SKILL.md` frontmatter.
2. Resolve all local references and scripts; fail on missing or escaping paths.
3. Build a clean canonical package with no development-only files or secrets.
4. Produce host-specific packages from the canonical package without changing business behavior.
5. Install into an isolated project-level test location for each target host.
6. Verify discovery, explicit invocation, reference loading and script execution under declared permissions.
7. Record host version, package digest, invocation transcript and results.
8. Release only adapters that pass their declared host-specific gates.

## 6. Scope boundary

This contract initially targets Codex and Claude Code. Other agent hosts may be added as adapters after their official packaging and runtime behavior are inspected and tested. Compatibility with a shared `SKILL.md` format is a useful baseline, not proof of complete cross-host equivalence.
