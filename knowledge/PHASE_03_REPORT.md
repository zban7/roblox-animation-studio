# Fase 03 — Fundação da nova engine

Base `9315bc2`, branch `studio-development`. A baseline audiovisual da Fase 02 continua pendente por limitações da execução do Blender na nuvem. O trabalho desta fase usou Blender 4.3.2 somente para autoria e exportação GLB. A auditoria e o renderizador legados ficaram preservados. [Relatório da Fase 02](BASELINE_REPORT.md)

## Recorte implementado

| Área | Entrega |
| --- | --- |
| Contrato legado | Validação Zod, plano v1, resolução do elenco global/local, FPS da história e da cena, conversão de studs e eixo, arredondamento em empates para o par, ordenação estável dos beats e das tomadas, diagnósticos dos campos extra de beats e shots. O plano conserva os dados brutos para extensões. |
| Assets | Registro GLB validado, material PBR e texturas embutidas, carregamento assíncrono com Drei e a barreira de Suspense de ThreeCanvas. Instâncias R6 clonam a hierarquia e compartilham geometria e materiais carregados do cache. |
| R6 e atuação | `rig.make` e o resolvedor original `walk_planted` geram o rig rígido e os canais de caminhada no Blender. O GLB exporta os pivôs e três decals originais. O exportador acrescenta animação de cabeça e alcance do braço para este recorte. |
| Interação | A posição inicial do pacote coincide com o ponto de contato no quadro 128. Até o contato, fica no balcão. A partir dele, acompanha o ponto de pega do braço. |
| Montagem | `LobbyProof` usa ThreeCanvas, câmera em movimento com cortes nos quadros 83 e 129, luz com sombras e legendas em alemão. Passos, percepção e pega são cues Remotion. |
| Skills | 14 skills oficiais do Remotion instaladas para Codex no commit registrado em `skills-lock.json`. A adaptação NoCodeHack em `.agents/skills/nocodehack-roblox/` referencia os guias e algoritmos originais. |

O Blender exporta os assets como Y-up em metros. O adaptador para os dados do roteiro converte `(x, y, z) → (x, z, -y) × 0,5`. Os GLBs já usam a base de destino. No Three.js o sampler avalia os canais GLB em `frame / fps` com ações pausadas e atualização de delta zero. As expressões, tomadas, legendas e cues têm índices absolutos. A demonstração usa um plano de direção próprio. A ligação entre um plano adaptado e o renderizador depende de bindings de elenco, cenário e atuação ainda em aberto.

O cenário do saguão foi montado no Blender com geometria própria e modelos Kenney CC0 do `furniture-kit` já versionados. A personagem exportada usa o R6 embutido de NoCodeHack, com cabelo e decals gerados pelo motor. Os três WAVs derivam de efeitos Kenney CC0 já versionados. [Catálogo](../skills/roblox-engine/engine/assets/kenney/catalog.md) · [Licenças de áudio](../skills/roblox-engine/engine/assets/sfx/LICENSES.md) · [Licença do motor](../LICENSE)

## Ambiente e reprodução

Node 24.22.3, npm 11.19.1, TypeScript 5.9.3, React e React DOM 19.2.0, Three.js 0.182.0, React Three Fiber 9.8.2, Drei 10.7.9, Remotion, CLI, Media e Three 4.0.547, Zod 4.6.7, Python 3.12.14 e FFmpeg 7.1.5. O npm resolveu os peers com a linha React 19 e a versão única do Remotion. Um `npm ci` em diretório limpo instalou 303 pacotes em 26 s. O npm 11 avisou sobre o postinstall do esbuild. A compilação e o bundle Remotion funcionaram com a configuração atual. O Three.js 0.170.0 aparece apenas como dependência isolada de `stats-gl`, que integra a árvore de Drei. A aplicação usa Three.js 0.182.0. `registry.npmjs.org/-/ping` retornou HTTP 200 e o GitHub respondeu à leitura do ref remoto. A rede restringe alguns domínios de documentação, então foram consultados os repositórios oficiais correspondentes quando disponíveis.

```sh
npm ci
npm run typecheck
npm test
npm run plan -- skills/roblox-engine/engine/stories/fmt_skit/story.json
npm run dev
npm run assets  # regeneração opcional com Blender e FFmpeg
mkdir -p studio/out
npm run still -- studio/out/notice.png --frame=105 --is-production=false
npm run render -- --is-production=false
ffprobe -v error -count_frames -show_streams -show_format studio/out/lobby-proof.mp4
ffmpeg -v error -i studio/out/lobby-proof.mp4 -f null -
```

O Chromium padrão do Remotion falhou por DNS no downloader. A tentativa HTTPS pelo proxy confirmou HTTP 403 para `remotion.media`. Nesta instância, passe `--browser-executable=/usr/bin/chromium --gl=swangle` ao still e ao render. A verificação usou Chromium 156.0.8078.79 e ANGLE/SwiftShader.

Referências oficiais consultadas [TypeScript](https://github.com/microsoft/TypeScript) · [React](https://github.com/facebook/react) · [Three.js](https://threejs.org/docs/) · [R3F](https://github.com/pmndrs/react-three-fiber) · [Drei](https://github.com/pmndrs/drei) · [ThreeCanvas](https://www.remotion.dev/docs/three-canvas) · [Skills Remotion](https://www.remotion.dev/docs/agents/skills) · [Zod](https://github.com/colinhacks/zod) · [Blender glTF](https://github.com/KhronosGroup/glTF-Blender-IO)

## Verificação

- TypeScript sem erros. Passaram os quatro testes de adaptação de `fmt_skit`, importação dos 12 `story.json` versionados, limites da timeline e carga GLB com poses por seek. `fmt_skit` produziu 1 cena, 24 FPS e 336 quadros. O teste Node carrega geometria, hierarquia e trilhas com GLTFLoader. O navegador exercita os GLBs originais com texturas.
- O Studio iniciou na porta 3010, compilou em 17,6 s e respondeu HTTP 200. O tempo inclui concorrência com outras verificações desta fase.
- A exportação autoral usou 2 threads. No trecho de caminhada principal, o algoritmo original registrou início no quadro 18 e fim da parada plantada no 67, passada efetiva de 24,01° e amplitude vertical de 0,031 m.
- Um still de teste no quadro 105 confirmou carregamento WebGL e leitura de decal, sombras, pacote e legenda. A inspeção motivou abrir os closes e suavizar contornos de sombra. Uma sequência isolada cobriu os quadros 0, 45, 105, 128, 182 e 239. O PNG do quadro 128 foi byte a byte idêntico a uma captura direta em outro processo (SHA-256 `f962b7f746135c6828958db19507a9ac0158781c31b04f4473878a5aae9e7577`). Um ajuste posterior no primeiro e no último plano manteve o segundo plano, que contém o quadro 128.

## Demonstração renderizada

O [MP4 de referência](../quality/phase-03/lobby-proof.mp4) tem 5.624.072 bytes e SHA-256 `c979e7b020aa8224c09d8ca47662ffafb4aac1bb0f9795f6058150693c02e810`. O ffprobe confirmou H.264, 1080 × 1920, 24 FPS e 240 quadros em 10,000 s. A faixa AAC tem dois canais a 48 kHz e duração de 10,005 s. O FFmpeg decodificou a mídia completa sem erros. A detecção de atividade registrou quatro passos e dois efeitos nas janelas esperadas. O pico medido foi −4,6 dBFS.

A inspeção de 12 quadros extraídos do MP4 confirmou a leitura da caminhada, reação, contato com o pacote, poses após a pega, sombras, cortes e legendas. Os closes têm sombras de contato marcadas e recorte lateral da silhueta no fim do último plano. Esta inspeção cobre a prova técnica e deixa a revisão editorial de um episódio para outra etapa.

Tempo de ponta a ponta de 9 min 24,9 s, cerca de 2,35 s por quadro incluindo bundle e codificação. A referência usa 2 vCPUs, concorrência 2 e renderização WebGL por software com `--gl=swangle`. Use o mesmo navegador, parâmetros e resolução para comparar desempenho.

## Pendências

- Fechar a baseline audiovisual legada e comparar contatos dos pés, acting, enquadramento, tempo por quadro e composição de áudio em histórias equivalentes.
- Expandir o adaptador para execução de poses, movimentação geral, props legados, câmeras automáticas, VFX, múltiplos atores e variantes de cena. A importação dos 12 exemplos cobre o contrato inicial. A execução das regras legadas preservadas nos dados fica para bindings futuros.
- A interação inicial cobre um único ponto de pega e translada o objeto em espaço de mundo. Entrega, soltura, orientação do objeto, colisões, rigs skinned importados e direção musical ficam para extensões.
- Revisar atuação e sincronização com vozes em alemão em uma composição de produção. A prova técnica tem legendas e efeitos sonoros.
