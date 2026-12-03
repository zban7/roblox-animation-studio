# Instruções do projeto

## Continuidade operacional

Execute missões pela fila persistente do STUDIO Bridge sempre que a operação for compatível com suas permissões. Mantenha um objetivo principal associado ao roadmap, com pendências, dependências, limites e recibos registrados no STUDIO Memory. Uma aprovação de lote deve delimitar todos os objetivos elegíveis. O ciclo valida e registra cada conclusão antes de enfileirar a próxima tarefa autorizada. Uma etapa bloqueada suspende suas dependentes e libera as pendências independentes já autorizadas. Separe o estado do lote do estado da fase e do projeto.

Mantenha Quality First, Token Efficiency, Execution Accelerator e o roteamento `adaptive-v1` onde aprovado. Use operações determinísticas para trabalho mecânico e Qwen com validação nas tarefas em que demonstrou competência. A autonomia não amplia permissões. Se o sandbox impedir uma operação, registre a limitação e mantenha a fase pendente quando o trabalho exigir novo escopo.

## Qualidade e eficiência do STUDIO

Aplique a [política de eficiência de contexto](knowledge/CONTEXT_EFFICIENCY.md) em tarefas, agentes, skills e pipelines. Preserve a profundidade de raciocínio, os testes, as evidências e os critérios de aceite. Carregue fontes verificadas por necessidade e preserve os originais. Use o fluxo integral se faltar evidência ou houver regressão. Delegue operações somente com equivalência validada, mantendo o executor capaz e autorizado para decisões complexas.

## Arquitetura obrigatória

O NoCodeHack Roblox Engine é a fundação inicial da nossa engine. Preserve o motor original em `skills/roblox-engine/engine/` como baseline de comparação. Mantenha o checkout de referência, seus exemplos, seus validadores e os avisos de licença disponíveis durante a migração.

- **Blender** prepara cenários, personagens, objetos, materiais, rigs e assets 3D. O Blender também executa a baseline legada para comparação.
- **Three.js e React Three Fiber** são o motor principal de animação, atuação, movimentação, interação, iluminação, câmeras e renderização 3D.
- **Remotion e @remotion/three** compõem e renderizam os episódios finais, incluindo edição, cortes, efeitos, legendas, memes e áudio.
- **Codex** apoia direção criativa, programação, automação e supervisão de qualidade.
- **ElevenLabs** gera narração e vozes em alemão. **FFmpeg e ffprobe** processam e validam mídia.

Migre em etapas com critérios de aceite. Reaproveite algoritmos, estruturas de dados, animações, assets licenciados, validações e conhecimento de direção. Preserve a semântica de histórias existentes ou registre explicitamente qualquer mudança aprovada. Use o motor original como referência de comportamento, com metas próprias de qualidade visual, velocidade de produção, reutilização, consistência e escala.

A Fase 03 estabelece a fundação TypeScript e a composição de referência. A [baseline audiovisual original](knowledge/BASELINE_REPORT.md) permanece pendente por limitações do ambiente e é necessária para validar equivalência completa. Essa pendência permite avançar com o recorte inicial da nova engine. Consulte o [plano de migração](docs/architecture-migration.md) e o [relatório da Fase 03](knowledge/PHASE_03_REPORT.md).

A engine TypeScript vive em `studio/`. Use `npm ci`, `npm run typecheck`, `npm test` e `npm run dev`. A skill em `.agents/skills/nocodehack-roblox/` orienta a migração a partir dos guias originais.

Para produzir em 30 FPS, use os perfis `LobbyPreview` (540 × 960) e `LobbyFinal` (1080 × 1920). `LobbyProof` continua em 24 FPS para comparação. Confira os comandos, o fallback por software e a validação de mídia na [configuração de render](knowledge/RENDER_CONFIGURATION.md). Antes de trocar versões, consulte o [relatório da toolchain](knowledge/TOOLCHAIN_REPORT.md) e a [compatibilidade de dependências](knowledge/DEPENDENCY_COMPATIBILITY.md).

Para áudio, use o CLI ElevenLabs no Node e faça estimativa e aprovação antes de uma operação paga. Entregue apenas WAVs e alinhamentos já preparados ao Remotion. Mantenha as credenciais em secrets ou no ambiente local ignorado pelo Git. Consulte a [integração ElevenLabs](knowledge/ELEVENLABS_INTEGRATION.md) e o [relatório de integrações](knowledge/INTEGRATIONS_REPORT.md).

O [Blender MCP](knowledge/BLENDER_MCP_INTEGRATION.md) é opcional para autoria. Use o addon oficial em loopback e preserve `npm run assets:models` para a produção automatizada.

Ao iniciar uma sessão Codex Cloud, aplique a skill `studio-cloud-init` e execute `bash scripts/cloud/bootstrap.sh --mcp` no checkout. Use `bash scripts/cloud/run.sh` para comandos que dependam dos binários restaurados. O Blender MCP inicia somente sob demanda. A restauração padrão usa Blender 4.3.2 e a baseline legada 5.2.5 é opcional. Consulte [Persistência do ambiente](knowledge/ENVIRONMENT_PERSISTENCE.md).

## Análise audiovisual

A Fase 04 tem o controle LobbyProof e recortes externos calibrados. Use o [inventário e o protocolo de coleta](references/README.md), mantenha insumos e derivados privados e registre cobertura, PTS, fatos e hipóteses por ID. Os [padrões de produção](knowledge/PHASE_04_REPORT.md) começam com evidência do LobbyProof. Valide as propostas com fontes externas antes de generalizar e use a [rubrica](knowledge/PRODUCTION_ROADMAP.md) para episódios.

O CLI em `references/multimodal/` opera offline por padrão. Use o HPE para candidatos por PTS, fluxo, janelas, regiões anotadas e som. Confira o [pipeline](knowledge/MULTIMODAL_ANALYSIS_PIPELINE.md) e o [relatório HPE](knowledge/PHASE_04.1.2_HPE.md). Use só as versões e intervalos autorizados na calibração. Para Gemini, confirme mídia, versão, intervalo, finalidade, modelo e cota Free antes de cada envio. Mantenha a revisão, o cache e as mídias fora do Git.

## STUDIO DNA

O [Studio DNA](knowledge/STUDIO_DNA.md) orienta o aprendizado a partir de referências e revisões humanas. Valide observações antes de promovê-las e preserve insumos privados. Aplique o [framework de qualidade](knowledge/QUALITY_FRAMEWORK.md) e os critérios do [roadmap](knowledge/PRODUCTION_ROADMAP.md). Prepare a 04.2 conciliando o inventário por ID, versão e escopo. A cobertura integral começa após a confirmação dessas referências.

## Persistência no GitHub

Ao concluir qualquer implementação, correção, atualização, integração, skill ou melhoria relevante, revise as alterações, execute os testes aplicáveis, atualize a documentação, faça commit e publique na branch `studio-development`. Confirme que o hash remoto obtido com `git ls-remote origin refs/heads/studio-development` corresponde ao commit local de `git rev-parse HEAD`. Nunca deixe progresso importante exclusivamente no ambiente temporário. Nunca publique credenciais, segredos ou arquivos privados.

Consulte o [estado do projeto](knowledge/PROJECT_STATUS.md) antes de avançar de fase.
