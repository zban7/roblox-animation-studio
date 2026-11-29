# Fase 04.1.2 · WeMM local no Ubuntu 24.04

Em 29/11/2026, o operador confirmou WSL2 e Ubuntu 24.04 LTS funcionando. No terminal Ubuntu, a RTX 5060 reportou KMD 621.01, CUDA UMD 13.5, 8.151 MiB totais, 1.202 MiB ocupados e 6.949 MiB livres. Essa leitura descreve o host antes da instalação do toolkit e do benchmark.

A sessão Codex anterior confirmou o checkout e a referência remota em `30558d4de4fcd4c04a13267129e5ecc7dcb06161`. O acesso ao Ubuntu por `wsl.exe` retornou `Wsl/E_ACCESSDENIED`. A política daquela sessão rejeitou a execução fora do sandbox. A instalação, a compilação e a inferência ficaram para a retomada.

## Retomada a partir de `c8412c5`

Nesta sessão, `wsl -d Ubuntu-24.04 -- nvidia-smi` retornou `Wsl/E_ACCESSDENIED` no sandbox e funcionou após aprovação da execução externa. A RTX 5060 reportou KMD 621.01, CUDA UMD 13.5 e 1.243 MiB ocupados dos 8.151 MiB disponíveis. O compilador CUDA ainda estava ausente nessa leitura. O Ubuntu tinha 7,1 GiB de RAM disponível e 954 GiB livres no sistema de arquivos virtual. A sincronização por fast-forward conservou o relatório local original em backup e incorporou o mesmo conteúdo como arquivo rastreado.

O `dpkg-query` confirmou `build-essential`, `cmake`, `git`, `python3`, `python3-venv`, `ffmpeg`, `time` e `wget` em Ubuntu 24.04. A simulação verificou 79 novos pacotes para o toolkit, zero atualizações, zero remoções e ausência de pacotes de driver NVIDIA Linux. O `cuda-driver-dev-13-5` contém arquivos de desenvolvimento para vinculação do toolkit. O driver em uso vem do Windows.

O APT concluiu a instalação de `cuda-toolkit-13-5` (`13.5.0-1`). O `nvcc` retornou `13.5.37` e listou `sm_120`. Antes do build, havia 7,1 GiB de RAM e 6.817 MiB de VRAM livres. O CMake 3.28.3 detectou GNU 13.3.0 e CUDA 13.5.37. O backend CUDA da revisão fixada ajustou a arquitetura solicitada `120` para `120a`.

## Instalação e compilação

A RTX 5060 é SM120 e o suporte de compilação começou no CUDA 12.8. Para instalação nova, o pacote NVIDIA `cuda-toolkit-13-5` existe para Ubuntu 24.04 x86-64 e corresponde à versão UMD informada. Se já houver um toolkit compatível, verifique `nvcc --version` e `nvcc --list-gpu-code` antes de instalar. A etapa de build depende do compilador e da revisão do llama.cpp usada pelo WeMM. O driver vem do Windows. Para evitar instalar driver dentro do WSL, revise a simulação APT antes de confirmar.

```bash
/usr/lib/wsl/lib/nvidia-smi
command -v nvcc && nvcc --version
free -h
df -h ~

dpkg-query -W build-essential cmake git python3 python3-venv ffmpeg time wget

# Execute este bloco se faltar um toolkit compatível.
wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2404/x86_64/cuda-keyring_1.1-1_all.deb
sudo dpkg -i cuda-keyring_1.1-1_all.deb
sudo apt-get update
apt-get -s install --no-install-recommends cuda-toolkit-13-5
# Confirme que o plano contém somente o toolkit e suas dependências, sem driver Linux.
sudo apt-get install --no-install-recommends --no-upgrade cuda-toolkit-13-5
export PATH="/usr/local/cuda-13.5/bin:$PATH"

nvcc --version
nvcc --list-gpu-code | grep -w sm_120
```

Use um checkout isolado no sistema de arquivos Linux. Registre o SHA Git do runtime e o SHA do snapshot Hugging Face. O build oficial fixa a revisão do llama.cpp. Reserve espaço para o toolkit, compilação e os 4,95 GiB do bundle GGUF. Registre a RAM livre antes da compilação e limite o paralelismo inicial.

| Componente | Revisão da retomada |
| --- | --- |
| WeMM-Video | `53628c07d30fd29e0339a9b10225c48e2507c484` |
| llama.cpp fixado pelo WeMM | `88aaf325a7026ac1127d0897394b0a3d6413dc2a` |
| `tencent/WeMM-Video-2B-GGUF` | `395e99f987a73915273943d4510e23004df7cede` |

O verificador upstream confirmou 21 arquivos do runtime e a revisão do llama.cpp. O snapshot GGUF foi baixado no cache Linux com os três componentes. As execuções de inferência usam `HF_HUB_OFFLINE=1` e saídas privadas.

```bash
mkdir -p "$HOME/roblox-wemm"
cd "$HOME/roblox-wemm"
git clone https://github.com/Tencent/WeMM-Video.git
cd WeMM-Video
git checkout --detach 53628c07d30fd29e0339a9b10225c48e2507c484
git rev-parse HEAD
python3 native/build.py --backend cuda --cuda-architectures 120 --jobs 2
export PATH="$PWD/native/install-cuda/bin:$PATH"

python3 -m venv .venv-gguf
source .venv-gguf/bin/activate
python -m pip install huggingface_hub==2.5.0
python native/run_hf.py --help
model=tencent/WeMM-Video-2B-GGUF
rev=395e99f987a73915273943d4510e23004df7cede
hf download "$model" language.gguf mmproj.gguf audio.gguf --revision "$rev"
export HF_HUB_OFFLINE=1
python native/run_hf.py --repo-id "$model" --revision "$rev" --gpu-layers 8 --context 4096 \
  --prompt 'Reply with the number after seven.' --output smoke-text.json
```

A prova textual usa o cache local dos três componentes e verifica carga, geração e offload no log. Use um diretório de resultados privado e nomes de saída novos. Se o processo atingir o limite de memória, registre o erro e isole a modalidade antes de aumentar o offload.

O build oficial terminou em 20 min 56,88 s, com RSS máximo de 874 MiB e dois jobs. O binário instalado carrega `libggml-cuda`, `libcudart.so.13`, `libcublas.so.13` e o `libcuda.so.1` do WSL. A prova offline respondeu `8` e transferiu 8/25 camadas para a RTX. A latência total foi 5,90 s, com RSS de 2.803 MiB e 3.944 MiB de pico de VRAM compartilhada sobre uma base de 1.127 MiB, um delta de 2.817 MiB. O Ubuntu mostrou 7.161 MiB de RAM disponível antes do teste e 6.634 MiB no mínimo amostrado.

[Guia oficial WeMM](https://github.com/Tencent/WeMM-Video/blob/main/native/README.md) · [GGUF 2B](https://huggingface.co/tencent/WeMM-Video-2B-GGUF) · [CUDA no WSL](https://docs.nvidia.com/cuda/wsl-user-guide/index.html) · [Pacotes NVIDIA para Ubuntu 24.04](https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2404/x86_64/)

## Provas e métricas

Revalidei no Windows os arquivos sintéticos existentes. O MP4 mudo tem 108 quadros em 4,5 s a 24 FPS, com cortes de referência já registrados em 1,25 e 3,00 s. O FFmpeg confirmou três onsets em 0,750021, 2,250021 e 3,750021 s. O marcador adicional em 4,522667 s coincide com o fechamento do filtro no fim da faixa. Os 17 testes existentes passaram em modo offline, com conexões bloqueadas no processo de teste. A invocação inicial herdou um proxy SOCKS para o qual o ambiente Python não tinha `socksio`. [Calibração sintética anterior](PHASE_04.1.1_INLINE_VIDEO.md)

No Ubuntu, prepare a versão audiovisual da mesma janela, o vídeo sem áudio e o WAV PCM. Execute três provas independentes, com as opções upstream `--video`, `--audio` e `--video-audio`. Comece com `--max-frames 16` nos passes de vídeo e peça, em inglês, ordem e timestamps aproximados de mudanças de cor, trajetória do quadrado ou eventos sonoros, conforme a modalidade. Omita a contagem e os tempos esperados do prompt. Calibre a evidência pela presença das duas transições, direção do movimento, três pulsos e ordem das alturas. Registre falsos positivos, omissões e erros de tempo por evento pareado.

Em cada execução, envolva o launcher com `/usr/bin/time -v` para latência de parede e RSS máximo reportado. Registre a memória disponível do Ubuntu antes e durante a execução. Em outro terminal, obtenha a VRAM de base e amostras do total usado com `nvidia-smi --query-gpu=timestamp,memory.used,memory.free --format=csv -lms 200`. O delta sobre a base é uma estimativa da GPU compartilhada. Registre camadas offloaded e capture o log. Cruze `native_video_metadata.source_frame_indices` em `<resultado>.json.evidence/request.json` com os PTS de todos os quadros do recorte lidos pelo FFprobe. Confirme a contagem do encoder na saída e calcule a cadência média pelo número de quadros dividido pela duração da janela. Registre a distribuição dos PTS quando houver amostragem não uniforme. Mantenha separados FPS da fonte, FPS solicitados, limite de quadros e cadência observada. Qualquer métrica não observada fica indeterminada.

Com a porta sintética satisfeita, faça os mesmos três passes em VIDEO_06 [14,23), mantendo o recorte e saídas locais. Adicione 14 s aos offsets reportados para comparar com o PTS original. Compare a cobertura dos seis cortes, antecipação e efeitos dos dois espirros, tela tripla, narração e efeitos percebidos. Use as âncoras publicadas para avaliação posterior, sem fornecer esses eventos no prompt do WeMM.

### Resultado sintético em duas rodadas

Os seis passes completaram com 8/25 camadas em CUDA, contexto 8.192 e quatro threads. Os passes visuais solicitaram 24 FPS, com limite de 16 quadros e orçamento de 2.097.152 pixels. O encoder recebeu 16 dos 108 quadros e produziu cadência média de **3,56 FPS** em 4,5 s. Os PTS foram de 0 a 4,458333 s, com intervalos de 0,291667 ou 0,333333 s. Os encoders de áudio nativo receberam 300 tokens de áudio por faixa, sem fallback. A segunda rodada alterou somente os prompts para separar observações visuais e sonoras e pedir respostas mais curtas.

| Rodada e modalidade | Latência total | RSS máx. MiB | RAM disponível inicial → mínima MiB | VRAM compartilhada base → pico MiB |
| --- | ---: | ---: | ---: | ---: |
| Inicial · Vídeo | 17,51 s | 2.803 | 7.268 → 6.515 | 1.318 → 4.336 |
| Inicial · WAV | 13,85 s | 2.832 | 7.253 → 6.439 | 1.207 → 6.554 |
| Inicial · Audiovisual | 15,91 s | 2.838 | 7.243 → 6.460 | 1.201 → 6.702 |
| Prompt focado · Vídeo | 7,68 s | 2.803 | 7.201 → 6.505 | 1.184 → 4.202 |
| Prompt focado · WAV | 8,46 s | 2.832 | 7.244 → 6.465 | 1.174 → 6.505 |
| Prompt focado · Audiovisual | 18,52 s | 2.838 | 7.224 → 6.453 | 1.174 → 6.652 |

- **Vídeo.** O primeiro passe identificou vermelho → verde → azul, com cortes relatados em 1,00 e 3,00 s. O erro médio dos dois pares foi 125 ms e a resposta terminou no limite de tokens. O segundo recuperou a trajetória esquerda → centro → baixo à direita, mas duplicou as trocas de cor e colocou todas entre 0,01 e 0,04 s.
- **WAV.** A referência contém três pulsos, em 0,75, 2,25 e 3,75 s, com alturas de aproximadamente 440, 880 e 660 Hz. O modelo ouviu bipes, relatou cinco e depois quatro, todos com a mesma altura percebida. A contagem e a descrição impediram parear inequivocamente os onsets por identidade do evento.
- **Audiovisual.** O primeiro passe adicionou um fundo amarelo-esverdeado, descreveu o quadrado como imóvel e afirmou silêncio. No segundo, localizou as duas trocas em 1,00 e 3,00 s, detectou quatro bipes de mesma altura e encerrou no limite de tokens. A estabilidade do runtime e a presença de sinais das duas modalidades sustentam uma prova exploratória em mídia real. A precisão temporal e a relação áudio-vídeo ainda exigem revisão por PTS e escuta.

### Comparação no VIDEO_06 [14,23)

O SHA-256 da fonte correspondeu ao manifesto local autorizado. O FFprobe confirmou 270 quadros a 30 FPS no recorte. Cada passe visual entregou 16 quadros de 384 × 672, com **1,78 FPS** efetivos. Na referência original, os PTS selecionados foram 14,000; 14,567; 15,167; 15,767; 16,367; 16,967; 17,567; 18,167; 18,767; 19,367; 19,967; 20,567; 21,167; 21,767; 22,367 e 22,967 s. Os passes com som usaram áudio nativo e 300 tokens de áudio por entrada. Os prompts pediram descrições por modalidade e omitiram as âncoras de referência.

| Rodada e modalidade | Latência total | RSS máx. MiB | RAM disponível inicial → mínima MiB | VRAM compartilhada base → pico MiB |
| --- | ---: | ---: | ---: | ---: |
| Inicial · Vídeo | 31,14 s | 2.844 | 7.132 → 6.415 | 1.206 → 4.445 |
| Inicial · WAV | 16,27 s | 2.829 | 7.258 → 6.478 | 1.205 → 6.487 |
| Inicial · Audiovisual | 35,20 s | 2.892 | 7.249 → 6.399 | 1.150 → 6.864 |
| Prompt focado · Vídeo | 23,68 s | 2.845 | 7.159 → 6.413 | 1.145 → 4.280 |
| Prompt focado · WAV | 16,12 s | 2.828 | 7.263 → 6.441 | 1.145 → 6.477 |
| Prompt focado · Audiovisual | 33,75 s | 2.892 | 7.199 → 6.376 | 1.146 → 6.755 |

As amostras de VRAM e `MemAvailable` foram coletadas aproximadamente a cada 200 ms durante cada processo. Os tempos são de parede e incluem carregamento, pré-processamento nativo e geração. A extração do recorte ocorreu antes dessa medição. Os dois passes visuais iniciais atingiram o limite de tokens. A rodada focada manteve as entradas e parâmetros para testar se pedidos mais concisos recuperariam a cobertura até o fim.

| Método em VIDEO_06 [14,23) | Cortes e leitura visual | Compreensão sonora |
| --- | --- | --- |
| Hydrogen manual | 6/6 âncoras comparadas, com erro absoluto médio de 18,2 ms. Relato detalhado de atuação e causalidade. | O relato manual detalhado usou evidência sonora textual. |
| Flash Lite, 8 FPS solicitados | 3/6 cortes, erro médio de 33,3 ms nos pareamentos, 6,719 s na chamada histórica. Identificou os dois espirros e a tela tripla. | A prova WAV separada recuperou a fala e o encadeamento narrativo, com caracterização limitada dos efeitos e erro de atribuição na frase final. |
| Método híbrido | 6/6 cortes em revisão da fonte a 30 FPS. Acrescentou imagens consecutivas para atuação, composição e partículas. | FFmpeg, Librosa e Faster Whisper forneceram medições do mix, onsets candidatos e palavras com tempos. A origem dos efeitos exige escuta dirigida. |
| WeMM local, vídeo inicial | 2/6 cortes, erro médio de 266,7 ms. Captou as mudanças de enquadramento iniciais, expressões e o tema visual da tempestade. | Passe mudo por desenho da prova. |
| WeMM local, audiovisual inicial | 3/6 cortes, erro médio de 188,9 ms. Identificou uma tela dividida de modo parcial e associou a tempestade à cidade. | A descrição concentrou-se em imagem e legendas. A rodada focada recuperou a narração, mas terminou antes de caracterizar os sons sem fala. |
| WeMM local, WAV | Passagem exclusivamente sonora. | Recuperou a cadeia narrada de espirros, furacão e terremoto. A primeira saída declarou ausência de efeitos. A segunda propôs ruído, clique, impacto e som eletrônico com atribuições incertas, sem caracterização confiável dos espirros audíveis. |

Foram pareadas por conteúdo as mudanças de enquadramento relatadas em 15 e 17 s com 14,866667 e 16,600000 s. O audiovisual inicial acrescentou a transição para a cidade em 18 s, ancorada em 17,966667 s. As três âncoras restantes ficaram sem par completo. O retorno ao avatar passou despercebido, a divisão foi descrita com dois painéis e a descida ficou incompleta ou foi descrita como escada. O texto sobre terremoto e a associação de imagens com a narração ficaram além do que a resolução temporal efetiva sustenta em alguns pontos. O passe visual focado alcançou o fim da janela, com timestamps em blocos de um segundo. O passe combinado focado ultrapassou o fim do recorte ao descrever um intervalo de 9 a 10 s e ainda terminou no limite de tokens.

As duas rodadas validam a execução local com CUDA nesta máquina. Use o WeMM como leitura semântica exploratória e confronte cortes, ações breves e áudio com as evidências do método híbrido. Os tempos de parede locais incluem trabalho diferente da latência histórica da API. As análises do recorte, mídias derivadas e logs ficaram no armazenamento local privado, com zero envio de mídia e zero consumo novo de API. Os 17 testes do pipeline multimodal passaram.

[Calibração Flash Lite](PHASE_04.1.1_CALIBRATION.md) · [Calibração híbrida e PTS](PHASE_04.1.2_HYBRID.md) · [Studio DNA](STUDIO_DNA.md)
