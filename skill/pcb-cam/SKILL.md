---
name: pcb-cam
description: "Projeta placas eficientes (trilhas a 45°, sem cantos de 90°, caminho curto, placa compacta), revisa projetos KiCad por CLI e prepara arquivos CAM no FlatCAM para entrega ao operador CNC/Candle. Use em fluxos PCB, Gerber, Excellon e G-code, distinguindo exportação de atuação física."
---

# PCB e CAM

- Comece em revisão somente leitura: confira `kicad-cli version` e ajuda local; gere ERC/DRC e exportações em pasta nova. Não use `--save-board` ou `--refill-zones` como parte de revisão sem edição autorizada.
- IPC/`kipy` depende da versão e da sessão aberta; cobertura de PCB não implica esquemático completo. Antes de editar, confira alterações pendentes e faça cópia.

## Projeto da placa: eficiência primeiro

Ao criar ou alterar layout e esquemático, siga estas regras e confira-as antes de exportar:

- **Ângulos:** trilhas só em segmentos de 0°, 45° ou 90° em relação aos eixos, e cada mudança de direção de no máximo 45°. Nunca canto de 90° nem ângulo agudo. Chanfre a 45° (ou use arco). Ângulo agudo prende ácido na corrosão e deixa lasca de cobre na fresagem. Em placa gerada por script, faça um `assert` que recuse outro ângulo, como em `examples/make_indicator_pcb.py`.
- **Caminho curto:** posicione os componentes na ordem do circuito (entrada → processamento → saída) para que cada trilha seja reta ou tenha uma diagonal só. Evite voltas, desvios e vias desnecessárias. Entre no pad pelo centro, alinhado ao eixo.
- **Placa compacta:** reduza a área até o limite de courtyard, furos de fixação e borda. Mantenha ≥ 1 mm entre cobre e borda, e mais se o recorte for por fresa. Confira com o DRC, não a olho.
- **Largura e folga:** largura por corrente (IPC-2221), com mínimo de 0,4–0,5 mm em placa fresada. Folga entre cobres ≥ largura de corte da ferramenta de isolação mais margem: a ponta V30 a −0,2 mm corta ~0,21 mm; prefira ≥ 0,4 mm. Não passe trilha entre pads de 2,54 mm em placa fresada.
- **Face única quando for CNC:** a fresadora não metaliza furos. Prefira rotear numa face só e usar jumper em vez de via (dupla face sem metalização segue [a referência de CAM](references/flatcam-evo-dupla-face.md)).
- **Plano de terra:** em placa fresada, preencher o cobre livre com GND reduz o tempo de isolação e melhora o ruído. Deixe-o contínuo sob sinais analógicos e ponha o desacoplamento (100 nF) junto ao pino de alimentação.
- **Serigrafia útil:** polaridade da alimentação (+ e −), pino 1, catodo de LED e diodo, referências legíveis, nunca sobre pads. Tire rótulos que não ajudam a montar, como os dos furos de fixação.
- **Esquemático legível:** ligações por fios, não só por rótulos de rede. Use símbolos de alimentação (+5V, GND) e PWR_FLAG, sinal fluindo da esquerda para a direita e bloco de título preenchido. Confira ERC, DRC com `--schematic-parity` e a netlist.

## CAM e máquina

- Para CAM, registre face/espelhamento, unidade, origem, fresa, profundidades, passes, avanço, altura segura e pós-processador. Não use valores de uma máquina como padrão universal.
- FlatCAM Evo 1.12 (Windows, build 2026-12-01) teve o fluxo CAM completo executado em 07/12/2026 no exemplo 3: importou o projeto Gerber/Excellon, gerou geometrias, jobs CNC e exportou oito arquivos G-code via Tcl/headless. Veja o [upstream do Evo](https://github.com/MariusAdrian88/FlatCAM_Evo) e o relatório/script reproduzível do projeto consumidor.
- A CLI validada aceita `FlatCAM-cli.exe --headless --shellfile=<arquivo.tcl>`. Proteja caminhos com espaços e não concatene entradas como código Tcl. Sequência usada: abrir projeto, definir unidades e origem, criar geometria CAM, criar job CNC e exportar. Neste build, `cncjob` rejeitou o parâmetro `toolchange`; os arquivos gerados são jobs de ferramenta única.
- A execução bem-sucedida confirma geração/exportação, mas não uma validação completa dos modos, arcos, offsets, envelope físico ou colisões do G-code. Faça revisão independente compatível com o dialeto. O sender integrado está desativado; use Candle como etapa separada e controlada pelo operador.
- Valide trajetória com ferramenta que compreenda os modos, arcos e offsets do dialeto; regex de XYZ não é simulador de colisão.
- Candle é um sender: visualizar não autoriza homing, movimento, spindle/laser ou envio de G-code. Não contorne bloqueios de movimento por ações genéricas de GUI. Operação CNC requer autorização específica e operador.
- Antes de gerar ou entregar CAM no Evo, leia [references/flatcam-evo-dupla-face.md](references/flatcam-evo-dupla-face.md): contorno, espelhamento, espera do spindle, dupla face, skew, placa torta, zero após reset e conferência do G-code.
- Na revisão de Gerber/furação, confira: as duas faces exportadas, contorno fechado, contagem de furos por diâmetro, furos metalizados ou não (define fios de passagem) e qual face o conector permite soldar.

Fontes: [KiCad CLI](https://docs.kicad.org/10.0/en/cli/cli.html), [IPC](https://dev-docs.kicad.org/en/apis-and-binding/ipc-api/index.html), [FlatCAM](http://flatcam.org/manual/), [FlatCAM Evo CLI](https://github.com/MariusAdrian88/FlatCAM_Evo/wiki/Command-Line-and-Headless), [FlatCAM Evo Tcl](https://github.com/MariusAdrian88/FlatCAM_Evo/wiki/Tcl-Command-Reference), [Candle](https://github.com/Denvi/Candle). Regras de layout aplicadas e conferidas (ERC/DRC/paridade) no exemplo 3 do README; CAM Evo gerado/exportado em arquivo, sem validação completa da trajetória ou ensaio na máquina.
