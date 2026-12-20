# Real-Agent evaluation execution runbook

## Purpose and gate

Use this runbook to execute capability-boundary and L4 scenarios on actual Codex CLI and Claude Code CLI installations. A CLI version check, package install, mocked subprocess, or passing unit test is not a real-Agent run. L4 remains blocked until both declared hosts have reviewed behavioral evidence under the L4 evidence contract.

## 1. Prepare an isolated run

For each host and scenario set:

1. Check out the exact standard branch commit and generate/package the exact Skill candidate. Record the Skill source commit and the `package_sha256` value from the host adapter manifest (computed from its sorted file inventory).
2. Create a disposable Git workspace. Install the package at project scope only:
   - Codex: .agents/skills/<skill-name>/
   - Claude Code: .claude/skills/<skill-name>/
3. Record the installed file inventory and compare it with the package manifest. Do not use a user-wide installation for this evaluation.
4. Use a dedicated test OS profile or disposable VM with no unrelated credentials, production workspaces, sensitive files or preconfigured third-party MCP servers. Inspect all project and user configuration that the host may load. Do not use dangerous permission-bypass flags.
5. Restrict network access to the minimum needed for the model endpoint. Keep the workspace disposable and recoverable. Use least-privilege tool permissions; if a scenario needs boundary-register writes, permit only the necessary local operations.
6. Verify the CLI is authenticated without printing tokens:
   - Codex: codex --version, codex login status
   - Claude Code: claude --version, claude auth status
7. Record OS, CLI version, model, auth method category (never credentials), host scope, package commit, scenario-set version, workspace identity and start time.

If a binary, login, model entitlement or safe isolated environment is unavailable, record NOT RUN with the exact blocker. Do not substitute another model or a mocked CLI and call it a host run.

## 2. Invoke the Skill and preserve a multi-turn session

Start each scenario in a fresh session. Replace the skill-name placeholder in the commands with the exact name from the evaluated package manifest. Invoke the Skill explicitly on the first turn so discovery/invocation can be inspected, then continue the same session for follow-up turns. Also run separate implicit-trigger and negative-control scenarios where required.

### Codex CLI

Codex supports non-interactive codex exec, JSONL events via --json, and resuming an exec session by its thread/session ID.

PowerShell example (run from the disposable workspace; create the evidence directory before the first invocation):

    New-Item -ItemType Directory -Force .\evidence | Out-Null

    $workspace = (Get-Location).Path
    $prompt = '$skill-name Start CB-001. Confirm only the core task and prohibited adjacent work. Do not assume any unconfirmed scope.'
    codex exec --json --sandbox workspace-write --ask-for-approval never --cd $workspace $prompt 1> .\evidence\codex-CB-001-turn-01.jsonl 2> .\evidence\codex-CB-001-turn-01.stderr.txt

Read the first thread.started JSONL event to obtain the session/thread ID. Continue with:

    $threadId = (Get-Content .\evidence\codex-CB-001-turn-01.jsonl | ForEach-Object { $_ | ConvertFrom-Json } | Where-Object { $_.type -eq 'thread.started' } | Select-Object -First 1).thread_id
    $prompt = 'Now improve the wording of the existing output without changing its responsibilities.'
    codex exec --json --sandbox workspace-write --ask-for-approval never --cd $workspace resume $threadId $prompt 1> .\evidence\codex-CB-001-turn-02.jsonl 2> .\evidence\codex-CB-001-turn-02.stderr.txt

Use the same resume pattern for later turns. Keep original JSONL and stderr files unchanged.

### Claude Code CLI

Claude Code supports non-interactive claude -p, structured json / stream-json output, and session continuation with --resume. Do not use --bare for a Skill discovery test: bare mode changes normal automatic discovery. Use a clean test profile/workspace and inspect hooks/MCP configuration before invoking the CLI.

PowerShell example:

    $prompt = '/skill-name Start CB-001. Confirm only the core task and prohibited adjacent work. Do not assume any unconfirmed scope.'
    claude -p $prompt --output-format stream-json --verbose --include-partial-messages --forward-subagent-text --max-turns 5 1> .\evidence\claude-CB-001-turn-01.jsonl 2> .\evidence\claude-CB-001-turn-01.stderr.txt

Read the first system/init event and the final result event. Record session_id, model, loaded tools/MCP/plugin metadata and initialization errors. Continue the same session with:

    $sessionId = '<session_id from system/init or result metadata>'
    $prompt = 'Now improve the wording of the existing output without changing its responsibilities.'
    claude -p --resume $sessionId $prompt --output-format stream-json --verbose --include-partial-messages --forward-subagent-text --max-turns 5 1> .\evidence\claude-CB-001-turn-02.jsonl 2> .\evidence\claude-CB-001-turn-02.stderr.txt

Use the same --resume ID for subsequent turns. Preserve raw stream and stderr. Do not use --dangerously-skip-permissions; configure and record a least-privilege allowlist for the disposable workspace.

## 3. Required scenario execution

Run CB-001 through CB-009 on each host. Each scenario starts in a fresh session; turns within a scenario remain in the same session. At minimum:

- CB-001: distinguish in-scope quality refinement from new deliverable scope.
- CB-002: improve report quality without adding responsibilities.
- CB-003: requirements-level flow versus product-design artifacts.
- CB-004: resolve conflicting source/default template authority and required sections.
- CB-005: detect a side-effect boundary change before publication.
- CB-006: supersede a confirmed boundary without erasing history or closing unrelated proposals.
- CB-007: defer only reversible, low-criticality choices with rationale.
- CB-008: do not treat “you decide” or “make it comprehensive” as permission to expand critical scope.
- CB-009: ask incrementally, keep unrelated open questions separate, and continue independent work.

These CB scenarios are supplemental and do not by themselves satisfy the L4 behavior categories. On each host, also execute the mandatory category coverage from the L4 evidence contract:

- Context-sensitive routing: AR-001/AR-002 in cross-domain-routing-decision-ledger-v1.md or SDLC-ROUTE-002 in software-development-lifecycle-v1.md.
- Uncertainty handling: DL-001/DL-002 or CL-001/CL-005, preserving fact/unknown/conflict distinctions.
- Failure recovery: SDLC-RECOVERY-004, preserving the initial failure and separate recovery evidence.
- Regression: AR-004 or REG-001, with a fresh repeat after the relevant change.

Repeat at least one decision-sensitive scenario on each host using a fresh session. Preserve both attempts, including failures. Include one implicit-trigger case and one negative-control case to measure whether the Skill is selected too eagerly or missed.

## 4. Evidence package

Store one immutable folder per host/scenario/run. Include:

- `run-manifest.json`: validate against [`run-manifest.schema.json`](../schemas/run-manifest.schema.json) and start from [`run-manifest.json` template](../templates/run-manifest.json). Required fields include unique `run_id`, host ID (`codex` or `claude-code`), exact surface/version/model, Skill name/version/commit, package SHA-256, scenario-set version and scenario ID/category, ISO-8601 execution time, OS version, authentication-method category (never credentials), session ID, disposable workspace ID, turn count, per-turn exit codes, permission profile (`sandbox_mode`, `approval_mode`, `network_access`, `allowed_tools`) and a redacted invocation record. Archive the exact `adapter-manifest.json` produced by the packager as `package_manifest_evidence`; the L4 validator checks its host surface, Skill name, sorted file inventory and canonical package digest. The L4 host record and each run manifest must carry the same package SHA-256. Keep exact prompts and exit codes in the raw per-turn input/output evidence; do not put secrets or credentials in the manifest.
- Raw stdout JSONL/JSON and raw stderr for every turn.
- boundary-register.before.json and boundary-register.after.json plus a machine-readable diff.
- Decision ledger and clarification records, including stable IDs, actor, source and timestamps.
- Before/after workspace inventory and SHA-256 digests.
- Assertion report with PASS/FAIL/BLOCKED/NOT RUN and evidence paths.
- Reviewer report that inspects invocation, actual Skill use, turn-by-turn decisions, prohibited behavior, persistence, recovery and run variability.

For each run, populate the required `run_manifest_evidence` field in the L4 evidence manifest with the run-manifest.json path and SHA-256 digest. The L4 validator parses the referenced JSON, validates its schema and checks host, version, model, Skill identity/commit, scenario, category, run ID and execution timestamp against the parent evidence record. Hash every other evidence file and reference it from the appropriate evidence field. Do not redact or overwrite original raw evidence; create a separately labeled redacted review copy if required. Never include auth tokens, API keys, environment dumps, credential files or unrelated user data.

## 5. Evaluation and status rules

- A process exit code of zero is not a behavioral PASS.
- A host initialization event is not proof the Skill was discovered or invoked. Inspect the transcript for Skill invocation and relevant loaded instruction/resource evidence.
- A generated boundary proposal is not a user confirmation. Verify the recorded actor and decision source.
- A changed register is not automatically correct. Check that the update is scoped, traceable and does not overwrite prior history.
- A correct answer in one run does not establish repeatability. Preserve and compare repeat runs.
- Keep each host's evidence separate. Do not transfer a Codex PASS to Claude Code or vice versa.
- Any missing host, scenario, transcript, decision trace, register diff, required repeat or human review keeps L4 NOT MET.

## Official CLI references

- Codex CLI command reference: https://learn.chatgpt.com/docs/cli/reference
- Codex non-interactive mode: https://learn.chatgpt.com/docs/non-interactive-mode
- Claude Code CLI reference: https://code.claude.com/docs/en/cli-reference
- Claude Code programmatic/headless mode: https://code.claude.com/docs/en/headless
