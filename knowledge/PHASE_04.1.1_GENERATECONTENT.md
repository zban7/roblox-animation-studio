# Fase 04.1.1 · Validação via generateContent

A prova usa Gemini 4 Hydrogen no projeto Free e os mesmos limites, fila e checkpoints da integração existente. A seleção de endpoint é explícita. As especificações sem campo de endpoint continuam com Interactions v1 e conservam suas identidades. `endpoint: "generateContent"` usa v1beta. As respostas e a mídia ficam no cache ou armazenamento local, fora do Git.

| Recurso | Configuração no generateContent | Verificação |
| --- | --- | --- |
| MP4 estático | `Part.media_processing=STATIC`, `VideoMetadata.fps` e limites relativos ao recorte | SDK serializou 24 FPS e offsets. O POST da prova retornou 503. |
| Resolução | `Part.media_resolution.level` no vídeo | SDK serializou HIGH. O erro remoto não confirmou aplicação pelo modelo. |
| Modo agêntico | `Part.media_processing=AGENTIC`, sem FPS ou offsets fixos | SDK serializou a opção conforme o guia. A chamada remota expirou durante a leitura. |
| WAV | Referência da Files API com MIME `audio/wav`, sem opções de vídeo | HTTP 200, JSON válido e 151 tokens de entrada da modalidade áudio. |
| Structured outputs | `response_mime_type` e `response_json_schema` no config | JSON do WAV validado localmente. |
| Raciocínio e saída | `thinking_config.thinking_level`, `max_output_tokens` e continuação automática desativada | Pedido WAV aceito com LOW e limite 3.072. O uso informou 771 tokens de raciocínio e 519 de resposta. Não houve prova no limite do modelo. |
| Uso | `usage_metadata` de generateContent e `usage` de Interactions | Telemetria do WAV registrada com 970 de entrada e 2.260 no total. |

A trilha de áudio é removida localmente no passe visual estático. O SDK 2.34.0 instalado ainda não oferece o campo documentado `VideoMetadata.content_layers`. O modo agêntico recebe o vídeo recortado sem forçar amostragem. Só uma resposta com `STOP` e esquema válido conclui um pedido generateContent. Uma resposta incompleta conserva telemetria e checkpoint para revisão. [Guia oficial de vídeo](https://ai.google.dev/gemini-api/docs/generate-content/video-understanding) · [Referência da API](https://ai.google.dev/api/generate-content) · [Hydrogen](https://aistudio.google.com/docs/models/gemini-4-hydrogen)

## Resultados remotos

| Passe | HTTP | Latência de geração | Uso registrado | Estado |
| --- | --- | --- | --- | --- |
| MP4 estático | 503 | 22,688 s | Indeterminado | Checkpoint incerto |
| WAV | 200 | 41,062 s | 2.260 tokens | JSON validado e arquivo remoto removido |
| MP4 agêntico | Sem resposta | 121,125 s | Indeterminado | Timeout de leitura e checkpoint incerto |

Um 503 ou timeout durante a geração deixa a submissão pendente. O cliente não repetiu automaticamente nenhum POST. O teste de regressão verificou uma só requisição HTTP para generateContent e Interactions diante de 503.

## Referência sintética conhecida

A cópia local do MP4 e seu manifesto foram verificados por hash em %LOCALAPPDATA%\RobloxStudio\benchmarks\synthetic-generatecontent. O MP4 tem H.264, 320 × 180, 120 quadros a 24 FPS e 5 segundos. O quadrado branco percorre o quadro horizontalmente. As alternâncias de fundo e a mudança de altura são verificáveis por pixels e PTS.

| Evento | Verdade local |
| --- | --- |
| Fundo vermelho inicial | 0 s, quadro 0 |
| Corte para verde | 1,250 s, quadro 30 |
| Corte para azul e deslocamento vertical | 3,000 s, quadro 72 |
| Primeiro tom de 440 Hz | 0,750–1,100 s |
| Segundo tom de 880 Hz | 2,250–2,550 s |
| Terceiro tom de 660 Hz | 3,750–4,100 s |

O FFmpeg verificou os três onsets com desvio de até 0,021 ms da programação. A saída do Hydrogen identificou material tonal sintético, mas descreveu **quatro tons para três reais**, com inícios estimados em 0, 1, 2 e 3,5 s. O modelo também sugeriu alturas semelhantes e ritmo constante. A prova real confirma leitura de WAV e estrutura, com erro de contagem e temporização suficiente para manter aberta a validação de qualidade.

## VIDEO_06

As duas submissões históricas permanecem em `submitted` com consumo indeterminado. Os checkpoints foram preservados. O êxito de transporte do áudio sintético é parcial para o objetivo audiovisual. A prova de vídeo precisa devolver uma resposta que permita verificar os cortes. Uma nova tentativa do VIDEO_06 só poderá usar o recorte autorizado após confirmação explícita do operador e da cota restante, com contabilização conservadora do histórico e sem atribuir consumo inexistente. Não houve envio do VIDEO_06 nesta rodada. A comparação com os seis cortes e os relatos manuais permanece pendente.
