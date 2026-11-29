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

As [evidências iniciais](STUDIO_DNA_EVIDENCE.md) registram técnicas e antipadrões localizados da Fase 04.1.2, com propostas e critérios de validação para a engine.

O [pipeline existente](MULTIMODAL_ANALYSIS_PIPELINE.md) fornece a espinha dorsal. Para cobertura integral após calibração, registre análise global, janelas detalhadas cobrindo a timeline, áudio independente, medições locais e validação cruzada. Distinga o que cada método cobriu, incluindo intervalos faltantes, PTS da fonte, frequência solicitada ao provedor e o que foi efetivamente verificável. Priorize ações rápidas, mudanças de plano, diálogo e efeitos sincronizados. Reuse o cache e os checkpoints e trabalhe com a cota restante do projeto.

Na 04.1.2, compare 9, 20 e 30 s a 24 FPS solicitados com conteúdo, modelo, resolução e prompt controlados. Use janelas aninhadas com as mesmas âncoras e replique em trechos de complexidade distinta. O CLI vigente aceita 5–15 s na passagem visual. Habilitar 20/30 s exige mudança delimitada e testada naquela fase. Meça omissões, falsos positivos, erro de PTS, cobertura, qualidade das observações, latência, tokens e requisições por minuto de fonte. Registre eficiência e precisão separadamente. Depois compare Hydrogen, Gemini 3.8 Flash, Gemini 3.6 Flash e variantes Lite disponíveis. Valide cada modelo por modalidade e tarefa antes de lhe delegar provas críticas.

## Aprendizado após a produção

Compare a intenção de direção com o render, marque erros por versão, reteste o conserto e decida se o aprendizado deve virar padrão, teste ou anotação contextual. A engine deve oferecer capacidades verificáveis em Blender, Three.js/R3F e Remotion, com reprodução determinística e revisão humana nos pontos subjetivos. O [roadmap](PRODUCTION_ROADMAP.md) governa a criação dos registros definitivos, skills e episódios.
