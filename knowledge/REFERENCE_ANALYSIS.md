# Análise audiovisual da Fase 04

A amostra disponível tem **zero referências externas** e **um controle interno**. O LobbyProof permite medir o que o Studio já faz e revelar lacunas verificáveis. Recorrência entre produtores, convenções de formato e relação com audiência estão em aberto. Veja a [ficha do LobbyProof](../references/analysis/INT-LOBBY-01.md), a [timeline](../references/analysis/INT-LOBBY-01.timeline.json), os [240 quadros em CSV](../references/analysis/INT-LOBBY-01.frames.csv) e o [inventário](../references/INVENTORY.csv).

| Técnica no controle | Evidência | Interpretação testável |
| --- | --- | --- |
| Preparação da pergunta antes da pista | INT-LOBBY-01 f82–86 · 3,417–3,583 s | Testar uma abertura original em que a pergunta antecede uma pista legível e a reação tem tempo próprio. |
| Corte em torno do contato | INT-LOBBY-01 f127–136 · 5,292–5,667 s | Separar aproximação, contato e elevação. Testar a troca de câmera antes e depois da pega para ver qual preserva a leitura do gesto. |
| Mudança emocional em camadas | INT-LOBBY-01 f85–101 e f151–167 | O decal muda em um quadro e a cabeça continua em curva. Testar um pequeno atraso entre olhos, cabeça, expressão e braço. |
| Custo de sustentar um plano | INT-LOBBY-01 f184–239 · 7,667–10,000 s | A câmera segue, com pouca mudança de pose e sem novo cue. Testar encurtamento ou uma reação secundária motivada pela ação. |

## Procedimento comparativo

1. Atribua um ID por versão e confirme o escopo da autorização. Congele o hash do insumo. Meça mídias por versão, sobretudo se houver reedição ou taxa variável.
2. Decodifique todos os frames. Use os candidatos automáticos para ordenar a revisão. Faça uma passagem contínua, distribua os quadros sem lacunas em folhas sequenciais e amplie movimentos, oclusões, cortes, transições e eventos de áudio. Registre os intervalos realmente vistos por método e resolução.
3. Registre limites de plano pelo PTS de apresentação. Anote ação primária e secundária, posição e pose relativa, rosto, escala, eixo, câmera, luz, espaço, overlays e som. Cruze cada observação com o frame inicial e final, incluindo vizinhos dos cortes.
4. Faça uma revisão do áudio completo com fones, em velocidade original e em trechos repetidos. Compare transientes, fala, trilha e ambiência. Havendo autorização e ferramenta local adequada, alinhe palavras e frases e revise manualmente nomes, pausas e fronteiras. Use a assinatura acústica e a imagem para marcar eventos e meça seus resíduos com sinal.
5. Monte uma matriz por técnica com colunas por ID. Use `presente`, `ausente no trecho revisado`, `indeterminado` ou `não revisado`. Documente casos contrários e preserve o denominador. Compare quantas obras independentes exibem a técnica e em que função narrativa. Técnicas específicas de uma obra ficam vinculadas ao ID.
6. Em cada registro técnico use `observado` para imagem/áudio, `medido` para ferramenta, `confirmado em fonte` quando código ou projeto comprovarem a hipótese e `hipótese` quando o mecanismo for indistinguível no produto final. Para a hipótese, registre indícios, alternativas e confiança. Prioridade de desenvolvimento e efeito de retenção são avaliações independentes.

Os padrões de produção ligados abaixo são propostas da engine para validar. Os parâmetros iniciais vêm da comparação interna e de metas de projeto. A matriz de obras permanece vazia até receber mídia externa autorizada. [Animação](ANIMATION_STANDARD.md) · [Visual](VISUAL_BIBLE.md) · [Câmera](CINEMATOGRAPHY_STANDARD.md) · [Edição](EDITING_STANDARD.md) · [Som](SOUND_DESIGN_STANDARD.md) · [História](STORYTELLING_STANDARD.md)
