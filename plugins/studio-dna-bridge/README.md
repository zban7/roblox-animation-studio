# STUDIO DNA Bridge

Local ChatGPT Desktop plugin that starts a Python MCP STDIO server, which starts the installed Codex App Server through STDIO. No network listener, WebSocket, tunnel, or public endpoint is created.

Requirements: Windows PowerShell 5.1, Codex CLI 0.167.0 or compatible, Python 3.12, Git and ChatGPT Desktop.

After the bridge runtime exists, from the repository root:
~~~powershell
.\integrations\studio-dna-mcp\setup.ps1 -RegisterMarketplace
py -3.12 .\integrations\studio-dna-mcp\smoke_test.py
~~~
The setup writes only %LOCALAPPDATA%\StudioDNA\bridge.json and registers the local repo marketplace. It does not install or update software. The smoke test creates an ephemeral read-only thread and does not start inference.

Restart ChatGPT Desktop, open Plugins Directory, select STUDIO DNA Local Plugins, and install STUDIO DNA Bridge. Real Codex turns consume the existing authenticated Codex account usage; the smoke test does not.
