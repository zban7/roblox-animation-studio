# Fase 04.1.2 — Hybrid Perception Engine

Para a revalidação dos 29 testes e as comparações complementares, consulte o [relatório de retomada](PHASE_04.1.2_FINALIZATION.md).

## Resultado

O HPE acrescenta uma passagem offline ao CLI multimodal. Em VIDEO_06 [14,23), processou 270/270 quadros a 30 FPS e encontrou os seis cortes revisados. A ablação no mesmo proxy de 160 × 288 reduziu candidatos de 37 para 6, com os mesmos PTS das seis âncoras. A comparação histórica em 64 × 96 tinha 35 candidatos, 29 deles no movimento contínuo após o último corte. O ajuste ao controle usa diferença de luminância e contraste com a mediana vizinha. O escore bruto continua disponível para revisão.

| Método em VIDEO_06 | Cortes pareados | Erro médio dos pares | Latência observada |
| --- | ---: | ---: | ---: |
| Diferença simples, mesmo proxy do HPE | 6/6 | 0 ms | Reaproveitou os quadros decodificados |
| HPE, DIS e quatro regiões | 6/6 | 0 ms | 2,89 s visuais |
| Hydrogen manual | 6/6 | 18,2 ms | Indisponível |
| Flash Lite, 8 FPS solicitados | 3/6 | 33,3 ms | 6,719 s na chamada histórica |
| WeMM audiovisual, 16 quadros | 3/6 | 188,9 ms | 35,20 s |

Os seis cortes do HPE foram pareados por igualdade de PTS, com zero falsos positivos na amostra de calibração. A inspeção dos quadros estabeleceu as âncoras antes do ajuste. O Flash Lite reconheceu os dois espirros e a tela tripla. O relato manual do Hydrogen detalhou atuação e usou evidência sonora textual. O WeMM recuperou parte do enredo, descreveu a tela tripla com dois painéis e caracterizou sons de modo inconsistente. O HPE localiza mudanças para revisão. As latências cobrem trabalhos diferentes.

O WSL retornou `Wsl/E_ACCESSDENIED` e a aprovação de execução externa foi rejeitada automaticamente nesta sessão. A configuração de 16 quadros permanece a única medição WeMM. A progressão 32/64, 108/216, as janelas curtas de inferência e o agrupamento de WAV a 0,5 s seguem como provas condicionadas ao acesso. O WeMM permanece complementar para leitura exploratória. [Prova CUDA anterior](PHASE_04.1.2_WEMM.md) · [Calibração temporal](PHASE_04.1.2_TEMPORAL_PERCEPTION.md)

## Cena, fluxo e profundidade

Os sintéticos recuperaram um corte, um flash com retorno da composição e um fade curto a partir do escuro, todos com PTS conservados. O flash usa brilho e retorno de aparência em um quadro, que também pode ocorrer em inserções breves. Dissolves, VFX e transições com luminância intermediária exigem revisão. A documentação do PySceneDetect oferece alternativas em HSV, histogramas e comparação adaptativa. A inspeção do método motivou a ablação em OpenCV. O pacote PySceneDetect ficou sem teste direto. [Detectores PySceneDetect](https://www.scenedetect.com/docs/latest/api/detectors.html) · [Licença](https://github.com/Breakthrough/PySceneDetect/blob/main/LICENSE)

| Prova no proxy de 160 × 288 | Farnebäck | DIS | Lucas–Kanade + RANSAC |
| --- | ---: | ---: | --- |
| Translação global sintética de (3, −2) px | Erro mediano 0,00012 px | Erro mediano 0,146 px | Translação estimada (2,988, −2,027) px, 180 correspondências |
| Interior de objeto sintético com movimento independente | Erro mediano 7,35 px | Erro mediano 6,89 px | Transformação predominante com 164 de 173 pontos válidos |
| VIDEO_06 [14,23) | 4,08 s visuais | 2,69 s visuais | Suporte suficiente em 204 de 263 pares sem corte |

DIS é a configuração inicial pela latência real. Farnebäck fica disponível para ablação. Ambos tiveram erro alto sobre o movimento independente sintético. A transformação global 2D mede aparência e pode conter paralaxe, deslocamento do assunto e erros de estimação. Velocidade, direção e aceleração usam pixels do proxy e segundos de PTS. A grade de 3 s com 1 s de sobreposição marcou quatro janelas de detalhe alto em VIDEO_06. A passagem computacional registrou 270 quadros processados, zero entregues a modelo e zero revistos semanticamente pelo comando. As contagens de revisão humana são registradas à parte. [OpenCV DIS](https://docs.opencv.org/4.x/de/d4f/classcv_1_1DISOpticalFlow.html) · [Torchvision RAFT](https://docs.pytorch.org/vision/stable/models/raft.html)

## Objeto, corpo e rosto

O rastreamento parte de uma região anotada, registra caixa, PTS, escala e suporte e interrompe a identidade ao cruzar um corte candidato ou perder pontos consistentes. O ensaio sintético recuperou uma translação e interrompeu o ID no corte. No VIDEO_06, a primeira face acompanhou 38 quadros após a semente até 16,566667 s e parou no corte. Capacete e tronco acompanharam 38 quadros cada no mesmo plano. A segunda face acompanhou seis quadros após a semente e perdeu suporte após 19,6 s. O ensaio mede continuidade. O erro de caixa em mídia real permanece indeterminado.

Revise olhos, boca, articulações, preparação, reação e contato em quadros originais consecutivos. Use os recortes nativos nas ações rápidas e nas perdas de rastreio. Inclinação, olhar, lip-sync, oclusão, pose e interpenetração dependem da evidência visível. A geometria 2D permanece uma observação da imagem. [MediaPipe Pose](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker) · [MediaPipe Face](https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker)

## Som e música

O HPE mede um WAV PCM privado com FFmpeg e NumPy. Registra EBU R128, silêncio, fluxo espectral com passo de 10 ms, RMS, energia por banda e candidatos a batidas quando a periodicidade sustenta uma estimativa. A prova sintética de 120 BPM foi recuperada dentro de 3 BPM. O silêncio não ativou candidatos. A tentativa com Librosa neste ambiente falhou na pilha nativa Numba. O caminho legado foi preservado e a nova análise usa o WAV FFmpeg com o cálculo NumPy.

Em VIDEO_06 foram medidos 25 candidatos de onset, 18 janelas de energia e quatro proximidades entre mudança visual e onset. Os candidatos mais próximos dos marcadores híbridos prévios de 16,77 e 19,70 s ficaram em 16,74 e 19,68 s. A aproximação ajuda a localizar escuta e tem origem sonora indeterminada. A periodicidade ficou abaixo do limiar de BPM. Faster Whisper CPU reutilizou pesos locais e retornou 31 palavras com timestamps. Fala, origem dos efeitos, eventos candidatos e batidas continuam com evidência separada.

| Passe em VIDEO_06 | Latência total | Tempo de áudio | Pico de RAM do processo Python |
| --- | ---: | ---: | ---: |
| Visual DIS e regiões | 3,23 s | — | 61,3 MiB |
| Visual, regiões e mix | 3,90 s | 0,25 s | 60,6 MiB |
| Visual, mix e palavras Faster Whisper CPU | 6,50 s | 3,44 s | 232,9 MiB |

As amostras usaram timeline em cache. Os picos excluem filhos FFmpeg. O HPE usou CPU e o consumo de VRAM de sistema ficou sem medição. Houve zero requisições de inferência remota e zero tokens de API.

## Transferência

A calibração reaproveitou os recortes [0,9) autorizados de VIDEO_10 e VIDEO_13. A comparação visual de quadros anteriores e posteriores abrangeu a união dos candidatos dos dois detectores.

| Recorte | Quadros | Candidatos brutos → HPE | Tempo visual | Onsets candidatos |
| --- | ---: | ---: | ---: | ---: |
| VIDEO_10 [0,9) | 270 | 8 → 8 | 1,90 s | 32 |
| VIDEO_13 [0,9) | 216 | 7 → 6 | 1,56 s | 25 |

Em VIDEO_10 foram claras a passagem para a composição afastada em 2,666667 s e a transição para o piso quadriculado em 5,666667 s. Os candidatos em 2,333333 e 2,500000 s coincidem com ações rápidas na mesma composição geral e pedem quadros adicionais. Em VIDEO_13, a transição da rua para o quarto em 3,041667 s e o retorno à rua em 5,958333 s ficaram claros. O candidato removido em 1,083333 s é adjacente ao primeiro reenquadramento, com o mesmo personagem e cenário. O caso de 2,333333 s permanece ambíguo. Precisão e recall integrais desses recortes exigem revisão independente de toda a janela. A redução 37 → 6 de VIDEO_06 tem alcance local.

## Tecnologias e limites

| Tecnologia | Decisão |
| --- | --- |
| OpenCV, FFprobe, FFmpeg e NumPy | Aprovados no controle para triagem por PTS, movimento aparente e acústica. |
| PySceneDetect | Alternativa para comparação em HSV e fades graduais após validar pacote e versão. |
| RAFT Small e Large | Adiados. Validar pesos, versão TorchVision/CUDA, VRAM e erro residual antes de adotar. Small tem prioridade caso a ablação justifique. |
| MediaPipe | Adiado para personagens estilizados. As regiões com anotação e os quadros nativos já integram o fluxo. |
| Demucs e AudioSep | Separação a avaliar em prova isolada. Demucs tradicional fornece categorias musicais, e o stem residual pode conter múltiplas fontes. AudioSep separa por descrição. Antes de instalar, verifique código, pesos e uso comercial. Compare vazamento, artefatos e sincronia contra o mix original. |
| YAMNet | Candidato com 521 classes, janela de 0,96 s e passo de 0,48 s. Exige modelo local, classificação revisada e ferramentas de tempo mais fino. |
| Gemini e WeMM | Complementares por modalidade. As comparações publicadas usam evidência histórica autorizada. |

[Demucs](https://github.com/facebookresearch/demucs) · [AudioSep](https://github.com/Audio-AGI/AudioSep) · [YAMNet](https://www.tensorflow.org/hub/tutorials/yamnet)

## Validação e passagem para 04.2

Os 29 testes passaram no ambiente Windows antes da interrupção. Incluem regressões do pipeline e provas sintéticas de corte, flash, fade, movimento, rastreamento, PTS, sobreposição e áudio. A versão para publicação foi recomposta a partir das alterações registradas após a indisponibilidade do ambiente. A reexecução dos testes no checkout publicado exige um executor disponível.

Para divergências, localize o acontecimento e consulte os PTS, a modalidade original e a região relevante. Use o comando `review` para registrar atribuição e resultados concorrentes e use os contratos do Studio DNA para manter fatos, inferências e casos inconclusivos. A 04.2 começa pela conciliação privada de ID, hash e autorização das 17 referências. A triagem local e a revisão visual começam por fontes confirmadas. [Pipeline](MULTIMODAL_ANALYSIS_PIPELINE.md) · [Studio DNA](STUDIO_DNA.md) · [Roadmap](PRODUCTION_ROADMAP.md)
