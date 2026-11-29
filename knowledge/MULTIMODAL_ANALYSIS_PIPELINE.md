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
