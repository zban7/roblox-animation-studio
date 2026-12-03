---
name: cinematic-camera
description: Projetar e validar tomadas de câmera do STUDIO em Three.js e React Three Fiber. Use para enquadramento, trajetória, FOV, eixo, oclusão e continuidade de câmera por quadro.
---

# Câmera cinematográfica do STUDIO

Use o [padrão de cinematografia](../../../knowledge/CINEMATOGRAPHY_STANDARD.md) e o [roteiro de produção](../../../knowledge/PRODUCTION_ROADMAP.md). Comece da shot list, das poses por quadro, dos olhos, objetos obrigatórios e geometria do set. Preserve ID, intervalo semiaberto, alvo e intenção dos planos.

Modele posição, alvo, orientação, FOV e interpolação separadamente. Escolha o movimento conforme o que precisa ficar visível. Preserve horizonte, direção e eixo, com exceção documentada quando for intencional. Em uma referência, investigue paralaxe e revelação de áreas encobertas antes de atribuir deslocamento 3D. Escala aparente também pode vir de variação de FOV ou recorte editorial.

Projete rostos, olhos e props obrigatórios em todos os quadros da tomada. Avalie margens conforme a área segura do formato e revise oclusão com a geometria da cena. Confirme nas imagens as fronteiras, os extremos da trajetória e o último quadro, onde uma deriva pode escapar das amostras intermediárias. Use os controles já aceitos quando o escopo for equivalente. Preserve casos que não permitem separar mecanismos.

Entregue tracks de câmera verificáveis por seek, os alertas com quadro e sujeito, e as exceções de direção. Qualifique uma trajetória como aceita somente depois de verificar o enquadramento e a continuidade no material renderizado correspondente.
