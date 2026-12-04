---
name: pcb-cam
description: "Revisa projetos KiCad por CLI e prepara arquivos CAM no FlatCAM para entrega ao operador CNC/Candle. Use em fluxos PCB, Gerber, Excellon e G-code, distinguindo exportação de atuação física."
---

# PCB e CAM

- Comece em revisão somente leitura: confira `kicad-cli version` e ajuda local; gere ERC/DRC e exportações em pasta nova. Não use `--save-board` ou `--refill-zones` como parte de revisão sem edição autorizada.
- IPC/`kipy` depende da versão e da sessão aberta; cobertura de PCB não implica esquemático completo. Antes de editar, confira alterações pendentes e faça cópia.
- Para CAM, registre face/espelhamento, unidade, origem, fresa, profundidades, passes, avanço, altura segura e pós-processador. Não use valores de uma máquina como padrão universal.
- Confirme a sintaxe Tcl/headless do FlatCAM instalado. Proteja caminhos com espaços e não concatene entradas como código Tcl.
- Valide trajetória com ferramenta que compreenda os modos, arcos e offsets do dialeto; regex de XYZ não é simulador de colisão.
- Candle é um sender: visualizar não autoriza homing, movimento, spindle/laser ou envio de G-code. Não contorne bloqueios de movimento por ações genéricas de GUI. Operação CNC requer autorização específica e operador.

Fontes: [KiCad CLI](https://docs.kicad.org/10.0/en/cli/cli.html), [IPC](https://dev-docs.kicad.org/en/apis-and-binding/ipc-api/index.html), [FlatCAM](http://flatcam.org/manual/), [Candle](https://github.com/Denvi/Candle). Procedimento documental, sem ensaio CAM/CNC desta skill.
