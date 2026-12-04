---
name: slicer-fabrication
description: "Prepara fatiamento por OrcaSlicer ou Bambu Studio, compara perfis e encaminha jobs a uma integração de impressora configurada quando houver pedido explícito. Use para passar de modelo 3D a 3MF/G-code e impressão rastreável."
---

# Fatiamento e encaminhamento de impressão

## Preparação
1. Confira fatiador/versão, máquina, bico, material/placa, unidade e objetivo. Priorize OrcaSlicer para o fluxo aberto; mantenha Bambu Studio como alternativa de compatibilidade com a máquina.
2. Use CLI quando suficiente e ajuda do executável para flags. Resolva perfis herdados, preserve o modelo/projeto e gere revisão nova.
3. “Ótimo” precisa de objetivo: usar padrão `equilibrado` previamente calibrado da oficina, se existir; caso contrário obter critério entre tempo, acabamento, material e resistência. Não invente calibração ou chamar menor tempo de melhor perfil universal.
4. Confira escala, orientação, mesa, suportes, paredes, camadas, avisos e start/end G-code. Compare candidatos dentro dos limites calibrados; mantenha o resultado e seus parâmetros.

## Envio
- Fatiar por CLI e enviar à impressora são interfaces separadas. Use somente um adaptador configurado e validado para modelo/firmware/transporte; não presuma que instalar o slicer habilita impressão por agente.
- Pedido explícito como “fatie com o perfil equilibrado e imprima na impressora X” pode autorizar esse job. Use o cadastro da máquina, material e condição da mesa já verificados, sem perguntar novamente o que foi informado.
- Se houver dado ausente, erro de hardware, mesa não verificada ou solicitação de confirmação da própria integração, resolva antes do envio. Não desabilite controles para prometer operação sem perguntas.
- Não reenvie automaticamente um job cujo despacho tenha resultado incerto. Leia o estado da impressora e diferencie enviado, aceito e impressão iniciada.
- Credenciais ficam em cofre/ambiente local. Não grave códigos em projeto ou perfil versionado.

Fontes: [Orca CLI](https://github.com/OrcaSlicer/OrcaSlicer/wiki/cli_mode), [Bambu CLI](https://github.com/bambulab/BambuStudio/wiki/Command-Line-Usage), [Bambu Connect](https://blog.bambulab.com/updates-and-third-party-integration-with-bambu-connect/), [adaptador MCP comunitário](https://github.com/DMontgomery40/bambu-printer-mcp). O adaptador declara controles e limites por firmware/plataforma; não foi instalado ou homologado nesta skill.
