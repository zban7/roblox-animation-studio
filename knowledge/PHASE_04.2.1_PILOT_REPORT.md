# Fase 04.2.1 · Reference Intelligence

[Índice dos resultados e inventário por ID](PHASE_04.2.1_RESULTS_INDEX.md)

O piloto retomou do checkpoint `4332af86` no Windows original. O HPE offline decodificou **7.501 quadros**, com as três timelines completas. Foram preservados o mix integral de cada referência, as fronteiras e amostras por PTS, os checkpoints dos segmentos candidatos e os registros das 12 passagens de cada vídeo. As decisões artísticas verificadas vêm dos controles revistos na Fase 04.1.2. A execução integral produziu medições e candidatos novos, com revisão visual semântica e escuta dirigida ainda em aberto.

## Inventário

As fichas privadas vincularam 17 IDs a itens do Drive. O inventário local conferiu os 18 arquivos registrados por SHA-256 e leu streams e contagem de pacotes sem erros reportados pelo ffprobe. Em 16 IDs o tamanho da cópia organizada coincide com o tamanho registrado do Drive. Em VIDEO_04, a cópia organizada tem o mesmo SHA-256 de VIDEO_03. A alternativa local tem tamanho compatível com o Drive e streams legíveis. A identidade byte a byte com o Drive continua pendente. Ambas as cópias permanecem no acervo. Os 14 IDs fora do piloto ficaram no escopo de inventário. A decodificação integral foi aplicada aos três pilotos autorizados.

## Matriz de cobertura

| Referência | Faixa visual · FPS | Quadros decodificados e processados | Segmentos candidatos | Contexto / detalhe HPE / sequência densa | Quadros nativos / recortes de âncora | Mix integral | Revisão visual reaproveitada |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [VIDEO_06](PHASE_04.2.1_VIDEO_06.md) | 121,300 s · 30 | 3.639 | 63 | 5 / 61 / 18 | 1.087 / 103 | 121,343991 s | Controle em `[14;23)`, com seis cortes confirmados e três sequências consecutivas revistas na calibração. |
| [VIDEO_10](PHASE_04.2.1_VIDEO_10.md) | 75,633333 s · 30 | 2.269 | 83 | 3 / 38 / 10 | 754 / 24 | 75,650612 s | `[8,000;8,800)`, 24 quadros consecutivos. |
| [VIDEO_13](PHASE_04.2.1_VIDEO_13.md) | 66,375000 s · 24 | 1.593 | 40 | 3 / 33 / 10 | 528 / 24 | 66,378792 s | `[6,250;7,250)`, 24 quadros consecutivos. |

A revisão inicial por contexto dos dois últimos vídeos também reaproveita as 18 amostras a 2 FPS da calibração em cada `[0;9)`. Os três perfis privados vinculam versão, inventário de cenas, leituras narrativas iniciais e observações por timestamp. O HPE executou suas medições sem um modelo audiovisual. A [prova visual local separada](PHASE_04.2.1_LOCAL_VISION.md) produziu candidatos adicionais, com zero novos quadros aceitos em revisão semântica. O OCR nativo sinalizou texto em 395 de 704 amostras. Os 186 segmentos candidatos resultam de 183 fronteiras propostas e dos três inícios de vídeo. As seis âncoras do controle em VIDEO_06 formam o conjunto de cortes verificados quantitativamente nesta retomada.

| Passagens | Saída desta rodada | Estado da revisão |
| --- | --- | --- |
| 01–02 · Contexto e narrativa | Janelas de contexto, OCR, ASR com PTS e beats propostos em todos os pilotos. | Hipóteses de gancho, progressão e recompensa foram delimitadas por intervalos. Relações fala–imagem fora dos controles exigem revisão. |
| 03 · Mapeamento temporal | PTS e quadros integrais. Pares adjacentes e segmentos com checkpoint. | Seis âncoras de VIDEO_06 reconciliadas. Microsegmentos de VIDEO_10 e outras fronteiras novas continuam candidatos. |
| 04–05 · Atuação corporal e facial | Ajuste global e residual, sequências densas, quadros e recortes nativos. | Dois ciclos expressivos em VIDEO_06, boca e legenda em VIDEO_10, pose e gráficos em VIDEO_13 têm evidência histórica localizada. Contatos, mudanças de pose, rig e lip-sync no restante estão em aberto. |
| 06–08 · Câmera, design, iluminação | Amostras, estatísticas de composição, luma, cor e movimento por segmento. | A tela tripla e a legibilidade de silhueta estão ancoradas. Perspectiva, luz, materiais, sombras e transformações de câmera exigem confirmação visual. |
| 09 · Efeitos | Detalhe nativo em âncoras, pares de mudança e candidatos temporais. | Nuvem e poeira no controle de VIDEO_06. Origem e comportamento de efeitos fora dele permanecem em revisão. |
| 10–11 · Som, montagem e sincronização | WAVs completos, níveis, onsets, texto local, classes acústicas e controle com rotação de tempo. | A duração do mix foi medida separadamente. Fontes sonoras e pareamento semântico entre cue e imagem aguardam escuta. |
| 12 · Auditoria | Versões, scopes, contagens, tipos de evidência, fronteiras de conclusão e fila de retestes. | Processamento técnico integral dos pilotos concluído. Identidade de VIDEO_04 e aceite semântico continuam pendentes. |

## Comparação e casos contrários

**Atuação e composição.** VIDEO_06 mostra preparação facial e inclinação antes de uma expansão visual; VIDEO_10 combina mudança de boca e de tipografia com uma silhueta legível; VIDEO_13 oferece um caso de pose quase fixa enquanto muda a composição gráfica. Os três controles sustentam a necessidade de trilhas distintas para personagem e overlay. A qualidade da pausa de VIDEO_13 depende de sua função no beat. O residual de imagem pode responder às três situações e não determina sozinho a expressividade.

**Câmera e montagem.** VIDEO_06 mantém o corte de 21,566667 s e evita os picos espúrios do controle de diferença de pixels na movimentação que segue. VIDEO_10 apresenta dez segmentos candidatos com menos de 100 ms, incluindo material fora da janela de calibração. Para revisão, priorize o par que abre o microsegmento e o retorno posterior, com o teste de continuidade em janela maior. Os ajustes globais sustentados foram 2.986/3.576, 1.319/2.186 e 1.478/1.553 pares, respectivamente. Isso mede suporte da transformação na imagem. Composição, paralaxe, oclusão e baixa textura são explicações concorrentes para os erros.

**Som e sincronização.** A contraprova girou circularmente o mapa de onsets 511 vezes por vídeo dentro da janela visual, com deslocamento sorteado longe de zero, mantendo o mesmo pareamento por diferença de até 250 ms. A distribuição testa coincidências sob a densidade e o agrupamento de onsets, com as limitações de um deslocamento global. O controle tem valor exploratório e preserva a necessidade de escuta.

| Referência | Proximidades observadas | Percentis 5/50/95 com onsets deslocados | Rotações com contagem ≥ observada |
| --- | ---: | ---: | ---: |
| VIDEO_06 | 47/62 | 44 / 48 / 52 | 387/511 |
| VIDEO_10 | 61/82 | 62 / 68 / 73 | 496/511 |
| VIDEO_13 | 38/39 | 30 / 33 / 36 | 4/511 |

Em VIDEO_06 e VIDEO_10, proximidade por si só tem pouco poder de seleção nesse controle. Em VIDEO_13 ela ajuda a priorizar escuta de fronteiras, com a causa comum ainda em aberto. Batida, fala, escolha editorial e efeito podem ficar juntos no mix. A classificação inicial por acervo permanece informativa. O piloto não atribuiu notas finais nem usou alcance de plataforma como evidência causal.

## Candidatos aos registros do Studio DNA

| ID e registro | Evidência e contexto | Implementação candidata e teste de aceite |
| --- | --- | --- |
| EX-0421-01 · Excellence | EV-06-001. A preparação antes de um efeito localizado permite ler causa e consequência. Caso contrário: efeito perde a origem se a reação é ocluída ou a pose chega depois. | Animation e Visual Effects Engines vinculam `prepare`, `action`, `emit` e `recover` ao relógio da tomada e a um socket. Teste duas variações com expressão e pose ordenadas, origem legível e revisão no recorte móvel. |
| EX-0421-02 · Excellence | EV-06-002. Painéis em escalas diferentes tornam consequências simultâneas comparáveis. Excesso de overlay compete com a ação. | Cinematic Camera, Environment, Storytelling e Editing Engines. Teste uma regra de escala numa fixture original com painéis legíveis em 540 × 960, sem perder reação ou direção do olhar. Parametrize a ordem de entrada e o tempo de leitura. |
| EX-0421-03 · Excellence | EV-10-001. Separação cromática e legenda variável preservam a leitura quando a boca muda. | Animation e Editing Engines. Trilha de legenda com região de exclusão facial. Teste contraste, tamanho e colisão em 540 × 960 enquanto expressão e ênfase tipográfica variam de forma independente. |
| AP-0421-01 · Anti-Pattern | EV-06-003 e EV-0421-10-T01. Um limiar L1 pode converter movimento em cortes ou confundir flash com microcorte. | Quality Control Engine abre candidatos de duração muito curta e examina retorno ao estado anterior. Teste um corte rápido legítimo, uma transição luminosa e um movimento contínuo com picos. |
| AP-0421-02 · Anti-Pattern | EV-13-001. Variação concentrada em gráficos pode esconder falta de resposta corporal no beat. Uma pausa intencional é o caso contrário. | Animation e Quality Control Engines exigem intenção de atuação na tomada. Fixture com pausa aprovada e tomada ativa em que a legenda muda, com decisão diferente para cada variante. |
| AP-0421-03 · Anti-Pattern | EV-0421-ALL-A01. Densidade de onsets pode produzir coincidência sem pareamento de conteúdo. | Sound e Editing Engines exigem escuta de revisão ou cue de origem para atribuir o som. Teste com fala, música e eventos reordenados, e reporte a janela temporal e o controle concorrente. |
| CAP-0421-01 · Capability | EV-0421-ALL-T01. Análise da janela visual e mix completo têm limites de tempo próprios. | Production Orchestrator mantém medição e checkpoint por versão, escopo e passagem. O kit offline passou em fixture com áudio maior que o vídeo e em três referências. A integração na engine continua candidata. |
| CAP-0421-02 · Capability | EV-06-001, EV-10-001, EV-13-001. Regiões de atuação, efeitos e texto têm relações diferentes com o plano. | Quality Control e Production Orchestrator mantêm trilhas independentes, boxes anotados, validade por PTS e estado de oclusão. Teste continuidade, perda, reaparição e mudança de identidade, com caixa de referência na resolução da fonte. |

## Decisão de metodologia

O caminho Windows está pronto para preparar inventário, checkpoints, revisão assistida, cortes candidatos e mix completo. O novo kit oficial mantém a janela e o SHA-256, exporta resolução nativa sem mudar ordinais e preserva áudio além do vídeo. O arquivo pode ser reprocessado com as mesmas chaves sem refazer o HPE. Os testes de regressão passaram com uma faixa sonora mais longa que o vídeo e com fronteiras e ordinais sintéticos conhecidos.

**Ainda falta evidência para autorizar a expansão da metodologia às 14 referências restantes.** O aceite exige revisão visual e escuta offline das âncoras novas e casos contrários, com classificação de fronteiras e notas por dimensão conforme a rubrica. O kit preserva os pontos de revisão e a [fila do HPE](HPE_EVOLUTION_BACKLOG.md) registra os critérios para continuar. Os pilotos usaram zero envio de mídia e zero faturamento.
