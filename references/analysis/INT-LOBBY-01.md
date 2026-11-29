# INT-LOBBY-01 — LobbyProof

Controle interno de autoria e divulgação registradas na [Fase 03](../../knowledge/PHASE_03_REPORT.md), com recursos licenciados descritos no relatório. A [mídia](../../quality/phase-03/lobby-proof.mp4), a [timeline](INT-LOBBY-01.timeline.json) e as [métricas de todos os quadros](INT-LOBBY-01.frames.csv) identificam o mesmo render. Sem métricas públicas verificadas. O áudio contém cues da prova e o alemão aparece na legenda.

## Cobertura

240 quadros decodificados e inspecionados sequencialmente em 12 folhas de 20, com miniaturas de 169 × 300 px. Recortes ampliados em 18, 34, 50 e 65 para apoios, 85/86 para a troca de rosto, 128/129 para a pega e 152/239 para a expressão e as margens. A análise da faixa foi por amplitude e EBU R128 no WAV completo, com conferência dos cues no código. A escuta perceptiva ficou pendente. O arquivo apresenta 239 intervalos uniformes de 3.750 ticks na base 1/90.000.

## Planos e transições

| Plano | Frames e tempo | Observação no vídeo | Verificação na engine |
| --- | --- | --- | --- |
| S01 | 0–82 · 0,000–3,458 s | Parece mais estático durante o primeiro meio segundo. Os blocos dos membros se alternam na marcha, com destaque nas passadas 18, 34, 50 e 65. Dos 67 aos 82 o corpo para e a câmera continua. A entrada do texto em 82 antecede a mudança de ângulo. | R6 rígido no GLB com `walk_planted` e câmera em deslocamento suavizado. O vídeo 2D permite avaliar legibilidade dos apoios, mas medir deslizamento em metros requer o rig e o piso. |
| S02 | 83–128 · 3,458–5,375 s | Corte seco: balcão e pacote entram na imagem com o rosto maior. Sorriso vira boca reta e sobrancelha inclinada em 86. A cabeça abaixa, o braço se estende e sua extremidade se aproxima da caixa. A mesa clara compete com o contorno da legenda nesse plano. | Decal sem interpolação em 86, pitch/yaw autorados no Blender. FOV constante e translação. A traseira do pacote coincide com a mão na imagem; a posse lógica começa em 128. |
| S03 | 129–239 · 5,375–10,000 s | Corte seco para o outro ângulo antes da elevação ficar clara. Pacote emerge do balcão por volta de 133–136. Em 152 sorriso e legenda aparecem juntos. Depois de 184 há pouca variação no braço e o rosto desliza para a direita no quadro. Em 239 parcialmente se recortam o cabelo e a silhueta. | O socket entrega posição mundial; a caixa conserva rotação de mundo. O movimento de cabeça e a câmera seguem no último plano. O sorriso sustentado de olhos fechados pertence ao decal de alegria. |

O classificador de diferença de cinza marcou 83 e 129, com 0,207009 e 0,223700. O maior valor fora desses cortes foi 0,020923, em 67. Nenhum par igual na miniatura de cinza. O plano final contém pose sustentada e movimento de câmera. A inspeção não identificou rampas de velocidade, crash zoom, freeze, shake, flash, partículas, memes ou foco seletivo nessa prova. Os FOVs de 39°, 42° e 43° são valores confirmados no [plano fonte](../../studio/src/demo.ts), recuperáveis porque o render é interno. Para referências externas, variação de perspectiva e parallax sustentam hipóteses de movimento, com grau de confiança em vez de lente exata.

## Atuação, luz e cena

Os tons quentes de pele, balcão e caixa se separam do ambiente predominantemente petróleo. O piso e a parede formam planos amplos, com painéis, filete dourado e vasos indicando escala. Logo no 0 há uma grande sombra em primeiro plano, mas sua origem fica fora do enquadramento. Em 85/86 e 152/239 a sombra do cabelo deixa recorte perceptível no rosto. Em 128/129 a textura clara da fita distingue a caixa da mão, mas as faces amarelas se aproximam em valor. O [exportador](../../studio/tools/export_assets.py) confirma bevel, PBR, fonte dos kits e curvas de cabeça e braço; [Proof](../../studio/src/Proof.tsx) confirma luz hemisférica, chave quente, recorte frio e sombras PCF. Reflexos de ambiente e AO dedicado não estão no caminho de render do plano.

A alternância de membros e a chegada com parada fazem o corpo parecer intencional em S01. S02 combina orientação de cabeça, troca de expressão e alcance em tempos diferentes. S03 repete o decal por 88 quadros, cerca de 3,67 s, sem piscada independente visível ou movimento labial. A prova cobre uma caminhada, uma parada e uma interação com objeto. Corrida, turnos entre atores, espera expressiva, entrega e soltura requerem fixtures próprias.

## Sincronismo e estrutura

| Referência | Medição | Leitura |
| --- | --- | --- |
| f18/34/50/65 | Cues em 0,750 / 1,417 / 2,083 / 2,708 s; atividade começa até 0,1 ms depois | Cada passo marca a cadência. O frame e o apoio visível são a base para calibrar o plantado. |
| f82 → f83 → f86 | Pergunta em 3,417 s; pacote em 3,458 s; decal e cue em 3,583 s; onset em 3,585 s | Texto antecede a pista por 41,7 ms. O conhecimento do público antecede a reação do personagem. |
| f128 → f129 | Posse e cue programados em 5,333 s; corte em 5,375 s; onset em 5,383 s | Áudio audível cruza o corte: +49,3 ms do contato programado e +7,6 ms do corte. O resíduo inclui o ataque do sample e o limiar. |
| f152 → final | Legenda e sorriso em 6,333 s; legenda termina em 9,333 s | A recompensa visual chega 1,000 s após a posse. Do último cue até o fim são cerca de 4,47 s abaixo de −45 dBFS. |

O AAC estéreo mede −12,1 LUFS integrados, 17,1 LU de LRA, −4,64 dBFS de pico de amostra e −4,6 dBTP. O limiar de atividade é −45 dBFS com janelas de silêncio de pelo menos 80 ms. As medidas descrevem uma prova curta e esparsa. As duas frases são cartelas de diálogo, sem gravação correspondente no plano. Não há velocidade de fala, ênfase ou transcrição de palavras a medir.

No primeiro segundo há entrada na caminhada e um passo, sem objetivo declarado. Aos 3 s, o personagem já parou perto da borda e a premissa ainda é indeterminada. Aos 5 s, o objeto está visível e a mão se aproxima dele. Aos 10 s, a ação está resolvida e o estado final difere do inicial. O pequeno descompasso entre o que vemos e o que o personagem percebe oferece ironia dramática. O material demonstra uma pergunta e uma resolução, sem obstáculo, escalada, twist ou loop editorial identificados. Isso descreve a estrutura, sem inferir desempenho de retenção.
