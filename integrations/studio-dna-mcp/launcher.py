from __future__ import annotations
import json, os, runpy, sys
from pathlib import Path

def main() -> None:
    base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local"))
    config = base / "StudioDNA" / "bridge.json"
    if not config.is_file():
        print("Run integrations/studio-dna-mcp/setup.ps1 first.", file=sys.stderr)
        raise SystemExit(2)
    try:
        payload = json.loads(config.read_text(encoding="utf-8-sig"))
        root = Path(payload["repo_root"]).expanduser().resolve(strict=True)
    except Exception as exc:
        print(f"Cannot load STUDIO DNA bridge config: {type(exc).__name__}", file=sys.stderr)
        raise SystemExit(2)
    server = root / "integrations" / "studio-dna-mcp" / "server.py"
    if not server.is_file():
        print("Configured checkout lacks integrations/studio-dna-mcp/server.py.", file=sys.stderr)
        raise SystemExit(2)
    os.environ["STUDIO_DNA_REPO_ROOT"] = str(root)
    runpy.run_path(str(server), run_name="__main__")

if __name__ == "__main__":
    main()
