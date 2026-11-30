# Fase 04.2.1 · Revisão de aceite semântico

A revisão no Windows partiu de `fa1f26a1` e conferiu os três originais e os três WAVs pelos SHA-256 preservados. Foram lidos diretamente dos originais **275 quadros-alvo e mais 84 quadros de contexto**. O HPE e os kits existentes foram reutilizados. As comparações novas têm artefatos privados próprios com o ordinal, o PTS e o método.

**Decisão.** O aceite localizado avançou para a estrutura de três painéis do VIDEO_06 e para três retornos fotométricos de um quadro no VIDEO_10. Também foi confirmada uma mudança de escala aparente no hold do VIDEO_13. O aceite semântico integral dos pilotos permanece em aberto. A revisão visual artística conserva as âncoras históricas. A escuta humana independente, o lip-sync fonético e a intenção das pausas continuam pendentes. As demais 14 referências ficam no inventário.

## Cobertura medida

| Referência | Prioridades diretamente amostradas | Quadros-alvo únicos | Com vizinhos | Aceite novo na fonte |
| --- | --- | ---: | ---: | --- |
| VIDEO_06 | `[16,600;17,400)`, `[19,400;19,967)`, `[19,966667;21,566667)`, `[21,566667;22,666667)` | 122 | 134 | Estrutura de três painéis nos 48 quadros da janela. As duas bordas correspondem aos PTS 19,966667 e 21,566667 s. |
| VIDEO_10 | `[8;8,8)`, `[43,266667;46,333)` e dez microsegmentos | 129 | 195 | Três retornos fotométricos de um quadro. A classe do evento e sua intenção editorial têm estados próprios. |
| VIDEO_13 | `[6,25;7,25)` | 24 | 30 | Ajuste espacial entre primeiro e último quadro sustenta uma mudança de escala da imagem. A pose visualmente quase fixa tem apoio da revisão histórica. |

Os ordinais usam a mesma timeline dos perfis, a partir de zero. No VIDEO_06, o quadro 599 aparece na janela até 19,967 s e na janela que começa em 19,966667 s. Foi contado uma vez. As métricas de imagem usam os quadros dos originais, luma de 288 × 512 para diferenças e ajuste ORB, e pixels nativos para a fração de regiões quase brancas. A revisão portátil em recortes é assistiva. O texto de OCR e as respostas brutas permanecem privados. Os quadros analisados tecnicamente e os quadros representados em entradas do modelo não contam como novos quadros de revisão artística integral.

## Evidências por trecho

| ID, passagem e faixa | Observação na fonte e estado | Interpretação, contraprova e confiança |
| --- | --- | --- |
| **EV-0421-S06-01** · 04/05/09 · `[16,600;17,400)`, quadros 498–521 | A calibração documenta a preparação e a expansão branca. Na região central nativa, os pixels quase brancos crescem de 11,32% no quadro 506 para 20,31% no 509, em 16,866667–16,966667 s. O quadro 498 abre uma mudança de plano. Aumento de área claro confirmado. | A reação prepara o efeito e sustenta sua leitura local. O plano de entrada altera a área branca do fundo e precisa ficar fora da estimativa de expansão. A máscara inclui fundo e gráficos. Confiança alta na medida e na âncora histórica, parcial para o centro de emissão e a dissipação por quadro. |
| **EV-0421-S06-02** · 04/05/09 · `[19,400;19,967)`, quadros 582–599 | A calibração registra o segundo gesto. A região central quase branca cresce de 8,57% no quadro 590 para 18,07% no 593, em 19,666667–19,766667 s. O quadro 599 pertence à composição tripla. A expansão no recorte e a troca de composição são confirmadas. | A repetição cria antecipação antes da troca de escala. O crescimento de pixels brancos pode incluir translação da forma e zonas claras de fundo. A saída do modelo divergiu na trajetória e fica como hipótese. Confiança alta nos PTS e média na trajetória descrita. |
| **EV-0421-S06-03** · 03/06/07/09/11 · `[19,966667;21,566667)`, quadros 599–646 | Nos 48 quadros, a mediana do perfil vertical tem suas duas maiores descontinuidades em 33,4% e 66,6% da altura. Os picos medem 48,63 e 43,38 níveis de cinza por linha no proxy. Os planos vizinhos têm bordas muito mais fracas perto dessas posições. No quadro 612, a leitura visual local identificou três regiões empilhadas. Estrutura confirmada, em concordância com EV-06-002. | As regiões colocam consequências em escalas diferentes no mesmo instante de leitura. A calibração sustenta os motivos de avatar, vento e poeira. Matéria, causa física e continuidade em 3D ficam inconclusivas. A descrição de objetos do modelo diverge da âncora. Confiança alta na estrutura e média na explicação narrativa. |
| **EV-0421-S06-04** · 03/06/11 · `[21,566667;22,666667)`, quadros 647–679 | A saída da tela tripla ocorre entre 646 e 647. O novo recorte contém diferenças internas maiores que a da fronteira, como 669→670 com L1 de 0,308 contra 0,246 na saída. A revisão histórica registra movimento contínuo após o plano. A regra de tomar todos os picos como novos cortes foi refutada nesse controle. | A troca de composição deve ser marcada separadamente do deslocamento posterior. O ajuste afim perde cobertura nas transições mais rápidas. Movimento de personagem, paralaxe e transformação em tela continuam explicações concorrentes. Confiança alta na fronteira e baixa na mecânica de câmera. |
| **EV-0421-S10-01** · 04/05/08/11 · `[8;8,8)`, quadros 240–263 | A revisão histórica distingue abertura de boca, mudança de escala da legenda e silhueta legível. A rechecagem direta leu os 24 quadros e localizou os maiores pares em 248→249 e 260→261. OCR local reconheceu texto em 16 quadros, com geometria insuficiente para medir a mesma palavra por três amostras. Boca e legenda têm aceite histórico. Forma fonética segue inconclusiva. | Texto e expressão podem dar ênfase em ritmos diferentes. A cor de fundo ajuda a ler a silhueta. Variação de OCR e oclusão da boca podem romper o alinhamento aparente. Confiança alta no contraste e na observação histórica, baixa no lip-sync atribuído à fala do WAV. |
| **EV-0421-S10-02** · 03/04/06/08/09 · `[43,266667;46,333)`, quadros 1298–1389 | Amostragem direta de 92 quadros. O par de entrada 1297→1298 tem L1 de 0,252 e suporte afim em menos de 1% da área do proxy. Os maiores pares internos também apresentam ajustes localizados. Há mudança de imagem. Separar atuação, fundo, variação luminosa, câmera e efeito permanece inconclusivo. | Evite resolver uma ação com um ajuste apoiado por uma região pequena ou por um overlay. A baixa cobertura também pode vir de oclusão, baixa textura e grandes deslocamentos. Confiança alta na mudança visual e baixa na causa. |
| **EV-0421-S10-M** · 03/08/09/11 · dez microsegmentos | Cada segmento foi comparado ao quadro anterior e ao posterior. Em S045, S047 e S057, uma subida de luma é seguida por queda de grandeza semelhante, e os vizinhos têm L1 ≤ 0,068. O retorno fotométrico está confirmado. A classe editorial está registrada abaixo. | A inserção temporária pode ser um flash, alteração de composição ou cutaway de um quadro. Um classificador de cortes deve comparar os dois lados. Confiança alta no retorno, moderada a baixa para a causa editorial. |
| **EV-0421-S13-01** · 04/05/06/09/11 · `[6,25;7,25)`, quadros 150–173 | A âncora histórica separa pose quase fixa, texto e gráfico de dinheiro. Entre 150 e 173, 79 correspondências afins cobrem cerca de 17,5% da imagem por envoltória convexa e sustentam escala aparente de 1,111. A diferença de luma cai de 0,131 para 0,034 após registro. A escala da imagem é confirmada. | O quadro pode se aproximar ou crescer durante um hold, com atuação corporal relativamente estável na revisão histórica. Zoom físico, recorte digital e composição podem produzir esse resultado. A intenção da pausa e a trajetória isolada do dinheiro seguem inconclusivas. Confiança alta no ajuste observado, média na inferência de pose, baixa na atribuição de câmera. |

Sete leituras visuais locais usaram 25 quadros únicos extraídos sem perdas dos originais. Seis entradas compararam quatro estados ordenados. Uma entrada mostrou o quadro completo 612 em resolução nativa para evitar a confusão entre painéis da obra e a diagramação da folha. Essa leitura recuperou a estrutura tripla, em acordo com as bordas medidas. No VIDEO_10, o modelo descreveu a legenda como constante e a câmera como fixa, com apoio insuficiente no controle. No VIDEO_13, identificou pose estável, texto variável e mudança de um objeto verde. Essa última leitura é compatível com o contraste de trilhas na revisão histórica. Forma específica, trajetória e expressão propostas pelo modelo permanecem candidatas.

| Recorte de conferência visual | Quadros | Região normalizada `(x1; y1; x2; y2)` |
| --- | --- | --- |
| VIDEO_06 · primeiro gesto | 499, 503, 505, 509 | `(0,22; 0,18; 0,78; 0,72)` |
| VIDEO_06 · segundo gesto | 583, 587, 591, 596 | `(0,12; 0,13; 0,90; 0,78)` |
| VIDEO_06 · tela tripla | 612 | Quadro inteiro em resolução de origem |
| VIDEO_06 · saída | 646, 647, 651, 666 | Quadro inteiro em cada amostra |
| VIDEO_10 · rosto e texto | 242, 249, 250, 261 | `(0,13; 0,23; 0,87; 0,72)` |
| VIDEO_10 · janela rápida | 1297, 1310, 1340, 1384 | Quadro inteiro em cada amostra |
| VIDEO_13 · pose e gráfico | 150, 155, 162, 173 | `(0,12; 0,23; 0,88; 0,76)` |

### VIDEO_10 · Microsegmentos

A diferença L1 compara a luma normalizada. Entrada e saída usam os vizinhos imediatos. A coluna Antes→depois permite identificar retorno mesmo quando as duas fronteiras têm picos. Uma fronteira registrada na timeline continua candidata até haver evidência de sua classe editorial.

| Segmento · intervalo s | Quadros | Entrada | Saída | Antes→depois | Estado |
| --- | ---: | ---: | ---: | ---: | --- |
| S036 · `[36,966667;37)` | 1109 | 0,272 | 0,249 | 0,337 | Inconclusivo. As imagens vizinhas permanecem distantes. |
| S045 · `[47,900;47,933333)` | 1437 | 0,311 | 0,286 | 0,062 | Retorno confirmado. A luma sobe 0,308 e cai 0,278. Flash ou inserção em revisão. |
| S047 · `[48,600;48,633333)` | 1458 | 0,262 | 0,242 | 0,066 | Retorno confirmado. A luma sobe 0,251 e cai 0,227. Flash ou inserção em revisão. |
| S049 · `[49,533333;49,566667)` | 1486 | 0,259 | 0,217 | 0,249 | Inconclusivo. O ajuste residual tem apoio em cerca de 1% da imagem. |
| S056 · `[55,066667;55,133333)` | 1652–1653 | 0,245 | 0,297 | 0,431 | Inconclusivo. O par central é próximo. A janela encosta em S057 e merece revisão conjunta. |
| S057 · `[55,133333;55,166667)` | 1654 | 0,297 | 0,279 | 0,068 | Retorno confirmado. Subida e queda de luma próximas de 0,24. A mudança ocorre no fim da sequência S056–S057. |
| S072 · `[64,133333;64,166667)` | 1924 | 0,342 | 0,264 | 0,371 | Inconclusivo. A escala espacial do ajuste tem suporte insuficiente. |
| S076 · `[66,333333;66,400)` | 1990–1991 | 0,246 | 0,190 | 0,395 | Inconclusivo. A luma sobe e permanece mais alta após a janela. A solução afim degenerada foi descartada. |
| S078 · `[67,233333;67,266667)` | 2017 | 0,237 | 0,214 | 0,280 | Inconclusivo. Pode ser um estado intermediário de montagem ou de efeito. |
| S082 · `[74,433333;74,500)` | 2233–2234 | 0,174 | 0,191 | 0,208 | Inconclusivo. Há continuidade parcial de estrutura, com movimento e edição concorrentes. |

## Áudio independente e pareamento

A análise abaixo mede janelas de 10 ms dos WAVs integrais, mantendo a base temporal e os canais. Confronta o mapa de fala local e as classes acústicas já preservadas. Essa etapa é **uma medição independente do mix**. A identificação perceptiva de efeitos, ambiente e interpretação musical exige escuta humana local e permanece pendente.

| ID e faixa | Resultado direto | Estado |
| --- | --- | --- |
| **EV-0421-SA06** · VIDEO_06, aproximadamente 16,74 e 19,68 s | No primeiro marcador, o maior aumento de RMS próximo ocorre em 16,750 s, +14,88 dB sobre a janela anterior. No segundo, ocorre em 19,720 s, +3,82 dB. A fala estimada se sobrepõe a ambos. | Ataques próximos confirmados como medidas do mix. O emissor, a origem do efeito, o lip-sync e a associação causal continuam inconclusivos. |
| **EV-0421-SA10** · VIDEO_10 `[8;8,8)` e `[43,266667;46,333)` | Na primeira janela, há um ataque com energia alta de agudos em 8,280 s. O candidato de fala começa em 8,340 s. Na segunda, fala estimada e música se alternam como classe dominante do mix. | Os tempos são pistas para escuta. Um ataque começa fora da faixa da palavra estimada. O conteúdo fonético, a música e a origem do som continuam inconclusivos. |
| **EV-0421-SA13** · VIDEO_13 `[6,25;7,25)` | O WAV mono tem uma subida de RMS de +9,54 dB em 6,770 s na vizinhança de 6,750 s. As classes amplas sugerem mistura de fala e música. | O ataque é mensurável. Sua relação com o gráfico, a legenda ou a atuação permanece inconclusiva. |

## Estado das 12 passagens

| Passagem | VIDEO_06 | VIDEO_10 | VIDEO_13 |
| --- | --- | --- | --- |
| 01 · Contexto | Escalas e composição tripla confirmadas no trecho. Reprodução semântica integral pendente. | Ambientes e silhueta sustentados na âncora. Cobertura integral pendente. | Rua e prop monetário sustentados na âncora. Cobertura integral pendente. |
| 02 · Narrativa | Repetição e mudança de escala sustentam a hipótese de consequência. | Incômodo e escalada permanecem hipóteses de fala e montagem. | Repetição monetária e alívio permanecem hipóteses de narrativa. |
| 03 · Temporal | Fronteiras de entrada e saída da tela tripla e movimento seguinte. | Dez microsegmentos checados individualmente. Três retornos confirmados. | PTS e quadros 150–173 vinculados à pose. |
| 04 · Corpo | Preparação e inclinação na revisão histórica. Apoios e contatos inconclusivos. | Gesto e deslocamento na janela rápida ainda competem com a composição. | Pose quase fixa na âncora histórica. Intenção da pausa inconclusiva. |
| 05 · Facial | Expressão antecede a emissão na âncora. Lip-sync inconclusivo. | Boca legível e variável. Correspondência fonética em aberto. | Variação facial do modelo sem confirmação independente. |
| 06 · Câmera | Três regiões e corte de saída confirmados. Câmera física inconclusiva. | Mudança forte de imagem e suporte espacial insuficiente para separar câmera e ação na janela rápida. | Escala aparente confirmada. Zoom, recorte e composição seguem possíveis. |
| 07 · Arte e modelagem | Objetos e relações de escala compõem o quadro. Geometria, profundidade e materiais em revisão. | Cenário interno presente no controle histórico. Materiais e continuidade da janela rápida em revisão. | Rua e área gráfica na âncora histórica. Malha, rig e profundidade em revisão. |
| 08 · Luz | Contraste entre regiões legível. Origem da luz e sombras em revisão. | Três saltos luminosos breves. Flash como técnica continua candidato. | Variação espacial registrada. Iluminação física, sombras e contraste fora da âncora em revisão. |
| 09 · VFX | Expansão branca e poeira na âncora. Origem e dissipação exigem box detalhado. | Variações tipográficas aceitas na âncora. Efeitos luminosos da janela rápida em revisão. | Texto e elemento monetário mudam na âncora. Trajetória e mecânica em revisão. |
| 10 · Som | WAV e ataques medidos. Escuta independente pendente. | WAV e diferenças espectrais medidas. Escuta independente pendente. | WAV mono e ataque medidos. Escuta independente pendente. |
| 11 · Edição | Entrada, saída e recorrência de picos confirmadas. Fontes de som por parear. | Três retornos confirmados. Classes editoriais e lip-sync pendentes. | Três camadas de interesse no controle. Coordenação causal com som em revisão. |
| 12 · Auditoria | Versão conferida e 122 quadros-alvo. | Versão conferida, 129 quadros-alvo e dez microsegmentos. | Versão conferida e 24 quadros-alvo. |

## Testes e próximos critérios

O histórico do piloto registra a execução de 31 testes no Windows, incluindo as duas regressões acrescentadas em `b4aa88a`. A nova execução em `fa1f26a1` usou o mesmo Python do ambiente multimodal, sem instalação adicional. O comando foi `python -B -m unittest references.multimodal.test_pipeline references.multimodal.test_hpe`. A saída mostrou `Ran 31 tests in 5.191s`, `OK`, código 0. Isso valida a suíte de regressão. O aceite artístico depende da revisão por passagem.

Para reprodução e aceite, revise localmente primeiro S045, S047 e S057, seguidos das sete fronteiras restantes do VIDEO_10. A escuta deve partir do WAV independente, registrar a evidência perceptiva antes de mostrar o vídeo e só depois cruzar os PTS. Em seguida, feche os recortes nativos de boca e olhos e o par de pose com texto e gráfico no VIDEO_13. A avaliação das outras 14 referências aguarda a decisão sobre os três pilotos.

[Índice dos pilotos](PHASE_04.2.1_RESULTS_INDEX.md) · [Evidence Registry](STUDIO_DNA_EVIDENCE.md) · [Critérios reutilizáveis](STUDIO_DNA_ACCEPTANCE_FIXTURES.md)
