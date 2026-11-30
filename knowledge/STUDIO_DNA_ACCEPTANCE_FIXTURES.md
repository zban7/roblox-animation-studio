# Studio DNA · Critérios de aceite do piloto

Estes exemplos usam assets originais e parâmetros fixados no plano. Os controles confirmados sustentam os critérios abaixo. As implementações em Remotion e Three.js continuam candidatas até executar as fixtures e registrar o resultado.

## Excellence

| ID e evidência | Exemplo original | Critério de aceite |
| --- | --- | --- |
| EX-0421-01 · EV-06-001, EV-0421-S06-01 e EV-0421-S06-02 | Um mensageiro recua e abre a mão antes de liberar uma faísca. A reação se repete com um atraso diferente. | Defina `anticipate`, `emit` e `recover` como cues independentes no relógio do plano. No Three.js, marque a origem com um objeto filho ou ponto da malha. No Remotion, marque o mesmo ponto na composição de referência. Nos quadros antes da emissão, o gesto já deve começar e a faísca deve estar ausente. No primeiro quadro visível, a emissão deve tocar o ponto de origem. Revise dissipação e oclusão em 540 × 960. |
| EX-0421-02 · EV-06-002 e EV-0421-S06-03 | Três vistas simultâneas mostram um gesto, um objeto em outro aposento e uma consequência exterior. | Faça a montagem com as três faixas verticais empilhadas em Remotion e mantenha um relógio de cena compartilhado pelas vistas Three.js. Compare o quadro anterior, o primeiro e o último da composição, e o primeiro quadro do plano seguinte. A saída deve ocorrer no PTS previsto, com leitura de três áreas e sem cortes extras durante o movimento que segue. Insira uma versão com painéis de alturas diferentes para verificar que a leitura depende da composição. |
| EX-0421-03 · EV-10-001 e EV-0421-S10-01 | Personagem no balcão reage com a boca enquanto uma legenda dá ênfase a um trecho. | Verifique a silhueta em fundo claro e fundo escuro. Anime boca e tipografia em trilhas distintas. Nos quadros de ênfase, a faixa de texto deve respeitar as áreas combinadas de olhos e boca. O aceite do lip-sync exige guia fonético, expressão legível e escuta humana do cue. |

## Anti-Patterns

| ID e evidência | Erro a detectar | Critério de aceite |
| --- | --- | --- |
| AP-0421-01 · EV-0421-S06-04 e EV-0421-S10-M | Contar como corte toda subida de diferença de luma, inclusive flash de um quadro. | Crie quatro casos com PTS marcados no Remotion. Use um corte persistente, uma transição luminosa de um quadro com retorno, um cutaway de um quadro e movimento contínuo com picos. Os retornos devem entrar na revisão com contexto de ambos os lados. Atribua a classe editorial usando o plano de composição e a imagem, inclusive quando a métrica do flash e do cutaway for parecida. |
| AP-0421-02 · EV-13-001 e EV-0421-S13-01 | Atribuir atuação a legenda, prop ou mudança de escala de tela, ou tratar todo hold como falha. | Reproduza um hold deliberado com legenda e prop ativos enquanto a vista cresce. Crie um caso contrário com o mesmo enquadramento, mas um beat que exige resposta no corpo. Demonstrar que pose local, escala aparente e trilha gráfica podem variar independentemente. Aceite o hold intencional e sinalize o beat ativo sem gesto. |
| AP-0421-03 · EV-0421-ALL-A01 e EV-0421-SA06/10/13 | Atribuir uma fonte sonora porque um ataque está perto de um corte. | Faça a montagem com fala, música e um efeito de fonte conhecida. Registre o primeiro julgamento apenas com o mix, depois dê acesso às trilhas e à imagem. Use outra versão com onsets rotacionados ou deslocados. Atribua a fonte só quando houver acordo perceptivo ou evidência da trilha, mantendo as outras hipóteses inconclusivas. |

## Capabilities

| ID e evidência | Requisito candidato | Verificação |
| --- | --- | --- |
| CAP-0421-01 · EV-0421-ALL-T01 | Manter quadros da faixa visual e amostras do mix em bases temporais vinculadas. | Um clip sintético de vídeo com áudio além do fim visual deve preservar o número de amostras e os PTS das duas faixas. A regressão do kit cobre esse requisito. A integração no orquestrador de produção continua candidata. |
| CAP-0421-02 · EV-0421-S06-03, EV-0421-S10-02 e EV-0421-S13-01 | Manter caixas e cues em trilhas de atuação, prop, câmera ou transformação de tela e overlay. | Em um teste de Three.js com translação do sujeito, emita os seus pontos no mundo e na tela. Em outra variante, conserve a pose e aplique zoom de câmera ou escala de composição. Em Remotion, altere a legenda de forma independente. O teste deve distinguir as variantes por trilha anotada e marcar ajuste degenerado ou região ocluída para revisão. |

[Revisão de aceite](PHASE_04.2.1_SEMANTIC_ACCEPTANCE.md) · [Evidence Registry](STUDIO_DNA_EVIDENCE.md)

## Complementos derivados da revisão audio-first

| Critério existente | Controle adicional | Resultado exigido |
| --- | --- | --- |
| EX-0421-01 · Emissão | Sobrepor ao efeito original um objeto branco do cenário e um deslocamento aparente da vista, com emissor marcado na fixture. | Distinguir o ponto marcado do centro do maior componente da máscara. Registrar perda do rastreamento quando a correspondência desaparecer. Conferir quadros antes da emissão, durante a expansão e depois do recuo. |
| AP-0421-01 · Continuidade | Introduzir um plano escuro e interrompê-lo por um único quadro claro com geometria parcial. Depois retomar o plano escuro. | Agrupar a continuidade entre os quadros escuros, preservar o ID da interrupção e distinguir a perda de apoio da transformação. Testar também um corte real que permaneça e um compósito que falhe no modelo de brilho uniforme. |
| AP-0421-03 · Fonte sonora | Exportar WAVs com o mesmo ataque posto em trilha diferente, usando o vídeo da fixture apenas na segunda etapa. | Conservar amostras, trecho e mapeamento de PTS. Fixar a anotação da primeira escuta antes de revelar as imagens e trilhas. Exigir uma consistência auditiva ou trilha conhecida para atribuir fonte. |
| CAP-0421-02 · Escala e pose | Usar um hold com dois takes de mesma projeção em Three.js e Remotion, um alterado na câmera e outro na composição. Acrescentar mudanças independentes de texto e prop. | Medir escala na periferia, centro, parte superior e inferior. Manter os dois mecanismos equivalentes na imagem sem classificação física automática. Use as trilhas anotadas para distinguir o mecanismo na fixture. |
