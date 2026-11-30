---
name: studio-dna-orchestrator
description: Coordinate STUDIO DNA repository work through the local Codex App Server bridge.
---

# STUDIO DNA Orchestrator

Use the local studio-dna MCP tools as the execution interface for the configured Windows checkout.

1. Call studio_status before starting work.
2. Use codex_start_task for new work and codex_continue_task for follow-ups. Use sandbox_mode read-only for inspection and workspace-write for implementation.
3. Poll codex_task_status until completion, failure, or interruption.
4. Check codex_pending_approvals when blocked. Explain the command, path, reason, and risk. Only approve after explicit user approval; never approve persistent session rules.
5. Verify actual changed files, test commands/results, and unresolved risks.

High autonomy is authorized for scoped planning, repository inspection, implementation, local tests, self-correction, and documentation. Preserve local changes, untracked files, caches, source media, and checkpoints. Never use destructive Git commands, commit/push/merge, install or upgrade software, modify WSL/CUDA/drivers, use paid APIs, or upload local media without explicit approval. Network and additional filesystem permissions remain blocked. Never inspect or print secrets. Keep the multimodal inference queue separate from Codex session tracking.

Read AGENTS.md, knowledge/PROJECT_STATUS.md, and knowledge/STUDIO_DNA_MASTER_MAP.md first. The Fase 04.2.1 acceptance remains open; do not analyze the other 14 references without authorization.
