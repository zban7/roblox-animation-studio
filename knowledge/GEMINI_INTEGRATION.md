# Integração com Gemini

O adaptador usa o SDK Python oficial `google-genai`, Gemini Developer API e `gemini-4-hydrogen` por padrão. A geração usa Interactions v1. A descoberta e o upload usam v1beta. A credencial vem de `GEMINI_API_KEY`. No Windows o CLI também consulta a variável persistida do usuário se ela ainda não chegou ao ambiente do processo. O CLI registra somente a etapa, o tipo de falha e o status HTTP disponível.

| Capacidade | Configuração implementada | Evidência em 29/11/2026 |
| --- | --- | --- |
| Autenticação e acesso ao modelo | `doctor --online` lista modelos e consulta o ID | Chave configurada no Windows. DNS impediu validação HTTP. |
| Upload | Files API, espera por processamento e tentativa de exclusão em todos os desfechos | Implementado com SDK. Execução real pendente. |
| Vídeo estático | `processing.type=static`, offsets, amostragem de até 24 FPS e camada de frames para detalhe | Documentado. Aceitação da combinação no projeto e cadência efetiva pendentes. |
| Agentic Video Understanding | `processing=agentic` com exploração interna do vídeo | Documentado. Suporte real e custo-benefício pendentes. |
| Áudio independente | WAV PCM com tipo `audio/wav` | Documentado. Escuta remota pendente. |
| Media resolution | `resolution` no item de vídeo, com níveis low, medium e high | Documentado. Diferença prática pendente. |
| Structured outputs | `response_format` com JSON Schema e checagem de conteúdo, campos e intervalos | Documentado. Aceitação pelo projeto pendente. |
| Cotas | RPM, TPM e RPD locais configurados pelo operador | Limites efetivos do projeto devem ser consultados no AI Studio. |

Use um projeto com plano **Free** confirmado no AI Studio e a chave desse projeto. Gemini lista modelos sem confirmar o plano de cobrança da chave. O manifesto exige a confirmação do plano pelo operador e uma autorização que cubra hash da versão da mídia, modelo, intervalo, passagem e uso de dados pelo serviço. O CLI não habilita faturamento e bloqueia manifestos declarados como pagos. O plano gratuito pode usar o conteúdo para melhorar produtos, conforme os termos do Google. `store=false` desativa o histórico da interação, sujeito às regras de tratamento do serviço. A retirada do arquivo da Files API é uma operação separada e a falha fica registrada quando a resposta está disponível.

- [Chaves](https://ai.google.dev/gemini-api/docs/api-key) · [Cotas](https://ai.google.dev/gemini-api/docs/rate-limits) · [Termos](https://ai.google.dev/gemini-api/terms)
- [Vídeo](https://ai.google.dev/gemini-api/docs/video-understanding) · [Áudio](https://ai.google.dev/gemini-api/docs/audio) · [Structured outputs](https://ai.google.dev/gemini-api/docs/structured-output) · [Media resolution](https://aistudio.google.com/docs/media-resolution)
- [SDK oficial](https://github.com/googleapis/python-genai) · [Interactions](https://ai.google.dev/gemini-api/docs/interactions)

## Evidência operacional no Windows

O preflight desta sessão parou na importação de `google-genai` e não atingiu o endpoint autenticado. A presença de `GEMINI_API_KEY` no Windows foi confirmada como valor booleano. A consulta ao painel de cotas exigiu login. Após restaurar a conectividade, confirme o plano do projeto associado à chave e os limites efetivos no [painel de cotas do AI Studio](https://aistudio.google.com/rate-limit). Use `doctor --online` para discovery, e a resposta do benchmark para demonstrar acesso de geração. Uma listagem de modelos não comprova cota, plano ou aceitação de mídia.

## Evidência da primeira tentativa real

A chave autenticou a consulta de modelos e o operador confirmou a associação ao projeto Free que exibe as cotas de Hydrogen. Os dois arquivos do recorte autorizado chegaram à Files API, e as chamadas de geração falharam. Uma consulta só com texto também falhou com HTTP 503. O adaptador passou a preservar o status HTTP reportado pelo SDK sem registrar corpo da resposta ou credencial. Consulte [a tabela de resultados](PHASE_04.1.1_REPORT.md#primeira-prova-real--studio-dna).
