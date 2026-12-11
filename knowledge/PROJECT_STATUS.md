# Estado do Roblox Animation Studio

A infraestrutura da Fase 03.3 foi validada em checkouts limpos na imagem Codex Cloud selecionada. A engine TypeScript e os perfis `LobbyProof`, `LobbyPreview` e `LobbyFinal` conservam a configuração validada. Blender prepara e exporta assets, Three.js e React Three Fiber executam a cena, e Remotion compõe a entrega. A autoria MCP fica disponível sob demanda em loopback. [Arquitetura](../docs/architecture-migration.md) · [Fase 03.3](PHASE_03.3_REPORT.md)

A Fase 04 publicou o protocolo de análise e a auditoria do LobbyProof. A cobertura do controle inclui 240 quadros consecutivos e medições da faixa de áudio. As prioridades da engine e as 11 especificações são provisórias até a comparação externa. [Relatório da Fase 04](PHASE_04_REPORT.md)

A Fase 04.1.1 validou as passagens visuais e de WAV separado em VIDEO_06 [14,23). A prova Flash Lite Free via inline e a comparação com os relatos manuais de AI Studio estão registradas. O relato detalhado do Hydrogen usou evidência sonora textual. [Fase 04.1.1](PHASE_04.1.1_REPORT.md) · [Calibração por dimensão](PHASE_04.1.1_CALIBRATION.md)

O [Studio DNA](STUDIO_DNA.md) rege aprendizado e revisão de evidências. Na Fase 04.1.2, o HPE acrescentou detecção por contexto, fluxo óptico, planejamento de janelas, rastreamento de regiões anotadas e análise de mix ao CLI local. VIDEO_06 confirmou os seis cortes do controle. A calibração local das janelas de 9, 20 e 30 s orienta a preparação da 04.2. [Pipeline](MULTIMODAL_ANALYSIS_PIPELINE.md) · [Relatório HPE](PHASE_04.1.2_HPE.md)

| Pendência | Classificação | Condição de conclusão |
| --- | --- | --- |
| Inventário externo e permissões | Necessário para a cobertura integral da 04.2 | Conciliar os 17 itens previstos por ID, versão e autorização. O [inventário versionado](../references/INVENTORY.csv) registra INT-LOBBY-01. |
| WeMM denso em CUDA | Calibração complementar | Os passes de 32/64 quadros e a prova sonora de 0,5 s já rodaram em CPU no WSL. Uma repetição em CUDA depende da margem de VRAM medida. |
| Comparações remotas em 20/30 s | Complementares | Confirmar autorizações específicas, cota Free e transporte antes de enviar. |
| Geração de voz | Opcional para análise da Fase 04 | Preparar áudio fora do render no ambiente com acesso à API quando houver produção de voz autorizada e custo aprovado. |
| Setup como padrão e cache durável no Codex Cloud | Não bloqueante para recuperação manual pelo checkout | Aprovar e publicar a configuração proposta, iniciar nova instância e confirmar o checkout, o bootstrap e a duração do cache. |
| Equivalência com a baseline audiovisual legada | Não bloqueante para iniciar a Fase 04 | A validação da Fase 02 continua registrada com seus pré-requisitos e bloqueios. |
| Windows/RTX, navegador do Remotion e OAuth MCP | Opcional para o fluxo Cloud validado | Verificar no host ou cliente correspondente quando esses caminhos forem usados. |
| Demonstração de voz em alemão | Opcional para a conclusão da infraestrutura | Com autenticação e voz autorizadas, confirmar a tarifa e obter aprovação do consumo estimado. |

[Recuperação do ambiente](ENVIRONMENT_PERSISTENCE.md) · [Configuração de render](RENDER_CONFIGURATION.md) · [Baseline](BASELINE_REPORT.md) · [Preparação para análise](../references/README.md)

A fila remota preserva checkpoints, reconciliação e proteção de cotas. A prova Flash Lite a 8 FPS solicitados teve a melhor cobertura narrativa entre as variantes medidas. [Resiliência](PHASE_04.1.1_RESILIENCE.md) · [Prova sintética inline](PHASE_04.1.1_INLINE_VIDEO.md) · [Calibração Flash Lite](PHASE_04.1.1_CALIBRATION.md)

O WeMM foi validado no Ubuntu 24.04 com CUDA Toolkit 13.5 e RTX 5060. A passagem audiovisual CUDA de 16 quadros pareou três cortes do recorte de 9 s. A retomada confirmou o ambiente e mediu 16/32/64 quadros na CPU. A GPU estava com pouca VRAM livre. O WeMM continua complementar e o HPE sustenta a revisão por PTS. [Prova CUDA](PHASE_04.1.2_WEMM.md) · [Densidade temporal](PHASE_04.1.2_TEMPORAL_PERCEPTION.md) · [Retomada local](PHASE_04.1.2_FINALIZATION.md#wemm-em-cpu-no-wsl)

O HPE tem comparação quantitativa em VIDEO_06 e provas de transferência delimitadas em VIDEO_10 e VIDEO_13. A retomada verificou os 29 testes do código publicado e documentou a calibração complementar. A 04.2 começa pela conciliação privada dos 17 IDs, versões e escopos. O protocolo de 12 passagens já vincula o estudo aos contratos de evidência. [Retomada local](PHASE_04.1.2_FINALIZATION.md) · [Protocolo](REFERENCE_STUDY_PROTOCOL.md) · [Roadmap](PRODUCTION_ROADMAP.md)

## Fase 04.2.1 · processamento local dos pilotos

A execução nativa Windows completou o HPE offline em VIDEO_06, VIDEO_10 e VIDEO_13, com 7.501 quadros e os três mixes integrais. Os perfis privados e checkpoints registram as 12 passagens por vídeo, os seis cortes reconciliados e a cobertura visual histórica reaproveitada. A prova portátil de visão acrescentou candidatos de contexto e deixou lacunas de atuação e efeitos nos controles. As novas fronteiras, interpretações visuais e fontes sonoras ainda exigem revisão na fonte. A cópia alternativa de VIDEO_04 segue pendente de confirmação por checksum do Drive. A expansão para as outras 14 referências aguarda aceite semântico. [Relatório do piloto](PHASE_04.2.1_PILOT_REPORT.md) · [Prova visual local](PHASE_04.2.1_LOCAL_VISION.md) · [Fila do HPE](HPE_EVOLUTION_BACKLOG.md) · [Checkpoint inicial](SESSION_CHECKPOINT.md)

A etapa de aceite conferiu 275 quadros-alvo dos originais e acrescentou evidência sobre a composição tripla, três retornos de luma de um quadro e a escala aparente durante um hold. As classes editoriais dos microsegmentos e a escuta independente ainda precisam de revisão. [Revisão de aceite](PHASE_04.2.1_SEMANTIC_ACCEPTANCE.md)

A etapa audio-first preparou os WAVs e seus recortes sem perdas para escuta local. A nova comparação confirma que o estado escuro em S056 reaparece depois do pulso claro de S057 e que a escala aparente em VIDEO_13 aparece em quatro regiões da imagem. As trajetórias de VIDEO_06 registram quadros e lacunas de apoio da máscara. A escuta perceptiva e as classes editoriais continuam pendentes. [Revisão audio-first](PHASE_04.2.1_SEMANTIC_ACCEPTANCE.md#segunda-revisão--audio-first)

## Orquestração e mapa mestre · fundação inicial

A iniciativa de alta autonomia integra o mapa mestre, agentes personalizados do Codex e uma ponte local MCP para o Codex App Server. O desenho respeita a arquitetura de produção existente e separa a fila de sessões Codex da fila de inferência multimodal.

- [Mapa mestre do STUDIO DNA](STUDIO_DNA_MASTER_MAP.md): módulos, dependências, fluxo de evidências e produção.
- [Integração ChatGPT–Codex](CODEX_CHATGPT_INTEGRATION.md): topologia local-first, política de permissões, instalação e smoke tests.
- Agentes personalizados em `../.codex/agents/`: explorador, analista de referências, engenheiro de animação, revisor de áudio, revisor de qualidade e curador de conhecimento.
- Bridge MCP STDIO: schemas do Codex App Server 0.167.0 analisados; scaffolding do plugin local, launcher, setup e smoke test preparados. O runtime server.py e os testes ainda precisam ser implementados e validados no Windows.

**Estado de ativação:** mapa, seis agentes e scaffolding do plugin estão em branch de trabalho. O runtime MCP ainda está pendente; não registrar/instalar o plugin nem executar setup até a implementação e os testes locais. A sessão web não possui acesso direto ao processo local. Não exponha o App Server em WebSocket nem use túnel como atalho.

A fila `references/multimodal/queue.py` permanece exclusiva para pedidos multimodais, quotas, circuitos e reconciliação. O registro local do bridge guarda somente metadados de sessões Codex. Mídia, WAVs, manifests, transcrições, caches e checkpoints permanecem privados e fora do Git.

A compatibilidade do App Server está em CODEX_APP_SERVER_0.167.0_COMPATIBILITY.md; a tarefa de implementação local está em CODEX_BRIDGE_IMPLEMENTATION_TASK.md.

A Fase 04.2.1 continua aberta; esta iniciativa não altera o aceite semântico nem autoriza a análise das outras 14 referências.
