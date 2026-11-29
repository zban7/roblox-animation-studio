# Fase 04.1.2 · Calibração híbrida e inteligência local

## Decisão

No VIDEO_06 [14,23), Flash Lite a 8 FPS padrão oferece uma primeira leitura narrativa. A combinação com PTS, imagens consecutivas e revisão do áudio fornece evidência para engenharia reversa inicial de cortes, composição e timing de atuação. A identificação de fontes sonoras e a generalização semântica permanecem pendentes. A rodada fez zero requisições de análise, consumiu zero tokens novos e preservou os checkpoints.

| Evidência | Resultado no VIDEO_06 | Limitação |
| --- | --- | --- |
| Flash Lite em cache | 3/6 cortes, erro médio de 33,3 ms nas correspondências. 5.856 tokens e 6,719 s na chamada anterior. Identificou os dois espirros e a tela tripla. | Omitiu o avanço para plano mais fechado em 14,866667 s, a abertura do enquadramento em 16,600000 s e o retorno ao avatar em 19,133333 s. |
| FFprobe, OpenCV e quadros consecutivos | Recuperaram os três cortes omitidos. Os seis PTS confirmados foram 14,866667, 16,600000, 17,966667, 19,133333, 19,966667 e 21,566667 s. Três novas sequências de 27 quadros cada detalharam os dois espirros e a saída da tela tripla. | 6/6 é cobertura reconstruída com revisão da própria fonte, sem avaliação cega. A resolução temporal visual é um quadro de 33,3 ms. |
| Hydrogen manual | Relato detalhado orientou a revisão de mudanças faciais, antecipação e consequências. A avaliação anterior mediu erro médio de 18,2 ms nas seis âncoras e máximo de 50,3 ms. | Hipóteses sobre FOV, técnicas de composição e camadas internas ficaram sem confirmação. |
| FFmpeg, Librosa e Faster Whisper em cache | −13,9 LUFS, −1,5 dBTP, 40 candidatos a onset e 31 palavras com horários estimados. Onsets em 16,77 e 19,70 s ficam próximos aos dois espirros visuais. O marcador de fala em 21,08 s e a revisão anterior sustentam a correção da associação narrativa feita pelo WAV remoto no encerramento. | Proximidade temporal no mix é evidência de alinhamento candidato. Origem, conteúdo exato dos efeitos e separação de voz, música e efeitos exigem escuta dirigida. |

A revisão confirmou a sequência de mudança de expressão, inclinação da cabeça e expansão de partículas brancas nos dois espirros. Na composição tripla há avatar em cima, vento no painel intermediário e poeira no painel inferior perto de 21 s. A imagem confirma a poeira e alteração visual no painel. A causa física, os parâmetros de câmera e eventuais rachaduras ficaram sem confirmação. [Calibração anterior](PHASE_04.1.1_CALIBRATION.md)

## Janelas aninhadas de VIDEO_06

FFprobe forneceu PTS e o FFmpeg decodificou a cadência original de 30 FPS. OpenCV mediu distância L1 entre proxies cinza 64 × 96, normalizada por área e intensidade, com limiar 0,15. O tempo é uma execução por janela, inclui a extração do proxy e exclui a leitura comum de PTS, a revisão e o áudio. As seis âncoras do trecho central foram detectadas nas três janelas.

| Janela da fonte | Quadros | Candidatos acima do limiar | Candidatos por minuto de fonte | Tempo |
| --- | ---: | ---: | ---: | ---: |
| [14,23) · 9 s | 270 | 35 | 233,3 | 2,609 s |
| [8,5;28,5) · 20 s | 600 | 42 | 126,0 | 2,468 s |
| [3,5;33,5) · 30 s | 900 | 65 | 130,0 | 2,664 s |

No trecho central, 29 picos adicionais se concentram após 21,566667 s, durante a movimentação pelo cenário. Use os 20–30 s para triagem de contexto e revise candidatos em sequência curta, sobretudo em planos com movimento rápido. A primeira revisão detalhada continua com janelas de aproximadamente 9 s. Os tempos isolados não sustentam uma conclusão de velocidade relativa. A comparação de profundidade e tokens em 20/30 s a 24 FPS solicitados aguarda autorização externa e controle de tamanho do inline. O limite visual existente de 5–15 s foi preservado.

## Provas locais em outras referências

O operador confirmou o uso local de VIDEO_10 e VIDEO_13. A janela inicial [0,9) foi usada nos dois vídeos, com 18 amostras visuais a 2 FPS, seguidas de 24 quadros consecutivos em um ponto selecionado de cada vídeo. O FFmpeg mediu os mixes de 9 s. As provas avaliam a transferência do procedimento local e o tipo de evidência obtida. A comparação semântica multimodal entre modelos nestes vídeos ainda está pendente.

| Referência | Cobertura e medição | Observação localizada | Limitação |
| --- | --- | --- | --- |
| VIDEO_10 | Fonte de 30 FPS. Detalhe em [8,0;8,8). −14,2 LUFS e −1,4 dBTP no mix. | Enquadramentos entre sala e cozinha preservam a leitura da silhueta. No detalhe, alterna a abertura da boca, muda a escala da legenda e mantém a separação cromática entre gato e fundo. | Projeção e materiais do render de origem, além do alinhamento fonético, não foram verificados. |
| VIDEO_13 | Fonte de 24 FPS. Detalhe em [6,25;7,25). −13,6 LUFS e −0,8 dBTP no mix. | A silhueta do avatar mantém gesto e pose praticamente fixos enquanto a nota e o texto mudam. A rua permanece legível e o motivo do dinheiro fica claro. | A rigidez é perceptível nessa tomada. Intenção da pose, colisões e comportamento do rig de origem continuam indeterminados. |

Versões por SHA-256, mapeamento privado de arquivos e quadros derivados ficam fora do Git. [Evidências e critérios iniciais](STUDIO_DNA_EVIDENCE.md)

## WeMM-Video-2B GGUF no WSL2

| Item | Resultado e condição |
| --- | --- |
| Blackwell | RTX 5060, CC 12.0/SM120, driver 621.01. CUDA 12.8 introduziu suporte de compilação a SM120. No WSL2, use o driver NVIDIA do Windows e um toolkit CUDA compatível com a distribuição, sem instalar driver Linux. |
| Instalação | Autorizada pelo operador. A primeira chamada sem elevação retornou que o WSL não estava instalado. Após a tentativa de elevação, o WSL reportou versão 3.0.5 e kernel 6.18.58.1-1. O registro do Ubuntu 24.04 via instalador retornou sucesso com reinicialização necessária. A execução da distribuição continua por verificar após o boot. |
| Quantização e recursos | Bundle Apache-2.0, opção GGUF Q4_K_M, com componentes de linguagem, visão e áudio na mesma revisão, 4,95 GiB em arquivos. Host com 15,89 GiB de RAM e 1,37 GiB disponíveis na amostra. GPU com 8.151 MiB totais e 3.946–5.633 MiB livres nas duas leituras. Os picos de RAM e VRAM do runtime seguem sem medição. |
| Offloading | O runtime Linux documenta CMake 3.20+, C++17, Git, Python 3.10+, FFmpeg, build CUDA com `--cuda-architectures 120` e offload configurável por `--gpu-layers`. Compile com paralelismo conservador. Teste texto sintético, imagem/vídeo e WAV com poucas camadas em GPU antes de aumentar o offload. Registre camadas realmente transferidas, RAM/VRAM de pico, latência e eventual OOM. |
| Vídeo, áudio e FPS | O launcher documenta entrada de vídeo, áudio e vídeo com áudio. Isso estabelece a interface declarada. A inferência, cobertura semântica, amostragem efetivamente recebida e qualidade dependem do teste local. Registre os quadros/timestamps selecionados pelo pré-processamento, além de FPS da fonte e vazão. Use um clipe sintético com marcadores por quadro antes de repetir [14,23) no VIDEO_06. |

Depois do boot, verificar `wsl --list --verbose`, concluir o primeiro início do Ubuntu 24.04 e testar `nvidia-smi` na distribuição. Antes de compilar ou baixar pesos, conferir memória livre novamente, fixar as revisões oficiais e preparar armazenamento local privado. Medir primeiro em mídia sintética e comparar vídeo, WAV e fluxo conjunto em VIDEO_06 somente se os testes estiverem estáveis.

[Instalação Microsoft](https://learn.microsoft.com/en-us/windows/wsl/install) · [Tabela de GPUs NVIDIA](https://developer.nvidia.com/cuda/gpus) · [CUDA 12.8](https://docs.nvidia.com/cuda/archive/12.8.0/cuda-toolkit-release-notes/) · [CUDA no WSL](https://docs.nvidia.com/cuda/wsl-user-guide/index.html) · [Runtime WeMM](https://github.com/Tencent/WeMM-Video/blob/main/native/README.md) · [GGUF oficial](https://huggingface.co/tencent/WeMM-Video-2B-GGUF)
