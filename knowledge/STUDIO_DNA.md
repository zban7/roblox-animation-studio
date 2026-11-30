# STUDIO DNA · Creative Intelligence & Continuous Evolution System

O Studio DNA aprende técnicas de múltiplas referências, identifica suas fragilidades e combina o que funciona em produções originais. Qualidade tem precedência sobre velocidade, evidência sobre suposição, profundidade sobre cobertura aparente e sistemas reutilizáveis sobre correções pontuais. Priorize execução e cotas gratuitas quando preservarem a qualidade exigida. Calibre qualquer mudança de método antes de escalar.

## Contratos conceituais

| Registro | Campos mínimos e relações |
| --- | --- |
| Reference DNA | ID estável, versão/hash, origem, escopo de autorização, duração, streams, cobertura por método, dimensões avaliadas, IDs de evidência, limitações e métricas de plataforma com data e fonte. Cada uma das 17 referências terá um perfil. |
| Evidence Registry | ID único, versão do contrato, referência/versão, intervalo semiaberto em segundos da fonte e quadro/PTS quando disponível, modalidade, apontadores privados, método e versão, modelo/parâmetros ou medição local, confiança justificada, classificação, qualidade técnica, aplicabilidade, proposta, critério de aceite, estado, revisor e data. |
| Excellence Library | ID da técnica, objetivo, mecanismo observável, IDs de evidência validada, contexto, pré-condições, casos contrários, variações originais, limitações e critério de aceite. Abrange atuação, narrativa, câmera, composição, luz, VFX, timing cômico, transições, som e edição. |
| Anti-Pattern Library | ID, sintoma, evidência, impacto, contexto de reprodução, gravidade, causa candidata e proteção proposta. Ligue o item a um teste, verificação de ferramenta ou critério humano quando implementar a proteção. |
| Capability Registry | ID, versão, IDs de evidência, técnica ou antipadrão, skill associada, alvo de implementação, teste, critério, resultado, estado e limitações. Uma capacidade pode atender vários problemas. |
| Continuous Evolution | ID de episódio e revisão, versão avaliada, pedido do operador, evidência antes/depois, causa revisada, aprendizado, avaliação de reutilização, regressão ou critério adicionado, responsáveis e fechamento. |

Uma evidência pode ser **fato verificado**, **inferência** ou **hipótese**. Respostas do modelo entram como candidatas; revisão humana e dados de origem sustentam a promoção de observações a fatos. O estado inicia como proposto, pode passar a em revisão e termina validado, inconclusivo ou refutado. Guarde o motivo da decisão e seu vínculo com a revisão. Evidência contraditória continua rastreável. Use o [framework de qualidade](QUALITY_FRAMEWORK.md) para dimensões e decisões.

Registre acessos de análise local, envio a cada provedor e publicação separadamente. Vídeos, áudio, transcrições, manifests, respostas e cache privados ficam fora do Git. Dados publicáveis referenciam métodos e resultados agregados autorizados.

## Cobertura das referências

O [protocolo de estudo em 12 passagens](REFERENCE_STUDY_PROTOCOL.md) usa os contratos acima. Registre cobertura e lacunas por passagem no Reference DNA. Vincule novos itens do Evidence Registry à passagem e à dimensão da observação. Uma evidência pode sustentar várias passagens mantendo o mesmo ID.

As [evidências iniciais](STUDIO_DNA_EVIDENCE.md) registram técnicas e antipadrões localizados da Fase 04.1.2, com propostas e critérios de validação para a engine.

O [pipeline existente](MULTIMODAL_ANALYSIS_PIPELINE.md) fornece a espinha dorsal. Para cobertura integral após calibração, registre análise global, janelas detalhadas cobrindo a timeline, áudio independente, medições locais e validação cruzada. Distinga o que cada método cobriu, incluindo intervalos faltantes, PTS da fonte, frequência solicitada ao provedor e o que foi efetivamente verificável. Priorize ações rápidas, mudanças de plano, diálogo e efeitos sincronizados. Reuse o cache e os checkpoints e trabalhe com a cota restante do projeto.

Use o HPE offline como primeira passagem. Em VIDEO_06, 9 s concentraram a revisão comparativa e 20–30 s acrescentaram contexto. A grade sobreposta de 3 s ofereceu contexto detalhado com menos leituras repetidas que 1–2 s. Use os intervalos menores para atuações ou efeitos já localizados. Conte quadros decodificados, processados, entregues aos modelos e revisados, com lacunas por referência e modalidade. [Calibração temporal](PHASE_04.1.2_TEMPORAL_PERCEPTION.md)

Ao revisar divergências, retenha o acontecimento, o intervalo e os resultados concorrentes no Evidence Registry. Revise PTS, quadros vizinhos, movimento aparente, regiões anotadas e mix original conforme a dimensão. Registre fato, inferência, hipótese ou resultado inconclusivo com o motivo. Aplique ao Capability Registry somente mecanismos validados no contexto relevante. Valide profundidade, cobertura e custo antes de ampliar a cota ou a janela. O CLI de envio visual mantém seu escopo de 5–15 s. [Relatório HPE](PHASE_04.1.2_HPE.md)

Na Fase 04.2.1, o kit offline comprovou o preparo integral dos três pilotos, incluindo áudio independente, checkpoints por cena e exportação de quadros nativos. Registre a execução técnica e o aceite por passagem com os próprios níveis de evidência. Use os casos contrários do piloto antes de generalizar movimento, expressividade ou sincronização por onset. A promoção dos candidatos ao Studio DNA exige confirmação de conteúdo nas lacunas registradas. [Relatório do piloto](PHASE_04.2.1_PILOT_REPORT.md) · [Fila do HPE](HPE_EVOLUTION_BACKLOG.md)

A revisão de aceite validou duas divisões horizontais no VIDEO_06, três retornos fotométricos de um quadro no VIDEO_10 e mudança de escala aparente durante o hold do VIDEO_13. Os exemplos reutilizáveis formalizam testes de continuidade, atuação e composição em Remotion e Three.js. O aceite do lip-sync, da origem de sons e da mecânica de câmera segue dependente de revisão local. [Revisão de aceite](PHASE_04.2.1_SEMANTIC_ACCEPTANCE.md) · [Fixtures de aceite](STUDIO_DNA_ACCEPTANCE_FIXTURES.md)

## Aprendizado após a produção

Compare a intenção de direção com o render, marque erros por versão, reteste o conserto e decida se o aprendizado deve virar padrão, teste ou anotação contextual. A engine deve oferecer capacidades verificáveis em Blender, Three.js/R3F e Remotion, com reprodução determinística e revisão humana nos pontos subjetivos. O [roadmap](PRODUCTION_ROADMAP.md) governa a criação dos registros definitivos, skills e episódios.
