# Fase 04 — Engenharia reversa audiovisual

**Estado: entrega parcial.** Base `eaf8b5c2c55e1965205e39f79a2752c113891de9` na branch `studio-development`. O corpus externo aguarda vídeos, origem e escopo autorizado. A busca cobriu o material recebido e as áreas de mídia do checkout, o histórico do inventário, releases e artefatos de Actions. Os insumos encontrados foram o MP4 de controle LobbyProof e um MP4 de diagnóstico de codificação no pacote da Fase 02. O diagnóstico não representa uma obra a comparar.

## Cobertura e resultados

| Corpus | Vídeos | Quadros medidos | Quadros inspecionados visualmente | Áudio |
| --- | ---: | ---: | ---: | --- |
| Referências externas | 0 | 0 | 0 | Aguardando mídia |
| Controle interno | 1 | 240 | 240 em folhas consecutivas a 169 × 300, com 10 recortes ampliados | Uma faixa medida integralmente. Escuta perceptiva pendente. O plano de origem tem seis cues, com texto alemão em duas legendas. |

O H.264 tem 1080 × 1920, 24 FPS constantes e três planos. Os cortes em f83 e f129 foram confirmados nas folhas e no código. O texto em f82 introduz a pergunta um quadro antes de a caixa aparecer. O contato lógico em f128 precede por 49,3 ms a atividade da pega acima do limiar e por um quadro a mudança de ângulo. O último plano sustenta a alegria por cerca de 3,67 s. Nos quadros finais a câmera leva o rosto até a margem, onde o cabelo perde parte da silhueta. [Ficha com tempos](../references/analysis/INT-LOBBY-01.md) · [Timeline](../references/analysis/INT-LOBBY-01.timeline.json) · [CSV](../references/analysis/INT-LOBBY-01.frames.csv)

As prioridades iniciais são ligação do plano ao runtime, pose por camadas, contato com transform completo, validação de enquadramento, eventos audiovisuais por onset e um perfil de episódio. Os princípios propostos de cenário, câmera, montagem e narrativa partem do controle e da arquitetura. A comparação entre obras, as métricas de retenção e a validação empírica externa das skills continuam pendentes. [Lacunas](ENGINE_GAP_ANALYSIS.md) · [Roadmap e rubrica](PRODUCTION_ROADMAP.md)

## Documentação

- [Método de análise](REFERENCE_ANALYSIS.md), [inventário e extração](../references/README.md) e ficha do controle com dados estruturados.
- [Direção de arte](VISUAL_BIBLE.md), [animação](ANIMATION_STANDARD.md) e [cinematografia](CINEMATOGRAPHY_STANDARD.md).
- [Edição](EDITING_STANDARD.md), [som](SOUND_DESIGN_STANDARD.md), [storytelling](STORYTELLING_STANDARD.md) e [localização alemã](GERMAN_LOCALIZATION_STANDARD.md).
- [Lacunas](ENGINE_GAP_ANALYSIS.md), [roteiro de produção](PRODUCTION_ROADMAP.md) e [11 contratos de skills](PHASE_04_SKILL_SPECS.md).
- [Orientações do repositório](../AGENTS.md) e [estado do projeto](PROJECT_STATUS.md).

## Verificação

- Bootstrap do checkout com Node 24.22.3, Blender 4.3.2, FFmpeg 7.1.5 e componentes Blender MCP preparados. Compilação TypeScript íntegra, 5 testes da engine e 3 testes de integração passaram. A integração foi exercitada pelos testes locais; a autenticação ElevenLabs ficou fora da rodada.
- `media:check` confirmou o MP4 e decodificação completa, com hash do controle correspondente ao registrado na Fase 03. O coletor produziu 240 linhas e 240 JPEGs. A segunda execução confirmou cache por identidade e data de modificação.
- Dois arquivos sintéticos de 18 quadros testaram VFR sem áudio e VFR com duas faixas AAC, uma deslocada. O coletor preservou a contagem, identificou cadência não uniforme, produziu dois WAVs independentes e conservou o start do stream deslocado. Os resultados sintéticos verificam comportamento do coletor e ficam fora da contagem de mídia analisada.
- Um terceiro arquivo sintético testou a seleção explícita de um segundo stream de vídeo, com 10 quadros. Um índice de áudio como seleção de vídeo foi rejeitado. A verificação de integridade cruzou inventário, hash, PTS, limites da timeline, CSV reproduzido e links locais.
