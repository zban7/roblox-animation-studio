---
name: remotion-editing
description: Compor e validar a montagem do STUDIO no Remotion. Use para cortes, transições, efeitos 2D, legendas, áudio preparado, preview e master.
---

# Montagem do STUDIO no Remotion

Use o [padrão de edição](../../../knowledge/EDITING_STANDARD.md), o [avaliador de timeline](../../../studio/src/timeline.ts) e a [configuração de render](../../../knowledge/RENDER_CONFIGURATION.md). Receba shot list, tracks, cues, legendas, áudio preparado e versões dos assets. Use um relógio de composição e intervalos semiabertos. Preserve PTS e taxa da fonte na análise. Converta a partir da mesma origem para o perfil de produção e confira colisões por arredondamento. Para voz gravada, reutilize o [componente de áudio e legendas](../../../studio/src/RecordedAudio.tsx) com os WAVs e alinhamentos já preparados. Revise o início inclusivo e o fim exclusivo das frases no FPS da composição.

Associe cada corte ou transição à sua função narrativa. Revise o quadro anterior, o da fronteira e o seguinte, com atenção a pose, direção, silhueta e objeto. Compare a fronteira visual com o cue programado e o onset medido. Quando a fala atravessar o corte, diferencie frase em andamento de início de frase. Preserve a relação observada como evidência editorial com escopo explícito.

Use Remotion para composição e efeitos de tela e R3F para eventos que dependem de profundidade ou oclusão. Confira a ordem das camadas, a área segura, a leitura da legenda e a ação encoberta. Valide seek e reprodução por trechos, com atenção a eventos simultâneos. Entregue timeline, preview, master e relatório de fronteiras, sincronismo e exceções do perfil.
