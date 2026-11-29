# Bíblia visual

O controle INT-LOBBY-01 usa fundo petróleo, pele quente, bancada alaranjada e fita clara. As massas de cor separam personagem, espaço e objeto com geometria simples. Em f128, a mão e o papelão têm valores próximos e a fita ajuda a recuperar a silhueta do objeto. Em f85–86 e f239, a sombra do cabelo corta o rosto. Para cenários novos, avalie visibilidade de olhos e objeto antes de aumentar detalhe. [Evidência e autoria](../references/analysis/INT-LOBBY-01.md)

## Autoria e exportação

- Faça o bloco inicial em escala de mundo compatível com a engine. Defina um personagem de escala conhecida, piso em altura documentada, centro de base para objetos, sockets para apoios e pegas e colisores simples. O adaptador legado usa 0,5 m/stud e base Y-up no Three.js. Inspecione GLB exportado e o eixo de avanço em uma posição assimétrica.
- Separe zonas de atuação, fundo e primeiro plano. Em vertical, preserve caminho, cara e prop dentro do enquadramento pretendido. Repetição modular dá escala com poucos recursos. Um acento claro ou quente pode destacar a pista. Revise o quadro também em escala de celular e em cinza para detectar conflito de valor.
- Comece com materiais PBR simples, bevel onde a luz deve desenhar contorno, repetição por instâncias e até uma família de texturas por conjunto. Use espaço sRGB para cor e linear para mapas de roughness/normal/metalness. Identifique transparência e incidência de sombra no catálogo. Adote atlas, LOD ou texturas comprimidas após medir memória e perda visual no preview.
- Exporte GLB com nomes estáveis e metadados em `extras` ou manifesto pareado. O contrato de catálogo proposto contém versão, hash, licença, dimensões, base, colisores, apoios, sockets, variantes e materiais compartilháveis. Confirme unidade, pivô, animações, cor e semântica de contato carregando o arquivo no Three.js.

## Luz e revisão

Comece com chave que modele a face, preenchimento suficiente para ler a expressão e contraluz quando a silhueta se fundir com o fundo. Limite a área do mapa de sombras à atuação e teste primeiro a 540 × 960. Compare em 1080 × 1920 a sombra de contato, serrilhado no rosto e reflexos. Teste AO de contato autorado, mapa de ambiente e rugosidade por material em mudanças isoladas. Controle exposição e mapeamento tonal por cenário. Use quadros com pele iluminada e contra a luz para medir ganho de legibilidade, e registre tempo por quadro antes de habilitar efeitos por padrão.

Aprovação de um set exige vista geral e close com personagem, objeto em contato, legibilidade nas zonas de atuação e comparação dos dois perfis. Registre ao menos draw calls, triângulos, dimensões de textura, tempo da primeira imagem e tempo por quadro em trechos comparáveis. Use o custo da primeira fixture do projeto como orçamento inicial. [Exportador](../studio/tools/export_assets.py) · [Configuração de render](RENDER_CONFIGURATION.md)
