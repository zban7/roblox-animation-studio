# Referências audiovisuais da Fase 04

O [inventário](INVENTORY.csv) começa sem registros. Adicione uma linha por versão de vídeo após o recebimento e atribua um identificador estável. Registre a origem, a data, o responsável pelos direitos, o estado e o escopo da autorização. Aponte para o registro de autorização por uma referência adequada à visibilidade do repositório.

Guarde vídeos, capturas, transcrições e comprovantes privados no armazenamento autorizado. Use o campo de origem no CSV somente para URLs públicas adequadas ao Git. Quando a origem for privada, use no registro privado o mesmo identificador do inventário. Registre separadamente permissões para análise local, envio a terceiros e publicação de evidências quando aplicáveis.

## Coleta técnica

Use FFprobe na cópia autorizada para registrar duração, resolução, proporção de exibição, codecs, pixel format, cor e características de áudio. Para classificar taxa fixa ou variável, confira timestamps quando as taxas declaradas deixarem dúvida. Deixe campos desconhecidos em branco e registre a causa nas observações.

```sh
ffprobe -v error -show_format -show_streams -of json /caminho/privado/referencia.mp4
```

## Registro de análise

Crie uma ficha por ID após a autorização de análise. Registre intervalos com timestamps inicial e final, tomada e corte, enquadramento, movimento, atuação, luz, cor, composição, montagem, música, efeitos, voz, legendas e sincronismo conforme houver evidência. Vincule as observações aos trechos correspondentes, marque hipóteses e compare mais de uma referência antes de generalizar. Use os achados para fundamentar as 11 skills personalizadas quando a Fase 04 começar.
