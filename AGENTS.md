# Instruções do projeto

## Arquitetura obrigatória

O NoCodeHack Roblox Engine é a fundação inicial da nossa engine. Preserve o motor original em `skills/roblox-engine/engine/` como baseline de comparação. Mantenha o checkout de referência, seus exemplos, seus validadores e os avisos de licença disponíveis durante a migração.

- **Blender** prepara cenários, personagens, objetos, materiais, rigs e assets 3D. O Blender também executa a baseline legada para comparação.
- **Three.js e React Three Fiber** são o motor principal de animação, atuação, movimentação, interação, iluminação, câmeras e renderização 3D.
- **Remotion e @remotion/three** compõem e renderizam os episódios finais, incluindo edição, cortes, efeitos, legendas, memes e áudio.
- **Codex** apoia direção criativa, programação, automação e supervisão de qualidade.
- **ElevenLabs** gera narração e vozes em alemão. **FFmpeg e ffprobe** processam e validam mídia.

Migre em etapas com critérios de aceite. Reaproveite algoritmos, estruturas de dados, animações, assets licenciados, validações e conhecimento de direção. Preserve a semântica de histórias existentes ou registre explicitamente qualquer mudança aprovada. Use o motor original como referência de comportamento, com metas próprias de qualidade visual, velocidade de produção, reutilização, consistência e escala.

A etapa atual é de estabilização da baseline original. Acompanhe os resultados no [relatório da baseline](knowledge/BASELINE_REPORT.md). A implementação da migração começa após estabelecer e registrar uma baseline audiovisual funcional. Consulte a [decisão arquitetural e o plano de migração](docs/architecture-migration.md) para o recorte da baseline, as responsabilidades e os critérios de passagem.
