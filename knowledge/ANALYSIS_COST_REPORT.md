# Consumo e custo da análise multimodal

Em 29/11/2026, o benchmark local chegou à inspeção dos timestamps do VIDEO_06. A sessão fez **0 uploads, 0 gerações e consumiu 0 tokens Gemini**. Não houve alteração no faturamento. Não há saída da API, consumo por modalidade ou tempo de inferência para comparar com o AI Studio.

| Prova inicial | Estimativa de entrada do CLI | Limite solicitado de saída | Equivalente tarifário estimado |
| --- | ---: | ---: | ---: |
| Visual estático, 9 s, 24 FPS, high, frames | 62.528 tokens | 4.096 | US$ 0,124512 |
| WAV separado, 9 s | 2.336 tokens | 4.096 | US$ 0,034224 |

A estimativa visual usa 216 amostras solicitadas × 280 tokens por quadro e margem de 2.048 para prompt e overhead. A estimativa sonora usa 32 tokens/s conservadores mais a mesma margem. A tabela de Media Resolution indica cerca de 25 tokens/s para Gemini 4. O equivalente usa US$ 1,50 por milhão na entrada e US$ 7,50 por milhão na saída, incluindo pensamento. A tarifa reduzida para cache implícito é US$ 0,075 por milhão. Os valores ilustram a tabela Standard e não são um orçamento de cobrança nem um teto garantido. [Preços](https://ai.google.dev/gemini-api/docs/pricing) · [Resolução e tokens](https://aistudio.google.com/docs/media-resolution)

Quando houver resposta, a auditoria preserva os contadores de `usage`, incluindo entrada, saída, pensamento, cache e uso de ferramentas quando reportados. O equivalente pago trata ferramentas como entrada e pensamento como saída, condicionado à semântica dos contadores do provedor. O preço de outros modelos fica indeterminado até cadastrar a tarifa. A exploração agêntica é variável e a comparação deve usar custo reportado, latência e acurácia na mesma janela com o mesmo modelo e resolução.

O banco privado reserva o TPM estimado antes do envio e atualiza o registro com o valor observado, quando disponível. RPM é contado em janela móvel de um minuto. RPD usa o dia de Los Angeles. As estimativas locais não incluem o consumo de outros clientes do mesmo projeto. Erro 429 interrompe o lote. Revise cota e consumo no AI Studio antes de retomar.

## Reteste operacional

A sessão de validação operacional realizou 0 uploads e 0 gerações, com 0 tokens Gemini consumidos. A autenticação parou antes de alcançar a API, e plano e cotas do projeto não foram confirmados. Latência, uso por modalidade e precisão temporal remota permanecem sem medição. O faturamento não foi alterado.

## Primeira tentativa real no projeto Free

O operador confirmou o vínculo da chave com o projeto Free e as cotas exibidas de 5 RPM, 250.000 TPM e 20 RPD para Hydrogen. O manifesto aplicou tetos locais menores para o lote de dois jobs. A Files API aceitou o clipe e o WAV. As duas chamadas de geração falharam sem `usage` e sem latência registrada. O consumo real é **desconhecido**, inclusive para a tentativa diagnóstica só com texto que retornou 503 em 32,344 s. Confira a utilização no AI Studio antes de decidir por outra submissão. Os valores estimados acima continuam sendo projeções. O faturamento não foi alterado.

O painel informou 1.864 tokens de entrada, zero de saída, 21 solicitações e seis HTTP 503 em agregado. Esses números foram registrados no cache privado sem atribuição aos dois pedidos do VIDEO_06. Os testes textuais posteriores reportaram 191 tokens totais nas seis respostas com uso disponível. [Matriz por endpoint e modelo](PHASE_04.1.1_RESILIENCE.md#testes-de-texto-sem-mídia)

Na rodada generateContent, o WAV sintético reportou 970 tokens de entrada, 519 de resposta, 771 de raciocínio e 2.260 totais. O MP4 estático retornou 503 e o agêntico expirou sem contadores. Os consumos das duas tentativas históricas de VIDEO_06 continuam indeterminados. [Relatório da rodada](PHASE_04.1.1_GENERATECONTENT.md)

A rodada de MP4 inline reportou 42.990 tokens nas seis respostas observadas do 3.5 Flash Lite. A 24 FPS, a modalidade vídeo usou quatro vezes mais tokens em resolução alta. As chamadas Hydrogen e 3.6 Flash ficaram sem telemetria. [Tabela por configuração](PHASE_04.1.1_INLINE_VIDEO.md#prova-controlada)

A calibração real Flash Lite do VIDEO_06 totalizou 79.885 tokens reportados em quatro POSTs. A variante de 8 FPS padrão usou 5.856 tokens. A de 24 FPS alta usou 57.941, sem recuperar as omissões principais. [Tabela de uso e qualidade](PHASE_04.1.1_CALIBRATION.md#flash-lite-no-video_06)
