# Fase 02 — Baseline original do NoCodeHack Roblox Engine

**Estado: validação parcial.** O motor de referência é a versão 1.16.0 no commit `eb053344781fdfb97284d41c5232dba9d19a8a85`. A referência audiovisual ainda depende da execução no Blender oficial 5.2.5 LTS. O motor, as histórias e os validadores originais permanecem intactos.

## Ambiente e bloqueio

| Componente | Observação |
| --- | --- |
| Host | Linux x86_64, glibc 2.41, Intel Xeon Platinum 8573C. A quota observada é de quatro CPUs e o limite do cgroup é 32 GiB. |
| Blender | `/usr/bin/blender` é 4.3.2. Serve para os diagnósticos de construção e projeção abaixo. O 5.2.5 permanece indisponível. |
| Distribuição oficial | Proxy recusou com HTTP 403 a conexão ao servidor oficial de releases e à página de download. A política aplicada ao ambiente corrente está restrita e sem os domínios personalizados propostos no rascunho. O instalador interrompeu na obtenção do checksum. A existência e o layout do pacote exato no servidor são verificações pendentes. |
| Python | 3.12.14 com NumPy 2.3.5 e Pillow 13.0.0. Python embarcado no Blender 5.2.5 permanece por validar. |
| FFmpeg e ffprobe | Ambos 7.1.5 na máquina. O instalador confirmou os encoders libx264/AAC e os filtros ASS, loudnorm e ebur128. A mixagem isolada produziu AAC decodificável. |
| GPU | Ausência de `nvidia-smi` e `/dev/dri` no executor. VRAM indisponível para medição. Use um host com GPU para medir o custo de produção e, no host atual após instalar o Blender, restrinja o primeiro teste ao draft. |
| Recursos externos | O preflight aponta falta das bibliotecas de cabelo, face e roupa. A API pública de miniaturas também retornou HTTP 403 no proxy. Nenhum arquivo ausente foi substituído por placeholder. |

[Setup e inventário do ambiente](../quality/baseline/diagnostics/) · [Rascunho e decisão técnica](../docs/architecture-migration.md)

## Lint e dependências de assets

O lint original foi executado de novo nas 12 histórias rastreadas. Oito passaram sem avisos (sete `fmt_*` e `dragon_in_the_park`). `parody_dbz_fight` e `parody_dbz_fight_slower` tiveram 11 erros cada, com 9 e 10 avisos respectivamente. `pro_bad_grade` e `pro_complex_fight` tiveram dois erros cada, sem avisos. Os logs incluem o contexto de cada referência. Os avisos de qualidade nas paródias devem continuar visíveis depois de resolver as bibliotecas.

| Referência ausente | Entrada no manifest | Caminho de recuperação |
| --- | --- | --- |
| `lib:vegeta2`, `lib:goku1`, `lib:spiky_anime1` nas duas paródias | Cabelos 118542056615761, 117751926591479, 121195128796896 | Roblox Studio MCP em modo Edit e coleta de mesh/textura no host com cache do Studio. |
| `lib:spiky_anime1`, `lib:ponytail3` em `pro_bad_grade` | Cabelos 121195128796896, 78611999653225 | Mesmo fluxo Studio MCP. |
| `lib:spiky_anime1`, `lib:short_anime1` em `pro_complex_fight` | Cabelos 121195128796896, 5728231159 | Mesmo fluxo Studio MCP. |
| `lib:vegeta_armor2` nas duas paródias | Camisa 6245033312, calça 6245040505 | API pública de miniaturas para os templates. |
| `lib:goku_gi1`, `lib:6476167301` nas duas paródias | Camisas 4726830505 e 6476167301, com template 6476167285 para a segunda | API pública de miniaturas. |
| `lib:hoodie1`, `lib:jeans1` nas duas paródias | Camisa 3469262007 e calça 3963288475, templates 3469261987 e 3963288423 | API pública. IDs resolvidos com a ordenação de tags do linter no manifest completo. |
| `emo:shock` nas duas paródias | Há entradas `shock` em `library/manifest/faces/`, incluindo 23261769 e 416846300 | API pública. `face_ok()` exige que a emoção exista na biblioteca carregada a partir de `assets/faces/*/meta.json`. Reexecutar após coletar os rostos para confirmar a resolução real. |

O inventário local mostra 0/53 cabelos, 0/132 rostos, 0/114 roupas, 0/24 animações, 0/9 sets e 0/14 sprites de aura. O fluxo oficial do projeto usa `tools/fetch_library.py public` para rostos, roupas e auras e `tools/fetch_library.py jobs` para gerar as instruções Studio MCP para cabelos, clips e sets. Use o host com Studio e seu cache para coletar os cabelos, então transfira os arquivos gerados autorizados e valide o status antes do lint. Animações e sets estão ausentes no inventário geral, mas não aparecem como erros de referência nos quatro logs. A coleta depende da disponibilidade de cada item e de seus direitos de uso.

[Logs e saídas de lint](../quality/baseline/lint/) · [Inventário original](../quality/baseline/diagnostics/library.txt)

## Enquadramento de fmt_skit

O `REPORT PASS` e `L1.cam.faces.ok=false` coexistem. O teste L1 registra `S01 wide` (quadros 0–16) e `S04 wide` (64–95) como `Sis: subject hidden`. `l1_cam._faces()` inclui no rótulo a personagem em foco, Sis, ao incorporar a regra `camera.unread()` de visibilidade do sujeito secundário. O relatório dá visibilidade de face 1,0 para Sis e 0,0 para Bro nas duas tomadas, com a cabeça de Bro em 0,0 no indicador secundário.

A inspeção da cena salva no Blender 4.3.2 projetou as duas cabeças. Sis permanece no quadro nos seis pontos amostrados. Bro começa em `x=0,980` no primeiro wide e cruza a borda direita (`x>1`) nos demais pontos. No segundo wide, Bro aparece fora da borda em toda a amostra (`x=1,046–1,327`) e com a face voltada para longe da câmera (cosseno negativo). São tomadas wide autorais de dois personagens. O aviso descreve perda do sujeito secundário e é consistente com o recorte e a orientação medidos. A projeção é uma inspeção geométrica da cena salva. A aparência final e a leitura em movimento requerem o vídeo. Preservei câmera e história de referência para avaliar o enquadramento futuro.

[Relatório e log originais](../quality/baseline/original/gates-fmt_skit/) · [Projeções amostradas](../quality/baseline/diagnostics/camera-projection.log)

## Benchmark observado

| Métrica | Resultado |
| --- | --- |
| Preparação de `fmt_skit` | 96,6 s de construção reportada em Blender 4.3.2. Etapas: beats 5,8 s, cleanup 10,0 s, shots 76,4 s e gates/VFX 4,2 s. Medição anterior de referência, sem controle isolado de carga para comparação de desempenho. |
| Preparação de `fmt_in_this_world` | Duas cenas passaram nos gates e nos checks L1 presentes em Blender 4.3.2. Construção de 24,2 s e 33,8 s, respectivamente. Tempo total do comando 69,87 s. Cada relatório descreve 288 quadros de timeline, ainda sem imagens. |
| Renderização por quadro e resolução real | Sem amostra válida. O draft original falhou antes de produzir PNG em `look.py`, ao acessar `Scene.compositing_node_group`. As dimensões configuradas no roteiro ou no renderizador são alvos, não medições de saída. |
| RAM e VRAM | A execução anterior de `fmt_skit` não registrou RSS. O diagnóstico de `fmt_in_this_world` mediu 437.052 KiB de RSS máximo de filho (426,8 MiB). VRAM indisponível. O runner mede RSS máximo de filho em KiB, uma estimativa de pico por processo, não o consumo simultâneo da árvore inteira. |
| Enquadramento | Dois wides perdem Bro conforme a projeção acima. Gates reportaram cortes OK; esse resultado não cobre legibilidade dos rostos. |
| Interação, fluidez e qualidade visual | `fmt_skit` reportou zero penetrações e zero deslizamento no resumo. A cena não cobre pega, entrega ou soltura. Avaliação perceptiva de fluidez, luz e acabamento visual pendente. |
| Áudio isolado | Mix original executado com relatórios da cena, três cues de efeito e três trechos de fala com blips originais. Master WAV medido em -15,5 LUFS e -2,0 dBFS de pico. O artefato AAC estéreo de 48 kHz e 14,8 s (inclui a cauda do mixer) foi decodificado integralmente. |
| Sincronização audiovisual | Tempos de cues registrados no log de áudio. Sincronismo perceptivo, cortes com áudio e fala labial ainda dependem de um vídeo muxado. |

[Gates de in_this_world](../quality/baseline/diagnostics/in_this_world-gates-4.3.2/) · [Áudio diagnóstico](../quality/baseline/diagnostics/audio-only.m4a) · [Falha do draft original](../quality/baseline/original/draft-fmt_skit/)

## Execução reproduzível em Linux

Pré-requisitos: Bash, Python 3.10+, NumPy, Pillow, curl, GNU tar com xz, sha256sum, bibliotecas de sistema do Blender e FFmpeg com os encoders e filtros acima. Para reproduzir os pins Python observados em Linux com Python 3.12, use um venv e instale `numpy==2.3.5 Pillow==13.0.0` pelo índice oficial PyPI. Mantenha `BASELINE_PYTHON` com caminho absoluto para o Python desse ambiente.

Da raiz do checkout:

```bash
blender_path=$(quality/baseline/setup-linux.sh) || exit
export BLENDER="$blender_path"
quality/baseline/run-linux.sh fmt_skit
BASELINE_TIER=none quality/baseline/run-linux.sh fmt_pov
BASELINE_TIER=none quality/baseline/run-linux.sh fmt_time_skit
BASELINE_TIER=none quality/baseline/run-linux.sh fmt_narrated_twist
quality/baseline/run-linux.sh fmt_in_this_world
```

- Na nuvem, defina `BASELINE_TOOLS_DIR` para uma pasta gravável fora do checkout, como `/workspace/scratch/roblox-baseline`. Para instalar pela rede, aplique a permissão de `download.blender.org` nas configurações do ambiente. Para as bibliotecas públicas, aplique também `thumbnails.roblox.com` e `*.rbxcdn.com`. Valide a política no runtime.
- Para uma instalação sem acesso ao servidor na máquina de destino, obtenha em um host autorizado o [arquivo Linux x64 do Blender e seu checksum oficial](https://download.blender.org/release/Blender5.2/). Transfira os dois como foram publicados e aponte `BLENDER_OFFICIAL_BUNDLE_DIR` para a pasta. O script exige o SHA-256 oficial antes de extrair e confere versão e API antes de retornar o executável. O caminho de instalação bem-sucedida e o runner com 5.2.5 ainda não foram exercitados.
- O runner usa uma cópia isolada do motor e um diretório novo por execução em `quality/baseline/runs/` por padrão. Preserva relatórios, logs, inventário com hashes, tempo e RSS, além do MP4 e da inspeção ffprobe quando o render conclui. Falhas ficam no diretório da rodada. Para comparar duas sessões, mantenha o mesmo commit, inventário de assets, versão e ambiente de render.
- Para verificar iluminação com materiais e luzes de cena, rode `BASELINE_TIER=preview quality/baseline/run-linux.sh fmt_skit` depois do draft. O draft usa o caminho rápido da engine. Para avaliar locomoção, rode também `fmt_time_skit` com render. Ao rodar o preview, registre dispositivo, segundos por quadro e coerência com a prévia. Em host GPU, amostre RAM/VRAM ao longo da execução e registre o intervalo de amostragem.
- `fmt_in_this_world` contém texto de narração. O mixer original mantém a narração sem mídia em silêncio. Para um teste com narração audível, use uma cópia com clipes licenciados referenciados por `narrate_voice` e passe a pasta via `BASELINE_INPUT_DIR`. Preserve a cópia original e identifique versão e idioma da mídia adicional.
- Antes de aceitar uma rodada, confira FPS, proporção, resolução real, número de quadros, duração e streams no JSON do ffprobe. Veja o MP4, confira luz, atuação, fluidez, leitura de rosto e sincronismo nos cortes e cues. Arquive mídia pesada externamente com hash e referência no relatório.

## Condições para iniciar a migração

1. Executar o Blender 5.2.5 oficial, validar a decodificação do vídeo e do áudio de `fmt_skit`, e repetir em uma pasta limpa para comparar eventos, cortes, métricas e artefatos.
2. Conservar resultados e registrar desvios conhecidos, incluindo os dois wides. Documentar separadamente testes de locomoção, de interação e de assets que ainda estiverem sem cobertura.
3. Anexar revisão visual e auditiva e preencher as métricas ainda sem amostra. A cobertura com o Roblox Studio amplia a referência depois da primeira passagem com recursos embutidos.

O Blender atua nesta fase como renderizador da referência comparativa e permanece como ferramenta de autoria 3D na arquitetura futura. Three.js com React Three Fiber assume a animação e o render 3D. Remotion assume a composição e a entrega dos episódios.
