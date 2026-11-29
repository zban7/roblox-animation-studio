# Arquitetura e migração da engine audiovisual

**Estado da decisão** — arquitetura aprovada. Auditoria inicial concluída. Baseline audiovisual pendente.

## Arquitetura de destino

O fluxo parte dos assets preparados no Blender e de histórias com beats e planos. O motor Three.js avalia a cena em um quadro explícito, e React Three Fiber monta a cena 3D. Remotion, com `@remotion/three`, controla o quadro da composição e entrega o episódio final. O Codex dirige, programa, automatiza e supervisiona a qualidade ao longo do fluxo. ElevenLabs gera diálogo e narração em alemão. FFmpeg e ffprobe tratam e inspecionam os arquivos de mídia.

Blender é a ferramenta de autoria 3D. Os episódios finais são compostos e renderizados pelo pipeline Three.js/R3F/Remotion. A renderização Blender do NoCodeHack permanece disponível como referência de comparação durante a transição.

| Fronteira | Responsabilidade |
| --- | --- |
| Autoria e catálogo | GLB/glTF para geometria, materiais PBR, rigs e clips reutilizáveis. Metadados versionados para unidades, pivôs, colisores, apoios, pontos de pega e licença. |
| Compilação da história | Resolver elenco, IDs, defaults, cenas, beats e dependências em um plano versionado, com diagnósticos, tracks, eventos, cortes e sementes. |
| Motor de cena | Avaliar movimento, atuação, interações, câmeras, iluminação e VFX de espaço 3D por quadro. R3F apresenta o estado calculado. |
| Composição audiovisual | Remotion controla tempos, cortes, montagem, efeitos de tela, legendas, memes, áudio, cards, freeze e split. Um corte 3D tem seu plano calculado na engine e sua posição editorial resolvida na composição. |
| Voz e entrega | Gerar e armazenar mídia `de-DE` fora do render, com perfil de voz por personagem, versão do modelo, duração medida e identidade do clipe. FFmpeg processa mídia e verifica loudness, picos, codecs e sincronismo. |

## Auditoria do NoCodeHack 1.16.0

Referência inspecionada: `eb053344781fdfb97284d41c5232dba9d19a8a85`. Os caminhos abaixo são relativos a [engine](../skills/roblox-engine/engine/).

| Sistema | Evidência e comportamento | Estratégia de reaproveitamento |
| --- | --- | --- |
| Contrato e orquestração | `story.py` faz lint, mescla visual de elenco com overrides das cenas, resolve família de rosto e expande `story.json` em `short.json`. `build.py` é o orquestrador acoplado a bpy. `short.schema.md` descreve os campos. | Manter entrada compatível e o linter Python como referência inicial. Capturar expansão, precedência, defaults e diagnósticos em fixtures. Separar compilação de avaliação; migrar partes à medida que forem cobertas. |
| Cenários e props | `sets.py`, `rooms.py`, `staging.py`, `affordances.py` e `assets.py` resolvem presets, decoração, apoios e obstáculos. Kenney já é GLB, com escala por kit, pivô no centro da base e alturas de apoio derivadas da geometria. | Carregar GLB existentes diretamente; preservar escala, pivô e semântica de apoio. Preparar assets novos no Blender. Versionar semântica de cenário junto ao catálogo e testar contato com superfícies. |
| Rigs, clips e atuação | `rig.py`, `poses.py`, `faces.py`, `outfits.py` e `accessories.py` definem o visual modular R6. `anims.py` converte rotações, retargeta e ajusta grounding. `acting.py` injeta reações e estabiliza famílias de expressão. `lookat.py` limita e suaviza o olhar. | Reusar hierarquia, pivôs, curvas e tabelas de pose compatíveis; usar tracks GLB quando a origem permitir. Portar seleção de poses, expressões, olhar e blends com testes de continuidade e consistência entre cenas. |
| Locomoção e espaço | `build.py:plan_path` e `locomotion.py` combinam planejamento, curvas, passos plantados, giros e poses de sentar/levantar. `space.py` e `interact.py` consultam volumes, BVH, penetração e folgas. | Portar cálculos por função com entradas numéricas e comparar caminhos, trajetórias e tempos. Trocar consultas bpy por consultas geométricas do runtime mantendo margens e exceções explícitas. |
| Interação e ação | `interact.py` resolve alcance e contato; `grab.py` define posse, entrega e ancoragem; `release.py` e `build.py` calculam arcos e soltura. `fight.py`, `vfx.py`, `creatures.py`, `beasts.py` e `dragon.py` adicionam atuação de ação, efeitos e criaturas. | Reusar eventos, janelas e regras de autoria e separar tracks de pose, dono do prop e cues audiovisuais. Começar com uma interação simples; migrar ação elaborada e criaturas depois da paridade básica. |
| Câmeras, luz e imagem | `camera.py` é gramática de planos, ranking de candidatos, enquadramento, raycasts, oclusão e continuidade de cortes. `look.py` define looks, contraste de mood, iluminação e operações do renderizador Blender. | Portar gramática, métricas e scoring; substituir projeção e queries geométricas. Recriar looks com materiais PBR, exposição e iluminação controladas. Usar referências próprias de direção de arte além das demonstrações antigas. |
| Áudio e edição | `tools/sound_mix.py` deriva cues a partir de beats e relatórios retimados, mistura música/FX e mede loudness. `tools/overlays.py` contém timing dos elementos ASS, freeze e split. `tools/voices.py` faz cache e normaliza voz, mas regrava o roteiro. | Reusar extração de eventos, convenções de timing e material licenciado. Migrar apresentação para Remotion. Gerar voz alemã e alinhamento em artefatos derivados; separar narração de fala labial e usar credenciais só no processo de geração. |
| Validação | `tools/story_lint.py`, `build.py:gates`, `l1_*.py`, `tools/level1.py` e relatórios de câmera/áudio dão sinais distintos de qualidade. O runner L1 procura fixtures `L1_*`, ausentes neste checkout. `story.py` pode imprimir `STORY FAIL` e terminar com status zero. | Preservar lint e métricas, distinguir falha, aviso, skip e teste ausente. Exigir relatório novo por cena, contagem de casos e evidência em disco. Comparar comportamento e enquadramento, com tolerâncias, entre renderizadores. |

Os manifests em `library/manifest/` contêm IDs e metadados. A auditoria encontrou 0/53 cabelos, 0/132 rostos, 0/114 roupas, 0/24 animações e 0/9 sets importados do Roblox. Os modelos Kenney e outros arquivos distribuídos devem manter sua proveniência. Preserve `LICENSE`, `NOTICE` e os avisos dos bundles de modelos, áudio e partículas. Valide direitos por asset antes de importar ou redistribuir material externo. A existência de um ID no manifest documenta uma referência; registre separadamente a autorização, a origem e a versão do arquivo usado.

## Baseline e critério de entrada

O [relatório da Fase 02](../knowledge/BASELINE_REPORT.md) contém as medições e instruções de reprodução atualizadas.

### Evidência atual

- Lint executado nas 12 histórias versionadas. Oito passaram sem avisos: os sete exemplos `fmt_*` e `dragon_in_the_park`. Dois exemplos `parody_dbz_fight*` falharam com 11 erros cada, incluindo referências a cabelo, roupa e `emo:shock`. `pro_bad_grade` e `pro_complex_fight` falharam com dois erros de cabelo cada. Reavalie com as bibliotecas montadas antes de classificar o erro facial como defeito do roteiro.
- O exemplo `fmt_skit` com recursos embutidos passou no lint e nos gates de construção (`--tier none`), com zero penetrações e zero deslizamento no resumo. `L1.cam.faces` registrou o rosto de Sis oculto em duas tomadas wide. Preserve o diagnóstico e use-o como oportunidade de melhoria visual.
- O draft de um quadro no Blender 4.3.2 falhou em `Scene.compositing_node_group`. O README pede Blender 5.2. O download oficial encontrou HTTP 403 na tentativa anterior de onboarding. O teste isolado codificou H.264 com FFmpeg e confirmou a leitura com ffprobe. A composição com áudio da baseline permanece por validar.

### Como fechar a baseline

1. Disponibilizar Blender 5.2 a partir da distribuição oficial verificada e apontar `BLENDER` para ele. Registrar versão, SHA do checkout, versões Python/FFmpeg, ambiente de render e inventário com hash dos recursos. Usar passagens locais e diretórios de saída novos. Manter o motor fonte intacto.
2. Rodar `tools/story_lint.py` e `story.py --tier none` sobre cópias de `fmt_skit`, `fmt_pov`, `fmt_time_skit` e `fmt_narrated_twist`. Cobrem diálogo, perspectiva, locomoção e montagem com narração/freeze. Capturar `short.json`, `report.json`, `report.txt`, logs e métricas por cena. Para interações pouco cobertas pelos exemplos, especificar posteriormente fixtures pequenas de pega, entrega e soltura e rodá-las nos dois motores.
3. Renderizar pelo menos `fmt_skit` completo em draft e executar `tools/sound_mix.py` sobre a cópia. Usar áudio disponível ou fixture local autorizada na verificação de narração. Confirmar decodificação integral, streams de vídeo e áudio esperados, fps, proporção, duração, frames de corte e sincronismo. Revisar o vídeo, guardar frames representativos e distinguir avisos conhecidos de falhas.
4. Repetir a execução mínima num diretório limpo e comparar ordem de eventos, quadros de corte, relatórios e mídia. Registrar versões, comandos, saídas de referência e desvios aceitos. Arquivar material pesado fora do Git, com índice e hashes. Recursos dependentes do Roblox ampliam a cobertura após verificação de acesso e de licença.

A Fase 03 inicia a fundação TypeScript e um corte vertical com a biblioteca embutida enquanto a baseline audiovisual original permanece pendente. A comparação completa ainda requer vídeo com áudio revisado, relatórios por cena reproduzíveis e documentação dos desvios. O [relatório da Fase 03](../knowledge/PHASE_03_REPORT.md) registra o recorte, os comandos e os resultados.

## Plano incremental de migração

| Etapa | Entrega limitada | Condição de passagem |
| --- | --- | --- |
| 1. Contrato e comparação | Adaptador da história legada e plano de cena versionado. Preservar linter e relatórios Python para comparação. Expor diagnósticos de campos ainda sem suporte. | Mesma resolução de cast, defaults, duração, ordem e precedência de beats no recorte escolhido. Fixtures cobrem dados anteriores, arredondamento e referências ausentes. |
| 2. Corte vertical | Renderizar no Three.js/R3F, via `@remotion/three`, um plano de `fmt_skit` com cenário, dois personagens, diálogo e corte editorial. Provar carregamento de assets e render headless em ambiente fixado. | Quadro idêntico em avaliações repetidas no mesmo ambiente e dentro da tolerância visual ao variar ambiente. Seek direto e render por trechos produzem o mesmo estado; assets e fontes ficam prontos antes da captura. |
| 3. Movimento e interação | Migrar caminho, apoio dos pés, olhar, blends, posse de prop e contato, em fatias separadas. | Comparar tracks, deslizamento, alcance e interpenetração com os limites da baseline. Cobrir início/fim de cena, eventos simultâneos, mudanças de dono e continuidade após cortes. |
| 4. Direção e edição | Migrar gramática de câmera, POV, exposição, luz, iluminação por cenário e VFX 3D. Compor timeline com alemão, música, FX, legendas, freeze, split, memes e transições em Remotion. | Revisão de rostos, continuidade e espaço seguro de legendas. Cues, vozes e cortes alinhados ao quadro. Entrega com áudio/vídeo íntegros e métricas registradas pelo FFmpeg. |
| 5. Ampliação e produção | Expandir formatos, elenco, cenários, criaturas e animações. Versionar presets artísticos e catálogos. Cachear compilação e mídia por conteúdo e processar cenas independentes em paralelo. | Comparar episódios representativos lado a lado, aprovar ganhos de qualidade e medir tempo de produção, custo, throughput e capacidade de retomar renders. Manter o pipeline de comparação acessível. |

## Regras de equivalência e objetivos de qualidade

- Centralizar transformação de coordenadas na fronteira: fonte Z-up, destino Y-up, com base proposta `(x, y, z) → (x, z, -y)` e 0,5 metro por stud na entrada legada. Testar avante, yaw, rotações de pais e pivôs com figuras assimétricas. Aplicar conversão de espaço ao roteiro e ao dado legado uma vez; carregar GLB no sistema do arquivo.
- Avaliar cada quadro por índice, FPS e semente. O legado usa quadros desde zero e `round(t * fps)` de Python, inclusive empates para o par. Registrar intervalos e prioridades no plano. Usar simulação offline ou checkpoints determinísticos para sistemas que exigem histórico. Evitar dependência de relógio, ordem de processamento e taxa de atualização da máquina.
- Comparar métricas de comportamento antes de comparar pixels: IDs, duração, eventos, contatos, velocidade, deslizamento, oclusão, tamanho do rosto e continuidade. Usar tolerâncias por métrica e revisão humana para composição, atuação, materiais, iluminação, leitura em tela móvel e naturalidade do alemão.
- Medir tempo até a primeira prévia, tempo de recompilar após edição, segundos por quadro, memória de pico, custo por minuto e taxa de acerto do cache. Fixar budgets após medir a baseline e o corte vertical. Usar perfil de entrega inicial representativo de 1080 × 1920 e derivar outros formatos da mesma história.
- Tratar os resultados do NoCodeHack como referência de regressão. A direção de arte própria deve avaliar também consistência de materiais e personagens, poses legíveis, luz com contraste intencional, ação clara e acabamento audiovisual em amostras comparáveis.

## Referências internas

- [Guia de campos](../skills/roblox-engine/engine/short.schema.md), [formatos](../skills/roblox-engine/engine/FORMATS.md), [direção](../skills/roblox-engine/engine/DIRECTING.md) e [guia de roteiro](../skills/roblox-engine/engine/WRITER_GUIDE.md)
- [Orquestração](../skills/roblox-engine/engine/story.py), [construção](../skills/roblox-engine/engine/build.py), [lint](../skills/roblox-engine/engine/tools/story_lint.py) e [runner L1](../skills/roblox-engine/engine/tools/level1.py)
- [Licença](../LICENSE) e [aviso do projeto](../NOTICE)
