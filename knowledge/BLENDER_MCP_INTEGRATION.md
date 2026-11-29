# Blender MCP — Fase 03.2

A publicação estável verificada foi `mcp-for-blender` 2.4.0 no PyPI, com Python ≥3.10. O pacote oficial fornece o servidor MCP via stdio e inclui o addon do próprio projeto. O pacote, o addon e os comandos vieram exclusivamente da distribuição do repositório oficial. O processo precisa alcançar um Blender gráfico no mesmo host. A versão testada do addon recusaria iniciar o socket em `blender -b` porque depende do loop de eventos. [Repositório oficial](https://github.com/ahujasid/mcp-for-blender) · [Pacote oficial](https://pypi.org/project/mcp-for-blender/2.4.0/)

## Teste funcional no Cloud

A nuvem tinha Blender 4.3.2, Python 3.12.14 e `uvx`, sem display ativo. Para o ensaio, um Xvfb extraído de pacote Debian em pasta temporária forneceu um display local em software. O addon oficial veio do wheel 2.4.0 e foi carregado num Blender descartável. O transporte do cliente até o MCP foi stdio, e a ponte do addon escutou exclusivamente em `127.0.0.1:19876`. O Xvfb foi iniciado com `-nolisten tcp`. Nenhuma porta foi publicada.

| Verificação | Resultado |
| --- | --- |
| Inicialização e inventário MCP | Protocolo MCP 2025-11-25. O addon reportou protocolo 17 compatível e versão 2.0. |
| Inspeção | `get_scene_info` descreveu a cena, os tipos e os objetos selecionados. |
| Edição | `execute_blender_code` criou uma esfera, modificou sua posição e aplicou um material teal com Principled BSDF. |
| Rig e animação | Criou armature e dois keyframes de rotação. O teste inspecionou pose intermediária. |
| Exportação | O operador oficial `bpy.ops.export_scene.gltf` produziu GLB 2.0 com malha, material, skin e trilha de animação. |
| Inspeção visual | `look` devolveu um PNG 640 × 640. A esfera, o material e a região de apoio foram verificados na imagem. |
| Encerramento | Sessão stdio, Blender e display descartável encerrados. A porta 19876 ficou sem listener. |

A ponte funcionou na nuvem sob um cliente MCP stdio de teste. A sessão ativa do Codex Cloud não teve uma conexão persistente a esse Blender. O arquivo `.codex/config.toml` contém um perfil `studio_blender` desabilitado por padrão. Ative-o apenas num cliente no mesmo host de um Blender com addon ativo. O socket do addon não oferece autenticação ou criptografia. Use loopback e mantenha a execução restrita à sessão de autoria.

## Windows opcional

1. Instale `uv` e use o Blender gráfico. Preserve a versão validada da Fase 03.1. Instale o addon empacotado com o comando abaixo.
2. Em uma cena nova e sem salvar, habilite o addon nas preferências. Na aba do addon, inicie o servidor em `127.0.0.1:9876`. Confirme no PowerShell que o endereço local e a porta correspondem à sessão.
3. Num projeto confiável, habilite `studio_blender` ou use o registro CLI equivalente. Evite cadastrar duas entradas com o mesmo nome. Reinicie o cliente Codex e confira `get_addon_status` e `get_scene_info`.
4. Antes de editar uma cena real, execute o smoke test em cena descartável. Ele valida criação, material, rig, animação, exportação e captura. Abra `viewport.png` e confira visualmente o teste. Encerre o addon ao terminar.

```powershell
uvx mcp-for-blender==2.4.0 install-addon
Get-NetTCPConnection -State Listen -LocalPort 9876
codex mcp add studio_blender -- uvx --from mcp-for-blender==2.4.0 mcp-for-blender --host 127.0.0.1 --port 9876
codex mcp list
uv run --no-project --with mcp-for-blender==2.4.0 python studio/tools/blender-mcp-smoke.py --output studio/out/blender-mcp-smoke
```

Para reproduzir a verificação em uma máquina Linux sem display, instale Xvfb pelos mecanismos do host, use um display X local sem TCP e execute o Blender gráfico nesse display. Evite mapear o socket do addon como serviço HTTP. A validação no Windows indicado e sua GPU ainda dependem de execução local. O comando `npm run assets:models` continua independente do addon.

[Guia de integração Codex do projeto](https://github.com/ahujasid/mcp-for-blender#codex) · [Configuração da engine](RENDER_CONFIGURATION.md)
