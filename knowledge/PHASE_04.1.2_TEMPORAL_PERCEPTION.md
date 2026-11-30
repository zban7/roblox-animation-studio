# Fase 04.1.2 — Densidade temporal e transição para 04.2

A [retomada local](PHASE_04.1.2_FINALIZATION.md) registra os novos testes no WSL. As condições de acesso e memória abaixo descrevem a rodada original.

A calibração retomou `6f35a6d22624f8470d6951ad9bec574e0274c38e`. O Windows mediu novamente os recortes de VIDEO_06, com a fonte conferida por SHA-256. A sessão recebeu `Wsl/E_ACCESSDENIED` e a execução externa foi automaticamente rejeitada. O código da revisão instalada sustentou a análise dos parâmetros. Os novos passes GPU seguem sem medição.

## Amostragem WeMM

As observações se referem ao WeMM `53628c07d30fd29e0339a9b10225c48e2507c484`, ao llama.cpp `88aaf325a7026ac1127d0897394b0a3d6413dc2a` e ao bundle da [prova CUDA anterior](PHASE_04.1.2_WEMM.md).

| Parâmetro | Efeito na revisão fixada |
| --- | --- |
| `--fps` e `--max-frames` | Usa contagem dividida por FPS médio, piso inicial de quatro amostras, limite de fonte e argumento e arredondamento para pares. O limite padrão 128 pode ser alterado. Os índices são aproximadamente uniformes entre a primeira e última amostra. |
| `--total-pixels` | O limite por quadro segue `2 × total_pixels / quadros`, limitado a 786.432 pixels, com piso de 4.300 no cálculo do teto. O redimensionamento usa múltiplos de 32. |
| Resolução e tokens visuais | O pré-processador informa `resized_width`, `resized_height`, `grid_thw` e `source_frame_indices`. Pares temporais e mesclagem espacial permitem estimar posições visuais por `(quadros/2) × (largura/32) × (altura/32)`. Os `chunks` do resultado concluído permitem verificar o total real. |
| `--context` e `--max-new-tokens` | O contexto precisa acomodar entrada e reserva de saída. O modelo rejeita a prova quando a soma excede a capacidade. A configuração anterior usou 8.192. Use respostas concisas e registre `finish_reason`. |
| `--gpu-layers` e `--batch` | Oito camadas pedidas transferiram 8/25. Um valor não zero também seleciona os projetores visual e sonoro na GPU. O launcher fixa lote 512 e o CLI nativo aceita `--batch`. |

[Launcher](https://github.com/Tencent/WeMM-Video/blob/53628c07d30fd29e0339a9b10225c48e2507c484/native/run_hf.py) · [CLI](https://github.com/Tencent/WeMM-Video/blob/53628c07d30fd29e0339a9b10225c48e2507c484/native/include/native_cli.h) · [Pré-processamento](https://github.com/Tencent/WeMM-Video/blob/53628c07d30fd29e0339a9b10225c48e2507c484/native/include/native_video.h)

### Projeções com 24 FPS pedidos, 2.097.152 pixels e origem 1080 × 1920

| Janela | Quadros | FPS efetivo | Entrada visual | Tokens visuais estimados |
| ---: | --- | ---: | ---: | ---: |
| 9 s | 16 medidos | 1,78 | 384 × 672 | 2.016 |
| 9 s | 32 projetados | 3,56 | 256 × 480 | 1.920 |
| 9 s | 64 projetados | 7,11 | 192 × 320 | 1.920 |
| 9 s | 108 projetados | 12,00 | 128 × 256 | 1.728 |
| 9 s | 216 projetados | 24,00 | 96 × 160 | 1.620 |
| 1 s | 24 projetados | 24,00 | 288 × 544 | 1.836 |
| 2 s | 48 projetados | 24,00 | 192 × 384 | 1.728 |
| 3 s | 64 projetados | 21,33 | 192 × 320 | 1.920 |

Um orçamento fixo troca detalhe espacial por densidade. Para manter 384 × 672, 32 quadros requerem aproximadamente 4,19 milhões de pixels e 64 requerem 8,39 milhões. Com 64, as 8.064 posições visuais estimadas deixam 128 posições no contexto original para todo o restante. O pico medido na prova audiovisual de 16 quadros foi 6.864 MiB compartilhados numa RTX de 8.151 MiB.

Use `--prepare-only` para validar geometria e amostragem. Comece por vídeo mudo em 32 quadros, com orçamento fixo e os demais parâmetros comparáveis. Avance a 64 apenas após conferir margem de memória e resultado. Considere 108/216 se 64 mostrar ganho semântico relevante, a resolução ainda servir à dimensão e o contexto e a memória sustentarem a passagem. Cruze índices, PTS, `video_info`, `chunks`, camadas, RSS, VRAM, latência e limite de resposta. Compare 1/2/3 s ao redor dos mesmos acontecimentos, com preparação e desfecho preservados. Os tempos de cada amostra no registro de origem têm precedência sobre a taxa solicitada.

## Áudio de 300 posições

A preparação usa áudio mono a 16 kHz. Cada bloco tem 480.000 amostras após o preenchimento, com mel 128 × 3.000 e passo de 10 ms. A janela e o avanço do Q-Former usam cinco posições do encoder após a redução do Whisper. O checkpoint produz 300 posições a cada 30 s, com passo nominal de 0,1 s. WAVs de 1, 2, 3 e 9 s ocupam um bloco. Recortar altera o contexto ativo e o preenchimento, preservando 300 posições.

No WAV independente, o CLI nativo oferece `--timestamp-interval-sec`. Testar 0,5 s frente ao padrão de 1 s altera os marcadores textuais e preserva o número de posições. No fluxo conjunto, o agrupamento segue pares visuais e amostras efetivas de áudio. `--audio-compute bf16|f32` altera o modo numérico. Avalie palavras, fontes sonoras, contagem e erro temporal separadamente. [Áudio nativo](https://github.com/Tencent/WeMM-Video/blob/53628c07d30fd29e0339a9b10225c48e2507c484/native/include/native_audio_features.h) · [Agrupamento](https://github.com/Tencent/WeMM-Video/blob/53628c07d30fd29e0339a9b10225c48e2507c484/native/include/native_audio_layout.h)

## Comparação híbrida medida

O FFprobe forneceu PTS. O FFmpeg decodificou proxies de cinza de 64 × 96 preservando a cadência. O OpenCV mediu diferenças absolutas normalizadas, com limiar inclusivo de 0,15. Três repetições por duração produziram os mesmos candidatos. O áudio foi medido à parte por EBU R128.

| Janela | Quadros | Candidatos totais | Fora dos 9 s centrais | Âncoras centrais | Mediana de triagem visual | Mix | Pico verdadeiro |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 9 s · [14,23) | 270 | 35 | 0 | 6/6 | 1,064 s | −13,9 LUFS | −1,5 dBTP |
| 20 s · [8,5 a 28,5) | 600 | 42 | 7 | 6/6 | 1,317 s | −14,4 LUFS | −1,5 dBTP |
| 30 s · [3,5 a 33,5) | 900 | 66 | 31 | 6/6 | 1,428 s | −14,6 LUFS | −1,5 dBTP |

Os 35 candidatos centrais foram preservados. Os 29 depois da última âncora são mudanças durante movimento contínuo. A execução histórica contou 65 no trecho de 30 s. A nova execução contou 66 com a diferença fora do centro. A latência exclui FFprobe compartilhado, áudio e revisão.

### Janelas sobrepostas no recorte central

Cada grade conserva 270 quadros únicos, 35 candidatos visuais e 40 onsets únicos do cache. Sobreposição aumenta o número de visitas a uma mesma ocorrência. Os 40 onsets vêm do método anterior e permanecem separados das medições acústicas do HPE.

| Duração | Passo | Janelas | Quadros por janela | Visitas a quadros | Visitas a onsets |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 9 s | 9 s | 1 | 270 | 270 | 40 |
| 1 s | 0,5 s | 17 | 30 | 510 | 75 |
| 2 s | 1 s | 8 | 60 | 480 | 72 |
| 3 s | 2 s | 4 | 90 | 360 | 55 |

No primeiro acontecimento, 1 s incluiu a abertura do enquadramento e 3 s acrescentaram a transição para a cidade. No segundo, 1 s incluiu a entrada da composição dividida e 2 s recuperaram o retorno anterior ao avatar. A comparação mede cobertura dos quadros vizinhos. A melhora semântica WeMM aguarda inferência. Use 20–30 s para contexto, 9 s para comparação detalhada e 1–3 s para revisar pontos específicos. A comparação semântica remota de 20/30 s depende de autorização específica, cota Free e transporte testado. O manifesto consultado delimita o envio de referência a [14,23).

[Relatório HPE](PHASE_04.1.2_HPE.md) · [Calibração híbrida anterior](PHASE_04.1.2_HYBRID.md) · [Roadmap](PRODUCTION_ROADMAP.md)
