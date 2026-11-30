# Studio DNA · Evidências iniciais

Registro v1, revisão Codex em 29/11/2026. Intervalos semiabertos, em segundos da fonte. As versões SHA-256, autorizações e os apontadores aos quadros, medições e relatórios privados ficam no armazenamento autorizado. Confiança alta descreve elementos visíveis no recorte. A aplicabilidade à engine e os critérios de aceitação são propostas para protótipos.

Para os novos estudos, mantenha IDs e intervalos e registre os vínculos por dimensão e passagem no [protocolo de 12 passagens](REFERENCE_STUDY_PROTOCOL.md). As observações v1 conservam seu escopo de calibração.

| Evidência | Referência e método | Observação, confiança e limites | Aplicação proposta e critério de validação |
| --- | --- | --- | --- |
| EV-06-001 · Técnica · validada no recorte | VIDEO_06 [16,600;17,400) e [19,400;19,967), 30 FPS. Quadros consecutivos PTS, comparação com Hydrogen manual e Flash Lite 8 FPS. | Fato, alta: o avatar muda expressão e inclina a cabeça antes da expansão da nuvem branca. A ação é legível e a origem visual do efeito é consistente. A curva de rig e o início acústico exato são indeterminados. | Blender prepara controles faciais. R3F agenda antecipação, ação, emissão e dissipação em quadros determinísticos. O teste exige sequência ordenada, emissão ligada ao ponto de origem e revisão visual dos dois momentos. |
| EV-06-002 · Técnica · validada no recorte | VIDEO_06 [19,966667;21,566667), 30 FPS. FFprobe, quadros consecutivos e comparação semântica. | Fato, alta: a divisão em três painéis mostra avatar, vento e efeito visual de poeira em espaços distintos. A leitura como cadeia causal é inferência apoiada pela sequência e pela narração. Rachaduras e movimento do solo ficaram sem confirmação. | Remotion compõe três vistas com o mesmo relógio da cena e hierarquia de leitura. Em 540 × 960, revisão humana deve localizar cada ação e ordenar os três eventos. Teste de composição verifica entrada e saída nos quadros do roteiro. |
| EV-10-001 · Técnica · validada no recorte | VIDEO_10 [8,0;8,8), 24 quadros consecutivos a 30 FPS. | Fato, alta: abertura da boca e escala da legenda variam enquanto o sujeito mantém silhueta legível contra um fundo de cor distinta. Avaliação contextual favorável à legibilidade. Lip-sync e técnica de render ficam em revisão. | R3F mantém silhueta, atuação facial e luz legíveis no enquadramento. Remotion aplica a ênfase tipográfica em trilha própria. A revisão em 540 × 960 exige boca e olhos visíveis durante a ênfase, com texto fora da região facial. |
| EV-13-001 · Antipadrão · validado no recorte | VIDEO_13 [6,25;7,25), 24 quadros consecutivos a 24 FPS. | Fato, alta: gesto quase fixo por aproximadamente 1 s enquanto legenda e elemento de dinheiro mudam. Inferência, média: a falta de variação corporal reduz a percepção de atuação se o roteiro exige uma ação. A pose pode ser deliberada. Interpenetração e causa no rig seguem sem comprovação. | Em Blender e R3F, marcar pausas intencionais e testar tomadas narrativamente ativas com pouca mudança de pose. A proteção aceita o hold documentado e sinaliza, para revisão humana, um take de ação com pose quase fixa e motion concentrado em overlays. |
| EV-06-003 · Antipadrão de análise · validado no recorte | VIDEO_06 [21,566667;22,666667), FFprobe, OpenCV proxys cinza e revisão dos quadros. | Fato, alta: o corte inicial de 21,566667 s é seguido por 29 candidatos acima de 0,15 durante o deslocamento visual. Classificar cada pico como corte inflaria a segmentação. O número depende da resolução e do limiar escolhidos. | Preservar a distinção entre candidato e corte revisado no Studio DNA. O teste de revisão deve conservar a fronteira inicial e evitar cortes extras no movimento contínuo. |

[Calibração e proveniência](PHASE_04.1.2_HYBRID.md) · [Contratos do Studio DNA](STUDIO_DNA.md)

## Fase 04.2.1

Registro v1, revisão técnica em 30/11/2026. As versões, os comprovantes privados e os checkpoints permanecem associados por ID e SHA-256. A classificação validada abaixo se aplica à medição especificada. Os mecanismos de direção seguem o estado das âncoras visuais originais.

| Evidência | Passagem e dimensão | Observação e estado | Aplicação e critério |
| --- | --- | --- | --- |
| EV-0421-ALL-T01 | 03/10/12 · Integridade, PTS e duração | Fato técnico validado. Decodificação integral em VIDEO_06 `[0;121,300)`, VIDEO_10 `[0;75,633333)` e VIDEO_13 `[0;66,375)`. Os mixes têm 121,343991, 75,650612 e 66,378792 s, respectivamente. | CAP-0421-01. Conferir amostras do WAV, equivalência de canais e contagem de quadros em mapas temporais independentes. |
| EV-0421-06-T01 | 03/06/09 · Edição, composição e VFX | Fato técnico validado no controle `[14;23)`. Os seis cortes anteriores reapareceram nos PTS esperados, quadros 446, 498, 539, 574, 599 e 647. Observações visuais de EV-06-001–003 continuam delimitadas à calibração. | EX-0421-01/02 e AP-0421-01. Reproduzir reação, emissão e composição no relógio de cena em uma fixture original. Confirmar corte e movimento contínuo em quadros adjacentes. |
| EV-0421-10-T01 | 03/04/05/06/11 · Fronteiras, movimento e atuação | Fato técnico validado. Dez segmentos candidatos com duração abaixo de 100 ms em `[0;75,633333)`. Causa em revisão. Em `[8;8,8)` o controle manteve a variação de boca e tipografia já registrada em EV-10-001 dentro do mesmo segmento candidato. | EX-0421-03 e AP-0421-01. Conferir em projeção móvel o conflito entre texto e rosto e o efeito de microcortes na continuidade. |
| EV-0421-13-V01 | 04/05/09 · Atuação e composição | Fato técnico localizado. Em `[6,25;7,25)`, quadros 150–173, o maior par de diferença média na região nativa foi inferior a 2,5% da escala de luma. A distinção entre pose, texto e prop é sustentada pela revisão de EV-13-001. A intenção da pausa é inconclusiva. | AP-0421-02. Confirmar separação de trilhas em fixture com pausa intencional e tomada ativa. |
| EV-0421-ALL-A01 | 10/11 · Som, edição e sincronização | Fato técnico exploratório em toda a faixa visual dos três pilotos. Com 511 rotações de onsets por referência, VIDEO_06 e VIDEO_10 ficaram dentro ou abaixo da faixa central de coincidências. VIDEO_13 superou o percentil 95, 38/39. Fonte e causa permanecem em revisão. | AP-0421-03. Testar controles de densidade temporal e exigir pareamento de conteúdo antes de atribuir som a ação ou corte. |
| EV-0421-V01 | 01/04/05/06/09 · Contexto, atuação, composição e VFX | Comparação de visão local em 88 quadros únicos representados nas folhas de 18 inferências. Elevar o orçamento visual recuperou parte de um efeito em VIDEO_06 e texto em VIDEO_13. A tela tripla e a variação do gráfico de dinheiro seguiram omitidas. Aceite semântico em aberto. | Comparar entrada temporal e recorte localizado com as mesmas âncoras antes de adotar a visão como revisão fina. Manter PTS e modalidade rastreáveis. [Prova visual](PHASE_04.2.1_LOCAL_VISION.md) |

[Perfis agregados, matriz e candidatos do piloto](PHASE_04.2.1_PILOT_REPORT.md)

## Revisão de aceite semântico

| Evidência | Passagem e dimensão | Estado e aplicação |
| --- | --- | --- |
| EV-0421-S06-01 / S06-02 | 04/05/09 · Preparação e expansão luminosa | Aumento da área quase branca confirmado nos quadros centrais dos dois gestos. As âncoras históricas sustentam a relação entre reação e efeito. Centro de emissão, dissipação precisa e fonte acústica em revisão. EX-0421-01. |
| EV-0421-S06-03 / S06-04 | 03/06/07/09/11 · Composição e continuidade | A leitura das divisões de imagem confirma três faixas e a fronteira de saída. O pico fotométrico no movimento seguinte excede a saída e refuta a regra de contar picos como cortes na âncora. EX-0421-02 e AP-0421-01. |
| EV-0421-S10-01 / S10-02 | 04/05/06/08/09/11 · Boca, texto e movimento | Variação de boca e legenda tem aceite histórico. Medidas novas confirmam alterações de imagem e deixam em aberto o lip-sync e a atribuição de câmera ou atuação na janela rápida. EX-0421-03, CAP-0421-02. |
| EV-0421-S10-M | 03/08/09/11 · Microsegmentos | Retorno fotométrico confirmado em S045, S047 e S057. As classes editoriais continuam abertas. Os sete demais segmentos exigem revisão de continuidade e composição. AP-0421-01. |
| EV-0421-S13-01 | 04/05/06/09/11 · Hold e escala | Mudança de escala aparente confirmada com registro espacial entre quadros. Pose quase fixa e mudança de texto e dinheiro permanecem sustentadas pela âncora histórica. Intenção e mecanismo de câmera inconclusivos. AP-0421-02, CAP-0421-02. |
| EV-0421-SA06 / SA10 / SA13 | 10/11 · Áudio por PTS | Ataques do WAV integral medidos separadamente de imagem. Fonte, sincronismo perceptivo e interpretação musical inconclusivos até escuta local. AP-0421-03. |

[PTS, recortes, confiança e estados](PHASE_04.2.1_SEMANTIC_ACCEPTANCE.md) · [Fixtures de aceite](STUDIO_DNA_ACCEPTANCE_FIXTURES.md)

## Audio-first · Evidência complementar

| Evidência | Passagem e dimensão | Estado e aplicação |
| --- | --- | --- |
| EV-0421-AF06-01 | 04/05/06/09 · Alteração clara em tela | Crescimento e recuo aparente no primeiro trecho, crescimento até próximo da troca no segundo. As coordenadas descrevem o componente dominante de cada quadro. Emissor, identidade física, camada, paralaxe e dissipação permanecem em revisão. Confiança alta na área bruta. EX-0421-01. [Trajetória por quadro](PHASE_04.2.1_VFX_TRAJECTORIES.md) |
| EV-0421-AF10-01 | 03/08/09/11 · Microsegmentos | Os dez foram comparados antes, durante e depois. O estado escuro de S056 mantém continuidade através da interrupção clara de S057. Três retornos claros confirmados, com classe editorial ainda inconclusiva. AP-0421-01. |
| EV-0421-AF10-02 | 04/05/06/11 · Boca, câmera e tipografia | A primeira janela preserva mais suporte espacial que a segunda. O contraste entre regiões, o histórico de boca e o OCR orientam o recorte. Faltam evidências de fonema, articulação e mecânica de câmera. EX-0421-03, CAP-0421-02. |
| EV-0421-AF13-01 | 04/05/06/09/11 · Hold e escala por regiões | Escala aparente de 1,106–1,114 em quatro seleções espaciais. A hipótese de ampliação restrita ao gráfico perde suporte. Mecanismo de câmera, trajetória do dinheiro e intenção da pausa inconclusivos. AP-0421-02, CAP-0421-02. |
| EV-0421-AFA-01 | 10/11 · Preparação da escuta | Três WAVs verificados e oito recortes PCM validados antes da imagem. As subidas de RMS, incluindo 55,040 s para S056/S057, são observações técnicas confirmadas. Escuta perceptiva e fontes pendentes. AP-0421-03. |

[Revisão audio-first](PHASE_04.2.1_SEMANTIC_ACCEPTANCE.md#segunda-revisão--audio-first)
