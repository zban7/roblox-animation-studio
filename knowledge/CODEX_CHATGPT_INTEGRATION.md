# STUDIO DNA - Integração ChatGPT e Codex

Estado: schemas do Codex App Server 0.167.0 analisados; scaffolding do plugin local preparado; runtime MCP ainda pendente de implementação e validação.

## Objetivo

ChatGPT atua como diretor e revisor; Codex executa tarefas no checkout Windows, com sessões retomáveis, subagentes e limites de segurança explícitos. A integração não duplica HPE, fila de inferência, caches ou checkpoints.

## Decisões técnicas

- Codex CLI local reportado: 0.167.0.
- Codex App Server usa JSON-RPC por STDIO: codex app-server --listen stdio://.
- O ZIP do operador contém 322 schemas. Os payloads initialize, thread/start, turn/start e thread/resume, além das respostas de aprovação, foram validados contra os schemas da versão 0.167.0.
- ChatGPT Desktop pode carregar plugins de marketplace local do repositório. O plugin fica em plugins/studio-dna-bridge; o marketplace em .agents/plugins/marketplace.json.
- ChatGPT web não consegue iniciar processos no Windows. A ponte local é usada no ChatGPT Desktop.
- Não é necessário publicar plugin público, criar endpoint HTTPS, usar túnel ou expor o App Server na rede.
- Agentes Codex ficam em .codex/agents/*.toml e herdam sandbox/aprovações do agente pai.

Documentação:
- https://developers.openai.com/codex/app-server
- https://developers.openai.com/codex/sandboxing
- https://developers.openai.com/plugins/build/plugins
- https://agent-plugins.org/schemas/1.0.0/mcp.schema.json
- https://modelcontextprotocol.io/specification/2026-07-28/server/discover

## Topologia

~~~mermaid
flowchart LR
    U[Operador] --> C[ChatGPT Desktop]
    C <-->|MCP local STDIO| P[Plugin STUDIO DNA]
    P --> L[launcher.py]
    L --> B[Studio DNA Bridge]
    B <-->|JSON-RPC STDIO| A[Codex App Server 0.167.0]
    A --> M[Codex principal]
    M --> S[Subagentes .codex/agents]
    M --> W[Checkout Windows]
    W --> G[Git, testes e ferramentas locais]
    M --> R[Relatórios e resultados]
    R --> B
    B --> C
~~~

O launcher lê o arquivo local %LOCALAPPDATA%\StudioDNA\bridge.json e carrega integrations/studio-dna-mcp/server.py. O servidor inicia o Codex App Server como processo filho. Não há TCP, WebSocket, túnel ou porta exposta. O bridge não oferece ferramenta MCP de shell arbitrário.

## Ferramentas MCP planejadas

| Ferramenta | Função |
| --- | --- |
| studio_status | Raiz, branch, HEAD, estado Git e versão Codex |
| codex_start_task | Criar thread e iniciar tarefa; read-only ou workspace-write |
| codex_continue_task | Retomar thread e iniciar novo turno |
| codex_task_status | Status, última mensagem, eventos e aprovações |
| codex_list_tasks | Listar sessões indexadas |
| codex_interrupt_task | Interromper último turno |
| codex_pending_approvals | Listar aprovações/pedidos pendentes |
| codex_resolve_approval | Aprovar uma vez, negar ou cancelar |
| codex_answer_user_input | Responder pedido de entrada |

SQLite fora do checkout guarda apenas IDs, rótulos genéricos, timestamps, último turno e status. Não grava prompts, transcrições, mídia ou segredos.

## Sandbox e autonomia

- read-only: inspeção sem escrita.
- workspace-write: escrita limitada à raiz configurada do repositório.
- networkAccess false em ambos os modos.
- approvalPolicy on-request e reviewer user.
- initialize com experimentalApi true e requiredHumanApproval true.
- Pedidos de comando/alteração de arquivo aguardam decisão humana de uma vez.
- Permissões adicionais de filesystem/rede são negadas; o bridge não pode ampliar permissões.
- Ambiente do processo filho filtrado; não herdar variáveis arbitrárias de API keys/tokens.
- Não fazer commit, push, merge, reset, clean, instalar, atualizar, excluir ou publicar por conta própria.

O smoke test não inicia inferência. Tarefas reais consomem o uso do perfil Codex autenticado no computador. O bridge não injeta API key nem chama uma API paga separada.

## Duas filas independentes

references/multimodal/queue.py permanece exclusiva para inferência multimodal, tentativas, cotas, circuitos e reconciliação. O SQLite do bridge é apenas índice de sessões Codex. Não misturar jobs multimodais, sessões de programação e checkpoints.

## Instalação local - após a implementação

Pré-requisitos reportados: Windows PowerShell 5.1, Codex CLI 0.167.0, Python 3.12.10 e checkout com AGENTS.md.

Depois de criar e testar o runtime, executar na raiz do checkout:

~~~powershell
.\integrations\studio-dna-mcp\setup.ps1 -RegisterMarketplace
py -3.12 .\integrations\studio-dna-mcp\smoke_test.py
py -3.12 -m unittest discover -s integrations/studio-dna-mcp/tests -p "test_*.py" -v
~~~

O setup deve validar raiz Git, AGENTS.md, codex e py -3.12; escrever somente o arquivo local bridge.json; e registrar o marketplace apenas quando a flag for passada. Não instalar ou atualizar software.

Depois, reiniciar ChatGPT Desktop, abrir Plugins Directory, selecionar STUDIO DNA Local Plugins e instalar STUDIO DNA Bridge. Iniciar conversa nova no Desktop e chamar studio_status.

## Critérios de aceite

1. studio_status retorna caminho, branch, HEAD e estado Git corretos.
2. Turno read-only lê AGENTS.md e PROJECT_STATUS sem alterar arquivos.
3. Turno workspace-write mínimo cria alteração reversível somente após aprovação do operador.
4. codex_task_status acompanha progresso e recupera thread após reinício.
5. Pedido de comando/arquivo fica pendente até decisão explícita.
6. Rede e permissões adicionais continuam bloqueadas.
7. Plugin funciona após reiniciar ChatGPT Desktop.

A integração não é considerada ativa antes dos testes Windows e ChatGPT Desktop. A Fase 04.2.1 continua aberta; a ponte não autoriza analisar as outras 14 referências.
