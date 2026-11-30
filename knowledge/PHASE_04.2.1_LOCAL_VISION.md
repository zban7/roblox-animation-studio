# Fase 04.2.1 · Visão portátil no Windows

A prova executou `llama-mtmd-cli` b10870 em CPU no Windows, com Qwen3-VL-2B-Instruct Q4_K_M e projetor visual Q8_0. A revisão dos pesos foi `52d6c8ffea26cc873ac5ad116f8631268d7eb503`. Os três SHA-256 conferiram com os publicados. O executável recebeu caminhos explícitos de pesos e imagens locais e rodou no perfil gerenciado. O uso de um binário portátil preservou o ambiente Python e as dependências existentes. [Release e atestado](https://github.com/ggml-org/llama.cpp/attestations/46165011) · [Pesos oficiais](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct-GGUF/tree/52d6c8ffea26cc873ac5ad116f8631268d7eb503)

O controle sintético de quatro painéis confirmou a ordem das quatro cores e a presença de círculos brancos apenas nos painéis 2 e 3. Nos testes de referência, cada entrada é uma imagem composta de seis quadros em ordem, com os PTS indicados no cabeçalho. A contagem de quadros da fonte descreve os quadros usados para compor a imagem. O modelo recebe uma imagem por execução e trabalha com a resolução reduzida da folha. As sequências nativas foram preservadas para inspeção de detalhes.

| Controle histórico | Resultado com o orçamento visual padrão | Lacuna para adoção |
| --- | --- | --- |
| VIDEO_06 · Primeira preparação e expansão branca | Recuperou parte do ambiente e do enquadramento. Repetiu uma descrição estática e omitiu a sequência de preparação e emissão. | Métricas de recall por cue devem incluir a origem e o tempo da mudança. |
| VIDEO_06 · Reação, tela tripla e saída | Recuperou texto compatível com a reação em uma amostra. A resposta omitiu a estrutura da tela tripla e chamou parte da câmera de fixa. | A calibração por PTS sustenta observações mais específicas. Duas mudanças de composição podem exigir entradas focadas separadas. |
| VIDEO_10 · Boca, silhueta e tipografia | Localizou o personagem e texto. Não recuperou de forma útil a mudança de boca e de escala tipográfica. | Confirmar olhos e boca no recorte nativo e comparar cada estado ao cue de fala. |
| VIDEO_13 · Pose e gráfico | Foi sensível à estabilidade da pose e à presença de um objeto. Omitiu a variação gráfica registrada. | Exigir contraprova com regiões independentes e manter a identidade do sujeito sob revisão. |

Mantive as imagens, prompts, limites de resposta e pesos fixos em três reexecuções. A única alteração foi `--image-min-tokens 1024`.

| Controle | CPU padrão → mínimo 1.024 | Mudança observada |
| --- | ---: | --- |
| VIDEO_06 · Primeira preparação e expansão | 25,05 → 32,77 s | A resposta passou a localizar o efeito próximo à cabeça. Ainda omitiu o gesto de preparação e descreveu a câmera como fixa apesar da mudança de plano no começo da folha. A legenda pode ter ajudado a nomear o evento. |
| VIDEO_06 · Segunda reação e tela tripla | 23,12 → 32,37 s | Localizou uma mudança mais cedo na reação. A tela tripla seguiu omitida. |
| VIDEO_13 · Pose e gráfico | 20,62 → 33,48 s | Recuperou a variação de texto e manteve a leitura de pose estável. Ainda omitiu a variação do elemento de dinheiro e propôs mudanças de expressão sem confirmação independente. |

O maior orçamento recuperou candidatos localizados ao custo de mais processamento. O controle deixou lacunas nos eventos que motivaram a análise de atuação e de VFX. As âncoras por PTS e os recortes nativos continuam como caminho de verificação.

## Cruzamento de imagem e texto local

| Intervalo de contexto | Candidato visual | Candidato de fala e decisão |
| --- | --- | --- |
| VIDEO_06 · 97,500–118,866667 s | Superfície luminosa, mudança de quadro e rosto em algumas amostras. | A fala sugere a revelação de um ponto de vista externo. A convergência orienta revisão de como a montagem apresenta a mudança de escala ao espectador. |
| VIDEO_06 · 73,000–94,600 s | A leitura de um objeto de tom dourado foi compatível com mais de uma forma. | A fala aponta uma moeda no experimento anterior. A diferença entre as modalidades deixa em aberto a correspondência de objeto e pose na imagem. |
| VIDEO_10 · 25,500–47,900 s | Candidatos de mudança de cor e efeito luminoso próximo aos olhos nas amostras de 42,900 e 47,900 s. | A transformação da atuação é hipótese. Revisar quadros contíguos para separar iluminação, overlay, expressão e montagem. |
| VIDEO_13 · 22,333333–42,041667 s | Mudança aparente de composição para uma grade de elementos verdes. | A fala mantém o motivo do dinheiro. O desenho e a origem dos elementos gráficos são candidatos para o recorte nativo. |

As 18 inferências com mídia dos pilotos somam 108 posições em folhas, representando 88 quadros únicos, com 41 de VIDEO_06, 23 de VIDEO_10 e 24 de VIDEO_13. Onze folhas cobrem as janelas de contexto, quatro cobrem âncoras e três medem o aumento do orçamento visual. A latência ficou entre 17,84 e 33,48 s, com mediana de 20,05 s. Foram usadas seis threads, temperatura zero, contexto 8.192 e limite de 182 tokens de resposta. Esses números medem o teste em CPU, incluindo a carga do modelo. Contagens e resultados privados são rastreáveis por PTS. Nenhum novo quadro recebeu aceite semântico por esta prova.

A prova avalia a geração de candidatos visuais. Enquadramento, atuação, overlays e intenção continuam sujeitos a confirmação na fonte. A avaliação sonora usa o mix preservado e os métodos separados do piloto. A nota artística de cada referência permanece em revisão.
