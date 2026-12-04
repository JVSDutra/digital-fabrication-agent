# Arquitetura pública e evolução

O produto passa a ser **Digital Fabrication Agent**, com base genérica em `skill/` e demonstrações por nível em `examples/`. A skill SolidWorks existente continua no mesmo caminho para preservar consumidores. O clone e o URL ainda têm o nome histórico; o nome sugerido para uma futura renomeação remota é `digital-fabrication-agent`.

## Consumo por uma oficina

Uma oficina pode fixar este repositório como submódulo Git e instalar as skills da pasta `skill/` junto de seus adaptadores internos. O consumidor registra um commit exato; atualizar o projeto público não muda automaticamente o commit em uso pela oficina.

Fluxo: publicar uma revisão → consumidor busca e revisa o diff → valida skills → atualiza o ponteiro Git → reinstala cópias quando necessário. Junções refletem a fonte em disco; processos dos agentes podem precisar recarregar as instruções.

Regras de máquina, materiais calibrados, destinos de arquivos e credenciais pertencem ao consumidor. Não os edite no submódulo. Melhorias genéricas voltam a este projeto por alterações públicas revisadas; não há sincronização automática no sentido privado → público.

## Um pedido até a impressora

OrcaSlicer e Bambu Studio têm interfaces CLI documentadas para fatiamento. A conexão da impressora é outra camada, por integração compatível com seu modelo, firmware e modo de autorização. Um MCP pode expor essa camada; uma skill orienta o agente, mas não implementa o transporte sozinha.

A experiência desejada é: “fatie este modelo no perfil equilibrado e imprima na máquina cadastrada”. Uma configuração inicial precisa definir impressora, bico, material, placa, perfil calibrado, transporte e verificação da mesa. O agente usa esses dados nas próximas tarefas e só pede informação quando algo faltar/mudar ou quando a integração exigir confirmação.

Não existe perfil universal ótimo para toda geometria. O sistema deve usar um objetivo conhecido e comparar alternativas dentro de limites calibrados; estimativas do fatiador não comprovam resistência. Enviado, aceito e iniciado são estados distintos: um timeout não autoriza reenvio cego.

Referências consultadas em 04/12/2026: [Orca CLI](https://github.com/OrcaSlicer/OrcaSlicer/wiki/cli_mode), [Bambu CLI](https://github.com/bambulab/BambuStudio/wiki/Command-Line-Usage), [integração oficial Bambu Connect](https://blog.bambulab.com/updates-and-third-party-integration-with-bambu-connect/), [MCP comunitário de impressão](https://github.com/DMontgomery40/bambu-printer-mcp). Esse MCP documenta verificações e confirmações; não promete impressão sem interação em toda condição e não foi testado aqui.
