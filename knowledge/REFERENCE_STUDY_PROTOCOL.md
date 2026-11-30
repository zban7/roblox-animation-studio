# Protocolo de estudo em 12 passagens

Prepare um `Reference DNA` por ID e versão SHA-256. Confirme a duração, as streams, a origem e o escopo autorizado para análise local. Registre permissões de envio e publicação em campos próprios. Guarde mídia, manifestos, resultados e revisões privadas fora do Git. Na 04.2, primeiro concilie as 17 entradas e execute as passagens de base nas fontes cujo escopo já foi confirmado. A 04.3 aprofunda narrativa e som usando a mesma timeline e os mesmos IDs.

| Passagem | Saída revisável | Conferência na fonte |
| --- | --- | --- |
| 01 · Contexto geral | Premissa, formato, duração, estilo, personagens e ambientes | Reprodução integral no escopo autorizado e anotação das lacunas. |
| 02 · Narrativa | Gancho, objetivo, conflito, viradas, preparação e recompensa | Relacione a fala, a ação e o momento em que o espectador recebe cada informação. |
| 03 · Mapeamento temporal | Planos, cortes, transições, ações e janelas por PTS | Verifique quadros adjacentes em fronteiras e marque duração e classe incerta. |
| 04 · Animação corporal | Antecipação, gesto, recuperação, apoios, contatos e posse de props | Confira sequência de quadros e marque oclusão, movimento de câmera e perda de região. |
| 05 · Animação facial | Olhos, boca, orientação de cabeça, mudança de expressão e tempo de fala | Revise recortes nativos, visibilidade e correspondência com o WAV quando houver fala. |
| 06 · Cinematografia | Enquadramento, composição, eixo, continuidade e movimento aparente | Verifique a sequência e considere paralaxe, overlays e movimento do personagem. |
| 07 · Cenários e modelagem | Layout, profundidade aparente, escala, materiais, props e continuidade espacial | Compare o mesmo ambiente em planos distintos e indique o que fica fora de quadro. |
| 08 · Iluminação | Direção aparente, contraste, cor, sombras e legibilidade | Compare sujeitos e superfícies em mais de um enquadramento e marque mudanças por cena. |
| 09 · Efeitos visuais | Gatilho, região de origem, duração, evolução e dissipação | Inspecione antes, durante e depois, registrando sobreposição, oclusão e associação sonora candidata. |
| 10 · Inteligência sonora | Fala, música, ambiente, efeitos e candidatos de início e fim | Escute o mix original independentemente da imagem, confira a associação com o vídeo e registre fonte indeterminada quando necessário. |
| 11 · Edição e sincronização | Cues de voz, imagem, legenda, efeito, corte e pausas | Compare os PTS das duas modalidades e registre a diferença com a precisão de cada medida. |
| 12 · Auditoria técnica | Cobertura, lacunas, divergências, evidências promovidas e próximos retestes | Confira versão, escopo, streams, intervalos, parâmetros, decisões de revisão e critérios de reaproveitamento. |

## Registro e aceite

1. Use segundos da fonte em intervalos semiabertos `[início,fim)` e conserve quadro e PTS quando disponíveis. Na cobertura do `Reference DNA`, registre por passagem e modalidade o escopo previsto, os intervalos cobertos, lacunas e motivo. Separe quadros decodificados, processados, entregues a modelos e revisados semanticamente. Conte a união dos intervalos para cobertura e registre a sobreposição como custo.
2. Registre `passagem` e `dimensão` nos novos itens do `Evidence Registry`, junto com os [campos mínimos existentes](STUDIO_DNA.md#contratos-conceituais). Reuse o mesmo ID ao citar a mesma evidência em outras passagens. Os registros v1 continuam válidos e podem receber esses vínculos durante a revisão.
3. Use contexto de 20–30 s, detalhe sobreposto de 3 s e recortes de 1–2 s para inspecionar um evento localizado. Use o HPE para levantar candidatos e a fonte para decidir. Registre resultados concorrentes, contraprovas e justificativa quando houver desacordo. Correlacionar um onset a um corte sustenta proximidade temporal. Atribuir a fonte sonora exige evidência adicional do mix e da cena.
4. Feche cada passagem com cobertura e estado de revisão. Um item validado, inconclusivo ou refutado mantém seu histórico. Na auditoria, associe técnicas e antipadrões aos itens validados, com contexto, evidência contrária e critério de aceite. A promoção ao `Capability Registry` exige aplicação e teste rastreáveis. Use a [rubrica de qualidade](QUALITY_FRAMEWORK.md) e o [roadmap](PRODUCTION_ROADMAP.md).
