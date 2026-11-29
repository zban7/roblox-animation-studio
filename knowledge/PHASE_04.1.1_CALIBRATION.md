# Fase 04.1.1 · Calibração multimodal do VIDEO_06

## Escopo e método

Janela [14,23) da fonte, 270 quadros a 30 FPS. O operador autorizou apenas o vídeo recortado e seu WAV para 3.5 Flash Lite no projeto Free, com limite de quatro submissões. A cota informada foi 15 RPM, 250.000 TPM e 500 RPD, com uso exibido de 8/500. Cada análise tem identidade privada por transporte, amostragem e resolução. Os dois checkpoints históricos do Hydrogen continuam incertos e contam no orçamento local. A autorização desta rodada permite a comparação explícita com outro modelo. As novas tentativas só prosseguem se os checkpoints desse modelo permitirem. Não houve alteração de faturamento.

O cliente inline usa o recorte preparado pelo FFmpeg, `Part.from_bytes` e `generateContent` v1beta. A resolução `default` deixa o campo ausente. A seleção de FPS permanece estática. O WAV recebe chamada própria. O conteúdo integral e os resultados privados permanecem fora do Git. [Guia Gemini](https://ai.google.dev/gemini-api/docs/generate-content/video-understanding) · [Prova sintética](PHASE_04.1.1_INLINE_VIDEO.md)

## Evidência local no mesmo trecho

| Dimensão | Evidência mais direta nesta rodada | Limite |
| --- | --- | --- |
| Fronteiras de plano | FFprobe fornece PTS de origem. OpenCV aponta deltas e a inspeção Codex de quadros consecutivos verifica os seis cortes em 14,866667, 16,600000, 17,966667, 19,133333, 19,966667 e 21,566667 s. | Alterações rápidas de composição ou partículas também produzem picos. |
| Expressão e composição | Codex conferiu faces e enquadramentos antes/depois. A maquete reaparece em escalas distintas, partículas brancas antecedem a divisão tripla e depois há retorno ao ambiente aberto. | Quadros inspecionados nos cortes oferecem cobertura pontual, inclusive quando o recorte inteiro foi decodificado. |
| Contexto e hipóteses | Relatos manuais do Hydrogen ajudam a nomear efeitos, antecipação e encadeamento. O relato detalhado teve erro médio de 18,2 ms nas seis âncoras verificadas e 50,3 ms de máximo. | A regularidade de animação, procedimento de composição e stems exigem confirmação independente. |
| Acústica e fala | WAV PCM de 9 s, estéreo, 48 kHz. FFmpeg mediu −13,9 LUFS e −1,5 dBTP. Librosa produziu 901 pontos RMS e 40 candidatos a onset. Faster Whisper/CTranslate2 CPU produziu 31 palavras com timestamps estimados. | Os onsets e picos pertencem ao mix. A transcrição não substitui avaliação de música, efeitos ou fonética. |

A classificação do Studio DNA continua a usar recorte, PTS, modalidade, origem, revisão e confiança. Não há nota geral de episódio para esta janela. [Prova local anterior](PHASE_04.1.1_REPORT.md#primeira-prova-real--studio-dna) · [Framework](QUALITY_FRAMEWORK.md)

## Modelo audiovisual local

O WeMM-Video-2B-GGUF oficial combina pesos de linguagem de 2,34 GiB, projetor de visão de 0,62 GiB e áudio de 1,99 GiB, somando 4,95 GiB em disco. Código e checkpoint escolhido são Apache-2.0. A RTX 5060 reportou 8.151 MiB totais e 5.604 MiB livres. O tamanho dos pesos em disco deixa pouca margem nesse estado para contexto, projetores, ativação ou decodificação, sem permitir estimar pico de VRAM real. A variante BF16 tem 6,12 GiB em arquivos e NVFP4 tem 4,90 GiB, com caminho publicado em vLLM modificado. O runtime GGUF documentado exige Linux, CMake, compilador C++17, FFmpeg e, para CUDA, toolkit/nvcc. O Windows atual não apresentou WSL instalado, CMake, Docker nem nvcc. O driver 621.01 e a arquitetura SM120 foram identificados. Nenhuma inferência WeMM foi medida neste host.

A avaliação de segurança confirmou origem, termos do checkpoint e uso de revisão fixada do llama.cpp no build. O launcher obtém três GGUFs que devem compartilhar a mesma revisão. A rota Transformers usa código customizado e pacotes externos. O teste reprodutível pede runtime isolado, revisão fixa de código e pesos, hashes verificados e execução local sem expor mídia. Nenhum instalador externo foi executado, e o host Windows atual não apresenta o ambiente documentado para a instalação desta rodada.

- Audio Flamingo 3 tem base 7B e licença NVIDIA OneWay Noncommercial. É candidato somente se uma avaliação de áudio específica justificar o teste e seu uso couber nos termos.
- Para Qwen2.5-Omni-3B, a própria ficha estima 18,38 GB para vídeo de 15 s em BF16. Não houve configuração quantizada audiovisual comprovada para este host nesta rodada.

[WeMM runtime](https://github.com/Tencent/WeMM-Video/blob/main/native/README.md) · [GGUF oficial](https://huggingface.co/tencent/WeMM-Video-2B-GGUF) · [NVFP4](https://huggingface.co/tencent/WeMM-Video-2B-NVFP4) · [Audio Flamingo](https://huggingface.co/nvidia/audio-flamingo-3-hf) · [Qwen Omni](https://huggingface.co/Qwen/Qwen2.5-Omni-3B)

## Coordenação no Codex

| Projeto avaliado | Prática adotada |
| --- | --- |
| codex-video-vision, MIT | Usar amostragem inicial e aprofundar em torno de eventos, reaproveitando FFmpeg e o cache do Studio. O fork integra MCP, quadros e transcrição, com teste upstream informado em macOS. |
| watch-video-skill, MIT | Exigir evidência local antes de descrever um vídeo e registrar lacunas. Extração de URLs, cookies, download e instalação auxiliar ficam fora desta calibração local. |
| video-evidence, AGPL-3.0 | Vincular conclusões a quadros, PTS e registros auditáveis. A prática foi incorporada como procedimento do Studio sem copiar código ou dependências do projeto. |

A skill de projeto `multimodal-perception` coordena os comandos e critérios já existentes. Nenhum dos três plugins upstream foi instalado. Evita-se, assim, repetir extração, transcrição, acesso a serviços ou regras de revisão.

[codex-video-vision](https://github.com/claytonwallrich/codex-video-vision) · [watch-video-skill](https://github.com/Dunteng/watch-video-skill) · [video-evidence](https://github.com/kenchikuliu/video-evidence)

## Flash Lite no VIDEO_06

Quatro POSTs chegaram à API, todos com HTTP 200, JSON válido e `STOP`. Dois preparos visuais iniciais ficaram retidos antes do POST pelo limite de tamanho. O recorte visual inline passou de 17,55 MB para 12,45 MB com H.264 CRF 20, preset slow. O FFprobe confirmou 1080 × 1920, 30 FPS e 270 quadros na versão enviada. Os três passes visuais usaram a mesma codificação. Os históricos do Hydrogen permanecem em `submitted`, sem consumo individual disponível.

| Passe | Latência de geração | Tokens entrada / resposta / total | Âncoras detectadas | Erro médio nas correspondências |
| --- | ---: | --- | ---: | ---: |
| 8 FPS, padrão | 6,719 s | 4.905 / 951 / 5.856 | 3 de 6 | 33,3 ms |
| 24 FPS, padrão | 8,266 s | 14.409 / 802 / 15.211 | 2 de 6 | 33,3 ms |
| 24 FPS, alta | 9,687 s | 57.177 / 764 / 57.941 | 2 de 6 | 83,3 ms |
| WAV independente | 3,328 s | 380 / 497 / 877 | — | — |

O total reportado foi 79.885 tokens. São medições de uma execução por configuração. O erro só usa os eventos explicitamente pareados por conteúdo. A ferramenta `review` calculou os deltas após somar 14 s aos offsets. Não atribuímos o início de um espirro ou tremor ao corte vizinho. As duas variantes padrão localizaram a transição ao nível da cidade em 18,00 s e a saída para a exploração do interior em 21,60 s. A variante de 8 FPS também localizou a tela tripla em 20,00 s. A variante alta marcou 21,70 s para a exploração do interior. Os cortes em 14,866667, 16,600000 e 19,133333 s ficaram ausentes como transições identificadas.

| Dimensão | Comparação das saídas com a referência |
| --- | --- |
| Cobertura narrativa | 8 FPS reuniu escala do avatar, dois espirros, furacão, tela tripla e descida. As duas saídas a 24 FPS preservaram as ações principais, omitiram o segundo espirro e não identificaram a composição tripla. |
| Atuação e movimento | 24 FPS padrão explicitou o avanço da cabeça e a forma das partículas. A 24 FPS alta reconheceu o tremor e a trajetória pelo interior. Os relatórios manuais detalham antecipação, troca de boca e recuperação, com maior cobertura temporal. |
| VFX e composição | Vento em espiral, partículas brancas e carros deslocados são descrições corroboráveis. Árvores girando, elevação de terreno e rachaduras na fonte ficaram sem confirmação local. Não os use como fatos. |
| Som semântico | O WAV identificou voz expressiva, o encadeamento entre espirros e desastres e o trecho sobre terremoto. Atribuiu o terremoto de novo à frase final, enquanto a revisão/transcrição local o situa antes. Música e efeitos ficaram pouco caracterizados. |
| Som objetivo | FFmpeg e Librosa fornecem nível e candidatos a eventos. Faster Whisper fornece trilha textual e tempos candidatos. A verificação por escuta e PTS sustenta a atribuição de fontes e a sincronização. |

Para este recorte, 8 FPS padrão oferece a melhor cobertura útil por token. Use a grade local de PTS para cortes, quadros consecutivos para expressão e composição, e a leitura Flash Lite para narrativa e hipóteses de efeitos. O ganho em detalhes de movimento a 24 FPS padrão é pontual; a resolução alta não recuperou os eventos faltantes nesta amostra. A prova operacional audiovisual com Flash Lite no trecho foi concluída. A calibração do modelo local e a generalização para outros vídeos continuam pendentes.
