# Persistência do Roblox Animation Studio no Codex Cloud

O checkout e o [bootstrap](../scripts/cloud/bootstrap.sh) restauram os binários, dependências, skills e configurações. A [skill de inicialização](../.agents/skills/studio-cloud-init/SKILL.md) orienta a primeira ação em uma nova conversa. O bootstrap usa o cache disponível, valida as versões e instala apenas o que falta. A publicação desta configuração como padrão para novas conversas depende da aprovação no ambiente Cloud.

## Configuração proposta para aprovação

| Campo | Valor proposto |
| --- | --- |
| Repositório | `zban7/roblox-animation-studio` |
| Ref e diretório | `studio-development` em `/workspace/roblox-animation-studio` |
| Imagem base | Cloud Linux x86-64 validada, com as bibliotecas Debian 13, Python 3.12, `uv`, Chromium e utilitários básicos |
| Script de setup | Substituir qualquer etapa obrigatória do instalador legado pelo comando abaixo |
| Rede | Manter a política atual. O bootstrap usa GitHub, npm, Node.js, Debian e PyPI. Nenhum portal novo |
| Cache | Quando houver volume privado durável, injetar `STUDIO_CACHE_DIR` com o mesmo caminho absoluto em todas as instâncias. O cache padrão fica no checkout |
| Credenciais | Vincular no Vault, quando disponível, `ELEVENLABS_API_KEY` ao processo Node com escopo e teto da conta. Usar OAuth para o MCP hospedado no cliente |

```sh
cd /workspace/roblox-animation-studio
bash scripts/cloud/bootstrap.sh --mcp
```

A interface de alteração da instância disponível nesta conversa aceita repositórios, rede e referências a secrets. Ela não aceita um script de setup ou uma montagem durável nessa operação. Depois de revisar o comando, use a configuração de origem do ambiente para salvar e publicar o setup para futuras conversas. Onde houver **Promote**, revise a mudança antes de promover. A instância observada usa overlay em `/workspace`, inclusive em `/workspace/shared`. A sobrevivência desses diretórios ao descarte da instância não foi comprovada.

## O que é restaurado

| Componente | Fonte de restauração |
| --- | --- |
| Node.js 24.22.3 e npm 11.19.1 | Imagem existente ou tarball oficial do Node em [artifacts.tsv](../scripts/cloud/artifacts.tsv), com SHA-256 fixo |
| Blender 4.3.2 | Imagem existente ou extração dos pacotes Debian exatos para binário e dados, no cache. Os pacotes extraídos usam as bibliotecas e o Python da imagem base |
| FFmpeg e ffprobe 7.1.5 | Imagem existente ou extração do pacote Debian exato, com as mesmas bibliotecas da imagem base |
| Xvfb e Blender MCP | Xvfb Debian `21.1.16-1.3+deb13u4`, wheel oficial `mcp-for-blender==2.4.0`, addon do wheel e [lock Python](../scripts/cloud/mcp-requirements.txt) |
| Three.js r182, R3F 9.8.2, Drei 10.7.9, Remotion 4.0.547 e SDK ElevenLabs 2.80.0 | `npm ci` a partir de `package-lock.json` |
| Skills do Remotion e NoCodeHack | As 14 skills oficiais vêm com o checkout em `.agents/skills`. A adaptação NoCodeHack e a nova skill de inicialização são versionadas no mesmo local |
| Blender, materiais, rigs e assets | Configuração de sessão em `scripts/cloud/start-blender-mcp.py`, exportador `studio/tools/export_assets.py`, NoCodeHack versionado, GLBs e fontes Kenney no repositório. Use `npm run assets` para regenerar os assets da prova |

O ambiente de autoria usa um perfil privado em `$STUDIO_CACHE_DIR/blender/4.3`, com o addon restaurado do pacote oficial. A sessão começa com defaults versionados. Salve cenas e bibliotecas Blender importantes em arquivos de projeto explícitos, com texturas empacotadas ou caminhos relativos. Versione os arquivos autorizados ou use armazenamento privado durável para as cenas e mídia que não devem ir ao Git. Para abrir uma dessas cenas com o MCP, indique um caminho absoluto em `STUDIO_BLEND_FILE` e use `--serve`. A execução automática de scripts embutidos na cena fica desabilitada.

## Cache, recuperação e operação

```sh
bash scripts/cloud/bootstrap.sh --mcp --check
bash scripts/cloud/run.sh npm run typecheck
bash scripts/cloud/run.sh npm run assets
bash scripts/cloud/blender-mcp.sh --smoke studio/out/blender-mcp-check
```

O bootstrap usa um lock contra execuções concorrentes. Se o recibo do lockfile e as dependências estiverem válidos, a nova execução pula `npm ci`. Em um novo checkout, o npm materializa `node_modules` usando o cache reaproveitado. O cache também inclui downloads, wheels uv, ambiente MCP e perfil do Blender. O cache de áudio existente em `.cache/elevenlabs` continua reconhecido. Para persistir áudio gerado, logs de consumo e reservas de pedidos no volume privado, defina `ELEVENLABS_CACHE_DIR` para um caminho nele. Mantenha esses arquivos fora de Git e de bundles públicos.

Para uma nova conversa com rede bloqueada, reapresente o volume privado e rode `bash scripts/cloud/bootstrap.sh --offline --mcp`. Para binários ausentes, use `STUDIO_OFFLINE_DIR` com os arquivos nomeados no manifesto. Os hashes são verificados antes da extração. Preferimos binários já provisionados. `--portable` força a seleção dos artefatos fixados para testar o caminho alternativo. Sem cache npm/wheels ou bundle do binário ausente, a primeira instalação ainda precisa de acesso à origem ou de uma imagem previamente preparada. Evite atualizar versões para contornar um bloqueio de rede.

O Blender MCP usa stdio, sobe o Xvfb sem TCP e liga o addon apenas em `127.0.0.1`. O perfil opcional `studio_blender` em `.codex/config.toml` inicia o wrapper quando habilitado em um cliente confiável na raiz do checkout. Por padrão ele fica desabilitado. A sessão fecha Blender e Xvfb ao encerrar o canal MCP. Para testar outra porta local, use `STUDIO_MCP_PORT`. Se a porta estiver ocupada, o launcher encerra a tentativa sem assumir o processo existente. Nenhuma porta do addon deve ser publicada.

### Blender 5.2.5 e render

O instalador [legado](../quality/baseline/setup-linux.sh) usa `set -euo pipefail` e `curl --fail` para obter o checksum oficial. O servidor respondeu HTTP 403 para esse checksum nesta instância. Se o Cloud executar esse instalador como uma etapa obrigatória, a falha interrompe o setup. O bootstrap padrão seleciona 4.3.2. `--try-baseline` executa o instalador legado com prazo limitado, registra falha como opcional e não troca o Blender usado em produção. Em modo offline, use o bundle oficial validado por `BLENDER_OFFICIAL_BUNDLE_DIR`. O runner legado conserva o requisito de 5.2.5.

O Chromium da imagem é o fallback de render se o host do browser empacotado do Remotion estiver bloqueado. `scripts/cloud/run.sh` disponibiliza seu caminho em `CHROMIUM`. Em Linux sem GPU, passe o caminho do Chromium e `--gl=swangle` ao render. O restante da configuração está no [guia de render](RENDER_CONFIGURATION.md).

## ElevenLabs

O conector do Codex retornou 20 vozes em alemão em consulta de leitura nesta sessão. O endpoint REST oficial respondeu HTTP 401 sem autenticação. A instância não tinha `ELEVENLABS_API_KEY` nem referência a esse secret no status do Cloud. O SDK e os testes sem cobrança são restaurados com o lockfile. A chave de produção precisa de vínculo pelo Vault, e o servidor MCP direto precisa do OAuth no cliente que o usar. Nenhuma geração paga foi executada. [Integração ElevenLabs](ELEVENLABS_INTEGRATION.md)

## Evidência de recuperação

Os testes foram executados em dois checkouts descartáveis criados com `git archive` na instância Cloud atual. A ferramenta disponível não permite provisionar uma nova máquina a partir de um rascunho nesta conversa.

- Com cache vazio, `--portable --mcp --check --try-baseline` restaurou Node/npm, Blender 4.3.2, FFmpeg/ffprobe, Xvfb, addon e dependências em cerca de 61 s. A tentativa do Blender 5.2.5 retornou 403 e a execução terminou com sucesso. TypeScript, cinco testes da engine e dois de integração passaram.
- Um segundo checkout sem `node_modules` restaurou o ambiente em modo offline a partir do cache em cerca de 29 s. A próxima execução reutilizou a instalação em cerca de 4 s. A remoção controlada do ffprobe no cache descartável foi reparada a partir do .deb verificado sem rede.
- O launcher funcionou tanto em `--smoke` quanto em `--serve` com um cliente stdio. O teste criou rig, material e animação, exportou GLB e devolveu um viewport que foi inspecionado. A porta local de teste ficou sem listener após as duas sessões.
- `npm run assets` regenerou os dois GLBs e os três WAVs. O cenário e os WAVs foram idênticos byte a byte. O GLB do personagem conservou JSON, estrutura, materiais e trilhas, com diferenças no payload binário. O GLB publicado foi preservado e os testes da engine também passaram sobre a regeneração.
