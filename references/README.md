# Referências audiovisuais da Fase 04

O [inventário](INVENTORY.csv) registra o controle interno INT-LOBBY-01. Para cada referência recebida, atribua um identificador estável por versão. Registre origem, data, responsável pelos direitos, estado e escopo da autorização. Aponte para o registro de autorização de acordo com a visibilidade do repositório. Quando houver métricas públicas verificáveis, registre consulta, plataforma, URL e data. Use campos vazios e observações para dados desconhecidos.

Guarde vídeos, capturas, transcrições integrais, cache e comprovantes privados no armazenamento autorizado. Use no CSV somente URLs públicas adequadas ao Git. Registre separadamente as permissões de análise local, compartilhamento com serviços e publicação de evidência. Para a origem privada, referencie o mesmo ID no registro local. A pasta [analysis](analysis/) contém derivados autorizados para publicação.

## Extração local e cache

Requisitos: Python 3.11+, FFmpeg e ffprobe. A análise lê o original e grava derivados em uma pasta de cache escolhida pelo operador. Use uma pasta privada fora do Git.

```sh
python3 references/analyze.py /caminho/privado/referencia.mp4 \
  --cache /caminho/privado/fase04/cache --jpegs
```

A pasta retornada usa SHA-256 do insumo e uma chave com versão das ferramentas, versão de esquema e opções. A saída só é disponibilizada após a extração completa e a conferência de contagem. Guarde o original e o cache no mesmo armazenamento autorizado para aproveitar a próxima execução. Omita `--jpegs` quando quiser apenas métricas, metadados e as faixas PCM.

| Arquivo | Conteúdo |
| --- | --- |
| `probe.json` | Formato, streams, taxas declaradas, resolução, DAR/SAR, codecs, start e tags de cor e idioma quando disponíveis. |
| `frames.csv` | Um registro por quadro apresentado do stream de vídeo selecionado. Índice base zero, ticks de apresentação e PTS do contêiner quando disponível, tempo relativo ao primeiro quadro, duração da fonte, tipo e métricas de proximidade. |
| `frames/00000000.jpg` | Derivados sequenciais para inspeção, quando solicitados. JPEG é proxy de revisão, limitado a 1080 × 1920 sem ampliar a fonte. Use decodificação nativa para coloração, detalhe e recortes que exigirem a resolução original. |
| `summary.json` | Hash, binários, modo de cadência observado, tempo-base, contagem e candidatos a corte. Lista streams de áudio e seus starts. Use taxa observada pelo intervalo entre primeiro e último PTS. Em VFR, use o PTS de cada quadro para marcação. |
| `audio-stream-N.wav` e `.log` | Um WAV PCM float por faixa. Medição EBU R128 com true peak e regiões abaixo de −45 dBFS com pelo menos 80 ms. Tempos do log relativos ao WAV; confira offset, priming e descontinuidades da faixa original antes de cruzar com o PTS do vídeo. |

A diferença média normalizada de cinza em 64 × 96 mede mudança entre quadros consecutivos. Uma diferença ≥0,15 entra na fila de candidatos. Pans rápidos, flashes e fades podem gerar falsos positivos ou omissões. Igualdade na miniatura indica igualdade do proxy. Revise os cortes em imagem e verifique orientação, cor e proporção nos arquivos com rotação ou pixels anamórficos. Por padrão o coletor seleciona o primeiro vídeo sem capa. Para analisar faixas de vídeo alternativas, repita com `--video-stream N`, usando o índice absoluto em `probe.json`. Referencie o índice na ficha para distinguir quadros com o mesmo ordinal.

## Fichas e timelines

Use `analysis/ID.md` e `analysis/ID.timeline.json` na versão publicável. Para cada cena/tomada inclua ID, personagens, pose, ações, enquadramento e movimento, luz, efeitos, som, interpretação e possível implementação. Tenha uma lista de eventos com frame e tempo, origem da evidência e medidas brutas. Registre dúvidas e evidência visual ou sonora associada. Padronize intervalos em `[start_frame, end_frame_exclusive)`. Em arquivos sem PTS confiável, explicite quais marcadores são estimados.

Inclua um bloco de cobertura com número de quadros processados, quadros inspecionados, método, resolução e janelas ampliadas. Aponte para o áudio autorizado e anote a cobertura de escuta ou análise. Consulte a [ficha](analysis/INT-LOBBY-01.md), a [timeline](analysis/INT-LOBBY-01.timeline.json) e a [metodologia comparativa](../knowledge/REFERENCE_ANALYSIS.md).

## Reproduzir a calibração

```sh
python3 references/analyze.py quality/phase-03/lobby-proof.mp4 \
  --cache /tmp/roblox-reference-calibration --jpegs
npm run media:check -- quality/phase-03/lobby-proof.mp4 LobbyProof
```

Na versão registrada, a contagem esperada é 240 frames a 24 FPS, com cortes confirmados nos quadros 83 e 129. Compare o SHA-256 e a ordem de colunas no CSV antes de comparar métricas de pixels entre versões diferentes do FFmpeg.
