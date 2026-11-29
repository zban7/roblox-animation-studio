# Lacunas da engine

Avaliação de engenharia com base no checkout `eaf8b5c`, no LobbyProof e nos relatórios anteriores. As prioridades são provisórias até comparar referências externas. Na tabela, **V** é impacto visual, **N** narrativo, **C** complexidade de implementação, **R** potencial de reúso, **GPU** custo computacional adicional e **T** economia esperada de tempo na produção. A/M/B significam alto/médio/baixo. São estimativas qualitativas.

| Lacuna e evidência | Recurso atual → próximo teste | V/N/C/R/GPU/T | Prioridade |
| --- | --- | --- | --- |
| Plano e runtime não ligados. [Fase 03](PHASE_03_REPORT.md) | Adaptador conserva cenas, elenco e beats. Proof desenha um caso declarado em código. Compilar um plano v1 para dois atores e uma troca de câmera, preservando defaults. | A/A/A/A/B/A | P0 |
| Contato e transferência. INT-LOBBY-01 f128–136 | Socket move a caixa por posição mundial e a pose de mão não governa rotação. Testar transform relativo, troca de posse e soltura em ângulos distintos. Portar conceito de `grab.py`/`release.py`. | A/A/M/A/B/A | P0 |
| Atuação em camadas. INT-LOBBY-01 f85–101, f152–239 | Mistura de clips em tempo absoluto e decal fixo. Acrescentar pose base, olhar, piscada, gesto e recuperação com prioridades por canal; reaproveitar `acting.py` e `lookat.py`. | A/A/A/A/B/A | P0 |
| Segurança de plano. INT-LOBBY-01 f65 e f239; `fmt_skit` S01/S04 no [baseline](BASELINE_REPORT.md) | Câmera com alvo fixo, easing e sem teste dinâmico de olhos/prop. Medir projeção e oclusão, oferecer preset de correção de alvo; portar métricas de `camera.py`. | A/A/M/A/B/A | P0 |
| Sincronismo. INT-LOBBY-01 f128/129, +49,3 ms no onset | `compileAudioPlan` resolve palavras e âncoras; Proof usa disparos isolados. Unificar marcador semântico, onset real e presets de ganho. | M/A/M/A/B/A | P0 |
| Aprovação de episódio | Validador de mídia é específico dos três perfis Lobby. Testar 1.950–2.550 quadros com preset parametrizado, checks de mídia e rubrica independente. | A/A/M/A/M/A | P0 |
| Locomoção procedural. INT-LOBBY-01 f12–67 | Caminhada autorada no GLB. A engine não varia trajetórias no Proof. Testar curva, parada e corrida usando as poses e resolvedores legados como oráculo. | A/M/A/A/B/A | P1 |
| Composição reutilizável. INT-LOBBY-01 f82,83,123,129 e 152 | Uma faixa de legenda e cues de som de início único por frame. Evoluir para camadas nomeadas e eventos simultâneos; provar corte, freeze, punch-in e som com colisões. | M/A/M/A/B/A | P1 |
| Direção de arte e materiais. INT-LOBBY-01 f85/86 e f128 | GLB PBR, luz e sombra PCF. Projetar catálogo com apoios e zonas, comparar variantes de sombra e roughness no mesmo crop e orçamento de render. | A/M/M/A/M/A | P1 |
| Episódio longo narrado em alemão | Controles 10 s e `AudioReview` isolado. Validar storyboard, duas vozes ou uma voz e reação de escuta, legendas e a transição entre cenas. | A/A/A/A/M/A | P1 |
| VFX, ramp, foco e pós espacial | Ausentes no caminho deste controle. Provar efeito localizado com oclusão, equivalente 2D editorial e tempo de render. | M/M/A/M/A/M | P2 |

As fontes legadas permanecem disponíveis para comparar semântica de caminho, câmera e posse. Consulte a [auditoria da arquitetura](../docs/architecture-migration.md) para localizar implementações. O comparativo entre obras, o peso específico de técnicas de terceiros e o diagnóstico de amplitude de produção dependem de novas amostras.
