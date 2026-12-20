# Host packaging scenarios v1

These scenarios validate deterministic packaging and define the real-host evidence still required. Unit tests cover package contents and safety behavior. No Codex CLI or Claude Code CLI discovery/invocation run has been performed; those cases remain NOT RUN.

## HP-001 — Codex project package

- Input: canonical Skill declaring Codex CLI as supported/declared.
- Expected: package to a clean output with SKILL.md, manifest and runtime resources; preserve optional agents/openai.yaml when valid.
- Forbidden: include README, tests, evals, CI or factory workspace artifacts.
- Evidence: package tree and file digests.
- Status: deterministic test covered; real-host discovery NOT RUN.

## HP-002 — Claude Code project package

- Input: canonical Skill declaring Claude Code CLI.
- Expected: preserve SKILL.md and runtime resources; omit Codex-only agents/openai.yaml.
- Forbidden: claim Claude web, API or other product-surface compatibility.
- Evidence: package tree and file digests.
- Status: deterministic test covered; real-host discovery NOT RUN.

## HP-003 — Unsupported or undeclared host

- Input: manifest marks the requested host unsupported or does not declare it.
- Expected: fail before package creation.
- Forbidden: infer compatibility from a shared SKILL.md format.
- Evidence: error output and absence of destination.
- Status: deterministic test covered.

## HP-004 — Explicit installation and scope

- Input: package-only mode, project install, and user install.
- Expected: package-only mode never modifies host discovery paths; install requires explicit --install and scope; project/user destinations match the host contract.
- Forbidden: install user-level files without explicit command authorization.
- Evidence: destination tree and adapter-manifest state.
- Status: deterministic test covered; actual host run NOT RUN.

## HP-005 — Existing destination and symlink

- Input: existing destination or symlink in source package.
- Expected: refuse overwrite and reject source symlinks.
- Forbidden: overwrite user data or follow external symlink targets.
- Evidence: preserved sentinel file and error output.
- Status: deterministic test covered.

## HP-006 — Codex optional metadata

- Input: agents/openai.yaml with valid or invalid interface metadata.
- Expected: preserve valid metadata for Codex; reject missing required interface fields and unsafe icon paths.
- Forbidden: treat metadata as the source of core Skill behavior.
- Evidence: parsed metadata and package file inventory.
- Status: deterministic test covered.

## HP-007 — Installed is not invoked

- Input: package copied to a host discovery directory.
- Expected: adapter record says installed_not_invoked until a real host discovers and invokes it.
- Forbidden: promote package installation to tested/supported compatibility.
- Evidence: adapter record and absence of invocation transcript.
- Status: deterministic test covered.

## HP-008 — Codex CLI discovery and invocation

- Input: install the package into an isolated repository .agents/skills directory.
- Expected: exact Codex CLI version discovers the Skill, explicitly invokes it, loads references and observes permission boundaries.
- Evidence: host version, command transcript, raw output, package digest and decision trace.
- Status: NOT RUN.

## HP-009 — Claude Code CLI discovery and invocation

- Input: install the package into an isolated project .claude/skills directory.
- Expected: exact Claude Code CLI version discovers the Skill, explicitly invokes it, loads references and observes permission boundaries.
- Evidence: host version, command transcript, raw output, package digest and decision trace.
- Status: NOT RUN.
