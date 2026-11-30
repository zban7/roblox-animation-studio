# STUDIO DNA · Master Map

> Mapa mestre da arquitetura, do conhecimento e do ciclo de produção. Atualizado em 30/11/2026.
>
> O mapa descreve o sistema existente e identifica explicitamente integrações propostas. Não substitui os contratos, protocolos ou relatórios vinculados.

## 1. Mapa mental

```mermaid
mindmap
  root((STUDIO DNA))
    Governança e conhecimento
      Reference DNA
      Evidence Registry
      Excellence Library
      Anti-Pattern Library
      Capability Registry
      Continuous Evolution
      Quality Framework
    Inteligência de referências
      Inventário de 17 IDs
      Protocolo de 12 passagens
      HPE offline
        FFmpeg e ffprobe
        OpenCV e fluxo óptico
        Visão e OCR
        Tracking
        Áudio e WAV independente
      Revisão humana
      PTS e evidências
    Produção
      NoCodeHack baseline legada
      Blender
        Cenários e assets
        Rigs e materiais
      Three.js e React Three Fiber
        Atuação e animação
        Câmeras e iluminação
        Interação e renderização 3D
      Remotion e Remotion Three
        Edição e composição
        Efeitos e legendas
        Render final
      ElevenLabs
      Validação de mídia
    Orquestração
      ChatGPT
        Planejamento e direção
        Pesquisa e revisão
      Codex
        Execução local Windows
        Sessões persistentes
        Subagentes especializados
      Ponte MCP local
        ChatGPT Desktop
        MCP STDIO
        Codex App Server STDIO
      GitHub
        Conhecimento versionado
        Revisão e publicação
    Qualidade
      Fixtures reproduzíveis
      Testes de regressão
      Benchmarks
      Revisão artística
      Auditoria de áudio e imagem
    Segurança e persistência
      Mídia e caches privados
      Checkpoints
      Fila multimodal existente
      Registro local de tarefas Codex
      Aprovação humana de ações críticas
```

## 2. Fluxo operacional

```mermaid
flowchart TD
    A[Referências autorizadas] --> B[Inventário, hash e escopo]
    B --> C[HPE offline e análise multimodal]
    C --> D[PTS, cenas, quadros e WAVs]
    D --> E[Revisão na fonte]
    E --> F{Estado da evidência}
    F -->|Confirmado| G[Evidence Registry]
    F -->|Inconclusivo| H[Hipótese e lacuna rastreável]
    F -->|Refutado| I[Contraprova e histórico]
    G --> J[Excellence / Anti-Patterns]
    G --> K[Capability Registry]
    J --> L[Direção e implementação]
    K --> L
    L --> M[Blender]
    M --> N[Three.js / React Three Fiber]
    N --> O[Remotion / Remotion Three]
    O --> P[Render e controle de qualidade]
    P --> Q[Revisão humana]
    Q --> R[Continuous Evolution]
    R --> J
    R --> K
```

## 3. Camadas e responsabilidades

| Camada | Responsabilidade | Fonte de verdade |
| --- | --- | --- |
| Governança | Contratos, estados de evidência, autorização e qualidade | [STUDIO_DNA.md](STUDIO_DNA.md), [QUALITY_FRAMEWORK.md](QUALITY_FRAMEWORK.md) |
| Referências | Inventário, hashes, escopo, timelines e 12 passagens | [references/README.md](../references/README.md), [REFERENCE_STUDY_PROTOCOL.md](REFERENCE_STUDY_PROTOCOL.md) |
| Percepção | Extração, HPE, candidatos visuais/sonoros e checkpoints | [MULTIMODAL_ANALYSIS_PIPELINE.md](MULTIMODAL_ANALYSIS_PIPELINE.md), `references/multimodal/` |
| Evidências | Fatos, inferências, hipóteses, contraprovas e decisões | [STUDIO_DNA_EVIDENCE.md](STUDIO_DNA_EVIDENCE.md) |
| Produção | Assets, animação, câmera, edição, áudio e render | [AGENTS.md](../AGENTS.md), [architecture-migration.md](../docs/architecture-migration.md) |
| Orquestração | Planejamento, tarefas Codex, subagentes e aprovações | [CODEX_CHATGPT_INTEGRATION.md](CODEX_CHATGPT_INTEGRATION.md) |
| Qualidade | Fixtures, regressões, revisão técnica e artística | [STUDIO_DNA_ACCEPTANCE_FIXTURES.md](STUDIO_DNA_ACCEPTANCE_FIXTURES.md), [PRODUCTION_ROADMAP.md](PRODUCTION_ROADMAP.md) |

## 4. Arquitetura de produção obrigatória

1. **NoCodeHack Roblox Engine:** fundação inicial e baseline legada. Preservar `skills/roblox-engine/engine/` e seus validadores.
2. **Blender:** cenários, personagens, objetos, materiais, rigs e preparação/exportação de assets.
3. **Three.js + React Three Fiber:** motor principal de animação, atuação, movimentação, interação, iluminação, câmeras e renderização 3D.
4. **Remotion + @remotion/three:** composição, edição, cortes, efeitos, legendas, áudio e render final.
5. **FFmpeg + ffprobe:** processamento e validação de mídia.
6. **ElevenLabs:** geração de voz somente após estimativa e aprovação de custo.

Não substituir essas responsabilidades por uma arquitetura paralela sem ADR, benchmark e aceite.

## 5. Orquestração: modelo operacional

- **ChatGPT:** direção estratégica, decomposição, pesquisa externa, análise crítica e revisão de entregas.
- **Codex principal:** agente executor no checkout Windows, responsável por coordenar subagentes, implementar, testar e relatar.
- **Subagentes Codex:** especialistas definidos em `.codex/agents/`; recebem tarefas delimitadas e devolvem evidências ao agente principal.
- **Ponte MCP local:** scaffolding do plugin e protocolo definidos em integrations/studio-dna-mcp e plugins/studio-dna-bridge; runtime MCP pendente de implementação local. O alvo usa STDIO, sem porta de rede nem túnel.
- **GitHub:** fonte versionada para documentação, código e decisões publicáveis.
- **Armazenamento privado local:** vídeos, WAVs, manifests, resultados brutos, caches e checkpoints. Nunca publicar mídia ou dados privados no Git.

A ponte não substitui a fila multimodal existente. `references/multimodal/queue.py` continua responsável por identidade, tentativas, cotas, circuito e reconciliação de inferência. O registro da ponte guarda apenas metadados de sessões Codex.

## 6. Limites de autonomia

| Nível | Permitido sem aprovação individual | Exige aprovação explícita |
| --- | --- | --- |
| Alta autonomia (adotada) | Explorar o repositório, planejar, editar arquivos atribuídos dentro do checkout, executar testes locais e documentar resultados | Acesso a mídia fora das raízes autorizadas, rede, envio externo, APIs pagas, instalação/upgrade de dependências, alterações globais, drivers/WSL/CUDA, exclusão, reset/clean, commit/push/merge e publicação |
| Subagentes | Leituras paralelas e implementações independentes em arquivos distintos, sob as permissões do agente pai | Alterar permissões, escapar do sandbox ou executar ações bloqueadas pelo pai |

Subagentes herdam sandbox e aprovações do agente pai. Instruções em arquivos TOML não são uma fronteira de segurança.

## 7. Estado atual

- Repositório: `zban7/roblox-animation-studio`.
- Branch de desenvolvimento: `studio-development`.
- Base de integração consultada: `ce813f3ec39eb68200b9bc49ec8a3cf1024d01d5`.
- Fase 04.2.1: aceite semântico integral dos três pilotos ainda aberto.
- VIDEO_06, VIDEO_10 e VIDEO_13: pilotos processados; 14 referências restantes continuam no inventário, sem expansão autorizada.
- Fila multimodal e mecanismos de resiliência: existentes.
- Mapa mestre, seis agentes Codex e scaffolding da ponte local estão em branch de trabalho. O runtime ainda depende da implementação do Codex e de smoke test no Windows e no ChatGPT Desktop.

## 8. Navegação

- [Estado do projeto](PROJECT_STATUS.md)
- [Contratos do Studio DNA](STUDIO_DNA.md)
- [Evidence Registry](STUDIO_DNA_EVIDENCE.md)
- [Roadmap](PRODUCTION_ROADMAP.md)
- [Protocolo de 12 passagens](REFERENCE_STUDY_PROTOCOL.md)
- [Pipeline multimodal](MULTIMODAL_ANALYSIS_PIPELINE.md)
- [Arquitetura ChatGPT–Codex](CODEX_CHATGPT_INTEGRATION.md)
- [Critérios de aceite da Fase 04.2.1](PHASE_04.2.1_SEMANTIC_ACCEPTANCE.md)
