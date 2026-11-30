# Codex task - implement the local STUDIO DNA bridge

Read CODEX_CHATGPT_INTEGRATION.md and CODEX_APP_SERVER_0.167.0_COMPATIBILITY.md first.

## Environment and schemas

Operator environment:
- Windows PowerShell 5.1
- Codex CLI 0.167.0
- Python 3.12.10
- Generated schemas at %TEMP%\studio-dna-schema-20261130-145153.zip

Inspect the ZIP directly if present. Do not regenerate schemas, install packages, update Codex/Python, or modify WSL/CUDA. Use Python standard library only. If jsonschema is already installed, validate payloads against the ZIP; do not install it.

## Preserve machine state

1. Inspect git status, HEAD, branch, untracked files and worktree.
2. Preserve every local modification, untracked file, private cache, source media and checkpoint.
3. If checkout is dirty, do not switch branches or edit it. Create a separate sibling worktree from current HEAD under %LOCALAPPDATA%\StudioDNA\worktrees\ using a new branch name and path. If unsafe or Git cannot create it, stop; do not clean or stash.
4. Do not repeatedly retry remote access if fetch fails.
5. Do not commit, push, merge, reset, clean, delete or overwrite existing files.
6. Do not install or upgrade anything.

## Required files

Create or complete additively:
- integrations/studio-dna-mcp/server.py
- integrations/studio-dna-mcp/launcher.py
- integrations/studio-dna-mcp/setup.ps1
- integrations/studio-dna-mcp/smoke_test.py
- integrations/studio-dna-mcp/README.md
- integrations/studio-dna-mcp/tests/test_bridge.py
- plugins/studio-dna-bridge/plugin.json
- plugins/studio-dna-bridge/mcp.json
- plugins/studio-dna-bridge/launcher.py
- plugins/studio-dna-bridge/README.md
- plugins/studio-dna-bridge/skills/studio-dna-orchestrator/SKILL.md
- .agents/plugins/marketplace.json

If a file already exists, inspect and preserve useful content; never overwrite blindly. Marketplace source path must be ./plugins/studio-dna-bridge.

## Codex App Server protocol

Start codex app-server --listen stdio:// as child process with shell=False. JSON-RPC messages are newline-delimited. Send initialize with clientInfo name studio_dna_bridge, title STUDIO DNA Bridge, version 0.1.0; capabilities experimentalApi true and requiredHumanApproval true; then send initialized notification.

Use thread/start, turn/start, thread/resume, turn/interrupt, and thread/read or thread/resume to rehydrate status.

thread/start uses configured repo root cwd, approvalPolicy on-request, approvalsReviewer user, sandbox read-only or workspace-write.
turn/start text input: [{type:text,text:task}].
read-only policy: {type:readOnly,networkAccess:false}.
workspace-write policy: {type:workspaceWrite,writableRoots:[repoRoot],networkAccess:false}.
Do not override model, effort, service tier or Codex authentication.

## MCP server

Implement dependency-free stdio MCP. Support legacy initialize through 2025-11-25 and modern server/discover/per-request metadata for 2026-07-28. Stdout is JSON-RPC only; diagnostics go to stderr.

Expose:
- studio_status
- codex_start_task
- codex_continue_task
- codex_task_status
- codex_list_tasks
- codex_interrupt_task
- codex_pending_approvals
- codex_resolve_approval
- codex_answer_user_input

Start/continue accept sandbox_mode read-only or workspace-write. Start returns thread_id and turn_id immediately; status polls progress and latest messages.

## Approvals

Handle server requests in supplied schema:
- command execution and file-change approvals remain pending for a one-time human decision;
- additional filesystem/network permission requests are denied, never granted;
- user-input requests are exposed and can be answered;
- unsupported requests are rejected.
Never allow approval for cwd, grantRoot or patch path outside configured repository. Never create persistent approval rules or approve-for-session decisions.

## Persistence and privacy

- SQLite under %LOCALAPPDATA%\StudioDNA stores only thread IDs, generic/explicit short labels, timestamps, last turn ID and status.
- Never store prompts, agent messages, transcripts, media, WAVs, manifests, caches, credentials or tokens in SQLite.
- Keep event buffers and pending approval details in memory.
- Filter inherited environment before App Server; do not pass arbitrary API keys or third-party credentials. Preserve only necessary Windows profile variables for Codex authentication.
- No generic shell tool in MCP surface.

## Local plugin

Root mcp.json uses type stdio, command py, args ["-3.12", "PLUGIN_ROOT/launcher.py"], cwd "PLUGIN_ROOT".
Launcher reads %LOCALAPPDATA%\StudioDNA\bridge.json, sets STUDIO_DNA_REPO_ROOT, and runs canonical server from configured checkout.
Setup detects Git root, verifies existing Codex/Python, writes only local bridge config, and registers repo marketplace only with -RegisterMarketplace.
Smoke test initializes App Server and creates one ephemeral read-only thread; it must not start a model turn or invoke inference.

## Tests

- unittest only; no third-party dependency.
- Test MCP initialize/discover/tools/list/tools/call, JSON-RPC stdio, redaction, sandbox payloads, approval mapping, outside-repo rejection, metadata persistence and restart rehydration.
- Run py -3.12 -m unittest discover -s integrations/studio-dna-mcp/tests -p "test_*.py" -v.
- Run py -3.12 -m py_compile on Python files.
- Parse plugin.json, mcp.json and marketplace JSON.
- Run no-inference smoke test only; never run a real inference task during bootstrap.
- Report exact commands/results and distinguish local unit tests from Windows App Server smoke test.
- Do not claim bridge active until ChatGPT Desktop installs it and studio_status succeeds.

Fase 04.2.1 semantic acceptance remains open. Do not analyze the other 14 references.
