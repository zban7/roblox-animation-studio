---
name: blender-environment
description: Preparar cenários e props modulares do STUDIO no Blender e validar a entrega em Three.js. Use para escala, pivôs, sockets, materiais, iluminação, catálogo e exportação GLB.
---

# Cenários do STUDIO no Blender

Comece pela shot list, pelas dimensões do personagem e pelos contatos exigidos na ação. Use a [bíblia visual](../../../knowledge/VISUAL_BIBLE.md) e as [configurações de render](../../../knowledge/RENDER_CONFIGURATION.md). Confira origem e licença dos módulos. Defina escala, eixo de avanço, altura do piso, zonas de atuação, pivôs, apoios, sockets e colisores simples. Mantenha os props manipuláveis independentes do cenário para que a engine possa resolver a mudança de posse.

Use o [exportador existente](../../../studio/tools/export_assets.py) como referência para GLBs com eixo Y-up e arquivos separados por asset. Entregue GLBs e um manifesto com nomes estáveis, versão, hashes, dimensões, licenças, materiais, apoios e sockets. Carregue os assets em Three.js e confira unidade, eixo e encaixes em poses assimétricas. Valide o apoio no piso e a independência do prop. Confira a mudança de posse e a trajetória de soltura caso a ação inclua esses eventos. No [controle do LobbyProof](../../../references/analysis/INT-LOBBY-01.md), use a pega em f128 para verificar a leitura do contato.

Revise um plano aberto e um close para verificar rosto, objeto, sombras e legibilidade no formato vertical. Compare os perfis de preview e final. Registre draw calls, triângulos, dimensões de texturas, tempo da primeira imagem e tempo por quadro em trechos comparáveis. Declare lacunas de validação quando um perfil ou contato ainda estiver pendente.
