# Roteiro de produção

| Ordem | Entrega | Verificação de saída |
| --- | --- | --- |
| 0 | Coleta autorizada e calibração de análise | Inventário por hash; todos os quadros decodificados, cobertura humana registrada, timelines por ID e matriz com casos contrários. O controle LobbyProof valida a coleta; a amostra externa aguarda material. |
| 1 | Plano v1 para caso original de dois personagens | Cenas, tracks, eventos e dependências resolvidas. Rodar legado e TypeScript nas fixtures aplicáveis. Verificar reprodução por seek aleatório e render por trechos. |
| 2 | Atuação, continuidade de câmera e posse | Caminhar, frear, perceber, entregar e soltar prop em uma cena de 8–12 s. Verificar planta do pé, socket completo, leitura de rostos e eixo. |
| 3 | Voz, edição e efeitos de baixo custo | Montar trecho original com 15–30 s e `de-DE`, áudio em stems, duas janelas de palavra → ação e pelo menos uma transição com função narrativa. Medir cue e pico no arquivo final. |
| 4 | Piloto original 65–85 s | 1080 × 1920 a 30 FPS, 1.950–2.550 quadros, decodificação integral, duração/especificação e legendas revisadas. Estimar tempo de render a partir de cenas representativas antes de iniciar. |
| 5 | Aprender com a produção | Comparar o piloto com a revisão anterior e com as referências autorizadas; priorizar uma mudança por ciclo. Registrar tipo de economia, tempo de prévia e final, custo, reprovações e retestes. |

As etapas 1–3 usam fixtures pequenas para reduzir custo e gerar critérios antes de um episódio longo. Compare preview e final no trecho que consome mais sombras, VFX e camadas; registre navegador, GPU, resolução, uso máximo de RAM/VRAM quando disponível, segundos por quadro e diferença de legibilidade. Os tempos da Fase 03 em software são referência de ambiente, não previsão de produção. [Configuração de render](RENDER_CONFIGURATION.md)

## Aprovação do episódio

Some dez critérios de 0–10. Cada nota cita pelo menos um plano, cue ou métrica. Use **0** para requisito ausente, **4** para falha repetida, **7** para problema perceptível que requer revisão, **8** para execução aceitável com falha menor, **9** para execução consistente e **10** para execução exemplar com evidência. Ausência de revisão pendente deixa o critério sem nota. A entrega exige **90/100 e todos os critérios ≥ 8/10**.

| Critério | Evidência exigida |
| --- | --- |
| Integridade de mídia | FFprobe, decodificação FFmpeg, resolução, duração, cadência e streams. |
| Premissa e abertura | Revisão em 1/3/5/10 s registra ação, objetivo e pista. |
| Progressão e resolução | Beats causais, decisão e recompensa verificáveis. |
| Locomoção e contato | Sequências de apoio e posse com comparação em metros e frames. |
| Atuação e rosto | Expressões, olho/cabeça, reações e turnos legíveis em contexto. |
| Direção de arte e luz | Legibilidade móvel, materiais consistentes e encaixe de prop. |
| Câmera e continuidade | Silhueta, enquadramento, eixo, oclusão e ponto de corte. |
| Edição e efeitos | Função, duração, posição da legenda e preservação de informação. |
| Som e sincronismo | Escuta integral, voz inteligível, onset, LUFS e dBTP final. |
| Alemão e acessibilidade | Revisão linguística, voz, legibilidade e ritmo de legendas. |

Use pelo menos uma revisão de imagem e uma com fones, e registre responsável, versão, resolução e trechos. O LobbyProof é controle de 10 s e fica sem nota geral de episódio. [Especificações das skills](PHASE_04_SKILL_SPECS.md)
