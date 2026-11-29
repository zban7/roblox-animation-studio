# Fase 04.1.2 · WeMM local no Ubuntu 24.04

Em 29/11/2026, o operador confirmou WSL2 e Ubuntu 24.04 LTS funcionando. No terminal Ubuntu, a RTX 5060 reportou KMD 621.01, CUDA UMD 13.5, 8.151 MiB totais, 1.202 MiB ocupados e 6.949 MiB livres. Essa leitura descreve o host antes do benchmark. O `nvcc` instalado e o pico do modelo ainda precisam ser medidos.

A sessão Codex confirmou o checkout e a referência remota em `30558d4de4fcd4c04a13267129e5ecc7dcb06161`. O acesso ao Ubuntu por `wsl.exe` retornou `Wsl/E_ACCESSDENIED`. A política da sessão rejeitou o pedido de execução fora do sandbox. A instalação de dependências, a compilação e a inferência ficaram pendentes. O Studio DNA e a skill mantêm as capacidades já validadas. Nenhuma mídia foi enviada a um serviço.

## Instalação a retomar em uma sessão Ubuntu autorizada

A RTX 5060 é SM120 e o suporte de compilação começou no CUDA 12.8. Para instalação nova, o pacote NVIDIA `cuda-toolkit-13-5` existe para Ubuntu 24.04 x86-64 e corresponde à versão UMD informada. Se já houver um toolkit compatível, verifique `nvcc --version` e `nvcc --list-gpu-code` antes de instalar. A etapa de build depende do compilador e da revisão do llama.cpp usada pelo WeMM. O driver vem do Windows. Para evitar instalar driver dentro do WSL, revise a simulação APT antes de confirmar.

```bash
/usr/lib/wsl/lib/nvidia-smi
command -v nvcc && nvcc --version
free -h
df -h ~

sudo apt-get update
sudo apt-get install --no-install-recommends build-essential cmake git python3 python3-venv ffmpeg time wget

# Execute este bloco se faltar um toolkit compatível.
wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2404/x86_64/cuda-keyring_1.1-1_all.deb
sudo dpkg -i cuda-keyring_1.1-1_all.deb
sudo apt-get update
apt-get -s install --no-install-recommends cuda-toolkit-13-5
# Confirme que o plano contém somente o toolkit e suas dependências, sem driver Linux.
sudo apt-get install --no-install-recommends cuda-toolkit-13-5
export PATH="/usr/local/cuda-13.5/bin:$PATH"

nvcc --version
nvcc --list-gpu-code | grep -w sm_120
```

Use um checkout isolado no sistema de arquivos Linux. Registre o SHA Git do runtime e o SHA do snapshot Hugging Face. O build oficial fixa a revisão do llama.cpp. Reserve espaço para o toolkit, compilação e os 4,95 GiB do bundle GGUF. Registre a RAM livre antes da compilação e limite o paralelismo inicial.

```bash
mkdir -p "$HOME/roblox-wemm"
cd "$HOME/roblox-wemm"
git clone https://github.com/Tencent/WeMM-Video.git
cd WeMM-Video
git rev-parse HEAD
CMAKE_BUILD_PARALLEL_LEVEL=2 python3 native/build.py --backend cuda --cuda-architectures 120
export PATH="$PWD/native/install-cuda/bin:$PATH"

python3 -m venv .venv-gguf
source .venv-gguf/bin/activate
python -m pip install huggingface_hub
python native/run_hf.py --help
model=tencent/WeMM-Video-2B-GGUF
rev=$(python -c 'from huggingface_hub import HfApi; print(HfApi().model_info("tencent/WeMM-Video-2B-GGUF").sha)')
printf 'Revisão GGUF: %s\n' "$rev"
test -n "$rev"
python native/run_hf.py --repo-id "$model" --revision "$rev" --gpu-layers 8 \
  --prompt 'Reply with the number after seven.' --output smoke-text.json
export HF_HUB_OFFLINE=1
```

A prova textual prepara o cache local dos três componentes e isoladamente verifica carga, geração e a possibilidade de inspecionar o offload no log. Use um diretório de resultados privado e nomes de saída novos. Se o processo atingir o limite de memória, registre o erro e isole a modalidade antes de aumentar o offload.

[Guia oficial WeMM](https://github.com/Tencent/WeMM-Video/blob/main/native/README.md) · [GGUF 2B](https://huggingface.co/tencent/WeMM-Video-2B-GGUF) · [CUDA no WSL](https://docs.nvidia.com/cuda/wsl-user-guide/index.html) · [Pacotes NVIDIA para Ubuntu 24.04](https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2404/x86_64/)

## Provas e métricas

Revalidei no Windows os arquivos sintéticos existentes. O MP4 mudo tem 108 quadros em 4,5 s a 24 FPS, com cortes de referência já registrados em 1,25 e 3,00 s. O FFmpeg confirmou três onsets em 0,750021, 2,250021 e 3,750021 s. O marcador adicional em 4,522667 s coincide com o fechamento do filtro no fim da faixa. Os 17 testes existentes passaram em modo offline, com conexões bloqueadas no processo de teste. A invocação inicial herdou um proxy SOCKS para o qual o ambiente Python não tinha `socksio`. [Calibração sintética anterior](PHASE_04.1.1_INLINE_VIDEO.md)

No Ubuntu, prepare a versão audiovisual da mesma janela, o vídeo sem áudio e o WAV PCM. Execute três provas independentes, com as opções upstream `--video`, `--audio` e `--video-audio`. Comece com `--max-frames 16` nos passes de vídeo e peça, em inglês, ordem e timestamps aproximados de mudanças de cor, trajetória do quadrado ou eventos sonoros, conforme a modalidade. Omita a contagem e os tempos esperados do prompt. Calibre a evidência pela presença das duas transições, direção do movimento, três pulsos e ordem das alturas. Registre falsos positivos, omissões e erros de tempo por evento pareado.

Em cada execução, envolva o launcher com `/usr/bin/time -v` para latência de parede e RSS máximo reportado. Registre a memória disponível do Ubuntu antes e durante a execução. Em outro terminal, obtenha a VRAM de base e amostras do total usado com `nvidia-smi --query-gpu=timestamp,memory.used,memory.free --format=csv -lms 200`. O delta sobre a base é uma estimativa da GPU compartilhada. Registre camadas offloaded e capture o log. Extraia a contagem e os PTS dos quadros realmente entregues ao encoder a partir do log ou instrumentação do pré-processamento upstream. Calcule a cadência média pelo número de quadros dividido pela duração da janela e reporte a distribuição dos PTS quando houver amostragem não uniforme. O limite de 16 e os 24 FPS da fonte são parâmetros. Qualquer métrica não observada fica indeterminada.

Com a porta sintética satisfeita, faça os mesmos três passes em VIDEO_06 [14,23), mantendo o recorte e saídas locais. Adicione 14 s aos offsets reportados para comparar com o PTS original. Compare a cobertura dos seis cortes, antecipação e efeitos dos dois espirros, tela tripla, narração e efeitos percebidos. Use as âncoras publicadas para avaliação posterior, sem fornecer esses eventos no prompt do WeMM.

| Método em VIDEO_06 [14,23) | Evidência atual |
| --- | --- |
| Hydrogen manual | Erro médio de 18,2 ms nas seis âncoras comparadas. Os relatos detalham atuação e causalidade. Hipóteses internas permanecem separadas. |
| Flash Lite, 8 FPS solicitados | 3/6 cortes, 33,3 ms de erro médio nos pareamentos, 6,719 s na chamada histórica. Identificou os dois espirros e a tela tripla. |
| Método híbrido | 6/6 cortes em revisão da fonte a 30 FPS. Acrescenta evidência visual e medições sonoras. Atribuição de efeitos no mix exige revisão dirigida. |
| WeMM local | Pendente. Cadência efetiva, RAM, VRAM, latência, precisão, omissões e compreensão sonora ainda não observadas nesta máquina. |

[Calibração híbrida e PTS](PHASE_04.1.2_HYBRID.md) · [Studio DNA](STUDIO_DNA.md)
