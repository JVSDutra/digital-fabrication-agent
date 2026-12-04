# CAD e MCP nativos do OrcaSlicer

A documentação oficial consultada em 04/12/2026 descreve uma aba **Design** experimental: sketches, sólidos paramétricos, histórico editável no projeto 3MF e importação/exportação STEP. Ela pode ser habilitada na inicialização com `--cad`. Isso corrige a lacuna da pesquisa inicial, que havia considerado apenas fatiamento e integrações externas.

O MCP nativo opera na sessão gráfica: `--mcp-port <porta>` habilita o endpoint local. A descoberta fica em `<datadir>/mcp/server.json` e contém um token. Não versionar, imprimir ou copiar esse arquivo para relatórios. `localhost` e uma allowlist no cliente não constituem sandbox.

O cliente experimental [orca_mcp_client.py](../examples/orca_mcp_client.py) usa a descoberta em memória, sem proxy, e limita suas chamadas aos comandos locais de modelagem e preparação dos exemplos. Não configura impressoras nem envia jobs. Antes de operar, conferir `app_state`, o catálogo instalado e `tool_describe`: documentação em `main` não comprova que todos os comandos estejam no binário instalado.

Comandos CAD são descobertos por `tool_list` com grupo `Design`, descritos por `tool_describe` e chamados por `tool_call`. Uma resposta com job pendente deve ser acompanhada por `app_wait`; nunca repetir a mutação por timeout. Antes de salvar, conferir geometria, unidades e arquivos de saída novos.

**Estado do ensaio:** OrcaSlicer 2.5.3 instalado e aberto em perfil isolado. Visual C++ 14.52.37029 instalado (retorno 3010: reinicialização pendente). O binário estável recusa as flags MCP; o arquivo `McpStdioBridge.cpp` não existe na tag `v2.5.3`, embora exista em `main`. Por isso o ensaio MCP usa uma nightly oficial portátil separada, com hash do asset conferido. Com a nightly, o cupom do exemplo 1 foi modelado na aba Design e fatiado pelo MCP, e as STL dos exemplos 2 e 3 foram fatiadas pelo mesmo cliente (04/12/2026). Nada foi enviado a impressora.

Fontes primárias: [Design tab](https://github.com/OrcaSlicer/OrcaSlicer/wiki/design_tab), [arquitetura MCP](https://github.com/OrcaSlicer/OrcaSlicer/blob/main/docs/HLSD/mcp-server.md), [comandos MCP](https://github.com/OrcaSlicer/OrcaSlicer/blob/main/docs/HLSD/mcp-tools.md), [atlas CAD](https://github.com/OrcaSlicer/OrcaSlicer/blob/main/scripts/CAD/tool_atlas.json).
