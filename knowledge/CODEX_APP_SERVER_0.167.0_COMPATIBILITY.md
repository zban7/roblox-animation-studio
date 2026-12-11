# Codex App Server 0.167.0 - Compatibility record

## Source

Generated schemas supplied by the operator:
- Command: codex app-server generate-json-schema
- CLI version: codex-cli 0.167.0
- Archive: studio-dna-schema-20261130-145153.zip
- 322 schema files; 543,524 bytes compressed.

The archive is a protocol schema bundle, not an installer.

## Verified request payloads

Payloads validated against the uploaded JSON schemas:

| Method | Schema | Validation |
|---|---|---|
| initialize | v1/InitializeParams.json | Passed |
| thread/start | v2/ThreadStartParams.json | Passed |
| turn/start workspace-write | v2/TurnStartParams.json | Passed |
| turn/start read-only | v2/TurnStartParams.json | Passed |
| thread/resume | v2/ThreadResumeParams.json | Passed |

workspace-write turn fields:
- input: [{ "type": "text", "text": ... }]
- sandboxPolicy.type = workspaceWrite
- writableRoots = [configured repository root]
- networkAccess = false
- approvalPolicy = on-request
- approvalsReviewer = user

read-only turn: sandboxPolicy = { type: readOnly, networkAccess: false }.

## Server requests

The supplied ServerRequest schema includes:
- item/commandExecution/requestApproval
- item/fileChange/requestApproval
- item/tool/requestUserInput
- item/permissions/requestApproval
- mcpServer/elicitation/request
- item/tool/call
- account/chatgptAuthTokens/refresh
- attestation/generate
- applyPatchApproval
- execCommandApproval

Bridge design:
- hold command/file-change approvals for a one-time human decision;
- deny additional filesystem/network permission grants;
- support user-input answer responses;
- reject unimplemented requests rather than silently approving them.

Approval response payloads validated against CommandExecutionRequestApprovalResponse, FileChangeRequestApprovalResponse, PermissionsRequestApprovalResponse, ApplyPatchApprovalResponse, ExecCommandApprovalResponse and ToolRequestUserInputResponse schemas.

## MCP protocol

Target supports legacy initialize versions through 2025-11-25 and modern server/discover plus per-request metadata for 2026-07-28. This is separate from Codex App Server JSON-RPC.

## Validation status

- Schema-level request/response validation: passed.
- Reference implementation tests: 18 passed in the model development environment; source is not yet in the repository.
- Python compilation and plugin JSON parsing: passed in the model development environment.
- Windows App Server handshake: pending.
- Actual model turn/inference: not run.
