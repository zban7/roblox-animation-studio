# Checkpoint da sessão — Fase 04.2.1

Pausa solicitada em 29/11/2026, horário de Brasília. A preparação começou no commit `cd4fb0ab5806395501773386d6557ccc066ade6a`, em `studio-development`. O checkout estava limpo no início. Este checkpoint registra a interrupção antes da primeira execução integral aceita pelo HPE.

## Acervo e ambiente

- As três fichas do Google Drive totalizam 17 IDs, com 9 referências boas a excelentes, 4 medianas e 4 de baixa qualidade. Os IDs das fichas foram preservados, inclusive VIDEO_10 → `video_08.mp4`, VIDEO_13 → `video_03_ruim.mp4` e VIDEO_17 → `video_09.mp4`. A listagem das três pastas confirma os nomes e tamanhos dos 17 arquivos no Drive.
- O acervo local correspondente contém 17 arquivos. Em 16 entradas, o tamanho coincide com o item vinculado no Drive. A sessão calculou os SHA-256 locais. A igualdade byte a byte com o Drive continua pendente, pois o conector não expôs SHA-256. Falta verificar duração, streams e integridade para o inventário completo.
- No acervo organizado, os arquivos atribuídos a VIDEO_03 e VIDEO_04 têm 92.719.517 bytes e SHA-256 idêntico. O VIDEO_04 do Drive tem 10.758.301 bytes. Uma cópia alternativa local tem 10.758.301 bytes e SHA-256 distinto. Compare a alternativa com o original do Drive antes de confirmar sua identidade ou trocar caminhos. Preserve ambas as cópias.
- O pedido da 04.2.1 delimita o estudo local integral a VIDEO_06, VIDEO_10 e VIDEO_13. Os demais IDs ficaram no escopo de inventário da sessão. As permissões de análise futura devem ser reconciliadas nas fichas privadas. Nenhum serviço de inferência externo recebeu mídia nesta sessão.
- O ambiente Python 3.12 da calibração está em `%USERPROFILE%\AppData\Local\RobloxStudio\multimodal`. O `doctor` offline confirmou FFmpeg e ffprobe 9.1, OpenCV 4.14.0.94, NumPy 2.2.6, Librosa 0.11.0 e Faster Whisper 1.2.1. A RTX 5060 estava visível no Windows com 8.151 MiB totais e 7.003 MiB livres na amostra. O WSL devolveu `Wsl/E_ACCESSDENIED` sob o perfil gerenciado. O caminho offline no Windows está disponível para retomar.

## Referências, cenas e passagens

| Referência | Evidência anterior preservada | Progresso novo da 04.2.1 |
| --- | --- | --- |
| VIDEO_06 | Fase 04.1.2 em `[14,23)`. Dois eventos com nuvem branca, sequência em três painéis e distinção entre um corte e o deslocamento seguinte. O mix tem candidatos de onset com fonte em aberto. | Cópia local vinculada e hasheada. `ffprobe` encontrou HEVC 1080 × 1920 a 30 FPS, 3.639 quadros declarados e faixa AAC estéreo a 44,1 kHz. A faixa de vídeo dura 121,300 s e o contêiner 121,343991 s. O HPE recusou o manifesto dentro do checkout antes de decodificar. Nenhuma cena ou passagem integral concluída. |
| VIDEO_10 | Fase 04.1.2 em `[8,0;8,8)`. Revisão de 24 quadros consecutivos, abertura da boca, variação da legenda e contraste da silhueta. Sincronização labial segue em revisão. | Identidade pela ficha, nome físico, tamanho e SHA-256 local registrados. Nenhuma cena ou passagem nova concluída. |
| VIDEO_13 | Fase 04.1.2 em `[6,25;7,25)`. Revisão de 24 quadros consecutivos e comparação de pose quase fixa com elementos gráficos em movimento. Intenção e causa permanecem em aberto. | Identidade pela ficha, nome físico, tamanho e SHA-256 local registrados. Nenhuma cena ou passagem nova concluída. |

Para a 04.2.1, o preparo da passagem 12 está parcial em VIDEO_06. A matriz das 12 passagens começa com cobertura semântica nova zero em todos os pilotos. A calibração anterior segue válida nos intervalos, versões e dimensões já registrados. [Evidence Registry](STUDIO_DNA_EVIDENCE.md) · [Protocolo](REFERENCE_STUDY_PROTOCOL.md)

## Retomada exata

1. Sincronize `studio-development` com o checkpoint publicado, preservando alterações locais. Os registros desta sessão ficam no mesmo computador em `.cache/phase0421-private/`, fora do Git. `drive-map.json` contém os 17 vínculos de origem, `local-sha256.json` contém as verificações locais e `VIDEO_06.json` guarda o manifesto preparado. `pilot_local.py` é um auxiliar de trabalho para inventário e folhas por PTS. Sua execução ficou pendente.
2. Reutilize o ambiente Windows validado e mantenha o benchmark existente em `%USERPROFILE%\AppData\Local\RobloxStudio\benchmarks\video06-14-23`, o benchmark temporário anterior em `%USERPROFILE%\AppData\Local\Temp\roblox-studio-video06-benchmark` e os resultados de `.cache/phase0412-probes/`. Os caches e filas anteriores foram preservados sem alterações.
3. Copie o manifesto `VIDEO_06.json` para um diretório privado gravável **fora do checkout**. Passe também um `--cache` externo ao checkout. Essa exigência vem da validação de caminhos do HPE e vale mesmo para diretórios ignorados pelo Git. Execute pelo venv Windows `python -m references.multimodal hpe <manifesto> --cache <cache> --audio`. Use o Faster Whisper local já validado para obter candidatos de tempos de palavras e preserve o mix para escuta. Confirme o total efetivamente decodificado e o fim independente da faixa sonora.
4. Termine VIDEO_06, depois VIDEO_10 e VIDEO_13. Vincule cada passagem às cenas e aos PTS, carregue os resultados históricos como âncoras e conte a nova revisão semântica separadamente. Conclua o inventário e publique um commit por referência após o respectivo fechamento. O lote seguinte aguarda a consolidação do piloto e a decisão do usuário.

## Entregas em aberto

Inventário conciliado por versão, streams e integridade. Três perfis Reference DNA. Novas evidências, técnicas, antipadrões e requisitos candidatos. Matriz de cobertura, comparação entre referências, avaliação da metodologia, relatório `PHASE_04.2.1_PILOT_REPORT.md` e atualização do Studio DNA. A fila de evolução do HPE deve incorporar limitações verificadas durante as próximas revisões. O piloto ainda não sustenta uma decisão de prontidão para as 14 referências restantes.
