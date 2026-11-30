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

## Segunda revisão · Audio-first

A rodada partiu de `ce813f3e`. Os seis documentos locais da rodada anterior continham o mesmo texto que o commit remoto, após leitura UTF-8 e normalização de fim de linha. As evidências anteriores e os kits foram preservados. A nova leitura direta cobriu 49 quadros no VIDEO_06, 194 no VIDEO_10 e 30 no VIDEO_13, incluindo vizinhos. São **273 quadros de conferência localizada**. Há sobreposição com as rodadas anteriores. A soma das rodadas não é cobertura semântica acumulada.

### Registro auditivo anterior à imagem

A escuta perceptiva ficou indisponível na sessão. Antes de abrir os quadros, o pacote privado preparou três mixes integrais, uma segunda passagem com oito recortes e uma folha de anotação. Os SHA-256 dos três WAVs conferiram com os registros anteriores. Os recortes foram copiados por intervalo de amostras PCM e relidos com igualdade byte a byte, na mesma taxa, largura e quantidade de canais. A playlist encadeia os três mixes antes dos recortes. As hipóteses visuais ficam fora da folha de escuta. O estado perceptivo foi registrado como **pendente** antes da análise visual.

| Referência | Recortes preparados a partir do WAV | Observação técnica anterior à imagem | Estado perceptivo |
| --- | --- | --- | --- |
| VIDEO_06 | 16,34–17,20 s e 19,28–20,18 s | Maior subida de RMS local em 16,750 s (+14,88 dB) e 19,720 s (+3,82 dB), em janelas de 10 ms. | Diálogo, música, fonte dos efeitos, timbre, espacialidade e camadas aguardam escuta. |
| VIDEO_10 | 8–8,8 s, 43,266667–46,333 s e três recortes com margem para S045, S047 e S057. A última margem também inclui S056. | Foram medidos os dez microsegmentos. S045 tem subida em 47,900 s (+4,95 dB), S047 em 48,570 s (+6,01 dB) e S056/S057 compartilham a mais forte na janela de busca, em 55,040 s (+3,33 dB). | As medidas apenas localizam pontos de escuta. A sequência de áudio do S057 tem a subida mais forte antes do quadro claro. Fonte e relação semântica aguardam escuta. |
| VIDEO_13 | 6,25–7,25 s | Subida de RMS em 6,770 s (+9,54 dB) no WAV mono. | Timbre, camada e relação com gráfico, fala ou legenda aguardam escuta. |

A folha registra início e fim no recorte, silêncio, fala, música, efeito, ambiente, ataque, duração, timbre, espacialidade, simultaneidade, observação, interpretação e confiança. Depois da anotação, o mapa converte o tempo local em PTS de origem. Até lá, os valores desta seção são medidas de amplitude do mix, sem identificação perceptiva de fontes.

### VIDEO_10 · Classificação individual

**EV-0421-AF10-01.** Foram comparados os quadros anterior, central e posterior de cada evento, com margem de até três quadros. A luma mediana foi medida no original. A continuidade de textura foi testada em proxy de 432 × 768 com SIFT, ajuste de similaridade e controles de exposição. O ajuste só passou com suporte geométrico distribuído e escala compatível. Um resultado sem registro robusto limita a classificação. As diferenças técnicas não identificam o gráfico nem o motivo de edição.

| Segmento · quadro(s) · PTS inicial | Classe aceita | Evidência e hipótese concorrente | Maior subida técnica do mix em ±150 ms |
| --- | --- | --- | --- |
| S036 · 1109 · 36,966667 | Inconclusivo | Os dois vizinhos continuam diferentes, sem ajuste robusto. Corte curto e alteração persistente de composição seguem candidatos. | 36,850 s · +7,23 dB |
| S045 · 1437 · 47,900000 | Inconclusivo | Mediana de luma 98→179→106. Há retorno de um quadro claro. O modelo de branco uniforme deixou erro RGB de 0,185. A leitura assistiva propõe uma forma luminosa, ainda sem confirmação de identidade ou camada. | 47,900 s · +4,95 dB |
| S047 · 1458 · 48,600000 | Inconclusivo | Mediana 91→138→98. Retorno claro e erro RGB de 0,189 no modelo de branco uniforme. Flash localizado e inserção seguem candidatos. | 48,570 s · +6,01 dB |
| S049 · 1486 · 49,533333 | Inconclusivo | Escurecimento 93→31→38. Há correlação de bordas com o quadro anterior e poucos pontos geométricos distribuídos. Transição luminosa é candidata, com mudança parcial de conteúdo ainda possível. | 49,450 s · +2,02 dB |
| S056 · 1652–1653 · 55,066667 | Inconclusivo | Entrada em imagem mais escura sem ajuste disperso com 1651. Há apoio espacial entre 1652 e 1653, e a imagem escura reaparece após S057. A duração cadastrada de dois quadros inclui apenas a parte anterior à interrupção clara. | 55,040 s · +3,33 dB |
| S057 · 1654 · 55,133333 | Inconclusivo | Pulso de luma 71→214→71. Há correspondências nos dois lados do quadro claro e retorno ao estado escuro. Flash localizado e compósito de um quadro são candidatos. O clareamento uniforme do quadro inteiro tem ajuste fraco. | 55,040 s · +3,33 dB |
| S072 · 1924 · 64,133333 | Inconclusivo | Mediana 230→226→143 e registro espacial insuficiente. A queda posterior não distingue microcorte e transição. | 64,050 s · +5,43 dB |
| S076 · 1990–1991 · 66,333333 | Inconclusivo | Mediana 74→143→144→201. Dois degraus de luma confirmados. Transição luminosa é candidata, sem continuidade de geometria confirmada entre os estados. | 66,320 s · +4,07 dB |
| S078 · 2017 · 67,233333 | Inconclusivo | Correlação de bordas 0,798 na entrada e 0,016 na saída. O quadro pode reter estrutura anterior com mudança de luma, seguida de outra composição. | 67,310 s · +6,34 dB |
| S082 · 2233–2234 · 74,433333 | Inconclusivo | Há geometria parcial e escala aparente na entrada e continuidade interna. A saída perde o apoio. Movimento e montagem seguem concorrentes. | 74,460 s · +7,19 dB |

Em **S056–S057**, a sequência 1651–1656 tem luma mediana **164 → 69 → 71 → 214 → 71 → 79**. O ajuste tem 92 correspondências entre 1652 e 1653, e 65 entre 1653 e 1655 com cobertura de 10,2% e diferença de luma alinhada de 0,048. A diferença 1651→1655 é 0,253 e fica sem ajuste robusto. Isso confirma que a imagem escura de S056 atravessa visualmente a interrupção de S057. Refuta a leitura de S056 e S057 como dois planos breves independentes neste teste. A identidade editorial do quadro claro segue inconclusiva. Confiança alta no retorno e média na continuidade de conteúdo.

### VIDEO_10 · Boca, tipografia e trecho rápido

**EV-0421-AF10-02.** Em `[8;8,8)`, 21 dos 23 pares internos têm ajuste com apoio de pelo menos 8% da imagem, contra 17 dos 91 pares em `[43,266667;46,333)`. Essa comparação descreve suporte de estrutura. Atribuir abertura de boca, corpo ou câmera exige observar sua região. As caixas de OCR do primeiro trecho situam o texto reconhecido entre aproximadamente 55% e 65% da altura. Sem uma cadeia de palavra ou pose identificada com consistência, a variação da caixa fica aquém de medir escala tipográfica quadro a quadro. A âncora anterior sustenta variação de boca e de legenda em trilhas próprias. O mapa de fala tem um candidato começando em 8,340 s. A correspondência de fechamento, abertura, fonema e legenda permanece **inconclusiva**. No trecho rápido, baixa continuidade espacial, oclusão e troca de enquadramento continuam explicações concorrentes. Confiança alta nas medidas e baixa na atribuição artística nova.

Uma máscara rosada no recorte nativo acima da faixa de OCR localizou o componente dominante com altura de 74 px no quadro 241 (8,033333 s), 24 px no 247 (8,233333 s), 84 px no 250 (8,333333 s), 14 px no 260 (8,666667 s) e 70 px no 263 (8,766667 s). A faixa de cor e a leitura assistiva tornam esse componente um candidato de detalhe oral fora da caixa da legenda. Ele pode trocar de identidade. O modelo chamou todas as amostras de boca aberta e deixou de separar essas mudanças. Altura do componente, formato da boca e estado fonético são observações distintas. No trecho rápido, o modelo reconheceu um marco apenas no fim e a trajetória que sugeriu fica inconclusiva. Os recortes nativos de referência são os quadros 240, 247, 249, 253, 260 e 263 para boca, e 1298, 1311, 1328, 1352, 1374 e 1389 para movimento.

### VIDEO_06 · Reconstrução em tela

**EV-0421-AF06-01.** Foram registrados os quadros 497–523 e 580–601, incluindo vizinhos. No primeiro trecho, a região clara cresce de 10,61% no quadro 504 para 25,69% no 517, em 16,800–17,233333 s, e cai a 12,49% no 523. O maior componente residual fica perto de `(0,724; 0,496)` no quadro 503 e de `(0,513; 0,448)` no quadro 514. Entre ambos há perda de registro e mudança do componente dominante. No segundo trecho, a região clara sobe de 9,38% no quadro 589 para 22,55% no 598. O componente dominante está perto de `(0,605; 0,531)` no quadro 590 e salta para `(0,223; 0,563)` no 594. O quadro 599 muda para a tela tripla e interrompe a observação. Esses pontos descrevem deslocamento do maior componente em tela, com possibilidade de troca de identidade.

O primeiro crescimento tem recuo aparente antes do fim da janela. No segundo, há redução transitória no quadro 595, seguida de novo aumento até o 598. A troca de composição no 599 interrompe a medição antes de uma redução sustentada. Registros periféricos válidos em 16/27 e 13/22 quadros permitem examinar parte do movimento relativo, com lacunas nos picos e no corte. A reação facial e a origem próxima à cabeça têm suporte das observações históricas. A localização exata do emissor, oclusão por camada, profundidade e paralaxe permanecem inconclusivas. Os ataques de 16,750 s e 19,720 s são referências de escuta, com fonte pendente. Confiança alta na área bruta e média no resíduo registrado. [Trajetória por quadro, incluindo lacunas](PHASE_04.2.1_VFX_TRAJECTORIES.md)

### VIDEO_13 · Pose, transformação e gráfico

**EV-0421-AF13-01.** Entre os quadros 150 e 173, quatro amostras de pontos estimaram escalas aparentes de 1,1059 na periferia, 1,1099 no centro, 1,1069 na faixa superior e 1,1136 na inferior. Os ajustes usam 78 a 107 correspondências e têm cobertura geométrica de 9,9% a 33,5%. A diferença de luma cai de 0,132 para cerca de 0,033–0,036 após os ajustes. Como a estimativa aparece fora do centro e é coerente entre regiões, a hipótese de ampliação confinada à legenda ou ao dinheiro perde suporte.

Na âncora histórica, a pose do personagem fica quase fixa enquanto texto e elemento monetário mudam. Nas amostras com OCR, a caixa reconhecida ocupa 26,5% da largura no quadro 150 e 16,8% no 168, enquanto a imagem apresenta ampliação no intervalo. O conteúdo reconhecido varia, então as caixas sustentam atividade da legenda e deixam aberta a escala de uma mesma palavra. A leitura assistiva dos quadros 150, 155, 162, 167, 171 e 173 recuperou a pose quase fixa, mas divergiu da âncora sobre o elemento verde. Ficam em revisão o rastreamento de articulações locais e a trajetória do dinheiro. Câmera, recorte digital e composição continuam hipóteses distintas com o mesmo resultado observável, e a pausa pode ser deliberada. O mapa técnico confirma o ataque de 6,770 s sem atribuir fonte. Confiança alta na escala de imagem, média na pose da âncora histórica e baixa em intenção, trajetória monetária e associação sonora.

As sete leituras assistivas desta rodada usaram 34 ordinais dos originais, com folhas separadas para S045, S047, S056–S057, S076, boca, trecho rápido e hold. Os quadros prioritários foram conferidos em resolução nativa para a extração e amostragem. A entrada do modelo reduziu os recortes para montar as folhas. As respostas servem de hipótese de observação. As medidas independentes e as contraprovas acima determinam o que recebeu aceite.

### Cobertura das 12 passagens e decisão desta rodada

| Passagens | Aprofundamento e lacuna restante |
| --- | --- |
| 01 · Contexto, 02 · Narrativa | Continuidade dos beats nas âncoras. Motivos de repetição e intenção de pausa continuam interpretação. A reprodução semântica integral segue em aberto. |
| 03 · Temporal, 11 · Edição | Dez microsegmentos conferidos por vizinhança, com relação S056–S057 explicitada. Classes editoriais permanecem inconclusivas. Trajetória por PTS de VIDEO_06 anexada. |
| 04 · Corpo, 05 · Facial | Pose do VIDEO_13 e boca/legenda do VIDEO_10 sustentadas pela revisão histórica. Identidade de articulações, contatos finos e lip-sync permanecem em revisão. |
| 06 · Câmera, 07 · Arte e modelagem, 08 · Luz | Escala aparente em regiões do VIDEO_13, contraste e luma dos dez segmentos do VIDEO_10 e registro periférico no VIDEO_06. Mecânica de câmera, geometria de cena, materiais e luz física seguem em aberto. |
| 09 · VFX | Medidas quadro a quadro para VIDEO_06. Emissor, camada e dissipação do mesmo efeito em revisão. No VIDEO_10, o caso de compósito luminoso pede confirmação local. |
| 10 · Som | Mixes e recortes prontos, medidas registradas antes da imagem. Escuta perceptiva, fontes, timbre, espacialidade e camadas continuam pendentes. |
| 12 · Auditoria | Checkout comparado ao remoto e 273 quadros diretamente conferidos. O comando `python -B -m unittest references.multimodal.test_pipeline references.multimodal.test_hpe` executou 31 testes em 4,107 s com `OK` e código 0, ante 31 em 5,191 s na rodada anterior. |

**Aceite parcial.** A prioridade seguinte é preencher e congelar a folha de escuta do Windows, antes de cruzar as anotações com os quadros. Em seguida, revisar os gráficos e a boca nos recortes de origem, e decidir a classe dos microsegmentos com a imagem e a escuta. As 14 referências seguintes permanecem no inventário.
