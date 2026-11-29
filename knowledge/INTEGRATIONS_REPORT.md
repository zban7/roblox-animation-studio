# Fase 03.2 — Integrações profissionais

Base `cd7b683bee0443f0d37289fe30eb012482c82174`, branch `studio-development`. A fase mantém as versões validadas do renderer, o motor NoCodeHack e os perfis da Fase 03.1. Acrescenta apenas o SDK oficial do ElevenLabs ao lockfile, o fluxo de áudio offline para Remotion e a configuração MCP.

| Integração | Estado verificado | Próxima autorização ou configuração |
| --- | --- | --- |
| ElevenLabs via conector Codex | Consulta gratuita de catálogo retornou 20 vozes em alemão. | Nenhuma para a consulta já executada. |
| MCP hospedado ElevenLabs | HTTPS e rota OAuth verificados. O servidor respondeu 401 ao handshake sem sessão. A entrada está versionada. | Concluir OAuth no cliente que for usar a entrada direta. |
| ElevenLabs SDK no Node | Contratos oficiais testados com HTTP simulado e FFmpeg real, incluindo transcrição Scribe, narração, diálogo, efeitos, limites, headers e cache. Estimativa funciona offline. | Injetar `ELEVENLABS_API_KEY` no ambiente seguro para os testes de leitura da API. Aprovar separadamente a cotação de qualquer geração ou transcrição paga. |
| Remotion e FFmpeg | `AudioReview` renderizou 12 quadros a 30 FPS, 540 × 960, com AAC estéreo a 48 kHz e legenda usando um tom sintético local. FFmpeg decodificou o arquivo. O PNG 105 de `LobbyProof` repetiu byte a byte a Fase 03.1. | Integrar as âncoras a ações específicas quando houver um roteiro para produção. |
| Blender MCP | Sessão stdio oficial e addon em loopback funcionaram temporariamente no Cloud. Houve inspeção, edição, material, rig, keyframes, GLB e captura visual. Os processos foram encerrados. | Habilitar o perfil no cliente que compartilhe o host do Blender, quando necessário. Validar Windows/RTX no host local. |

`npm ci` instalou 304 pacotes. `npm ls --all`, TypeScript, cinco testes da engine e dois testes de integração passaram. `npm audit` retornou zero vulnerabilidades. O teste local não consumiu créditos e não produziu episódio. A baseline audiovisual original do NoCodeHack continua pendente nos termos da Fase 02. Nenhum áudio de referência ou artefato privado de cache foi versionado.

[Integração ElevenLabs](ELEVENLABS_INTEGRATION.md) · [Integração Blender MCP](BLENDER_MCP_INTEGRATION.md) · [Fase 03.1](TOOLCHAIN_REPORT.md)
