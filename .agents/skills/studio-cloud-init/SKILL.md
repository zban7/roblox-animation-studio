---
name: studio-cloud-init
description: Restaurar e verificar o ambiente Codex Cloud do Roblox Animation Studio em um novo checkout ou quando faltarem ferramentas, dependências, caches ou integrações.
---

# Inicialização do Roblox Animation Studio no Codex Cloud

1. Confirme o remoto e a branch `studio-development` com `git remote -v` e `git status -sb`. Se a montagem estiver em outra branch e contiver trabalho a preservar, use um checkout separado da branch correta.
2. Rode `bash scripts/cloud/bootstrap.sh --mcp` na raiz. Aproveite `STUDIO_CACHE_DIR` se a configuração aprovada fornecer um armazenamento privado persistente. A opção `--offline` usa caches e artefatos existentes. A opção `--check` executa os testes e verifica a instalação principal. A preparação opcional do MCP tem prazo próprio.
3. Execute comandos do projeto por `bash scripts/cloud/run.sh npm test` quando precisar dos binários restaurados. Para render no Cloud, consulte `knowledge/RENDER_CONFIGURATION.md` e use o Chromium do sistema com SwiftShader quando necessário.
4. Confira os componentes MCP com `bash scripts/cloud/blender-mcp.sh --check`. Só inicie o Blender MCP para uma tarefa de autoria ou validação. Use `bash scripts/cloud/blender-mcp.sh --smoke studio/out/blender-mcp-check` para uma cena descartável, ou o perfil opcional `studio_blender` do Codex para stdio. Use loopback. No modo stdio, feche o canal ou envie SIGTERM ao processo do wrapper para desligar a sessão.
5. Confira ElevenLabs com uma consulta de leitura gratuita. O conector, o OAuth do MCP e a chave de API têm estados distintos. Se a chave estiver disponível no Vault, verifique a API com `bash scripts/cloud/run.sh npm run elevenlabs -- quota`. O CLI usa o proxy do Cloud e mantém a validação TLS. Se a API indicar que recebeu um ID de chave, corrija o segredo no Vault sem copiar o valor para o checkout. Preserve cache e autorização de custos. Consulte `knowledge/ELEVENLABS_INTEGRATION.md`.
6. Consulte `knowledge/ENVIRONMENT_PERSISTENCE.md` para os fallbacks e a configuração de novas conversas. O Blender 5.2.5 atende à baseline legada e só é tentado com `--try-baseline`.
