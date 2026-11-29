# Fase 03.3 — Consolidação da infraestrutura

Branch `studio-development`, base `c8d651ccddae65a5445ea8fe2671e291c7c111c7`, descendente de `ac51929a3c6a98f45de8611a92740595f01fba91`. O checkout montado estava na branch `work`. A fase usou um checkout separado da branch remota. Foram consultados o AGENTS.md, o plano de migração e os relatórios das Fases 02, 03, 03.1 e 03.2. [Estado do projeto](PROJECT_STATUS.md)

## Toolchain e recuperação

| Componente | Versões verificadas no Cloud |
| --- | --- |
| Ambiente base | Linux x86-64 com bibliotecas Debian 13, Python 3.12.14, uv 0.13.9 e Chromium 156.0.8078.79 |
| Autoria e mídia | Blender 4.3.2, Xvfb Debian 21.1.16-1.3+deb13u4, MCP for Blender 2.4.0 com addon do wheel, FFmpeg e ffprobe 7.1.5 |
| Runtime e engine | Node.js 24.22.3, npm 11.19.1, TypeScript 5.9.3, React e React DOM 19.2.0, Three.js r182, R3F 9.8.2, Drei 10.7.9, Remotion 4.0.547 e SDK ElevenLabs 2.80.0 |
| Skills | 14 diretórios Remotion iguais ao snapshot oficial `a3f4098a2afd0e13f6a6f8c8760e275f75457ea9`. Metadados da skill NoCodeHack e da skill de inicialização verificados junto com os guias de origem do NoCodeHack. |

O bootstrap usou primeiro os binários disponíveis na imagem. A recuperação alternativa foi exercitada com `--portable --mcp --check` em checkout e cache descartáveis vazios. Foram restaurados os artefatos verificados pelo manifesto, 304 pacotes npm e 30 pacotes Python do MCP. A recuperação levou cerca de 84 s. Um segundo checkout limpo reaproveitou os downloads e o cache npm em modo offline em cerca de 31 s. A execução seguinte reutilizou `node_modules` em cerca de 4 s. Com o artefato Xvfb retirado temporariamente do cache descartável, o bootstrap principal concluiu e o diagnóstico separado apontou a falta. O npm listou um aviso de postinstall do esbuild, com compilação e bundle funcionais. A fase manteve os lockfiles e as versões. [Setup para aprovação e instruções de recuperação](ENVIRONMENT_PERSISTENCE.md)

## Testes e regressões

- TypeScript compilou com `tsc --noEmit`. Passaram os cinco testes da engine, incluindo importação de 12 histórias de fixture, geometria e trilhas GLB via Three.js e limites da timeline. Os três testes de integração passaram, incluindo cache, timestamps, FFmpeg, proteção de custo e sanitização do erro de autenticação.
- O Blender abriu em batch, confirmou NumPy e disponibilizou o exportador glTF. O smoke test MCP criou material, rig e animação, exportou GLB 2.0 e capturou um viewport PNG 640 × 640, conferido visualmente. Um cliente stdio confirmou o protocolo 2025-11-25, escuta exclusiva em `127.0.0.1` e encerramento do listener por SIGTERM. `npm run assets` regenerou os dois GLBs e três WAVs sem o MCP. Cenário e WAVs coincidiram byte a byte. O GLB do personagem conservou o JSON e passou nos testes de carga e animação, com diferença no payload binário. Os binários versionados foram preservados. O exportador produziu GLB sem compressão Draco, conforme o fluxo atual.
- Um único quadro de controle foi renderizado, `LobbyProof` 105, PNG 1080 × 1920, Chromium do sistema e SwiftShader. A inspeção confirmou personagem, pacote, textura e legenda carregados. O SHA-256 do PNG foi `6dd9ae3cbdeac97fd9953fe745242a742bd6493e0cadb7ced19633d66dbee997`. Comparado com o quadro 105 decodificado do H.264 publicado, em YUV 4:2:0, o SSIM global foi 0,990442. A comparação inclui diferenças de codificação.
- O MP4 versionado de `LobbyProof` manteve o SHA-256 `c979e7b020aa8224c09d8ca47662ffafb4aac1bb0f9795f6058150693c02e810`. FFmpeg e ffprobe validaram a decodificação, 240 quadros a 24 FPS e áudio AAC estéreo a 48 kHz. A baseline audiovisual do motor legado fica com o estado já registrado. [Relatório da Fase 02](BASELINE_REPORT.md)

## ElevenLabs

O segredo HTTP está configurado para `api.elevenlabs.io`. O Node sem proxy falhou na resolução de rede. Com o proxy do ambiente, o SDK 2.80.0 chegou à API via HTTPS. `quota`, `voices workspace`, `voices library` e `usage 7` retornaram HTTP 400 com `api_key_id_used_as_api_key`. O CLI passou a distinguir esse erro sem reproduzir a resposta do provedor. Autenticação, vozes do workspace e limites seguem pendentes até que o valor seguro seja corrigido no Vault. O catálogo consultado pelo conector na fase anterior tem autenticação independente.

A demonstração planejada usa Multilingual v2 com uma voz alemã autorizada no workspace e o endpoint de narração com timestamps. O texto é “Heute gibt es eine Überraschung. Bist du bereit?” O estimador offline contou 48 caracteres e estimou 48 créditos a 1 crédito por caractere. A tarifa é provisória e depende da conta e da voz selecionada. O pipeline prepararia WAV PCM a 48 kHz e alinhamento por palavra. Nenhuma chamada paga foi feita. [Integração ElevenLabs](ELEVENLABS_INTEGRATION.md)

## Pendências classificadas

| Classe | Pendência |
| --- | --- |
| Bloqueante para análise da Fase 04 | Receber os vídeos autorizados e registrar as permissões no [inventário](../references/INVENTORY.csv). A estrutura começa sem amostras ou conclusões. |
| Bloqueante para validação da conta ElevenLabs | Vincular o segredo da chave no Vault e repetir as consultas gratuitas do SDK. |
| Não bloqueante | Aprovar e publicar a configuração padrão do Cloud, depois confirmar o setup em nova instância e a permanência do cache. Os testes desta fase usaram checkouts isolados na imagem disponível. |
| Não bloqueante para a Fase 04 | Equivalência audiovisual da baseline legada. |
| Opcional | Benchmark Windows/RTX, download do navegador oficial do Remotion e OAuth do MCP hospedado, conforme o fluxo escolhido. |
| Opcional | Executar a demonstração paga de narração após confirmar a tarifa e obter aprovação. |

O AGENTS.md agora exige revisão, testes, documentação, commit, publicação em `studio-development` e conferência do hash remoto. O [README das referências](../references/README.md) descreve como registrar dados técnicos, autorização e evidências para a Fase 04.
