---
name: sound-design
description: Planejar, sincronizar e validar o áudio do STUDIO. Use para spotting, voz, música, ambiência, efeitos, stems, continuidade no corte e medições do master.
---

# Som e sincronismo do STUDIO

Use o [padrão de som](../../../knowledge/SOUND_DESIGN_STANDARD.md) e o [plano de áudio](../../../studio/src/audio-plan.ts). Comece da timeline versionada, dos marcadores de imagem e das fontes autorizadas. Catalogue separadamente voz, música, ambiência e efeitos com origem, licença, hash e versão. Prepare stems WAV PCM a 48 kHz no fluxo local. Ao entregar voz gravada ao plano de áudio, informe o hash do WAV, o quadro inicial, a duração e o alinhamento de palavras em segundos relativos ao clip. Vincule as ações ao índice de palavra do alinhamento correspondente.

Ancore cada cue no relógio da cena por quadro e, quando houver voz, pelo intervalo da palavra ou da frase. Registre o disparo programado, o onset medido, o canal, o limiar e os offsets editoriais. Confirme a fonte pela escuta. Se o mix impedir a atribuição, registre a incerteza. No [controle LobbyProof](../../../references/analysis/INT-LOBBY-01.md), a pega foi programada em f128, o corte ocorreu em f129 e o onset foi medido em 5,383 s. Preserve as três referências na análise.

Ajuste voz, ambiência, música e efeitos preservando pausas e caudas intencionais. Revise inteligibilidade, continuidade nos cortes, LUFS integrados e pico verdadeiro no arquivo entregue. Use as metas do perfil aprovado. Entregue stems, mapa de cues, mix e medições, com desvios de sincronismo e exceções de mix registrados.
