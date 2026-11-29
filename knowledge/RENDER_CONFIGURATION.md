# Fase 03.1 — Configuração de render

| Composição | Dimensões | FPS | Uso |
| --- | --- | --- | --- |
| `LobbyProof` | 1080 × 1920 | 24 | Comparação com a referência da Fase 03. `npm run render` e `npm run still` conservam esse perfil. |
| `LobbyPreview` | 540 × 960 | 30 | Revisão rápida com JPEG, CRF 23 e mapa de sombras 1024². |
| `LobbyFinal` | 1080 × 1920 | 30 | Entrega com intermediários PNG, CRF 16 e mapa de sombras 2048². |

Os perfis 30 FPS usam H.264/AAC e Rec.709 na exportação. O canvas continua em sRGB, com iluminação e materiais avaliados pelo pipeline linear do Three.js e tone mapping ACES do R3F. ThreeCanvas ativa antialiasing. Os perfis usam PCF explícito, frustum de sombras ajustado à cena e as mesmas posições de câmera e luz. O perfil de 24 FPS conserva a configuração de cor de codificação anterior.

Cortes, expressões, legendas e cues são convertidos para o quadro de 30 FPS mais próximo. O primeiro corte fica no quadro 104 e o segundo no 161. A pega e o cue de áudio coincidem no 160. Os perfis Preview e Final têm a mesma timeline de 300 quadros. Os clips GLB são amostrados no tempo exato do frame, o que produz poses intermediárias a 30 FPS.

`useGLTF` mantém geometria, materiais e texturas em cache por URL no processo do navegador. Cada instância clona a hierarquia e mantém seu próprio mixer. A barreira de carregamento do ThreeCanvas precede a captura. Workers independentes podem carregar o mesmo GLB novamente. Os GLBs e WAVs permanecem no diretório público do bundle. Ao alterar um asset, use uma URL revisionada para versões simultâneas ou reabra a prévia e faça novo bundle. O cache de bundle do Remotion é distinto do cache GLB.

## Comandos portáveis

Use Node 24.22.3 conforme `.node-version`. Na nuvem, execute a partir do checkout. No Windows com RTX 5060 e Ryzen 7 5700X, instale o driver NVIDIA e disponibilize Node, Blender, FFmpeg e ffprobe no PATH. Confirme as versões com `node -v`, `blender -v`, `ffmpeg -version` e `ffprobe -version`. O passo Blender só é necessário para regenerar modelos. O passo de áudio usa Node e FFmpeg e funciona sem Bash. Mantenha Blender e FFmpeg anteriores lado a lado e selecione a versão pelo PATH para comparar. O validador também aceita caminhos absolutos nas variáveis `FFMPEG` e `FFPROBE`.

```sh
npm ci
npm run typecheck
npm test
npm run dev
npm run assets:models
npm run assets:audio
npm run render:preview -- --is-production=false
npm run render:final -- --is-production=false
npm run media:check -- studio/out/lobby-final.mp4 LobbyFinal
```

No Windows, comece com ANGLE e dois workers, inspecione o backend no navegador e confirme uso de GPU durante o render. O indicador em `chrome://gpu` do navegador escolhido ajuda a distinguir WebGL acelerado de SwiftShader. Aumente a concorrência após comparar tempo e pico de memória em dois intervalos idênticos. O backend WebGL e o encoder H.264 são decisões separadas. Esses passos ficam por executar no hardware Windows indicado.

```powershell
npm run render:final -- --gl=angle --concurrency=2 --frames=158-165 --is-production=false
npm run media:check -- studio/out/lobby-final.mp4 LobbyFinal 158-165
```

Na nuvem testada, o download do navegador padrão do Remotion retornou 403 e não há GPU visível. Use o Chromium já instalado com SwiftShader. Um intervalo inclusivo de quadros mantém o estado global da composição. Para renderizar um plano, copie o intervalo da timeline. A tomada 2 a 30 FPS tem quadros 104–160.

```sh
npm run render:preview -- --browser-executable=/usr/bin/chromium --gl=swangle --concurrency=2 --frames=18-29 --is-production=false
npm run media:check -- studio/out/lobby-preview.mp4 LobbyPreview 18-29
npm run render:final -- --browser-executable=/usr/bin/chromium --gl=swangle --concurrency=2 --frames=158-165 --is-production=false
npm run media:check -- studio/out/lobby-final.mp4 LobbyFinal 158-165
npx remotion render studio/src/index.ts LobbyFinal studio/out/phase31/stills --frames=0,56,131,228 --image-format=png --browser-executable=/usr/bin/chromium --gl=swangle --concurrency=2 --is-production=false
```

Os scripts escrevem em caminhos fixos dentro de `studio/out`. Para manter um render anterior, use o CLI com um caminho de saída diferente. Em caso de falha, capture o log com `--log=verbose`, verifique arquivos locais, browser e backend, e tente um frame próximo do erro. Reduza a concorrência para 1 quando houver pressão de RAM/VRAM. Em timeout de asset, confirme o bundle e a URL pública antes de alterar `--timeout`. Gere o mesmo intervalo após resolver a causa, mantendo composição e FPS.

O validador conta quadros, confere FPS, dimensão e duração, exige uma faixa de áudio e decodifica áudio e vídeo integralmente com FFmpeg. Ele informa o pico de áudio e os metadados. Para diagnóstico de mixagem, use EBU R128 e confira o alinhamento de eventos. Normalização de entrega deve ser aplicada a um arquivo de saída novo e validada antes de substituir a mixagem.

```sh
ffmpeg -hide_banner -i studio/out/lobby-final.mp4 -vn -af ebur128=peak=true -f null -
```

## Evidências de execução

- A baseline MP4 conserva SHA-256 `c979e7b020aa8224c09d8ca47662ffafb4aac1bb0f9795f6058150693c02e810`. Quatro PNGs de `LobbyProof` (0, 45, 105 e 182) coincidiram byte a byte em duas execuções. Contra os mesmos quadros decodificados do H.264 da Fase 03, SSIM foi 0,9940, 0,9933, 0,9911 e 0,9908. A comparação H.264/PNG inclui efeitos da codificação.
- A inspeção lado a lado cobriu cena inicial, caminhada, reação e pega. Legendas, cores, expressão e posicionamento permaneceram legíveis. Há variação no contorno das sombras e variação esperada de amostragem a 30 FPS. A imagem tem linhas por momento e colunas na ordem MP4 da Fase 03, `LobbyProof` atual, Preview 30 e Final 30. [Comparação visual](../quality/phase-03.1/render-comparison.jpg)
- Recorte Preview (quadros 18–29) confirmou 540 × 960, 12 quadros a 30 FPS e duração de contêiner de 0,405 s. Recorte Final (158–165) confirmou 1080 × 1920, 8 quadros a 30 FPS e 0,277 s. Ambos decodificaram em H.264/yuv420p/BT.709 com AAC estéreo 48 kHz. Picos de −8,9 e −15,4 dBFS.
- Benchmark indicativo na nuvem com 2 vCPUs, Chromium 156, concorrência 2 e SwiftShader. Os quatro PNGs por perfil de 30 FPS levaram 18,2 s na prévia e 28,4 s no final, incluindo inicialização e bundle em cache. Os recortes MP4 levaram 39,3 s e 79,5 s respectivamente. Os recortes têm conteúdo e número de quadros diferentes e passaram por carga concorrente, então os tempos não isolam o custo da resolução. O benchmark de GPU fica pendente no host Windows.

[Configuração de ThreeCanvas](https://www.remotion.dev/docs/three-canvas) · [Opções de render](https://www.remotion.dev/docs/cli/render) · [Backend Chromium](https://www.remotion.dev/docs/chromium-flags)
