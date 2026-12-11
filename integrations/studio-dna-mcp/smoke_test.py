from __future__ import annotations
import json, shutil, subprocess
from server import CodexAppServer, load_repo_root

def main() -> int:
    root = load_repo_root()
    codex = shutil.which("codex")
    if not codex: raise RuntimeError("Codex CLI not found.")
    version = subprocess.run([codex, "--version"], capture_output=True, text=True, timeout=10, check=True).stdout.strip()
    app = CodexAppServer(root)
    try:
        app.start()
        result = app.request("thread/start", {
            "cwd": str(root), "approvalPolicy": "on-request", "approvalsReviewer": "user",
            "sandbox": "read-only", "developerInstructions": "Smoke test only. Do not inspect or modify project files.",
            "ephemeral": True,
        })
        thread = result.get("thread") or {}
        if not thread.get("id"): raise RuntimeError("No ephemeral thread ID returned.")
        print(json.dumps({"ok":True,"codex":version,"initialize":"passed","ephemeral_read_only_thread":"passed",
                          "model_turn_started":False,"inference":"not invoked","repo":str(root)},indent=2))
        return 0
    finally:
        app.stop()

if __name__ == "__main__":
    raise SystemExit(main())
