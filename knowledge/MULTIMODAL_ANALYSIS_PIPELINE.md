# Pipeline de inteligência audiovisual multimodal

Execute na raiz do repositório com Python 3.11 ou 3.12, um ambiente virtual privado e FFmpeg/ffprobe no PATH. As variáveis `FFMPEG` e `FFPROBE` podem indicar executáveis específicos. As dependências Python são independentes da engine de render.

```powershell
python -m pip install -r references/multimodal/requirements.txt
python -m references.multimodal doctor
python -m references.multimodal doctor --online
python -m unittest references.multimodal.test_pipeline
```

| Passagem | Entradas | Saídas |
| --- | --- | --- |
| 01 · Compreensão global | Vídeo completo, `phase: global`. Use `mode: static` com 1 FPS e `mode: agentic` em execuções independentes para comparação. | Gancho, progressão, virada, cenas, eventos, contexto sonoro e prioridades para detalhe. |
| 02 · Visual | Segmentos de 5–15 s, `phase: visual`, amostragem de 8, 12 ou 24 FPS. `fps: "adaptive"` usa candidatos a corte e magnitude de fluxo do proxy para selecionar uma dessas taxas. | Observações sobre atuação, cinematografia e acabamento. Com `--local`, FFprobe preserva PTS e ordinais de origem e OpenCV calcula mudanças de pixels e fluxo óptico Farnebäck no proxy de 160 × 288. |
| 03 · Som | `phase: audio` e WAV PCM extraído antes de enviar. Para medições locais, use `--local`. | Escuta independente. Localmente, FFmpeg mede silêncio e EBU R128, Librosa calcula RMS, candidatos de pitch e onsets. `--whisper-model` acrescenta timestamps por palavra com um modelo CTranslate2 local. |
| 04 · Revisão | `review` recebe resultados remotos, referências às medições locais, pares temporais e observações manuais. | Candidatos, fatos creditados ao revisor, inferências, hipóteses, sugestões, limitações e erros de timestamp. |

Use o [coletor original](../references/analyze.py) para extrair quadros de revisão com ordinais e PTS rastreáveis. Leia os resultados em segundos relativos ao primeiro quadro apresentado. Compare os resultados na mesma janela semiaberta. Adicione o início de janela aos timestamps do Gemini. Confira a ferramenta de corte, atrasos do áudio, priming e descontinuidades quando a sincronização for crítica. Picos de fluxo apenas indicam deslocamento aparente. Picos sonoros e pitch do mix não identificam de forma confiável a fonte individual. Revise os acontecimentos com quadro anterior/posterior ou escuta repetida. Registre o timestamp medido e o ID do candidato em vez de editar silenciosamente a saída do modelo.

## Hybrid Perception Engine

Use `hpe` para medição offline por intervalo autorizado. O manifesto usa `source_sha256`, `start_s` e `end_s`. Reuse o cache privado e confira a versão e o escopo local de cada entrada.

Em verificações por correlação com tokens sonoros, use `read_mono_pcm` com a taxa da calibração e preserve os PTS do vídeo. Na 04.3A, a entrada derivada a 48 kHz preservou o aceite do controle V01 e a refutação do V04 por uma defasagem de três quadros. As duas decisões labiais permaneceram confirmadas. A verificação usou os quadros dos controles congelados.

```json
{
  "jobs": [{
    "source": "referencia.mp4",
    "source_sha256": "SHA256_VALIDADO",
    "start_s": 14,
    "end_s": 23,
    "cut_anchors_source_s": [14.866667],
    "regions": [
      {"id":"rosto-plano-1","role":"face","start_s":15.3,"end_s":16.6,"bbox":[0.33,0.39,0.34,0.21]}
    ]
  }]
}
```

```powershell
python -m references.multimodal hpe C:/privado/hpe.json --cache C:/privado/cache
python -m references.multimodal hpe C:/privado/hpe.json --cache C:/privado/cache --audio
python -m unittest references.multimodal.test_pipeline references.multimodal.test_hpe
```

O HPE decodifica todos os quadros do intervalo. Sinaliza cortes, flashes e fades curtos de ou para escuro. DIS é a configuração inicial de fluxo denso e `--flow farneback` mantém o controle. Correspondências Lucas–Kanade conferidas por ida e volta sustentam uma transformação global aparente. A diferença entre ela e o fluxo denso localiza regiões para revisão. Paralaxe, movimento do personagem, câmera e erro podem aparecer juntos nessa diferença.

As caixas usam x, y, largura e altura normalizados à imagem de origem. Informe o primeiro PTS já revisado. `role` aceita `object`, `accessory`, `face`, `body` e `landmark`. Revise olhos, boca, articulações e gestos em quadros consecutivos e recortes de resolução nativa. Ao perder uma região, preserve o intervalo e revise antes de atribuir o ID a uma nova caixa.

O planejamento usa janelas de 3 s, com 1 s de sobreposição e alvos de 8, 12 ou 24 FPS. A saída distingue quadros decodificados, processados, entregues ao modelo e revisados semanticamente. O envio depende de autorização e cota registradas. Use `cut_anchors_complete: true` após revisar todos os cortes do intervalo. Para respostas de modelos, use `review` e pareie eventos pelo conteúdo antes de calcular erro temporal.

`--audio` mede WAV PCM, onsets, bandas de energia e hipóteses de batida no mix. `--whisper-model` acrescenta palavras por timestamp usando pesos CTranslate2 já presentes. Uma proximidade entre onset e mudança visual é uma indicação para escuta. Confirme fontes sonoras no mix original e deixe a origem indeterminada quando faltar evidência.

Para preparar uma revisão local do vídeo integral, execute `python -m references.multimodal.study MANIFESTO EVIDENCIA_HPE SAIDA_PRIVADA`. Use um diretório por versão e janela. O kit verifica o hash e o intervalo, mantém os ordinais e os PTS, exporta quadros adjacentes às fronteiras candidatas e escolhe sequências consecutivas de detalhe. `--historical INICIO FIM` inclui sequências ancoradas em revisões anteriores. Em paralelo à janela sonora do HPE, o kit preserva o mix completo com frequência e canais da faixa de origem e audita sua duração em amostras. Os arquivos ficam fora do checkout. A preparação do kit ainda requer revisão dos candidatos na fonte.

[Relatório HPE](PHASE_04.1.2_HPE.md) · [Densidade temporal e WeMM](PHASE_04.1.2_TEMPORAL_PERCEPTION.md)

Para reproduzir a medição legada de pitch após falha nativa do Numba, execute a análise Librosa em processo dedicado, com `NUMBA_CACHE_DIR` apontando para um diretório privado novo e `NUMBA_NUM_THREADS=1` definidos antes de importar a biblioteca. O HPE usa FFmpeg e NumPy para análise própria do mix. Confira a [retomada local](PHASE_04.1.2_FINALIZATION.md) para os resultados medidos e use o [protocolo de 12 passagens](REFERENCE_STUDY_PROTOCOL.md) ao revisar referências.

## Primeiro lote

Crie este manifesto JSON em um diretório privado fora do repositório. Substitua os campos descritivos pelos valores reais. Os limites abaixo são exemplos locais, sujeitos à cota ativa. Use o mesmo caminho de cache para retomar.

```json
{
  "jobs": [
    {"source":"VIDEO_06.mp4","phase":"visual","start_s":14,"end_s":23,"fps":24,"resolution":"high"},
    {"source":"VIDEO_06.mp4","phase":"audio","start_s":14,"end_s":23}
  ],
  "policy": {
    "project_scope":"identificador-local-do-projeto-free",
    "project_tier":"free",
    "rpm":2,"tpm":100000,"rpd":2,"max_input_tokens":65000,"max_seconds":9,
    "media":[{"sha256":"SHA256_VALIDADO","start_s":14,"end_s":23,
      "phases":["visual","audio"],"models":["gemini-4-hydrogen"],
      "approval_reference":"registro-do-escopo-autorizado-para-o-servico"}]
  }
}
```

```powershell
python -m references.multimodal run C:/privado/prova.json --cache C:/privado/cache --local
python -m references.multimodal run C:/privado/prova.json --cache C:/privado/cache --local --send
```

A primeira execução calcula o hash e prepara medições locais. A segunda requer autorização do material e plano Free confirmado. Use `--whisper-model C:/privado/modelos/whisper-ct2 --device cuda` somente após validar o runtime. Para ampliar o lote depois do relatório inicial, ajuste `--max-jobs` e use jobs adicionais no manifesto autorizado. Campos `model` e `max_output_tokens` podem ser definidos por trabalho. `--max-runtime` é o orçamento para começar operações e limita chamadas remotas e a preparação para upload. O processamento local em curso pode concluir após esse prazo. O CLI fornece erros por trabalho, interrompe em 429 e registra checkpoints com SQLite. Respostas recebidas e resultados completos são retomados sem pagar ou enviar novamente. Uma rejeição inequívoca exige `--retry-rejected`. Um envio de resultado incerto requer reconciliação, pois repetir pode consumir a cota duas vezes. Preserve o cache junto com os dados privados autorizados.

Para consolidar, crie um JSON privado com `runs` mapeando rótulos para os JSONs Gemini, `local_evidence` com os JSONs locais e `verified_facts` com `source_s`, `description`, `reviewer`, `evidence` e `candidate_id` opcional. `comparisons` mapeia rótulos para listas de pares `reference_s` e `candidate_id` (formato `rótulo:índice`). Omita um lado para registrar omissão ou falso positivo. `user_observations` aceita o contexto manual.

```powershell
python -m references.multimodal review C:/privado/revisao.json --output C:/privado/resultado.json
```

Compare as saídas com o AI Studio nos mesmos acontecimentos e separe cobertura temporal, erro absoluto, omissões e falsos positivos. Para estático versus agêntico, faça uma comparação de controle com mesmo modelo, prompt, resolução, janela e critérios de avaliação. Registre consumo e latência de ambos. Nenhuma economia com modo agêntico foi medida nesta fase.

## Autoria e GPU

Modele poses, materiais e rigs no Blender. Converta sugestões revisadas em curvas por tempo e canais explícitos de atuação para Three.js e React Three Fiber. Remotion usa marcas de edição e áudio revisadas e dados já preparados. O runtime de render continua sem dependência do Gemini ou dos modelos Python. Preserve seek por frame e sementes controladas ao adotar técnicas.

O caminho CPU usa INT8 no Faster Whisper. O caminho RTX exige CTranslate2 com suporte CUDA float16 e runtime cuBLAS CUDA 12 e cuDNN 9 compatível. Para Blackwell considere CUDA 12.8 ou 12.9 e uma versão cuDNN 9 que liste a combinação na matriz. Confirme DLLs e execute uma transcrição curta em CUDA antes de usar em lote. A versão do driver não prova que as DLLs ou kernels estejam disponíveis. OpenCV usa a distribuição CPU; seu pacote padrão não habilita CUDA. FFmpeg usa recorte por filtro e codificação CPU para manter o caminho verificável. A GPU detectada nesta fase foi RTX 5060, driver 621.01. [Matriz cuDNN](https://docs.nvidia.com/deeplearning/cudnn/backend/latest/reference/support-matrix.html) · [Faster Whisper](https://github.com/SYSTRAN/faster-whisper#gpu)

## Retomada operacional no Windows

1. Use uma sessão cujo perfil gerenciado conceda a conectividade de saída para a instalação de ferramentas, Git e API Gemini, e permita atualizar os metadados Git do checkout. Quando a política permite, o Codex documenta acesso de rede no perfil `workspace-write`. Preserve o sandbox e solicite a mudança ao responsável pelo perfil quando a sessão bloquear aprovações. [Configuração do Codex](https://developers.openai.com/codex/config-reference)
2. Com permissões restauradas, confira `git status -sb` e faça `git fetch origin studio-development`. Neste caso, o checkout tem arquivos da fase sobre o commit anterior. Preserve essa cópia, compare com a ponta remota e prefira um checkout limpo separado se o fast-forward reportar conflito. Confirme `git rev-parse HEAD` e `git ls-remote origin refs/heads/studio-development`.
3. Instale Python 3.12 lado a lado com o Python existente. Use uma pasta privada para o venv. Verifique a versão selecionada e execute `pip check` após instalar o requirements. [Instalação oficial no Windows](https://docs.python.org/3/using/windows.html)
4. Use um build Windows x64 vinculado pela página oficial do FFmpeg. Confirme a origem, compare o checksum publicado quando disponível, e use `ffmpeg.exe` e `ffprobe.exe` do mesmo build. Valide as versões, a presença de `libx264` e a extração de vídeo e WAV por recorte. [Distribuições Windows listadas pelo FFmpeg](https://ffmpeg.org/download.html)
5. Execute os testes e o `doctor`. Rode a análise local com `--device cpu` e modelo Faster Whisper local antes de testar CUDA. Para CUDA, use uma combinação CUDA 12 e cuDNN 9 compatível com compute capability 12.0, confirme que a sessão carrega as DLLs e rode o mesmo WAV em CPU e GPU com caches identificados. Registre tempos e diferenças de timestamps.
6. Execute `doctor --online` e confira o projeto Free, Hydrogen e seus limites ativos no AI Studio. Com o escopo autorizado registrado, faça o lote de dois jobs de VIDEO_06, vídeo com 24 FPS solicitados e áudio separado. Registre tokens, latência, erro temporal, qualidade das observações e limitações antes de qualquer ampliação.

```powershell
py -3.12 --version
py -3.12 -m venv .cache/multimodal-py312
$analysisPython = ".cache/multimodal-py312/Scripts/python.exe"
& $analysisPython -m pip install -r references/multimodal/requirements.txt
& $analysisPython -m pip check
& $analysisPython -m references.multimodal doctor
& $analysisPython -m unittest references.multimodal.test_pipeline
& $analysisPython -m references.multimodal doctor --online
```

## Comandos para o benchmark no CMD do Windows

No checkout da branch, as instalações deste host usam os caminhos abaixo. O manifesto privado e o cache já existentes identificam a versão autorizada. Os comandos de conferência e análise local não enviam mídia. Um pedido pendente no cache continua bloqueando reenvio até a verificação de utilização e o tratamento explícito da tentativa anterior.

```bat
cd /d "%USERPROFILE%\OneDrive\Documentos\GitHub\roblox-animation-studio"
set "PY=%LOCALAPPDATA%\RobloxStudio\multimodal\Scripts\python.exe"
set "FFDIR=%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin"
set "FFMPEG=%FFDIR%\ffmpeg.exe"
set "FFPROBE=%FFDIR%\ffprobe.exe"
set "BENCH=%LOCALAPPDATA%\RobloxStudio\benchmarks\video06-14-23"
set "NUMBA_CACHE_DIR=%BENCH%\numba"
set "NUMBA_NUM_THREADS=1"
"%PY%" -m references.multimodal doctor --online
"%PY%" -m unittest references.multimodal.test_pipeline
"%PY%" -m references.multimodal run "%BENCH%\video06-local.json" --cache "%BENCH%\cache" --local --device cpu --whisper-model "%BENCH%\whisper-tiny.en"
```

Depois de conferir a utilização do projeto Free e resolver os checkpoints pendentes, o comando de envio autorizado para os dois jobs é:

```bat
"%PY%" -m references.multimodal run "%BENCH%\video06-authorized.json" --cache "%BENCH%\cache" --send --device cpu --max-jobs 2 --max-runtime 300
```

## Fila e reconciliação

Use o mesmo cache privado para preservar a deduplicação. O estado `submitted` representa um envio incerto e bloqueia também novas configurações da mesma mídia, janela e passagem. Um resultado completo será reutilizado.

```bat
"%PY%" -m references.multimodal queue --cache "%BENCH%\cache"
"%PY%" -m references.multimodal reconcile "%BENCH%\reconciliation.json" --cache "%BENCH%\cache"
```

O relatório agregado usa `kind: "aggregate"`, `evidence`, `input_tokens`, `output_tokens`, `requests` e `http_503`. Para uma tentativa individual definitivamente não processada, o relatório usa `kind: "confirmed_unprocessed"`, `key` completa da fila, `input_tokens` medidos e `evidence` identificando o registro individual. Depois, `resume` com o mesmo manifesto, `--send` e `--retry-rejected` permite uma nova submissão. As tentativas anteriores permanecem no histórico. Ausência de registro no painel agregado não equivale a uma conclusão individual.

O diagnóstico `probe` usa o manifesto como política, aceita só modelos Free confirmados e não envia mídia. Use um ID novo somente para uma nova medição intencional. Um ID repetido reaproveita o resultado ou estado já registrado. O limite configurado de RPD é local e não substitui a cota individual do painel.

```bat
"%PY%" -m references.multimodal probe "%BENCH%\video06-authorized.json" --cache "%BENCH%\cache" --model gemini-3.8-flash --endpoint generateContent --run-id rodada-01
```

Para seleção entre modelos, `model_candidates` é uma lista ordenada de IDs. O manifesto privado deve confirmar `model_limits[modelo].rpd` para mídia alternativa, conter evidência por modalidade em `model_validation[modelo][fase]` com `score` entre 8 e 10 e autorizar a mídia para aquele modelo. Uma prova de capacidade para fins de validação usa modelo explícito, `--validate-model` e documentação por modalidade em `model_trials[modelo][fase]`. A prova ainda exige autorização de mídia específica. O diagnóstico de texto jamais promove um modelo automaticamente.

## Seleção do endpoint para mídia

Cada job pode declarar `"endpoint":"generateContent"` e, opcionalmente, `"thinking_level":"low"`, `"medium"` ou `"high"`. A ausência de endpoint preserva o Interactions e as identidades antigas. FPS e resolução continuam vindo do job. A camada de resolução se aplica ao vídeo, e o modo agêntico deixa o FPS com o serviço. A opção de raciocínio deste CLI aplica-se a generateContent.

As reservas e checkpoints continuam no mesmo cache. Trocar o endpoint muda a identidade técnica do resultado, enquanto a guarda de envio incerto continua comparando mídia, janela e passagem. A escolha de endpoint não libera os dois pedidos históricos. [Prova real e compatibilidade](PHASE_04.1.1_GENERATECONTENT.md)

### Transporte inline

Para `generateContent` estático, o job pode usar `"transport":"inline"`. A resolução `"default"` omite o override. O clipe de vídeo usa compressão H.264 em resolução e cadência da fonte. O limite é 14 MB antes do base64. O WAV é enviado separadamente. Os defaults antigos conservam Files API e identidade de checkpoint.

A prova de outro modelo requer autorização de mídia, Free quota e modelo explícito. Caso existam submissões históricas incertas que o operador autorize comparar sem repetir, a política privada identifica `comparison.model`, `approval_reference` e `prior_uncertain_keys`. A passagem, janela, fonte e projeto precisam coincidir. Apenas checkpoints listados de um modelo diferente são excluídos da trava da comparação. Eles permanecem intocados no histórico. Um pedido incerto no novo modelo continua bloqueando novas variantes. [Calibração real](PHASE_04.1.1_CALIBRATION.md)
