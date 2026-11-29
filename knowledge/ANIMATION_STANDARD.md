# Padrão de animação

Em INT-LOBBY-01 f12–67 a caminhada combina pernas alternadas, braços em contrafase e parada reconhecível. Em f85–128, troca de rosto, inclinação e alcance têm curvas distintas. Em f152–239 a expressão sustentada e o braço quase imóvel expõem a falta de microatuação. A inspeção 2D confirma leitura e ordem, enquanto duração exata das curvas e posição de contato vêm do [exportador Blender](../studio/tools/export_assets.py) e do [sampler](../studio/src/animation.ts). [Evidência](../references/analysis/INT-LOBBY-01.md)

| Prioridade | Clips e canais reutilizáveis | Autoria e execução |
| --- | --- | --- |
| P0 | Começar, andar, parar, girar | Autore no Blender poses de contato, baixo, passagem e alto em um R6 de referência. Exporte curva de raiz e marcadores pé/lado/fase. Avalie apoio no mundo e root motion em Three.js. Reuse o resolvedor `walk_planted` como referência numérica. |
| P0 | Alcançar, pegar, sustentar, entregar, soltar | Autore extremos de alcance e follow-through no Blender. Em Three.js resolva sockets completos em espaço mundial, preserve offset local no contato e aplique mudança de dono por evento. Após soltar, avalie trajetória e apoio por tempo de cena. |
| P0 | Idle neutro, atento e tenso; glance; piscada; reação curta | Autore deslocamento de peso, cabeça e pausa em canais distintos. Camada de olhar com yaw/pitch limitados e semente de piscada por personagem e cena. Reuse parâmetros de `lookat.py` como dados iniciais e valide pontos de vista. |
| P1 | Escuta, fala curta, gesto de ênfase, recuo, alívio, apontar, ombros | Registre pose de antecipação, acento, recuperação e lado do gesto. Use os acentos de fala e o objetivo do olhar como entradas. Adote famílias de rosto estáveis por personagem e preserve ação da cabeça durante troca de decal. |
| P1 | Corrida, parada brusca, freada, salto, tropeço | Reduza apoio, aumente fase aérea e inclinação da raiz; varie spacing por aceleração. Priorize leitura do chão, silhueta em extremos e desaceleração. |
| P2 | Ação em dupla, sincronismo de grupos, acessórios secundários | Coordenar líder, seguidor e pausas em tracks. Use curvas locais e simulação pré-compilada quando necessário. |

## Contrato de atuação

1. Defina em Blender hierarquia, pivôs por peça R6, escala, eixo, deformação permitida e ponto de contato por pé ou mão. Trave o modelo de prova em poses assimétricas. Mantenha clips com identificador, período, loop, canal de raiz, canais de membros e marcadores semânticos. Inspecione a importação GLB em que a cena final é avaliada.
2. Na compilação, fixe ordem de avaliação: caminho e raiz, pose principal e blend, correção de apoios e alcance, cabeça e rosto, props, câmera. Dê propriedade por canal e resolva sobreposições por janela e peso. Use uma matriz/quaternion mundial para a transição de posse. O render de um quadro deve funcionar por seek direto. Use `frame / fps` na avaliação e semente fixa para variação.
3. Em gestos, experimente 2–5 frames a 30 FPS de antecipação e 3–8 de recuperação. Caminhada preserva spacing do ciclo no piso e desaceleração da raiz. Um braço pode chegar ao extremo depois da cabeça e ceder ao peso na volta. Ajuste após ver a pose em silhueta e em velocidade real. Use movimentos residuais menores que o acento principal.
4. No contato, compare trajetória lateral e altura do pé durante o plantado, volume cruzado e diferença antes/depois. Como critérios de fixture propostos, use deriva do apoio até 2 cm, salto de posição de prop até 1 cm e erro angular até 2° quando a pega exigir continuidade, com provas em ângulos diferentes. Documente exceções de direção. Teste `n−1,n,n+1`, frames aleatórios, render em duas partes, salto de tempo e fronteiras a 24/30 FPS.
5. Para dois atores, anote quem conduz, quem reage e qual informação cada um possui. Planeje estímulo, olhar, gesto e recuperação separadamente. Revise o rosto de quem fala e de quem recebe com um plano aberto que prove continuidade espacial.
