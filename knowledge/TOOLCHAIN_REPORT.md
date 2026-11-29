# Fase 03.1 — Toolchain de produção

Auditoria de 29 de novembro de 2026 sobre `studio-development`, base `27f104c1beab4f6a41754bfbe1a386f4c7871f31`. A configuração recomendada segue o lockfile e o Node da linha 24 LTS. Esta fase acrescenta perfis de render, proteção de compatibilidade e checagem de mídia multiplataforma. A [baseline da Fase 03](PHASE_03_REPORT.md) continua disponível em 24 FPS.

| Ferramenta | Ambiente testado | Estável encontrada e decisão |
| --- | --- | --- |
| Blender | 4.3.2 | Tags oficiais 5.3.0 (release), 5.2.5 (linha LTS alvo do legado) e 4.5.17 (LTS anterior). O código de exportação glTF em 5.2.5 ainda expõe `export_animation_mode` e `export_yup`. A interação de Actions, curvas, amostragem e materiais requer teste de exportação. O arquivo oficial 5.2.5 retornou HTTP 403, então a fase manteve 4.3.2 para autoria e preservou a pendência de render legado. [Tags Blender](https://github.com/blender/blender/tags) · [Exportador glTF 5.2.5](https://github.com/blender/blender/blob/v5.2.5/scripts/addons_core/io_scene_gltf2/__init__.py) |
| Three.js | r182 | r187 compila e renderiza no candidato isolado. O r182 continua como padrão após a comparação descrita abaixo. [Releases Three.js](https://github.com/mrdoob/three.js/releases) |
| React, R3F e Drei | 19.2.0, 9.8.2 e 10.7.9 | React 19.3.1, R3F 9.8.2 e Drei 10.7.9. Mantidos os pins. [Compatibilidade](DEPENDENCY_COMPATIBILITY.md) |
| Remotion e @remotion/three | 4.0.547 | 4.0.547. Manter a família no mesmo release. [Release](https://github.com/remotion-dev/remotion/releases/tag/v4.0.547) |
| TypeScript e Zod | 5.9.3 e 4.6.7 | 7.0.2 e 4.6.7. Manter TypeScript 5 neste recorte. [Compatibilidade](DEPENDENCY_COMPATIBILITY.md) |
| Node.js e npm | 24.22.3 LTS e 11.19.1 | O índice oficial lista 24.22.3 como patch da série 24 e 26.13.1 como LTS mais recente. A compilação e os renders foram verificados no 24.22.3, registrado em `.node-version`. [Índice Node.js](https://nodejs.org/dist/index.json) |
| FFmpeg / ffprobe do sistema | 7.1.5 / 7.1.5 | A tag estável n9.1 traz melhorias no encoder AAC e opções adicionais do ffprobe. Conferir a montagem legada e o áudio antes da troca via PATH. O host recusou o download HTTP, então ambos ficam na versão do sistema. O Remotion usa seu compositor empacotado, cujo FFmpeg reporta n7.1. Trocar o binário do PATH afeta validação e pré-processamento e não atualiza o encoder empacotado. [Changelog FFmpeg 9.1](https://github.com/FFmpeg/FFmpeg/blob/n9.1/Changelog) |
| Chromium | 156.0.8078.79 | O host do navegador padrão do Remotion retornou HTTP 403. O Chromium do sistema foi o caminho testado. [Configuração de render](RENDER_CONFIGURATION.md) |
| Remotion Agent Skills | 14, `a3f4098a2afd0e13f6a6f8c8760e275f75457ea9` | HEAD oficial igual ao install do lock. As 14 cópias coincidem byte a byte com o snapshot e têm front matter válido. A skill NoCodeHack também está presente e referencia os guias locais. [Snapshot](https://github.com/remotion-dev/skills/tree/a3f4098a2afd0e13f6a6f8c8760e275f75457ea9/skills) |

## Decisão sobre o Three.js r187

O caminho r186–r187 remove a implementação WebGPU de PCFSoftShadowMap e atualiza sombras WebGL, camadas da câmera e filtros. O r182 já redirecionava PCFSoft para PCF no WebGL. Tornamos PCF explícito no ThreeCanvas. A instalação candidata isolou `three` e `@types/three` em 0.187.0. Tipos, peers, testes, GLBs e quatro stills carregaram. O navegador emitiu avisos de `THREE.Clock` deprecado. As amostras r182/r187 tiveram SSIM RGB entre 0,9953 e 0,9979, com mudanças em contornos de sombra. Os renders de quatro quadros levaram 47,8 s no r182 com bundle frio e 56,8 s no r187 em outra pasta. As medições incluem o bundle e houve carga concorrente. Não há evidência de melhora de throughput ou de qualidade que justifique o risco de migrar agora. [Guia de migração Three.js](https://github.com/mrdoob/three.js/wiki/Migration-Guide) · [Releases r186](https://github.com/mrdoob/three.js/releases/tag/r186) e [r187](https://github.com/mrdoob/three.js/releases/tag/r187)

## Skills e lacunas

A verificação de arquivos cobriu nome e descrição dos 15 manifests, snapshot oficial e exemplos de uso no código e nos comandos desta fase. Os guias Remotion de ThreeCanvas, render e composição orientaram a implementação. O teste do inventário pelo app-server local do Codex parou por filesystem somente leitura no estado do CLI, inclusive com SQLite redirecionado para uma pasta temporária. O inventário do aplicativo não foi validado nesta instância.

As lacunas com aplicação no projeto são retargeting com pose de repouso, IK de pés e mãos, curvas de câmera e composição audiovisual sincronizada. Os guias atuais e exemplos oficiais bastam para a infraestrutura desta fase. As skills autorais de produção serão fundamentadas na análise futura de vídeos de referência. [Repositórios examinados](EXTERNAL_REPOSITORIES.md)

## MCP for Blender opcional

O projeto oficial `mcp-for-blender` 2.4.0 exige Python ≥3.10 para o servidor stdio. O addon roda no Blender. O servidor se comunica com uma sessão que tenha o addon iniciado no mesmo host ou em uma rede autorizada. Nesta instância o Blender batch roda, mas falta uma sessão gráfica com o addon, `DISPLAY` e servidor local ativo na porta 9876. O CLI Codex reconheceu a configuração temporária de registro com `uvx`, mas a conexão ao Blender e `get_scene_info` ficam por validar. Não foi alterada a configuração do usuário nem iniciado um serviço persistente. [Instalação oficial e integração Codex](https://github.com/ahujasid/mcp-for-blender#codex)

### Procedimento local

1. Use `uvx mcp-for-blender==2.4.0 install-addon` para instalar o addon empacotado conforme o procedimento oficial. No Blender, abra uma cena de teste e inicie o servidor MCP usando loopback e porta 9876. O socket do addon não autentica clientes. Mantenha-o local.
2. Com `uvx` disponível para o Codex, registre e confira o processo stdio no terminal local.

   ```text
   codex mcp add blender --env BLENDER_HOST=127.0.0.1 --env BLENDER_PORT=9876 -- uvx mcp-for-blender==2.4.0
   codex mcp list
   ```

3. Reinicie o cliente, peça a leitura de informações de uma cena de teste e confira nomes e contagem de objetos. Só depois teste edição em cópia descartável. Encerre o servidor do addon quando terminar.

O caminho de produção usa os scripts batch por padrão. O MCP, Roblox Studio, Roblox Studio MCP e RBXMonkey ficam disponíveis como integrações opcionais quando houver necessidade de autoria ou importação específica.
