# Fase 04.1.1 · Prova visual com MP4 inline

O **Gemini 3.5 Flash Lite Free leu o MP4 nativo** via `generateContent` v1beta, com os bytes em `inline_data`. O recorte mudo de 4,5 s foi extraído da mídia sintética já existente. O OpenCV conferiu 108 quadros a 24 FPS na fonte e os dois cortes em **1,25 s e 3,00 s**. O quadrado branco avança da esquerda para a direita e muda de altura no segundo corte.

## Prova controlada

O primeiro teste usou resolução padrão, 1 FPS implícito, saída de texto e o mesmo prompt nos três modelos. Os pedidos posteriores mantiveram MP4, modelo e prompt. Ajustaram uma variável por vez, primeiro acrescentando um esquema JSON, depois mudando FPS e, por último, a resolução. A opção agêntica ficou desativada. O código do diagnóstico usou a configuração de transporte existente de um único POST e registrou a intenção antes de cada envio.

| Modelo | Configuração | HTTP / latência | Tokens entrada / saída / total | Evidência visual |
| --- | --- | --- | --- | --- |
| Hydrogen | 1 FPS, padrão, texto | Timeout / 96,156 s | Indeterminado | Sem resposta |
| 3.6 Flash | 1 FPS, padrão, texto | 503 / 9,562 s | Indeterminado | Sem resposta |
| 3.5 Flash Lite | 1 FPS, padrão, texto | 200 / 2,859 s | 351 / 124 / 475 | Cores e movimento corretos, cortes aproximados |
| 3.5 Flash Lite | 1 FPS, padrão, JSON | 200 / 2,125 s | 351 / 74 / 425 | 1,50 e 3,00 s. Incluiu 0 s como corte |
| 3.5 Flash Lite | 8 FPS, padrão, JSON | 200 / 3,375 s | 2.397 / 84 / 2.481 | 1,25 e 3,00 s, sem corte adicional |
| 3.5 Flash Lite | 12 FPS, padrão, JSON | 200 / 3,766 s | 3.585 / 121 / 3.706 | 1,25 e 3,00 s. Incluiu 0 s como corte |
| 3.5 Flash Lite | 24 FPS, padrão, JSON | 200 / 3,391 s | 7.149 / 107 / 7.256 | 1,25 e 3,00 s, sem corte adicional |
| 3.5 Flash Lite | 24 FPS, alta, JSON | 200 / 5,641 s | 28.533 / 114 / 28.647 | 1,25 e 3,00 s, sem corte adicional |

O tempo zero é o início do clipe. Contá-lo como corte cria um falso positivo. **8 FPS em resolução padrão** foi a configuração mais econômica que acertou ambos os cortes e sua contagem neste clipe. A resolução alta a 24 FPS elevou os tokens da modalidade vídeo de 7.128 para 28.512 e não alterou a contagem nem os tempos. A variação do resultado a 12 FPS mostra que aumentar cadência não garante melhora. A amostra tem dois cortes alinhados à grade de 8 FPS, fundos sólidos e um objeto de alto contraste. Serve para validar transporte e análise básica e deixa pendentes movimento rápido, filtros densos e detalhe temporal em mídia real. As falhas ocorreram em modelos distintos sob o mesmo pedido mínimo, sem isolar sua causa no provedor.

As seis respostas com telemetria somaram 42.990 tokens. Os oito checkpoints do diagnóstico foram guardados junto ao MP4 sintético em `%LOCALAPPDATA%\RobloxStudio\benchmarks\synthetic-generatecontent\inline-probe`. A fila principal e os checkpoints do VIDEO_06 foram preservados. A evidência desta rodada se limita ao recorte sintético. A qualificação para outras mídias e a Fase 04.1.1 permanecem abertas.

### Configuração reproduzível

Use a sessão Free já configurada e uma submissão explícita por combinação. Com o SDK usado no projeto, a mídia curta é `types.Part.from_bytes(data=clip_bytes, mime_type="video/mp4")`. Omitir `video_metadata` e `media_resolution` aciona o padrão de 1 FPS. Para a prova controlada, atribua `types.VideoMetadata(fps=8)` à parte e configure a resposta com `response_mime_type="application/json"` e um `response_json_schema` que declare `colors`, `cuts_s` e `motion`. Para resolução alta, atribua `types.PartMediaResolution(level="MEDIA_RESOLUTION_HIGH")`. Registre o tempo de relógio, `usage_metadata` e o resultado, inclusive silêncio do provedor. O adaptador de produção continua com o fluxo de upload existente. [Guia oficial](https://ai.google.dev/gemini-api/docs/generate-content/video-understanding)

## Validação acústica separada

Extração em PCM 48 kHz. O FFmpeg mediu as saídas e entradas de silêncio com limiar de −38 dB e duração mínima de 100 ms. Os onsets ficaram em 0,750021, 2,250021 e 3,750021 s. O Librosa mediu RMS em janelas centrais de 10 ms, passo de 5 ms e limiar 0,03 na escala normalizada. O pico espectral foi calculado no miolo de cada pulso, com janela Hann.

| Evento | Intervalo RMS | Pico espectral |
| --- | --- | ---: |
| 1 | 0,75–1,10 s | 439,82 Hz |
| 2 | 2,25–2,55 s | 880,00 Hz |
| 3 | 3,75–4,10 s | 659,91 Hz |

A resposta anterior do Hydrogen reconheceu a natureza tonal sintética. A medição confirmou três pulsos; o modelo descreveu quatro e sugeriu alturas semelhantes. Use a saída semântica para descrição perceptiva e hipóteses. Contagem, frequência e tempos ficam como evidência medida com método e limiares registrados. Em som complexo, ruído, reverberação e eventos simultâneos exigem revisão do limiar e inspeção do espectrograma.

## Alternativas de evidência

Como o MP4 inline funcionou, esta rodada dispensou chamadas de imagens e nova importação manual. Se vídeo nativo ficar indisponível, as sequências de JPEGs com PTS, fluxo óptico do OpenCV, transcrição local e WAV independente podem entrar como métodos separados no contrato de evidência do Studio DNA. Registre os intervalos não amostrados. Para material avaliado no AI Studio, registre origem, variante de modelo, revisão humana e janela. O comando `review` já separa observações fornecidas pelo operador, saídas estruturadas e fatos verificados. Cada método tem cobertura própria e seus registros conservam essa proveniência. [Studio DNA](STUDIO_DNA.md) · [Pipeline](MULTIMODAL_ANALYSIS_PIPELINE.md)
