# ElevenLabs — Fase 03.2

## MCP oficial no Codex

O MCP hospedado usa HTTPS e OAuth. O endpoint está declarado em `.codex/config.toml`. O handshake sem sessão no Cloud retornou HTTP 401 com metadados OAuth, confirmando a rota e a exigência de autenticação. O conector ElevenLabs disponível no Codex retornou 20 vozes de narração em alemão em consulta de leitura. A sessão do conector é distinta da sessão OAuth de um servidor MCP cadastrado diretamente no cliente. [MCP hospedado](https://elevenlabs.io/docs/agents-platform/operate/hosted-mcp) · [Servidor oficial](https://github.com/elevenlabs/elevenlabs-mcp)

Em um cliente Codex que carregue o arquivo do projeto confiável, confirme a entrada com `codex mcp list`. Caso a configuração do workspace Cloud não carregue entradas de projeto, adicione a URL em **Settings → MCP servers** ou use o CLI no cliente autorizado. Conclua o fluxo OAuth na conta e confira uma operação de leitura, como busca de vozes.

```sh
codex mcp add elevenlabs --url https://api.elevenlabs.io/v1/mcp
codex mcp login elevenlabs
codex mcp list
```

## API para produção

O CLI usa o SDK oficial `@elevenlabs/elevenlabs-js` 2.80.0 exclusivamente no Node. No Cloud, vincule `ELEVENLABS_API_KEY` como segredo HTTP do Vault com destino exclusivo `api.elevenlabs.io`. O CLI usa `node --use-env-proxy` para herdar o proxy, o certificado e as regras de roteamento do ambiente. O SDK envia o valor fornecido pelo mecanismo de secrets no cabeçalho `xi-api-key`, com redirects desabilitados. Fora do Cloud, use a variável de ambiente ou o arquivo local `.env` ignorado pelo Git e protegido para o usuário. Use uma chave restrita aos endpoints necessários com teto de créditos na conta. Configure permissões de leitura para vozes, assinatura e uso quando usar esses comandos. Chaves e credenciais do MCP ficam em seus respectivos mecanismos de autenticação, fora do navegador e das props de render. [SDK oficial](https://github.com/elevenlabs/elevenlabs-js) · [Gerenciar API keys](https://elevenlabs.io/app/settings/api-keys)

```sh
npm run elevenlabs -- voices library storytelling
npm run elevenlabs -- voices library storytelling 1
npm run elevenlabs -- voices workspace
npm run elevenlabs -- quota
npm run elevenlabs -- usage 7
npm run elevenlabs -- estimate .cache/job.json
```

A biblioteca filtra `de`. A busca no workspace encontra vozes já disponíveis na conta. Use `nextPage` ou `nextPageToken` para continuar a consulta. Selecionar um ID da biblioteca no catálogo e autorizá-lo na conta são passos separados. Use IDs autorizados no perfil e confira idioma, direitos e preço da voz. [OpenAPI oficial](https://api.elevenlabs.io/openapi.json)

Se o CLI informar que a API recebeu um ID de chave, substitua o valor seguro pelo segredo da chave de API nas configurações do Vault. Após verificar a vinculação em uma nova conexão, repita as consultas de leitura. O [relatório da Fase 03.3](PHASE_03.3_REPORT.md) registra as respostas observadas.

### Pedidos e perfis reutilizáveis

Salve o arquivo de pedido e referências privadas em `.cache/`. O exemplo a seguir é um JSON ilustrativo para estimar offline. O valor da tarifa é entrada do operador e precisa refletir a cotação aplicável ao modelo, voz, workspace e plano atuais.

```json
{
  "voices": {
    "narrator": {
      "voiceId": "voice_id_do_workspace",
      "model": "eleven_multilingual_v2",
      "settings": {"stability": 0.55, "similarityBoost": 0.75, "style": 0.2, "speed": 0.95}
    }
  },
  "job": {"kind": "speech", "profile": "narrator", "text": "Heute gibt es eine Überraschung."},
  "pricing": {"reference": "Exemplo offline, confirme a tarifa na conta", "creditsPerUnit": 1}
}
```

Para compartilhar vozes entre arquivos, salve o objeto `voices` em outro JSON e informe `"voicesFile": "vozes.json"` no pedido. Perfis inline substituem a entrada compartilhada com o mesmo nome. Os preços são estimados em caracteres para voz e diálogo, segundos solicitados para efeitos e minutos da faixa de origem para transcrição. Use uma estimativa conservadora para arredondamentos, tarifas personalizadas e consumo mínimo. [Preços oficiais](https://elevenlabs.io/pricing)

| Pedido | Campos principais | Saída |
| --- | --- | --- |
| `speech` | `profile`, `text`, `seed` opcional | WAV e palavras alinhadas. O Multilingual v2 usa o texto em alemão e as configurações de voz. O v3 aceita tags emocionais no texto e estabilidade 0, 0,5 ou 1. |
| `dialogue` | `lines: [{speaker, profile, text}]`, `stability` opcional | Um WAV com interações geradas pelo Eleven v3 e palavras atribuídas a personagens pelos segmentos de voz. Até 2.000 caracteres e 10 vozes por pedido. Use tags emocionais quando apropriado. |
| `sfx` | `text`, `seconds` (0,5–30), `influence`, `loop` | WAV sem alinhamento de fala. |
| `transcription` | `file` relativo ao JSON, `language: "deu"` opcional, `diarize` | Texto e palavras com tempo e falante. FFmpeg extrai a primeira faixa para FLAC mono 16 kHz. O arquivo de referência precisa ser autorizado para envio a um provedor externo. |

Os perfis v2 controlam consistência e expressividade usando estabilidade, similaridade, estilo e velocidade. O v3 por timestamp tem um conjunto diferente de ajustes. No diálogo, cada personagem seleciona a voz do seu perfil, e a estabilidade é definida para o diálogo. As tags emocionais devem ser testadas em uma amostra aprovada antes da produção. [TTS](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps) · [Diálogo](https://elevenlabs.io/docs/api-reference/text-to-dialogue/convert-with-timestamps) · [Scribe](https://elevenlabs.io/docs/api-reference/speech-to-text/convert)

### Aprovação, cache e consumo

`estimate` é offline. Antes de um teste pago, apresente o texto ou a duração, a tarifa e a estimativa ao responsável e obtenha autorização. Só então use `npm run elevenlabs -- run CAMINHO --approve-credits N` com o limite autorizado. O teto local compara a estimativa e a entrada do operador. A proteção de cobrança efetiva depende do limite configurado na conta.

A pasta privada `.cache/elevenlabs` pode ser trocada por `ELEVENLABS_CACHE_DIR`. Use uma pasta por conta/projeto e preserve-a em armazenamento privado para reaproveitar mídia entre executores. O cache considera conteúdo, modelo, parâmetros, vozes e hash da mídia de origem. Cache hit dispensa nova chamada. A reserva por chave impede a geração concorrente do mesmo pedido.

`usage.jsonl` registra operação, estimativa, estado e ID do pedido quando retornado, além dos contadores que vierem nos headers. O contador de caracteres não deve ser tratado automaticamente como créditos. Use `quota` e `usage` para conciliar com a conta. O journal guarda metadados operacionais. O texto e o áudio ficam no cache privado.

O SDK faz zero retries automáticos. Em HTTP 429, aguarde o limite e confira o histórico antes de reenviar. Em timeout, erro ambíguo ou processamento incompleto após o envio, o diretório `<hash>.pending` mantém o pedido bloqueado. Concilie-o com o histórico, o journal e o saldo. Libere a reserva local apenas quando houver conclusão sobre a cobrança e a necessidade de reenvio.

### FFmpeg, palavras, ações e Remotion

Para áudio já no cache, `stage` copia o WAV para `studio/public/generated/` e imprime props de revisão. Essa pasta é ignorada pelo Git e servida quando incluída num bundle. Use-a apenas para mídias destinadas ao render em questão. FFmpeg normaliza o formato para PCM 48 kHz estéreo, preservando o início da faixa para manter os timestamps.

```sh
npm run --silent elevenlabs -- stage HASH > studio/out/audio-props.json
npx remotion render studio/src/index.ts AudioReview studio/out/audio-review.mp4 --props=studio/out/audio-props.json --frames=0-29 --is-production=false
```

Crie `studio/out` se preciso e escolha um intervalo que caiba na duração do clipe. Use o fallback da [configuração de render](RENDER_CONFIGURATION.md) na nuvem. Para uma montagem, combine clipes no array `clips` e informe `from`, `volume` e âncoras `anchors: [{id, word}]`, com índice zero-based da palavra. `compileAudioPlan` converte palavras, frases e ações para frames absolutos. `RecordedAudio` reproduz áudio e legendas. O chamador usa os frames de `actions` para disparar poses, efeitos ou cortes na sua cena. O Remotion lê apenas WAVs e metadados já preparados.
