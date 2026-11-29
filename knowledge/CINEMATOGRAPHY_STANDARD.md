# Padrão de cinematografia

No controle, f82/83 muda o ângulo para aproximar rosto e prop e f128/129 abre para mostrar a elevação. O deslocamento suave do último plano aproxima o rosto da borda direita em f239. Os FOVs fonte são 39°, 42° e 43° verticais, com posição interpolada por `3t²−2t³` e alvo fixo. São parâmetros do LobbyProof. [Plano fonte](../studio/src/demo.ts) · [Evidência](../references/analysis/INT-LOBBY-01.md)

## Leitura de um plano final

Marque escala aparente (geral, médio, close, extremo), altura, sujeito, direção da ação, entrada e saída de quadro e oclusores. Use pares próximos e fundo em duas profundidades. Movimento relativo de camadas e revelação de regiões encobertas favorecem a hipótese de deslocamento 3D. Escala uniforme e aumento de recorte em todo o quadro favorecem zoom de edição; variação de FOV 3D com posição fixa pode produzir sinal semelhante. Diferencie foco aparente de leve perda de resolução ou blur global. Relate uma faixa e confiança somente quando houver calibração. Compare aceleração por distâncias relativas entre quadros antes, no meio e no fim do movimento.

## Biblioteca proposta

| Preset | Controles | Caso e impedimento |
| --- | --- | --- |
| Estático, geral, médio, close, detalhe | sujeito, ocupação da tela, altura, yaw, FOV vertical | Use geral para geografia, médio para contato, close para reação e detalhe para prova do objeto. Teste armação e legibilidade no menor tamanho de saída. |
| Dolly e tracking | posição/alvo por tempo, eixo, duração, easing, horizonte, distância mínima | Aproxime na descoberta ou acompanhe deslocamento. Aplique teste de oclusão e verifique parallax do fundo. |
| Orbit e POV | ângulo inicial/final, raio, altura, alvo, limites de enquadramento e eixo | Use orbit para revelar relação espacial. POV registra origem, sujeito e continuidade de olhar. Preserve direção, com exceção anotada quando cruzar o eixo. |
| Zoom 3D por lente e punch-in | FOV inicial/final ou escala/crop 2D, ponto de origem, janela e curva | Use FOV para variação de lente na câmera e crop para ênfase editorial. Crash zoom é uma janela curta com recuperação; teste 4–8 frames como ponto de partida, observando nitidez e bordas. |
| Dutch, shake e foco | roll, envelope, seed, amplitude em graus ou pixels, plano focal, abertura aparente | Faça tilt/DOF 3D quando relação espacial importar. Use shake de câmera para parallax e shake de tela para ênfase na composição. Teste baixa amplitude e recuperação suficiente para ler o rosto. |

Parametrize cada tomada com `id`, início/fim em frames, sujeitos obrigatórios, alvo, intenção e critérios de continuidade. Comece usando a área central de 80% como guia para olhos e objeto obrigatório; adapte às máscaras de interface da plataforma e declare close com recorte intencional. Projete olhos, rosto e prop por frame, teste oclusão no mundo e revise mosaico nas margens e nos cortes. Use o alerta de rosto da baseline como referência de regressão e não pontue planos sem ver a imagem. [Câmera legada](../skills/roblox-engine/engine/camera.py) · [Baseline de visibilidade](BASELINE_REPORT.md)
