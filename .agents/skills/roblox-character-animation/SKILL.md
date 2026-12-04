---
name: roblox-character-animation
description: Preparar e validar animação R6 do STUDIO. Use para poses, locomoção, atuação, contatos com props e amostragem determinística em Three.js.
---

# Animação R6 do STUDIO

Siga o [padrão de animação](../../../knowledge/ANIMATION_STANDARD.md) e o [sampler existente](../../../studio/src/animation.ts). Comece do rig, dos beats, das âncoras de fala, das poses e dos apoios do set. Autore clips R6 no Blender com hierarquia, pivôs, raiz, membros e marcadores semânticos. Organize a atuação em antecipação, acento e recuperação. Revise a leitura de silhueta e a cadência em velocidade real.

Entregue GLBs, tracks e eventos de contato e expressão em um relógio comum. Em Three.js, avalie raiz e pose, correção de contato, cabeça e rosto, props e câmera nessa ordem. Calcule a transformação inicial do prop no espaço mundial na troca de posse. Aplique o offset local da pega em relação ao socket e resolva a trajetória após a soltura pelo tempo da cena. Valide que o mesmo quadro produz a mesma pose por seek direto, após um salto e em renders particionados.

Use f18, f34, f50 e f65 como amostras de apoio. Confirme a pega em f128 e a continuidade através do corte em f129 do [LobbyProof](../../../references/analysis/INT-LOBBY-01.md). Para ações novas, revise o quadro anterior, o do evento e o seguinte. Registre deriva do pé, salto de posição e erro angular do prop com os limites aprovados para o plano. O padrão oferece limites iniciais de 2 cm, 1 cm e 2° para os controles aplicáveis. Documente exceções de direção e verifique os contatos em mais de um ângulo quando a interação depender deles.
