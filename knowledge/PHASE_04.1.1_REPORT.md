# Fase 04.1.1 · Inteligência audiovisual multimodal

**Estado em 29/11/2026** · Infraestrutura implementada. Validação remota, comparação com AI Studio e medição sonora pendentes.

## Primeiro benchmark · VIDEO_06

A leitura local das tabelas MP4 de tempo de decodificação e composição e da lista de edição identificou uma faixa visual de 1080 × 1920 e uma faixa sonora a 44,1 kHz. A janela [14,23) contém **270 quadros a 30 FPS**, ordinais de origem de 420 a 689, de 14,000000 a 22,966667 s. A malha nominal de 24 FPS solicitada no teste manual contém 216 instantes. A cadência recebida pelo Gemini e a precisão dos acontecimentos associados a ela ainda precisam ser testadas. A inspeção do contêiner não descodificou os quadros nem analisou o som.

Os relatos manuais de visão global e da janela detalhada foram localizados para comparação privada. Use como âncoras a troca facial do personagem, o avanço de câmera e a transição de composição, após revisar seus quadros originais. O relato detalhado declara que a evidência sonora naquele teste era textual. A faixa sonora ainda precisa de escuta independente e alinhamento com os PTS. As afirmações sobre parâmetros de lente, rig, composição e stems seguem como hipóteses até que exista evidência adequada.

| Verificação | Resultado observado |
| --- | --- |
| Credencial | Variável de usuário persistida no Windows. Autenticação por HTTP pendente. |
| Rede | O terminal não resolveu os endereços de Gemini API, PyPI nem GitHub. |
| Análise local | Contêiner MP4 inspecionado com Node. FFmpeg/ffprobe remanescentes de outra instalação falharam na inicialização. Python 3.14.8 executou os testes unitários. PyPI inacessível para instalar as dependências de mídia e o SDK. |
| Testes | Seis testes unitários da infraestrutura com respostas Gemini simuladas. O typecheck e a suíte da engine ficaram bloqueados por dependências Node ausentes no cache local. |
| GPU | NVIDIA RTX 5060 com driver 621.01 detectada. CUDA/cuDNN/CTranslate2 e aceleração real pendentes. |
| Consumo Gemini | 0 uploads, 0 gerações, 0 tokens consumidos nesta sessão. |
| Lote | Somente o VIDEO_06 recebeu inspeção do contêiner. VIDEO_10 e VIDEO_13 ficam na fila após o relatório com consumo real e validação do recorte inicial. |

A aceitação da primeira prova exige autenticação e acesso ao modelo, um clipe visual de 9 s com a solicitação de 24 FPS, um WAV separado, structured outputs, contadores reais de uso, e comparação de âncoras com PTS e áudio de origem. A comparação estática/agêntica fica para depois da primeira prova. Os materiais e seus derivados privados ficam fora do Git.

[Integração Gemini](GEMINI_INTEGRATION.md) · [CLI e método](MULTIMODAL_ANALYSIS_PIPELINE.md) · [Custos](ANALYSIS_COST_REPORT.md)

## Validação operacional · 29/11/2026

A retomada partiu do conteúdo de `12447b8a6a64fe8f34a48d3a5f43ca7f4c6ef12a`. Uma comparação com a árvore registrada desse commit encontrou zero alterações de conteúdo ou arquivos extras versionáveis antes desta atualização. O checkout Windows ainda apontava a `c974106`. O terminal falhou em `git fetch --dry-run` e `git ls-remote` por DNS. A escrita do índice retornou permissão negada. O mecanismo oficial de aprovação rejeitou a solicitação antes de apresentar um prompt, pois o perfil gerenciado desabilita aprovação de sandbox e de permissões adicionais.

| Verificação | Evidência operacional |
| --- | --- |
| Python | Apenas o interpretador 3.14.8 estava disponível. O download do 3.12 e a instalação isolada das dependências ficaram bloqueados. |
| FFmpeg e ffprobe | Ausentes do PATH. Nenhuma distribuição nova instalada. |
| Gemini | A variável está configurada. `doctor --online` parou antes de autenticar por ausência do SDK. O terminal também falhou ao resolver o hostname da API. |
| Plano e cotas | O AI Studio abriu o login. Plano, cotas do projeto e acesso de geração ao Hydrogen seguem sem confirmação. |
| RTX 5060 | Driver 621.01 e compute capability 12.0 identificados. O `doctor` não conseguiu carregar cuBLAS CUDA 12 nem cuDNN 9. Nenhuma inferência em CUDA ou em CPU concluída. |
| Testes | Seis testes unitários passaram novamente. As respostas simuladas só cobrem os contratos locais. |
| Benchmark | A fonte local do VIDEO_06 foi identificada por SHA-256. Nenhuma chamada de mídia foi realizada. Consumo remoto real, latência e validação de conteúdo da janela continuam pendentes. |

A aprovação para envio precisa cobrir o vídeo recortado e o WAV do mesmo intervalo ao Gemini Developer API no projeto Free. A comparação com os dois testes manuais depende das respostas reais e da revisão dos PTS e da faixa sonora. A Fase 04.2 segue condicionada à demonstração visual e sonora. Consulte o [procedimento de retomada no Windows](MULTIMODAL_ANALYSIS_PIPELINE.md#retomada-operacional-no-windows).

## Primeira prova real · Studio DNA

A prova iniciou no commit `cbaf6130399b2882169988f8e256b9aa5497ec43`, igual no Windows e na branch remota. O operador confirmou o vínculo entre a chave configurada e o projeto Free que exibe 5 RPM, 250.000 TPM e 20 RPD para Hydrogen. A autorização de uso e envio cobriu apenas o recorte do VIDEO_06 de 14 a 23 s e seu WAV. O hash da versão foi conferido localmente. Sete testes unitários passaram após o ajuste de diagnóstico HTTP. O `doctor --online` encontrou `gemini-4-hydrogen` via chamada autenticada. Python 3.12.10, SDK 2.34.0, FFmpeg e ffprobe 9.1, OpenCV, NumPy, Librosa, Faster Whisper e CTranslate2 foram conferidos. `pip check` passou.

- **Visual** — 270 quadros originais a 30 FPS foram analisados em CPU. O envio solicitou 24 FPS em modo estático, camada de frames e resolução high. O serviço aceitou o clipe na Files API. A chamada de geração retornou `InternalServerError` sem resposta de análise.
- **Áudio** — A extração resultou em WAV de 9,000 s, estéreo, 48 kHz. O mix mediu −13,9 LUFS integrados e pico verdadeiro de −1,5 dBTP. Librosa produziu 901 pontos de RMS e 40 candidatos de onset. Faster Whisper tiny.en e CTranslate2 em CPU produziram 31 palavras com timestamps estimados. O pipeline reusou o áudio mono de 16 kHz já decodificado para resolver uma incompatibilidade de argumento entre Faster Whisper e PyAV. Duas âncoras de fala do relato manual apareceram na transcrição local. Um terceiro termo esperado não foi reconhecido na forma exata, por isso o alinhamento precisa de revisão humana. Os candidatos de pitch pertencem ao mix e não isolam a voz. A Files API aceitou o WAV separado. A geração retornou `InternalServerError` sem resposta de análise.
- **Controle do serviço** — Uma chamada curta só com texto no Hydrogen retornou HTTP 503 em 32,344 s. Isso demonstra que a falha também ocorreu sem mídia. O código HTTP específico dos dois pedidos de mídia não foi preservado pelo adaptador naquela execução. A correção posterior captura `status_code` e mantém o tratamento de pedidos com consumo incerto.
- **Tokens e latência** — As duas gerações de mídia não retornaram contadores de uso nem latência de geração registrada. Os pedidos permanecem pendentes de reconciliação no cache privado, que impede reenvio automático. [Relatório de consumo](ANALYSIS_COST_REPORT.md)

### Comparação local com o AI Studio

A sequência global descrita nos relatos é compatível com os quadros revisados do recorte. No relatório detalhado, seis fronteiras foram pareadas com o primeiro quadro do novo plano. A revisão usou quadros imediatamente antes e depois de cada candidato e PTS do ffprobe. Os desvios medem a diferença entre relato manual e fonte local.

| Evento revisado | Manual em s | PTS local em s | Desvio absoluto |
| --- | ---: | ---: | ---: |
| Aproximação por corte | 14,875 | 14,866667 | 8,3 ms |
| Retorno ao plano aberto | 16,583 | 16,600000 | 17,0 ms |
| Corte ao nível da cidade | 17,958 | 17,966667 | 8,7 ms |
| Retorno ao personagem | 19,083 | 19,133333 | 50,3 ms |
| Tela dividida em três | 19,958 | 19,966667 | 8,7 ms |
| Saída da tela dividida | 21,583 | 21,566667 | 16,3 ms |

O erro absoluto médio dessas seis âncoras foi **18,2 ms**, com máximo de **50,3 ms**. Os dois relatos convergem sobre a tela tripla e a descida de escala. O detalhe dos cortes melhorou a comparação, mas nomes de shaders, rigs, curvas e técnicas internas seguem como inferências ou hipóteses. A inspeção valida composição e montagem nas âncoras. Os onsets medidos próximos a ações são candidatos de sincronismo e não identificam efeitos ou stems por si só. Os relatos manuais não substituem a escuta de um resultado remoto independente. A precisão e a qualidade do Gemini para vídeo e áudio continuam sem avaliação.

A Fase 04.1.1 permanece aberta. Após serviço estável e reconciliação das duas tentativas, complete a análise visual e a sonora e use os mesmos PTS para pontuar acertos, omissões e precisão. Os demais vídeos ficam fora do lote.

A rodada seguinte registrou disponibilidade parcial de geração textual e adicionou fila, circuito, cotas por modelo, diagnóstico e reconciliação. O benchmark audiovisual continua aguardando reconciliação individual. [Resultado da rodada de resiliência](PHASE_04.1.1_RESILIENCE.md)

A rodada via generateContent obteve leitura real do WAV sintético com JSON e contadores. Os checkpoints do VIDEO_06 continuam retidos com consumo indeterminado. [Matriz e evidências](PHASE_04.1.1_GENERATECONTENT.md)

A prova inline posterior demonstrou análise nativa de MP4 sintético com 3.5 Flash Lite em resolução padrão, incluindo cortes corretos a 8 e 24 FPS. Continuidade e qualidade em mídia real permanecem pendentes. [Resultados por modelo e FPS](PHASE_04.1.1_INLINE_VIDEO.md)
