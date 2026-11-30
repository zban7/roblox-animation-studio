# Fase 04.1.2 · Recuperação e calibração complementar do HPE

## Checkout e ambiente

O checkout Windows estava em `6f35a6d`, com sete arquivos modificados e sete não rastreados. Preservei os 14 arquivos em uma cópia local conferida por SHA-256 e num stash dedicado. Caches e checkpoints existentes ficaram em seus diretórios. A branch avançou por fast-forward para `4f945612a7ce04e8d65c559eebf7c2344b5342d3`. Os cinco arquivos Python que ainda estavam fora do índice tinham blobs idênticos aos publicados. Os dois módulos Python já rastreados também eram idênticos à ponta publicada. As diferenças remanescentes eram de documentação e estão na cópia local.

Os 29 testes passaram no checkout do commit publicado com o ambiente Windows reutilizado. O `doctor` confirmou FFmpeg/FFprobe 9.1, NumPy 2.2.6, OpenCV 4.14.0.94, Librosa 0.11.0 e Faster Whisper 1.2.1. A sessão Windows detectou a RTX 5060, driver 621.01, com 8.151 MiB totais e 911–1.748 MiB livres nas leituras iniciais. No WSL, uma execução pontual aprovada confirmou Ubuntu 24.04, CUDA 13.5.37, cerca de 7 GiB de RAM disponível, os binários WeMM e os três GGUF do snapshot fixado. O teste CUDA histórico usou cerca de 2.817 MiB adicionais só para texto, e o passe audiovisual do VIDEO_06 chegou a 6.864 MiB compartilhados. Esses valores orientam o limite dos novos testes. [Benchmarks CUDA anteriores](PHASE_04.1.2_WEMM.md)

## Cortes, transições e movimento

PySceneDetect 0.6.7.1 rodou em um diretório de dependências isolado. Usei a mesma geometria de 160 × 288 e os PTS do FFprobe. O HPE recebeu luma, e o comparador recebeu BGR para usar seus componentes de cor. O trecho real foi VIDEO_06 [14,23), com SHA-256 conferido contra o registro privado e seis cortes revisados. Os tempos da tabela medem somente o detector PySceneDetect em quadros já decodificados.

| Método | Âncoras do VIDEO_06 | Candidatos adicionais | Prova sintética de flash, corte e fade |
| --- | ---: | ---: | --- |
| HPE | 6/6 | 0 | Tipificou o flash em 0,600 s, o corte em 1,167 s e o fade em 2,433 s. Marcou a volta abrupta após o preto como corte em 2,933 s. |
| Content, padrão | 6/6 em 0,125 s | 0 | Marcou o flash como corte, captou o corte de 1,167 s e omitiu a volta do preto. |
| Content, `min_scene_len=1` | 6/6 em 0,128 s | 33 | Marcou a entrada e a saída do flash, além do corte de 1,167 s. |
| Adaptive, padrão e `min_scene_len=1` | 5/6 em 0,125 e 0,124 s | 0 | Captou corte e volta do preto. Com espaçamento de um quadro, marcou os dois lados do flash. |
| Threshold, padrão | 0/6 em 0,023 s | 0 | Marcou 2,700 s, dentro do intervalo de preto entre a descida e o retorno. |

O Content padrão é uma segunda leitura útil para conferir o controle. Sua distância mínima entre eventos influencia o resultado e precisa de controles com cortes próximos. O experimento manteve o HPE como passagem padrão, com revisão de flashes e transições na fonte. [Detectores do PySceneDetect](https://www.scenedetect.com/api/)

No rastreamento, comparei OpenCV TrackerMIL com a região anotada e Lucas–Kanade/RANSAC do HPE. Em uma textura com translação e mudança progressiva de escala, o HPE rastreou os 14 quadros posteriores à semente antes do corte imposto, com IoU mínima de 0,911 e 0,074 s. O MIL devolveu 14 caixas, com IoU máxima de 0,262 e 0,418 s. Ao ocultar o alvo nos quadros 8–10, o HPE interrompeu no quadro 8. O MIL continuou emitindo caixas na oclusão e teve IoU zero nos quatro quadros seguintes. A calibração histórica do mesmo avatar em VIDEO_06 dá evidência de continuidade e perda de apoio, com erro de localização real ainda indeterminado. Mantenha as regiões vinculadas a uma identidade anotada e confirme reaparições na fonte. [Calibração de regiões no HPE](PHASE_04.1.2_HPE.md#regiões-de-objeto-corpo-e-rosto)

## Áudio local e separação

No WAV do VIDEO_06, o HPE reproduziu **25 candidatos de onset e 18 janelas de energia**, incluindo os candidatos em 16,74 e 19,68 s próximos dos dois acontecimentos do controle. A cadeia usa FFmpeg/NumPy. Uma prova com pYIN em tom de 220 Hz retornou 219,68 Hz com JIT e cache Numba limpo, e também com JIT desabilitado em processo independente. No mesmo WAV real, o caminho legado terminou em 36,15 s num processo novo com JIT, cache privado dedicado e uma thread Numba, produzindo 901 leituras RMS, 40 onsets e 497 candidatos de pitch do mix. A falha nativa anterior deixou de ocorrer com esse procedimento. Sua causa específica continua indeterminada. O HPE segue com suas medidas sem JIT e o ambiente instalado foi preservado.

O baseline de separação harmônica/percussiva usou STFT de 512 amostras, avanço de 128, medianas de 17 células e máscara quadrática, a 16 kHz. No sintético com fundo tonal e três transientes isolados conhecidos, o SI-SDR do componente de efeito subiu de **−16,96 para +16,54 dB** em 0,042 s. Os três onsets foram recuperados com e sem separação. O residual acrescentou um pico no fim da pista. No mix real, o componente percussivo manteve 16,74 e 19,68 s e aumentou os candidatos de 25 para 39 em 0,145 s. A separação por textura é uma prova controlada, com ganho de identificação no mix real ainda sem evidência. O mix original continua sendo a fonte de escuta e atribuição.

O código do AudioSep tem licença MIT. A distribuição do checkpoint e os termos de reaproveitamento dos pesos precisam de confirmação específica. O pipeline oficial usa ambiente Conda e configuração de áudio a 32 kHz para o checkpoint descrito. A prova deve medir ganho contra stem conhecido, vazamento, artefatos e alinhamento em CPU ou com margem de GPU comprovada. [Licença AudioSep](https://github.com/Audio-AGI/AudioSep/blob/main/LICENSE) · [Runtime e checkpoint](https://github.com/Audio-AGI/AudioSep) · [Arquivo do checkpoint](https://huggingface.co/spaces/Audio-AGI/AudioSep/blob/main/checkpoint/audiosep_base_4M_steps.ckpt)

## Transição para a 04.2

O [roadmap](PRODUCTION_ROADMAP.md#arquitetura-planejada-do-estúdio) registra a responsabilidade dos 11 módulos e seus pontos de integração com Blender, Three.js/R3F e Remotion. O [protocolo de 12 passagens](REFERENCE_STUDY_PROTOCOL.md) liga cobertura, lacunas e revisão aos contratos do Studio DNA. A próxima atividade é conciliar ID, versão e escopo das 17 referências. A execução desta rodada ficou nas provas sintéticas e no recorte autorizado de VIDEO_06. O lote integral permanece por iniciar.
