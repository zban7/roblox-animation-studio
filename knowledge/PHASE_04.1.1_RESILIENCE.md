# Fase 04.1.1 · Resiliência e disponibilidade Gemini

Em 29/11/2026, das 15h13 às 15h15 de Brasília, o projeto Roblox Animation Studio Free respondeu a parte dos testes textuais. A documentação do Gemini classifica HTTP 503 como indisponibilidade temporária ou sobrecarga e recomenda espera e backoff exponencial. O [painel do AI Studio](https://aistudio.google.com/status) não expôs o estado dos componentes na consulta documental. O [Google Cloud Service Health](https://status.cloud.google.com/) não indicava incidente amplo severo. As medições abaixo descrevem o projeto, os endpoints e a janela testada. [Erros da API](https://aistudio.google.com/docs/api-errors) · [Limites](https://aistudio.google.com/docs/rate-limits)

## Testes de texto sem mídia

A mesma instrução curta, com limite de 64 tokens, foi enviada em cada combinação. O Interactions usou v1. O `generateContent` usou v1beta após confirmação de `supported_actions` no catálogo autenticado. Regras diferentes de pensamento e limite de saída afetam a resposta ao prompt. Latência corresponde à chamada do SDK, incluindo possíveis retentativas internas daquela versão antes da correção. O tempo de consulta ao catálogo foi excluído de `generateContent`.

| Modelo | Endpoint | HTTP | Latência | Tokens entrada / saída / pensamento / total | Resultado |
| --- | --- | ---: | ---: | --- | --- |
| Gemini 3.8 Flash | Interactions | Sem status | 80,437 s | — | Timeout no cliente |
| Gemini 3.8 Flash | generateContent | 504 | 46,281 s | — | Excedeu prazo |
| Gemini 4 Hydrogen | Interactions | 503 | 31,094 s | — | Indisponível |
| Gemini 4 Hydrogen | generateContent | 200 | 5,812 s | 35 / 3 / 61 / 99 | Conteúdo diferente da resposta exata esperada |
| Gemini 3.6 Flash | Interactions | 503 | 31,172 s | — | Indisponível |
| Gemini 3.6 Flash | generateContent | 200 | 0,953 s | 5 / não informado / 60 / 65 | Resposta exata ausente |
| Gemini 3.5 Flash Lite | Interactions | 200 | 1,234 s | 5 / 2 / 0 / 7 | Conteúdo diferente da resposta exata esperada |
| Gemini 3.5 Flash Lite | generateContent | 200 | 1,046 s | 5 / 1 / não informado / 6 | Resposta exata confirmada |
| Gemini 3.1 Flash Lite | Interactions | 200 | 39,875 s | 5 / 2 / 0 / 7 | Conteúdo diferente da resposta exata esperada |
| Gemini 3.1 Flash Lite | generateContent | 200 | 0,813 s | 5 / 2 / não informado / 7 | Conteúdo diferente da resposta exata esperada |

As seis respostas 200 reportaram 191 tokens totais somados. O uso das quatro chamadas sem metadados permanece indeterminado. Um 200 mostra disponibilidade dessa chamada, e o teste textual não valida comportamento ou qualidade audiovisual. Os guias documentam modalidades de vídeo e áudio para [Hydrogen](https://aistudio.google.com/docs/models/gemini-4-hydrogen), [3.8 Flash](https://aistudio.google.com/docs/models/gemini-3.8-flash), [3.6 Flash](https://aistudio.google.com/docs/models/gemini-3.6-flash), [3.5 Flash Lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite) e [3.1 Flash Lite](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite). A escolha para o benchmark continua Hydrogen em modo visual estático de alta resolução, 24 FPS solicitados, com áudio separado.

## Reconciliação do VIDEO_06

O operador informou 1.864 tokens de entrada, zero de saída, 21 solicitações e seis erros 503 no painel. Registrei o agregado no banco privado e vinculei os dois checkpoints originais à fila. As submissões começaram às 14:47:38 e 14:48:24 de Brasília e continuam em `submitted`. O painel agregado não identifica chamadas, latências ou consumo por modalidade. O SDK anterior também podia repetir internamente o POST de Interactions apesar da configuração `attempts=1`. Não é possível reconstruir quantas tentativas HTTP ocorreram por job a partir desse agregado.

A prova audiovisual e a comparação de qualidade com o AI Studio aguardam evidência individual ou resultado recuperável. Nenhum arquivo foi reenviado nesta rodada. A confirmação de uso anterior por tentativa é necessária antes de liberar nova submissão. A eventual prova de um modelo alternativo requer autorização própria para mídia e RPD confirmado para esse modelo. Faturamento e chave ficaram intactos. A fase continua em 04.1.1.

## Resiliência

- O adaptador fixa uma tentativa para cada POST de geração no SDK instalado. Um teste com transporte HTTP simulado confirma uma única requisição diante de 503. Leituras idempotentes, incluindo descoberta e consulta de status de upload, podem receber duas retentativas com jitter.
- O SQLite conserva fila, identidade da análise, histórico de tentativas, quota e circuito. Duas falhas temporárias no modelo abrem o circuito por 120 s. Depois, apenas uma tentativa ocupa a janela de recuperação. Limites locais do projeto e do modelo são verificados na mesma reserva. Os tetos do modelo são 5 ou 15 RPM e 250.000 TPM conforme painel. O RPD declarado no manifesto é um teto local enquanto o painel individual não for confirmado.
- A seleção exige um modelo Free permitido. Alternativas para produção precisam de evidência de qualidade ≥ 8/10 na modalidade e autorização do recorte. A validação experimental aceita evidência de suporte documentado com `--validate-model`, RPD confirmado, modelo explícito e licença/autorização específica. Uma geração incerta bloqueia também outras configurações daquela mídia, janela e passagem.
- `queue` mostra checkpoints e circuito. `resume` reutiliza o mesmo manifesto e cache. `reconcile` registra agregados sem alterar acertos, estados ou estimativas por chamada. Para liberar uma tentativa específica, use evidência individual e a retomada explícita, conforme [comandos](MULTIMODAL_ANALYSIS_PIPELINE.md#fila-e-reconciliação).
