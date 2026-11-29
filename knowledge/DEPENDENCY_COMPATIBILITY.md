# Fase 03.1 — Compatibilidade de dependências

O lockfile usa versões exatas. `npm ci` instalou 303 pacotes nesta máquina. `npm ls --all` aceitou os peers. `npm audit --json` retornou zero avisos nas cinco severidades para 352 entradas resolvidas no grafo do lock. A auditoria cobre o ecossistema npm e a base de avisos consultada nesta execução. Houve um aviso npm sobre o postinstall não aprovado do esbuild. O pacote binário da plataforma permitiu compilar e montar os bundles verificados. [Registro npm](https://registry.npmjs.org/)

| Biblioteca | Instalada | Estável no registry | Decisão |
| --- | --- | --- | --- |
| Three.js | 0.182.0 | 0.187.0 | Candidato r187 isolado. O r182 segue travado enquanto o ganho não for demonstrado. |
| React Three Fiber | 9.8.2 | 9.8.2 | React `>=19 <19.4` e Three `>=0.156`. Peers mobile opcionais. O release corrige vazamento de portais e remoção com render por demanda. As APIs alpha WebGPU ficam fora do perfil atual. [Release R3F](https://github.com/pmndrs/react-three-fiber/releases/tag/v9.8.2) |
| Drei | 10.7.9 | 10.7.9 | React/DOM 19, R3F 9 e Three `>=0.159`. O Three 0.170.0 fica no ramo isolado de `stats-gl`. O release corrige SoftShadows e AccumulativeShadows, que são caminhos diferentes do PCF usado na prova. [Release Drei](https://github.com/pmndrs/drei/releases/tag/v10.7.9) |
| React / React DOM | 19.2.0 | 19.3.1 | Peers abrangem a série 19.3. O release 19.3.1 consultado corrige o transporte RSC. A composição atual é cliente e continua na versão que passou os renders. [Release React](https://github.com/facebook/react/releases/tag/v19.3.1) |
| Remotion / Media / CLI / Three | 4.0.547 | 4.0.547 | Manter sincronizados. `@remotion/three` exige Remotion 4.0.547, permite R3F ≥8 e Three ≥0.137. O release atual já inclui a correção de configuração de duração em Sequence. [Release Remotion](https://github.com/remotion-dev/remotion/releases/tag/v4.0.547) |
| TypeScript | 5.9.3 | 7.0.2 | Versão 7 usa compilador nativo. Avaliar diagnóstico e migração de tooling em conjunto. A compilação atual é pequena e não limita o render. [TypeScript 7](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/) |
| Zod | 4.6.7 | 4.6.7 | Usar o schema atual para planos e saída ffprobe. |

## Bibliotecas candidatas

Todas constavam no registry oficial. Os pacotes Remotion seguem o release 4.0.547, inclusive quando a licença do pacote referencia o texto de licença do Remotion. A adoção depende de um caso de uso mensurável. [Licenciamento do Remotion](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md)

| Candidata | Versão e licença | Compatibilidade e decisão |
| --- | --- | --- |
| `@react-three/postprocessing` | 3.2.2, MIT | Peers React 19, Three ≥0.156, R3F ≥9.7 e `postprocessing ^6.36`. Reservar para teste de AO ou bloom WebGL com pass explícito, checagem de MSAA, cor e tempo por frame. |
| `@remotion/effects` | 4.0.547, licença Remotion | Adequado a efeitos de composição. Correções recentes se concentram em precisão WebGPU. Planejar teste de captura antes de depender de um passe GPU. |
| `@remotion/captions` | 4.0.547, MIT | Útil ao montar legendas de transcrições temporizadas. A prova já tem intervalos e texto. |
| `@remotion/transitions` | 4.0.547, licença Remotion | Peers React/DOM ≥16.8. Aplicável quando a edição tiver transições com sobreposição e áudio. O corte seco atual é parte da referência. |
| `@remotion/media-utils` | 4.0.547, MIT | Peers React/DOM ≥16.8. Avaliar quando houver análise de mídia no browser. FFprobe e `@remotion/media` cobrem os caminhos atuais. |
| `@remotion/motion-blur` | 4.0.547, MIT | Peers React ≥16.8. A amostragem extra custa tempo. Avaliar nos planos rápidos e comparar com exposição ou desfoque de câmera no render 3D. |
| `@remotion/noise` | 4.0.547, MIT | Útil para ruído procedural com semente e coordenadas absolutas. A câmera atual interpola curvas sem ruído. |
| `@gltf-transform/core` e `@gltf-transform/functions` | 4.5.1, MIT | Processamento offline. Medir simplificação, deduplicação e compressão com um asset representativo antes de adicionar. Os dois GLBs da prova somados têm cerca de 167 KiB. |
| `three-mesh-bvh` | 0.10.0, MIT | Aceita Three ≥0.159. O grafo de Drei já inclui a versão indireta 0.8.3. Declarar versão direta somente ao incluir consultas explícitas de proximidade ou raycasts frequentes. |
| `@react-three/rapier` | 2.2.0, MIT | Peers React 19, R3F ≥9.0.4 na série 9, Three ≥0.159 e WASM separado. A pega é um vínculo animado. Para impactos futuros, primeiro provar seek determinístico e passo de simulação fixo. |

Alternativas sem dependências novas incluem `SkeletonUtils.clone/retargetClip`, `CCDIKSolver` e blend de ações do AnimationMixer, além de FFmpeg para nível, decode e sincronismo. Qualquer comparação de qualidade deve avaliar o mesmo plano, assets, cor e trajetória.
