# Eficiência de contexto no STUDIO

Qualidade, confiabilidade e capacidade criativa, técnica e perceptiva vêm antes de consumo e velocidade. Tarefas complexas mantêm o executor, o esforço de raciocínio e a profundidade necessários. O mesmo princípio se aplica a projetos futuros, agentes, skills, módulos e pipelines.

## Preparar cada tarefa

1. Fixe o objetivo, o projeto e as permissões. Identifique as saídas, os Quality Gates e as evidências exigidas. Use o [framework de qualidade](QUALITY_FRAMEWORK.md) e os critérios específicos da fase.
2. Busque a proveniência no índice do STUDIO Memory e nos recibos do Bridge. Carregue as fontes e as skills pertinentes à decisão atual por necessidade. Consulte a fonte integral sempre que falte contexto para julgar uma cena, um mecanismo ou uma divergência. Preserve decisões, contraexemplos, falhas, abstenções, referências por PTS e pendências.
3. Use recibos verificados para recuperar trabalho idêntico. A chave cobre projeto e revisão, entradas, versões do executor e ferramentas, parâmetros, políticas, critérios e evidências. Se uma dependência ou a abrangência da tarefa mudar, refaça a parte afetada com suas dependências e execute a validação exigida. Testes obrigatórios rodam segundo os critérios da entrega.
4. Use a política `conservative-v1` para tarefas já aprovadas. Scripts determinísticos podem executar operações mecânicas verificáveis. Delegação local precisa de escopo permitido, equivalência demonstrada nos mesmos critérios, validação independente e limite de retentativas. Escale tarefas complexas ou ambíguas ao executor capacitado e autorizado. Nenhuma limitação de consumo altera o esforço necessário ou amplia permissões.
5. Mantenha logs, resultados e mídia íntegros no local autorizado. Publique no contexto um índice com caminho, hash, janela ou linhas e os sinais necessários à decisão. Preserve a fonte integral para depuração e revisão. Checkpoints apontam para os artefatos existentes. Limite tentativas e exija nova evidência ou correção antes de repetir uma etapa.

## Recuperar um checkpoint com proveniência

O [leitor local](../scripts/studio_context.py) usa o `MANIFEST.sha256` existente. Informe o SHA-256 do manifesto obtido de um recibo confiável ou de um ZIP cuja integridade tenha sido verificada independentemente. A raiz deve ser um checkpoint extraído e autorizado para a tarefa. O mecanismo confere todos os arquivos listados. O texto só sai para caminhos exatos solicitados, com os hashes e sem reformulação. Sem `--read`, o comando retorna apenas o índice de fontes verificadas. Use duas ou mais opções `--read` para obter documentos específicos.

~~~powershell
py -3.12 -B scripts/studio_context.py $checkpoint --expect $manifestoVerificado --read comparacao/MATRIZ.csv --read comparacao/MANIFESTO.json
~~~

O leitor rejeita o reaproveitamento em caso de adulteração, arquivo ausente, escopo inválido ou conteúdo solicitado que não possa ser decodificado. Ele não decide se uma lista de fontes é completa para uma tarefa. Confira a cobertura antes de usar o resultado. Em caso de falha ou cobertura insuficiente, volte às fontes originais e aplique o fluxo completo. Para uma tarefa nova, use seu próprio escopo e recibo. Prefira delimitar um checkpoint por projeto e tarefa. O leitor não faz inferência, rede ou escrita.

## Aprovar e reverter

- Compare a saída com o fluxo integral nas mesmas fixtures, versões e critérios. Compare por requisito, incluindo decisões, limiares, PTS, fundamentação, falhas e abstenções. Uma falha relevante, evidência ausente ou avaliação insuficiente veta a promoção da estratégia. A pontuação média não compensa uma regressão em requisito individual.
- Mantenha o fluxo integral como referência e faça a seleção de contexto por tarefa. Para desativá-la, leia os originais autorizados diretamente e execute as verificações integrais. A mudança de modelo, de prompt de produção ou de worker exige validação própria com a mesma rubrica.
- Meça recursos por tarefa concluída, incluindo recuperação, novas leituras, retentativas e retrabalho. Registre tokens de entrada, saída e cache quando houver telemetria atribuível. Bytes de texto são uma métrica separada.
- Repositórios herdam o ponto de entrada via `AGENTS.md`. As novas integrações devem apontar para esta política e ligar cada objetivo ao escopo e aos critérios no manifesto do projeto. No Bridge, mantenha a preparação e a validação no lado do operador antes de criar o objetivo. O executor instalado mantém seu próprio contrato de autorização, roteamento e memória operacional.

## Verificação inicial

Em 3 de dezembro de 2026, a recuperação dos dois renders da 04.3A comparou 50 arquivos de texto recuperáveis com os três necessários para as decisões do ensaio. O pacote transmitido ao consumidor caiu de 597.100 para 14.084 bytes (97,6%). Os dois modos verificaram os mesmos 98 arquivos e produziram as mesmas 12 linhas da matriz, medições e proveniência, preservando o falso negativo e a abstenção. Foram conferidos oito testes do leitor, oito de Quality Gates e dez focados no roteamento e protocolo de inferência. A medição compara duas leituras locais e ainda não quantifica uso real de tokens ou créditos do Codex.

## Aceleração da execução

Agrupe termos literais compatíveis em uma chamada a `rg -n -F` com opções `-e`, dentro do mesmo escopo e com os mesmos filtros. Para decisões estruturais em Python, confirme com a AST. A rota `python_entrypoints` do Bridge já oferece essa verificação em arquivos autorizados.

Agrupe testes independentes em processos locais apenas quando os perfis, journals, arquivos temporários e demais recursos forem isolados. Use até dois processos para as suítes verificadas do Bridge. Mantenha etapas com estado compartilhado na ordem original e preserve o resultado por teste. Meça o fluxo serial e o paralelo com a mesma cobertura. Mantenha a execução em série se aparecer uma divergência ou se houver disputa por CPU, GPU, memória ou portas. Cada processo de inferência local continua sujeito aos limites do projeto e ao slot de GPU existente.

Na revisão isolada do Bridge R03, a cadência acelera apenas quando há progresso em um objetivo integralmente determinístico pelo `conservative-v1`, sem executor avançado permitido e com verificações de texto. Cada transição ainda relê o journal, respeita os controles e confirma os hashes. Mantenha a cadência original quando o worker estiver ocioso, aguardando um modelo ou operando fora desse perfil. As verificações literais curtas rodam em série após mostrar que o pool de threads adicionava custo. Reutilize a verificação já persistida somente para o mesmo conjunto de hashes confirmados. Após uma alteração autorizada, o worker executa novamente os gates. Em caso de alteração externa, ele bloqueia o objetivo.

A validação isolada com o intervalo padrão de 1 s mediu 5,089 s → 0,069 s para a fixture determinística, mantendo seis ciclos, os resultados dos gates e a sequência de journal. O agrupamento de busca preservou sete linhas e teve mediana de 62,3 ms → 21,4 ms. Os 32 testes preservaram os resultados em 5,218 s no modo serial e 2,971 s em dois processos. A comparação foi local e produziu zero chamadas de inferência. As medições valem para esses casos e a revisão do worker aguarda implantação própria.

## Referências técnicas

O `skills find` identificou [context-compression](https://skills.sh/muratcankoylan/agent-skills-for-context-engineering/context-compression) para medir o custo da tarefa completa e preservar a trilha de artefatos, e [memory-systems](https://skills.sh/muratcankoylan/agent-skills-for-context-engineering/memory-systems) para distinguir continuidade documental e estado operacional. O carregamento progressivo segue o [formato Agent Skills](https://agentskills.io/specification#progressive-disclosure). A abordagem reutiliza Markdown, manifests SHA-256 e o journal do Bridge em seus papéis atuais. A instalação de skills de terceiros não é necessária para o procedimento.
