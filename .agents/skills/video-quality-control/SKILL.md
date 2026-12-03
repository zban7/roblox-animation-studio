---
name: video-quality-control
description: Validar renders, cenas e episódios do STUDIO pela integridade da mídia, pelo relógio de quadros e pela rubrica perceptiva. Use em aceite de renders ou episódios, auditoria de regressões e comunicação de bloqueios de entrega.
---

# Controle de qualidade audiovisual do STUDIO

Determine o alvo antes de aplicar limites: fixture, prova, prévia, final ou episódio. Consulte o [perfil de render](../../../knowledge/RENDER_CONFIGURATION.md) e a [rubrica](../../../knowledge/QUALITY_FRAMEWORK.md). Use os critérios de episódio apenas quando o entregável for um episódio.

## Integridade técnica

Identifique a versão, o perfil, o hash e as dependências relevantes. Confira streams, duração, resolução, cadência e áudio com ffprobe e valide a decodificação integral no FFmpeg. Compare os PTS com o relógio de quadros do perfil e procure lacunas, duplicações e diferenças nos extremos dos intervalos. Preserve os intermediários e as medições necessárias para reproduzir divergências. Se houver uma prova equivalente já aprovada, cite o recibo e confira seus vínculos antes de decidir se precisa repetir a execução.

## Aceite perceptivo

Revise o material com os gates aplicáveis de legibilidade, atuação, enquadramento, continuidade, legenda, sincronismo e mix. Registre cada problema por quadro, PTS ou trecho. Use casos negativos para distinguir corte de pulso, movimento de câmera de recorte editorial e alinhamento de legenda de lip-sync. Preserve abstenções quando a oclusão, a amostragem ou a voz impedir um julgamento.

Em provas cegas, preserve o parecer antes de abrir a chave. Mantenha métricas automáticas e decisões humanas rastreáveis. Calcule a nota final quando as dimensões obrigatórias estiverem avaliadas. Registre aprovações, reprovações, bloqueios, critérios inaplicáveis com justificativa e a próxima ação verificável.
