# Digital Fabrication Agent

**Skills para um agente de IA projetar, conferir e preparar fabricação digital: CAD, PCB, CAM e fatiamento**

![Windows](https://img.shields.io/badge/plataforma-Windows-blue)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green)

Você descreve a peça ou o módulo, e o agente faz a cadeia de trabalho: modela no SolidWorks, confere medidas e interferências, exporta, fatia para impressão 3D e prepara a fresagem da placa no FlatCAM. Cada etapa termina com números conferidos e imagens. **O agente para antes da máquina:** imprimir, fresar ou mover uma CNC exige uma pessoa e autorização específica.

> *English summary:* agent skills for digital fabrication on Windows (SolidWorks, KiCad, FlatCAM, OrcaSlicer/Bambu Studio, Blender). Three worked examples with scripts, checks and screenshots. Nothing is sent to a machine. Docs are in Portuguese.

[O que dá para fazer](#o-que-dá-para-fazer) · [Como funciona](#como-funciona) · [Instalação](#instalação) · [Tutorial](#tutorial-três-exemplos) · [Como pedir](#como-pedir-ao-agente) · [Limites](#limites-e-segurança)

| Suporte paramétrico com mates | Caixa para a PCB do KiCad | Gerbers e G-code no FlatCAM |
|---|---|---|
| ![Suporte com o braço girado 45° no SolidWorks](docs/img/ex2-braco-45.png) | ![Caixa com a PCB e a tampa afastada](docs/img/ex3-caixa-aberta.png) | ![FlatCAM com Gerbers e trajetórias](docs/img/ex3-flatcam.png) |
| *Exemplo 2: o braço gira no pino pelos mates; base em verde-azulado, braço em laranja.* | *Exemplo 3: caixa feita em volta do modelo 3D da placa exportado do KiCad.* | *Exemplo 3: Gerbers importados no FlatCAM e as trajetórias de isolação, furação e recorte.* |

## O que dá para fazer

| Etapa | Programa | Interface usada | Situação |
|---|---|---|---|
| Peças, montagens, equações, mates, interferência, STL/STEP | SolidWorks 2025 | Servidor MCP local + API COM (pywin32) | **Testado** nos exemplos 2 e 3 |
| Modelagem simples dentro do fatiador | OrcaSlicer nightly (aba Design) | MCP nativo do Orca | **Testado** no exemplo 1 |
| Fatiamento e estimativas | OrcaSlicer; Bambu Studio | MCP do Orca; CLI do Bambu (a partir de 3MF) | **Testado** (só fatiamento) |
| Esquemático, PCB, ERC/DRC, Gerber, Excellon, STEP | KiCad 10 | `kicad-cli` | **Testado** no exemplo 3 |
| Isolação, furação, recorte, G-code | FlatCAM 8.991 | Tcl em modo headless | **Testado** (sem fresar) |
| Envio para a CNC | Candle | — | **Fora do escopo** |
| Malhas e renders | Blender | `--background --python` | Documentado; usado só para render |

"Testado" quer dizer que o script rodou nesta máquina, com conferências numéricas. Não quer dizer que a peça foi fabricada ou aprovada.

## Como funciona

```
Você ──► Agente (Claude Code, Codex...) ──► Skill (regras + lições) ──► Interface do programa ──► Programa aberto
                                                                         MCP, API COM ou CLI
```

- **Skill** é um arquivo `SKILL.md` com o passo a passo, as regras de segurança e as **lições**: contornos já testados para as armadilhas de cada API. É isso que evita repetir o mesmo erro na próxima vez.
- **Interface** é o que o agente usa para mexer no programa. Prefira a CLI ou a API oficial; um MCP dá acesso à sessão aberta.
- **Scripts dos exemplos** são o ponto de partida para seus projetos: cada etapa tem `assert`, então um erro aparece na hora, não na peça impressa.

| Skill | Use quando |
|---|---|
| [digital-fabrication](skill/digital-fabrication/SKILL.md) | O pedido cruza programas (CAD → impressão, PCB → caixa → CAM). Ela escolhe a cadeia e chama as outras. |
| [solidworks-agent](skill/solidworks-agent/SKILL.md) | Peças, montagens e desenhos no SolidWorks. |
| [pcb-cam](skill/pcb-cam/SKILL.md) | Revisão KiCad, Gerber/Excellon, CAM no FlatCAM. |
| [slicer-fabrication](skill/slicer-fabrication/SKILL.md) | Fatiamento no Orca ou no Bambu e comparação de perfis. |
| [blender-fabrication](skill/blender-fabrication/SKILL.md) | Conferir malhas e renderizar vistas técnicas. |

## Instalação

**Requisitos:** Windows 10 ou 11, Python 3.12 e um agente com suporte a skills e MCP (testado no Claude Code; no Codex, registre o MCP em `~/.codex/config.toml`). O SolidWorks é comercial e precisa de licença; os demais programas são gratuitos. Instale só os programas das etapas que você vai usar.

### 1. Skills

Copie as pastas de `skill/` para a pasta de skills do seu agente. No Claude Code: `%USERPROFILE%\.claude\skills\`.

```powershell
git clone https://github.com/JVSDutra/digital-fabrication-agent
Copy-Item -Recurse .\digital-fabrication-agent\skill\* "$env:USERPROFILE\.claude\skills\"
```

### 2. SolidWorks (MCP)

O servidor é o [alisamsam/solidworks-mcp](https://github.com/alisamsam/solidworks-mcp) (MIT). Leia o código antes de registrar.

```powershell
git clone https://github.com/alisamsam/solidworks-mcp C:\mcps\solidworks-mcp
cd C:\mcps\solidworks-mcp
git checkout ee8f42a1a919af5e0fa8d1dcd24270c9983ce027
py -3.12 -m venv .venv
.\.venv\Scripts\pip install "mcp>=1.0.0,<2" pywin32 python-dotenv
claude mcp add solidworks --scope user -- C:\mcps\solidworks-mcp\.venv\Scripts\python.exe C:\mcps\solidworks-mcp\solidworks_mcp_server.py
```

Os exemplos 2 e 3 também rodam como **script avulso** (`python script.py`), conectando ao SolidWorks aberto por `win32com`, sem passar pelo MCP. Para isso basta `pip install pywin32`.

### 3. KiCad, FlatCAM e fatiadores

| Programa | O que instalar | Conferir |
|---|---|---|
| KiCad 10 | instalador oficial | `kicad-cli version` |
| FlatCAM 8.991 | instalador Windows | abre com `--headless=1 --shellfile=script.tcl` |
| OrcaSlicer | estável para uso; **nightly** para o MCP e a aba Design | inicie com `--mcp-port 13629` em uma pasta de dados separada (`--datadir`) |
| Bambu Studio | instalador oficial | `bambu-studio.exe --help` |

O MCP do Orca grava um token em `<datadir>/mcp/server.json`. Não versione nem copie esse arquivo.

### 4. Teste rápido

Com o SolidWorks aberto, peça ao agente:

> Use a skill solidworks-agent. Rode `examples/flange_demo.py` numa pasta nova, mostre as conferências e as imagens.

A demo faz uma flange com furos, equações e material, um pino, a montagem com checagem de interferência, o desenho em PDF e os arquivos STL/STEP. A saída termina em `ok: tudo gerado em ...`. Se um `assert` falhar, a mensagem mostra o que mudou na sua instalação.

## Tutorial: três exemplos

Os três sobem de nível. Em todos: gerar em pasta nova → conferir → você aprova → só então fabricar.

### Exemplo 1 (simples): cupom de encaixe, modelado e fatiado no Orca

**Objetivo:** placa de 60 × 24 × 3 mm com três furos e três pinos de Ø 6, com folgas de 0,2, 0,4 e 0,6 mm, para descobrir qual encaixe a sua impressora entrega.

1. Abrir o Orca nightly com MCP numa pasta de dados separada e criar o cupom na aba Design: `examples/orca_coupon.py --profile <datadir> --output <pasta-nova>`, depois `examples/orca_complete_coupon.py` com os mesmos argumentos.
2. Conferir o volume da placa furada com a conta à mão: 4 030,28 mm³ (as folgas são diametrais: furos de Ø 6,2, 6,4 e 6,6). Mudar a espessura para 4 mm (5 373,71 mm³) e voltar, para provar que o modelo é paramétrico.
3. Fatiar (A1, bico 0,4, PLA, camada 0,2 mm, peça com 8 mm de altura): 40 camadas, cerca de 4,1 g. Repetir no Bambu Studio a partir do 3MF do Orca.

![Cupom fatiado no OrcaSlicer](docs/img/ex1-cupom-fatiado.png)

*Figura 1. Cupom fatiado no OrcaSlicer: miniatura do cupom no canto, estimativa por tipo de linha e total (4,08 g, 17 min). A barra à direita mostra 40 camadas de 0,2 mm até 8 mm de altura.*

**Depois de imprimir:** meça qual pino entra justo e anote a folga na seção "Adapte à sua oficina" da skill do SolidWorks.

### Exemplo 2 (intermediário): suporte articulado paramétrico, com mates

**Objetivo:** base, braço e pino que giram e se desmontam como na peça real, com as medidas principais num único arquivo de parâmetros.

**Onde mudar os valores:** `parametros-compartilhados.txt`, ligado às equações das três peças:

```
"Diametro_Pino" = 6
"Folga_Diametral" = 0.4
"Comprimento_Braco" = 43
"Recuo_Furos_Sensor" = 13
"Diametro_Furo" = "Diametro_Pino" + "Folga_Diametral"
"Posicao_Furos_Sensor" = "Comprimento_Braco" - "Recuo_Furos_Sensor"
```

No SolidWorks: *Ferramentas › Equações* mostra as variáveis vindas do arquivo (ícone de link). O link guarda o caminho absoluto do arquivo: se mover a pasta, refaça o link. A atualização foi testada pelo comando de reler o arquivo externo, não fechando e reabrindo o SolidWorks.

![Janela de equações do braço no SolidWorks](docs/img/ex2-equacoes.png)

*Figura 2. Janela Equações do braço. As variáveis globais (cinza, com a caixa de link marcada) vêm do arquivo de parâmetros; as equações de baixo ligam cada cota do esboço a uma variável: `D1@Sketch1` é o comprimento do braço, `D1@Sketch2` o furo do pivô, `D1/D3@Sketch3` a posição dos furos do sensor.*

**Mates:** o braço é concêntrico ao pino e fica livre para girar; há uma distância de 1 mm entre braço e orelha; o pino desliza no eixo. Assim dá para girar o braço e retirar o pino arrastando com o mouse.

| Braço girado 45° | Pino retirado |
|---|---|
| ![Braço girado 45 graus](docs/img/ex2-braco-45.png) | ![Pino retirado do conjunto](docs/img/ex2-pino-retirado.png) |
| *Figura 3. Braço girado 45° em torno do pino; interferência 0. A vista isométrica do SolidWorks deixa a placa da base em pé.* | *Figura 4. Pino deslizado para fora pelo mate concêntrico; o braço continua alinhado ao furo.* |

**Duas mudanças, um valor cada:**

| Mudança no arquivo | O que acompanha sozinho | Conferência |
|---|---|---|
| `Diametro_Pino` 6 → 8 | furos do pivô Ø 6,4 → Ø 8,4 na base e no braço | volumes recalculados; interferência 0 |
| `Comprimento_Braco` 43 → 58 | furos do sensor andam para a ponta (y 30 → 45) | volume do braço 6 483,48 mm³ |

| Pino Ø 8 | Braço 58 mm |
|---|---|
| ![Variação com pino de 8 mm](docs/img/ex2-pino-8.png) | ![Variação com braço de 58 mm](docs/img/ex2-braco-58.png) |
| *Figura 5. `Diametro_Pino` = 8: o pino engrossa e os furos da base e do braço passam a Ø 8,4 sozinhos.* | *Figura 6. `Comprimento_Braco` = 58: o braço cresce 15 mm e os furos do sensor acompanham a ponta.* |

Para rodar, com o SolidWorks aberto: `python examples/solidworks_suporte_parametrico.py C:\caminho\pasta-nova`. A pasta não pode existir (o script recusa sobrescrever). O script confere volumes, mates e interferência e exporta STL/STEP.

**Limite:** não há batente no giro. Para baixo, com a base apoiada numa mesa, a ponta do braço toca a mesa por volta de 20°, e a face de baixo encosta na borda da base por volta de 23° (contas pela geometria; a interferência foi conferida só a 0° e 45°). Os mates não impedem. O pino não tem trava e cai se a peça virar; o furo horizontal das orelhas sai ovalado em FDM (use furo em gota ou alargue depois). Com pino Ø 8, sobra só 0,8 mm de parede em volta do furo do braço: para pinos maiores, aumente também a cabeça do braço.

### Exemplo 3 (avançado): placa no KiCad, caixa no SolidWorks, impressão e CAM

**Objetivo:** um módulo indicador (entrada de 5 V, resistor de 1 kΩ, LED) com caixa impressa e placa fresada na CNC.

**3.1 KiCad.** `make_indicator_pcb.py` (no Python do KiCad) gera a PCB e um esquemático mínimo; `kicad_esquematico_fios.py` troca o esquemático por um desenhado com fios, como num datasheet, e mantém a PCB ligada a ele. ERC, DRC e paridade esquemático × PCB sem violações.

| Esquemático | PCB | 3D |
|---|---|---|
| ![Esquemático no KiCad](docs/img/ex3-kicad-esquematico.png) | ![PCB no KiCad](docs/img/ex3-kicad-pcb.png) | ![PCB em 3D no KiCad](docs/img/ex3-kicad-3d.png) |
| *Figura 7. Esquemático com fios: J1 (entrada 5 V), R1 (1 kΩ), D1 (LED), símbolos de +5V e GND e quatro furos M2.* | *Figura 8. PCB de 26 × 18 mm, trilhas só na face de cima (F.Cu), retas ou a 45° (sem cantos de 90°), furos M2 nos cantos e a polaridade da entrada (+ e −) na serigrafia, ao lado do J1.* | *Figura 9. Render 3D do KiCad (`kicad-cli pcb render`); este modelo, exportado em STEP, entra na caixa do SolidWorks.* |

Gerar, conferir e exportar:

```powershell
& "C:\Program Files\KiCad\10.0\bin\python.exe" examples/make_indicator_pcb.py --libraries "C:\Program Files\KiCad\10.0\share\kicad" --output C:\caminho\pcb
python examples/kicad_esquematico_fios.py C:\caminho\pcb C:\caminho\pcb-fios
cd C:\caminho\pcb-fios
kicad-cli sch erc --severity-all indicator-demo.kicad_sch
kicad-cli pcb drc --schematic-parity --severity-all indicator-demo.kicad_pcb
kicad-cli pcb export gerbers --output gerber/ indicator-demo.kicad_pcb
kicad-cli pcb export drill --excellon-separate-th --output gerber/ indicator-demo.kicad_pcb
kicad-cli pcb export step --output indicator.step indicator-demo.kicad_pcb
kicad-cli pcb render --side top --rotate "-35,0,25" --quality high --output render3d.png indicator-demo.kicad_pcb
```

**3.2 Caixa no SolidWorks.** `python examples/solidworks_caixa_pcb.py C:\caminho\pasta-nova indicator.step` desenha a caixa em volta da placa (apoios nos quatro furos M2, janela para o LED, abertura para os pinos do conector, tampa com torres que guiam os parafusos), importa o STEP e confere a montagem. Medidas da placa, furos, LED e J1 vêm do `design.json` que o gerador da PCB grava ao lado do STEP: se o layout mudar, a caixa acompanha. Saem SLDPRT, STEP, STL e 3MF de caixa e tampa; por fora, 32 × 24 × 26 mm.

- Estimado para placa de **2 mm**: 3,8 mm entre o componente mais alto e a tampa. O STEP medido tem placa de 1,51 mm; o script soma a diferença.
- Interferência 0; a contraprova com a placa deslocada 2 mm acusa 27,34 mm³.
- As torres da tampa param 0,8 mm acima da placa de 2 mm: o parafuso aperta a tampa contra a caixa, e a placa fica com essa folga. Antes de imprimir, alongue as torres até ~0,2 mm da placa medida ou prenda a placa com parafusos próprios.
- Peças de compra: 4 parafusos M2 de ~24 mm. A abertura de 4 × 6 mm passa os pinos do conector, não um conector fêmea com corpo.

| ![Caixa com a tampa afastada](docs/img/ex3-caixa-aberta.png) | ![Caixa fechada](docs/img/ex3-caixa-fechada.png) |
|---|---|
| *Figura 10. Tampa afastada: torres dos parafusos, janela do LED e abertura do conector; dentro, a placa sobre os apoios.* | *Figura 11. Caixa fechada com a placa dentro; interferência 0.* |

**3.3 Impressão (fatiamento).** Os 3MF do SolidWorks vão direto para a CLI do Bambu Studio, sem passar pelo Orca:

```powershell
python examples/bambu_fatiar_3mf.py C:\caminho\fatiamento C:\caminho\caixa\Caixa.3MF C:\caminho\caixa\Tampa.3MF
```

O 3MF do SolidWorks leva só a malha. Sem perfil, a CLI fecha sozinha; o script monta perfis completos de impressora, processo e filamento a partir dos perfis de sistema da instalação (A1, bico 0,4, "0.20mm Standard", PLA genérico), vira a tampa 180° no 3MF (torres para cima) e fatia: 120 camadas, 9,99 g, 28 min 15 s de impressão (35 min 26 s no total). Nada é enviado à impressora.

![Caixa e tampa fatiadas no Bambu Studio](docs/img/ex3-caixa-fatiada.png)

*Figura 12. Miniatura da mesa gerada pela CLI do Bambu Studio: caixa e tampa virada, com as torres para cima; 9,99 g em 120 camadas.*

**3.4 CAM no FlatCAM.** Importar Gerbers e Excellon com nomes claros, gerar isolação, furação e recorte com a sua biblioteca de ferramentas, e exportar um G-code por ferramenta.

![Projeto no FlatCAM](docs/img/ex3-flatcam.png)

*Figura 13. FlatCAM com o projeto do exemplo. À esquerda, os objetos com nomes claros: Gerbers (cobre, contorno, máscaras, serigrafia), Excellon (furos PTH e NPTH), geometrias e os 8 CNC Jobs. Na placa: recorte com quatro pontes (azul largo), isolação das trilhas (contornos azuis) e a ordem dos furos (amarelo, numerados).*

A biblioteca de ferramentas fica num JSON (`config/ttc450-ferramentas.json`): rotação, avanços, profundidades, Z de deslocamento e Z final de cada fresa. O exemplo usa uma ponta V de 30° a −0,2 mm (largura de corte 0,207 mm), brocas de 0,8 a 1,0 mm e fresa de topo de 2 mm para o recorte com quatro pontes. **Os valores são de uma máquina específica; meça os da sua.**

Ordem dos scripts em `examples/cam/`: `importar_kicad_flatcam.py` escreve o Tcl que importa Gerbers e Excellon com nomes claros e leva a placa à origem; `gerar_cam_ttc450.py` escreve o Tcl do CAM a partir da biblioteca e desse projeto; depois do FlatCAM, `exportar_cam_verificado.py` exporta os programas e registra cada ajuste com hash; `validar_cam_ttc450.py` confere os G-codes; `sincronizar_parametros_cam.py` grava no projeto do FlatCAM os mesmos parâmetros dos G-codes, para a interface mostrar o que foi usado.

O validador (`--self-test` roda as fixtures) confere cada G-code antes de ir para o operador: unidade em mm, coordenadas absolutas, rotação e avanço presentes, Z seguro antes do primeiro deslocamento, sem arcos inesperados. Ele **não** simula colisão nem limites da máquina.

**Cuidados deste exemplo:**
- a CNC não metaliza furos: com componentes PTH e trilhas só em cima, solde pelo lado do cobre ou faça uma variante com trilhas embaixo;
- algumas funções do FlatCAM 8.991 não rodam por script (a furação é assíncrona); o exemplo documenta o contorno;
- envio ao Candle, zeramento e fresagem são do operador.

## Como pedir ao agente

Seja específico em medida, material, máquina e o que conferir. Exemplos:

> Modele no SolidWorks um suporte para um sensor de 20 × 12 mm, com pivô de pino Ø 6 e folga de 0,4. Deixe as medidas em variáveis globais, monte com mates que deixem o braço girar e confira interferência a 0° e 45°. Exporte STL numa pasta nova.

> Pegue o STEP desta placa do KiCad e faça uma caixa com tampa, parede de 2 mm, janela para o LED e acesso ao conector. Confira a folga para placa de 2 mm e me mostre as imagens.

> Exporte os Gerbers desta PCB pelo kicad-cli, importe no FlatCAM e gere isolação com a ponta V30 da biblioteca. Não envie nada para a máquina; me mostre a trajetória e o relatório do validador.

A skill instrui o agente a mostrar o código antes de rodar algo arbitrário no SolidWorks e a parar se faltar informação (máquina, material, espessura da placa). Configure as permissões do seu agente para exigir aprovação; a skill sozinha não bloqueia nada.

## Como adaptar

- **Sua oficina:** edite a seção "Adapte à sua oficina" de cada skill: folgas medidas no cupom, perfis calibrados, pastas e o que nunca vai para o Git.
- **Sua biblioteca de ferramentas CNC:** copie o JSON do exemplo e troque pelos valores das suas fresas.
- **Lições:** quando o agente achar um contorno novo, peça para ele registrar na seção "Lições" da skill, com o motivo.
- **Regressão:** depois de atualizar SolidWorks, KiCad ou FlatCAM, rode os exemplos de novo; um `assert` que falha mostra o que mudou.

## Limites e segurança

- **Nada vai para a máquina pelo agente.** Imprimir, fresar, zerar ou mover eixos exige operador e autorização específica.
- "Testado" quer dizer conferido no computador: geometria, interferência, trajetória. Não substitui imprimir, medir e testar.
- `execute_python` do MCP do SolidWorks roda qualquer código com as suas permissões: revise o trecho antes de aprovar.
- **Um agente por vez** em cada programa: a API do SolidWorks atende uma chamada por vez, e a porta serial da CNC tem um único dono.
- Janelas modais (Equações, avisos) travam a API do SolidWorks: feche antes de continuar.
- Tokens (como o do MCP do Orca) e credenciais de impressora ficam fora do repositório.
- Modelos nativos, STL, STEP e G-code gerados ficam fora do Git; o repositório guarda scripts, skills e documentação.

## Problemas conhecidos

| Onde | Sintoma | Contorno |
|---|---|---|
| SolidWorks, equações | variável global com "mm" no valor é recusada | escrever só o número |
| SolidWorks, `AddMate5` | código de erro 1 parece falha | 1 é sucesso (`swAddMateError_NoError`) |
| SolidWorks, seleção por ponto | pega a face errada | pôr a vista frontal antes de selecionar |
| SolidWorks, STEP do KiCad | entra como montagem, não como peça | tratar como submontagem |
| Bambu Studio CLI | fecha com STL ou 3MF sem perfil; recusa perfil achatado sem `inherits` | `bambu_fatiar_3mf.py`: perfis completos que apontam para o perfil de sistema |
| FlatCAM 8.991 headless | `isolate` falha sem mensagem | começar o script com `new` |
| FlatCAM 8.991 headless | `quit_flatcam` não encerra | encerrar o processo pelo PID |
| Conector MCP do KiCad | cai ao iniciar (não acha `pcbnew`) | usar `kicad-cli` |
| MCP do SolidWorks, `create_new_part` | `swFileLoadError` | `NewDocument` com o template padrão do usuário |
| MCP do SolidWorks, `create_sketch` | "Could not select Top Plane" com template em português | selecionar o 1º `RefPlane` da árvore |
| MCP do SolidWorks, `draw_line` + `draw_arc` | pontas não fundidas, perfil aberto | `CreateSketchSlot` e conferir `IsClosed` |
| MCP do SolidWorks, `fillet_edges` | a seleção feita em outra chamada se perde | selecionar e criar a feature na mesma `execute_python` |
| MCP do SolidWorks, `list_features` | lista só o 1º item | percorrer `FirstFeature` / `GetNextFeature` |

Os contornos estão na seção "Lições" de cada skill. Se corrigir algum no servidor, mande para o [projeto original](https://github.com/alisamsam/solidworks-mcp).

Mais material: [habilidades testadas do SolidWorks (PDF)](docs/habilidades-solidworks.pdf), [arquitetura e consumo por outros repositórios](docs/fabricacao-digital.md), [CAD e MCP nativos do Orca](docs/orca-cad-mcp.md).

## Licença

MIT (veja `LICENSE`). SolidWorks é marca da Dassault Systèmes; KiCad, FlatCAM, OrcaSlicer, Bambu Studio e Blender pertencem a seus projetos. Este repositório não tem relação com eles.

## Histórico

- **04/12/2026:** publicação inicial (skill do SolidWorks e demo da flange).
- **04/12/2026:** ampliação para fabricação digital: três exemplos executados no computador (Orca, SolidWorks, KiCad, FlatCAM), revisados por três agentes revisores e pelo autor. Os scripts dos exemplos 2 e 3 foram rodados no SolidWorks 2025 antes da publicação; nesta cópia pública, só a forma de passar a pasta de saída e o STEP mudou (argumentos em vez de caminhos fixos), e essa mudança foi conferida sem o SolidWorks. Nada foi impresso nem fresado.
- **04/12/2026:** PCB com a polaridade da entrada (+ e −) na serigrafia e sem rótulos nos furos de fixação; esquemático desenhado com fios (`kicad_esquematico_fios.py`). Cadeia `make_indicator_pcb.py` → `kicad_esquematico_fios.py` rodada no KiCad 10.0.0: ERC 0, DRC 0, paridade 0. Placa refeita com 26 × 18 mm e trilhas só retas ou a 45° (o gerador recusa outro ângulo); a caixa lê as posições do `design.json` e ficou com 32 × 24 mm. Rodado de novo, nesta ordem: KiCad (ERC, DRC e paridade 0), SolidWorks 2025 (interferência 0, contraprova 27,34 mm³), CLI do Bambu direto do 3MF do SolidWorks (9,99 g) e FlatCAM 8.991 (`importar_kicad_flatcam.py` → `gerar_cam_ttc450.py` → exportação, validação dos 8 G-codes e sincronização). Nada foi impresso nem fresado.
