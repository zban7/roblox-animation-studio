---
name: nocodehack-roblox
description: Adaptar histórias e assets do NoCodeHack Roblox Engine para o Roblox Animation Studio. Use para stories, rigs R6, locomoção, atuação, câmeras, props ou comparação com o motor original.
---

# NoCodeHack no Codex

Leia o AGENTS.md e a fase atual antes de escolher um caminho. Consulte a skill de origem em skills/roblox-engine/SKILL.md para o conhecimento técnico. Trabalhe a partir do checkout versionado e preserve a pasta skills/roblox-engine/engine/ durante a migração.

- Para roteiros, use FORMATS.md, WRITER_GUIDE.md, DIRECTING.md e short.schema.md dentro do motor original. Resolva visual e identidade no elenco global, encenação no elenco da cena, atuação em beats e montagem em shots. Use o linter Python original em uma validação comparativa autorizada.
- Para R6, leia rig.py, poses.py, acting.py e faces.py. Preserve os pivôs do quadril, ombro e cabeça, as dimensões, a direção relativa à câmera, as expressões e os materiais de origem.
- Para movimento, consulte locomotion.py, que resolve apoio de calcanhar e ponta, início e parada plantados e altura do quadril. Para interação, consulte interact.py, grab.py, affordances.py e release.py. Compare contato e continuidade nos pontos em que a posse muda.
- Para tomadas, consulte camera.py e l1_cam.py. Verifique visibilidade de rosto, enquadramento e continuidade entre cortes. Use os relatórios da baseline quando disponíveis.
- Para biblioteca e FX, consulte library/manifest, assets/kenney, VFX e os avisos de licença em assets/. Mantenha origem e autorização das fontes externas. Para o áudio, consulte tools/sound_mix.py e a biblioteca CC0.
- Prepare GLB no Blender e execute animações pelo quadro do Remotion. Preserve escala e base do GLB. Para dados autorais legados use a conversão de studs e eixos da engine TypeScript.
- Para prévia e testes da engine, use npm run dev, npm run typecheck e npm test. Para inspecionar uma história legada use npm run plan -- caminho/story.json. Verifique a cobertura do adaptador no relatório da fase.
