---
name: studio-cloud-init
description: Restaurar e verificar o ambiente Codex Cloud do Roblox Animation Studio em um novo checkout ou quando faltarem ferramentas, dependências, caches ou integrações.
---

# Inicialização do Roblox Animation Studio no Codex Cloud

1. Confirme o repositório e a branch de trabalho com `git status -sb`. Use o checkout da sessão e preserve mudanças locais.
2. Rode `bash scripts/cloud/bootstrap.sh --mcp` na raiz. Aproveite `STUDIO_CACHE_DIR` se a configuração aprovada fornecer um armazenamento privado persistente. A opção `--offline` usa caches e artefatos existentes. A opção `--check` executa testes e verifica o Blender.
3. Execute comandos do projeto por `bash scripts/cloud/run.sh npm test` quando precisar dos binários restaurados. Para render no Cloud, consulte `knowledge/RENDER_CONFIGURATION.md` e use o Chromium do sistema com SwiftShader quando necessário.
4. Só inicie o Blender MCP para uma tarefa de autoria ou validação. Use `bash scripts/cloud/blender-mcp.sh --smoke studio/out/blender-mcp-check` para uma cena descartável, ou o perfil opcional `studio_blender` do Codex para stdio. Use loopback e desligue o serviço ao terminar.
5. Confira ElevenLabs com uma consulta de leitura gratuita. O conector, o OAuth do MCP e a chave de API têm estados distintos. Se a chave estiver disponível no Vault, verifique a API com `bash scripts/cloud/run.sh npm run elevenlabs -- quota`. Preserve cache e autorização de custos. Consulte `knowledge/ELEVENLABS_INTEGRATION.md`.
6. Consulte `knowledge/ENVIRONMENT_PERSISTENCE.md` para os fallbacks e a configuração de novas conversas. O Blender 5.2.5 atende à baseline legada e só é tentado com `--try-baseline`.
