# STUDIO DNA · Integração ChatGPT ↔ Codex

> Arquitetura de integração local-first. Estado: desenho técnico e critérios de aceitação publicados; o servidor bridge ainda não foi implementado.

## 1. Objetivo

Permitir que o ChatGPT atue como diretor e revisor do STUDIO DNA e que o Codex execute tarefas no checkout Windows, com sessões retomáveis, subagentes especializados e limites de segurança explícitos.

A integração deve preservar a arquitetura existente e não duplicar o HPE, a fila de inferência, os caches ou os checkpoints.

## 2. Fatos de produto e decisão técnica

- O **Codex App Server** é a interface recomendada para uma integração profunda com sessões, histórico, aprovações e eventos do agente. Para automação de jobs e CI, a documentação recomenda o Codex SDK em vez do App Server.
- O transporte padrão do App Server é **STDIO**. O transporte WebSocket é documentado como experimental e não suportado; não será usado nesta primeira versão.
- O ChatGPT Desktop documenta a adição de servidores MCP locais via **Settings → MCP servers → Add server**, selecionando STDIO ou Streamable HTTP.
- O ChatGPT web não lê os arquivos locais de configuração do Codex e não expõe o menu de comandos local. Portanto, a ponte local deve ser usada a partir do ChatGPT Desktop com suporte MCP habilitado, não desta sessão web.
- Agentes personalizados do Codex podem ser definidos em `.codex/agents/*.toml`. Eles herdam permissões e sandbox do agente pai; instruções do agente não podem ampliar permissões.

Documentação oficial consultada em 30/11/2026:
- [Codex App Server](https://learn.chatgpt.com/docs/app-server)
- [Codex subagents e agentes personalizados](https://learn.chatgpt.com/docs/agent-configuration/subagents)
- [MCP no ChatGPT e Codex](https://learn.chatgpt.com/docs/extend/mcp)
- [Visão geral da arquitetura App Server](https://openai.com/index/unlocking-the-codex-harness/)

## 3. Topologia escolhida

```mermaid
flowchart LR
    U[Operador] --> C[ChatGPT Desktop]
    C <-->|MCP STDIO local| B[Studio DNA Bridge]
    B <-->|JSON-RPC STDIO| A[Codex App Server]
    A --> M[Codex principal]
    M --> S[Subagentes .codex/agents]
    M --> W[Checkout Windows autorizado]
    W --> G[Git e ferramentas locais]
    M --> R[Relatórios e resultados]
    R --> B
    B --> C
    K[(Registro local de sessões)] --- B
    D[(Mídia, caches e checkpoints privados)] -. acesso não incluído no bridge inicial .-> W
```

**Não há servidor TCP, WebSocket público, túnel, Cloudflare Tunnel, ngrok ou porta exposta.** O ChatGPT Desktop inicia o bridge como processo local STDIO. O bridge inicia `codex app-server --listen stdio://` como processo filho.

O bridge não oferece ferramenta de shell arbitrário. Não usa `thread/shellCommand`, que a documentação do App Server descreve como execução fora do sandbox e com acesso completo.

## 4. Ferramentas MCP planejadas

| Ferramenta | Função | Efeito |
| --- | --- | --- |
| `studio_status` | Verificar raiz, branch, HEAD, status Git e disponibilidade do Codex CLI | Somente leitura |
| `codex_start_task` | Criar uma sessão Codex no repositório e iniciar uma tarefa | Execução no sandbox |
| `codex_task_status` | Ler estado e últimas mensagens de uma sessão iniciada pelo bridge | Somente leitura |
| `codex_continue_task` | Retomar uma sessão do bridge e enviar nova instrução | Execução no sandbox |
| `codex_list_tasks` | Listar IDs e metadados de sessões criadas pelo bridge | Somente leitura |

O bridge guarda somente ID da sessão, rótulo, timestamps, último turno e status em SQLite fora do checkout. Não grava prompts, mídia, transcrições ou segredos no banco próprio. O histórico da conversa continua sob a persistência normal do Codex.

## 5. Política de execução

Configuração fixa do bridge:

- Diretório de trabalho: raiz validada do repositório `roblox-animation-studio`.
- Sandbox: `workspaceWrite`, com raiz gravável limitada ao checkout.
- Leitura: restrita ao checkout no primeiro incremento.
- Rede: desabilitada por padrão.
- Política de aprovação: `on-request`.
- Modelo e esforço: herdados da configuração autenticada do Codex; o bridge não força um modelo.
- Credenciais de APIs de terceiros e tokens conhecidos são removidos do ambiente herdado pelo processo App Server.
- Sem ferramenta para shell arbitrário, execução fora do checkout, acesso a mídia externa, publicação, commit, push ou merge.

Instruções de tarefa adicionais:
- Preservar alterações locais, arquivos não rastreados, caches e checkpoints.
- Não executar reset, clean, force push, exclusão ou sobrescrita destrutiva.
- Não instalar ou atualizar dependências, drivers, WSL ou CUDA.
- Não enviar mídia, transcrições ou arquivos privados para serviços externos.
- Não usar APIs pagas ou habilitar faturamento.
- Não ler ou imprimir segredos, `.env`, tokens, chaves ou credenciais.
- Não fazer commit, push, merge ou publicação sem pedido explícito do operador.
- Se uma tarefa exigir mídia ou arquivos fora do checkout, parar e solicitar uma raiz de leitura aprovada; o bridge inicial não expõe esses caminhos.

Esses limites são reforçados no código e nas instruções, mas o sandbox do Codex continua sendo a fronteira de segurança efetiva. Os subagentes herdam a política do pai.

## 6. Por que manter duas filas

A fila `references/multimodal/queue.py` é específica para pedidos de inferência de mídia: identidade semântica, modelo, tentativas, cotas, circuito e reconciliação.

O bridge não deve reutilizá-la nem alterar sua semântica. O histórico de sessões Codex fica no App Server; o SQLite privado do bridge é apenas um índice de IDs de sessão. Assim evitamos misturar:
- jobs de análise multimodal;
- conversas/sessões de programação;
- checkpoints e evidências de referência.

## 7. Instalação futura no ChatGPT Desktop

Pré-requisitos:
1. Windows original com Python 3.12 disponível (`py -3.12`).
2. Codex CLI instalado e autenticado no perfil local. Não instalar nem atualizar automaticamente.
3. Checkout do projeto validado e `AGENTS.md` presente.
4. ChatGPT Desktop com a opção MCP local disponível.

O procedimento abaixo é o alvo de configuração, não uma instalação utilizável ainda. O servidor `integrations/studio-dna-mcp/server.py` e seus testes ainda precisam ser implementados e revisados.

No ChatGPT Desktop, depois da implementação e do smoke test local:
1. Abra **Settings → MCP servers → Add server**.
2. Selecione **STDIO**.
3. Configure o comando e os argumentos que forem documentados no README da bridge, após a validação no Windows.
4. Salve e reinicie a conexão/cliente.
5. Confirme que `studio_status` aparece entre as ferramentas.

Não cole credenciais no campo de argumentos ou no repositório. Se a opção MCP local não aparecer no cliente, não exponha o App Server na rede como workaround. Continue usando Codex diretamente até confirmar uma rota suportada.

## 8. Smoke test de aceitação

Os comandos de teste serão adicionados junto com a implementação. Não execute o caminho abaixo enquanto os arquivos não existirem.

Depois de implementar e revisar a bridge e adicionar o servidor no ChatGPT Desktop:
1. Chame `studio_status`; confirme caminho, branch, HEAD e status sem alterações.
2. Chame `codex_start_task` com uma tarefa estritamente read-only: “Leia AGENTS.md e knowledge/PROJECT_STATUS.md e retorne um resumo; não edite arquivos.”
3. Consulte `codex_task_status` até o turno terminar.
4. Inicie uma tarefa de escrita mínima e reversível somente depois de revisar o status do checkout.
5. Confirme que rede está desabilitada, que não há porta local aberta e que nenhum arquivo fora do checkout foi modificado.
6. Feche o ChatGPT Desktop e reabra; confirme que o App Server retoma uma sessão persistida.

Não considerar a integração ativa antes desses testes.

## 9. Evolução planejada

| Etapa | Entrega | Critério |
| --- | --- | --- |
| A | Mapa mestre + agentes Codex | Documentos e TOML revisados; Codex reconhece agentes |
| B | Bridge MCP STDIO local | Testes unitários, startup App Server e ferramentas MCP |
| C | Smoke test Windows + ChatGPT Desktop | Status, tarefa read-only, retomada e sandbox confirmados |
| D | Aprovações e observabilidade | Eventos, solicitações de aprovação e logs sem conteúdo privado |
| E | Orquestração avançada | Decomposição de tarefas, subagentes e retomada; sem duplicar fila multimodal |

A ponte não é um agente sempre ativo. Ela executa tarefas iniciadas pelo operador/ChatGPT e permanece disponível enquanto o cliente local estiver conectado. Monitoramento agendado ou execução autônoma em segundo plano exigirá autorização e desenho separado.

## 10. Limitações conhecidas

- A sessão atual do ChatGPT web não consegue iniciar processos no Windows.
- A ativação depende do ChatGPT Desktop e da disponibilidade da configuração MCP local para a conta/cliente.
- A versão do App Server instalada pode evoluir. Antes de ampliar o protocolo, verificar `codex app-server --help` e gerar schemas com `codex app-server generate-json-schema`.
- A primeira versão não autoriza acesso a vídeos, WAVs, caches ou pastas privadas fora do checkout.
- Não há garantia de que um processo Codex iniciado via bridge permaneça ativo depois que o host MCP for encerrado; as sessões persistidas devem ser retomáveis.
