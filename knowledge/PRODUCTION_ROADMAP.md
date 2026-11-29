# Roteiro de produção

## Fases do Studio DNA

| Fase | Entrega | Critério para avançar |
| --- | --- | --- |
| 04.1.1 | Validação operacional multimodal | Prova visual e WAV independente de VIDEO_06 [14,23), validação local, comparação manual e consumo real. |
| 04.1.2 | HPE e calibração de percepção | Medir o híbrido em 9, 20 e 30 s, validar candidatos e regiões no recorte de controle e registrar limites de áudio e modelos. |
| 04.2 | Engenharia reversa visual integral | Conferir ID, versão e escopo das 17 referências previstas. Registrar cobertura por PTS, revisão de cenas e lacunas por referência autorizada. |
| 04.3 | Engenharia reversa narrativa e sonora | Perfil narrativo e escuta independente associados à timeline. |
| 04.4 | Análise comparativa, excelência e antipadrões | Técnicas e erros revisados em múltiplas fontes, com contexto e casos contrários. |
| 04.5 | Consolidação do Studio DNA | Registros versionados, evidências, qualidade e lacunas revisados. |
| 05 | Desenvolvimento das 11 skills especializadas | Skills ligadas aos critérios e evidências aceitos. |
| 06 | Desenvolvimento avançado da engine | Capacidades reutilizáveis testadas e avaliação determinística. |
| 07 | Biblioteca reutilizável de produção | Assets e técnicas com origem, licença, versões e provas. |
| 08 | Episódio piloto | Produção original avaliada pelo framework de qualidade. |
| 09 | Avaliação e evolução contínua | Aprendizados, regressões e reteste ligados às versões do piloto. |
| 10 | Produção em escala | Qualidade estável, custo e ritmo medidos em ciclos repetíveis. |

[Studio DNA](STUDIO_DNA.md) · [Framework de qualidade](QUALITY_FRAMEWORK.md)

Prepare a 04.2 com um manifesto privado por referência, vinculado a hash e permissão. Use o HPE offline para mapear a timeline e priorizar janelas. Revise a fonte nos cortes, movimentos breves e transições. Verifique a transferência em cenas de complexidade distinta e registre cobertura e lacunas antes de promover técnicas. [Relatório HPE](PHASE_04.1.2_HPE.md)

## Fixtures e roteiro de produção

| Ordem | Entrega | Verificação de saída |
| --- | --- | --- |
| 0 | Coleta autorizada e calibração de análise | Inventário por hash, decodificação integral e cobertura revisada por ID. LobbyProof valida a coleta e VIDEO_06 serve de referência externa inicial. |
| 1 | Plano v1 para caso original de dois personagens | Cenas, tracks, eventos e dependências resolvidas. Rodar legado e TypeScript nas fixtures aplicáveis. Verificar reprodução por seek aleatório e render por trechos. |
| 2 | Atuação, continuidade de câmera e posse | Caminhar, frear, perceber, entregar e soltar prop em uma cena de 8–12 s. Verificar planta do pé, socket completo, leitura de rostos e eixo. |
| 3 | Voz, edição e efeitos de baixo custo | Montar trecho original com 15–30 s e `de-DE`, áudio em stems, duas janelas de palavra → ação e pelo menos uma transição com função narrativa. Medir cue e pico no arquivo final. |
| 4 | Piloto original 65–85 s | 1080 × 1920 a 30 FPS, 1.950–2.550 quadros, decodificação integral, duração/especificação e legendas revisadas. Estimar tempo de render a partir de cenas representativas antes de iniciar. |
| 5 | Aprender com a produção | Comparar o piloto com a revisão anterior e com as referências autorizadas; priorizar uma mudança por ciclo. Registrar tipo de economia, tempo de prévia e final, custo, reprovações e retestes. |

As etapas 1–3 usam fixtures pequenas para reduzir custo e gerar critérios antes de um episódio longo. Compare preview e final no trecho que consome mais sombras, VFX e camadas; registre navegador, GPU, resolução, uso máximo de RAM/VRAM quando disponível, segundos por quadro e diferença de legibilidade. Os tempos da Fase 03 em software são referência de ambiente, não previsão de produção. [Configuração de render](RENDER_CONFIGURATION.md)

## Aprovação do episódio

Use o [framework de qualidade](QUALITY_FRAMEWORK.md) para atribuir notas, calibrar revisores e aplicar os limites de aprovação. A tabela abaixo reúne verificações de produção que sustentam as notas.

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
