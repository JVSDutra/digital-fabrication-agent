# Digital Fabrication Agent · Agente de Fabricação Digital

🇧🇷 Português · [🇺🇸 English](README.en.md)

**Skills para um agente de IA projetar, conferir e preparar fabricação digital: CAD, PCB, CAM e fatiamento**

![Windows](https://img.shields.io/badge/plataforma-Windows-blue)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green)
![Feito por Claude](https://img.shields.io/badge/feito%20por-Claude-D97757?logo=claude&logoColor=white)
![Feito por Codex](https://img.shields.io/badge/feito%20por-Codex-412991?logo=openai&logoColor=white)
![Feito por Antigravity](https://img.shields.io/badge/feito%20por-Antigravity%20%28Gemini%29-4285F4?logo=googlegemini&logoColor=white)
![Feito por Qwen](https://img.shields.io/badge/feito%20por-Qwen-615CED)

Você descreve a peça ou o módulo, e o agente faz a cadeia de trabalho: modela, confere medidas e interferências, exporta, fatia para impressão 3D e prepara a fresagem da placa. Cada etapa termina com números conferidos e imagens. **O agente para antes da máquina:** imprimir, fresar ou mover uma CNC exige uma pessoa e autorização específica.

![Os três exemplos impressos numa bancada de eletrônica, com o notebook mostrando os agentes trabalhando em paralelo](docs/img/bancada.jpg)

*Os três exemplos sobre a bancada, renderizados no Blender pelo Claude. No notebook, os agentes rodando em paralelo no T3 Code.*

> **100% feito por agentes de IA.** Modelos, placa, caixa, fatiamentos, CAM, renders, animações, scripts e esta documentação foram produzidos por agentes operando os programas abertos no computador. A pessoa descreveu o que queria, informou máquina, ferramentas e filamento, e aprovou cada etapa.

| Agente | Modelo | O que fez |
|---|---|---|
| **Claude** (Claude Code) | Claude Opus 5.5 | refez o exemplo 3 (placa no KiCad, caixa no SolidWorks, fatiamento no Bambu, CAM no FlatCAM), participou do exemplo 2, revisou a fabricação, fez os renders e as animações no Blender e escreveu esta documentação |
| **Codex** | modelos GPT do Codex | planejou e coordenou os três exemplos, modelou o cupom no Orca, fez o suporte no SolidWorks, a primeira versão do CAM da TTC450 e a biblioteca de ferramentas do FlatCAM, consolidou as revisões e revisou o README (Codex Luna) |
| **Antigravity** | Gemini 4 Hydrogen | revisou a fabricação digital e a organização do README |
| **Qwen** (Qwen Code) | Qwen4-max | revisou a fabricação digital e a organização do README |

[Exemplos](#exemplos) · [Como funciona](#como-funciona) · [O que o agente precisa](#o-que-o-agente-precisa-saber) · [Instalação](#instalação) · [Como pedir](#como-pedir-ao-agente) · [Roadmap](#roadmap) · [Limites](#limites-e-segurança)

## Exemplos

| | Exemplo | Programas | O que é |
|---|---|---|---|
| <img src="docs/img/ex1-cupom-render.png" alt="Cupom de encaixe com três furos e três pinos" width="180"> | [**1. Cupom de encaixe**](docs/exemplos/01-cupom-orca.md)<br>simples | OrcaSlicer (aba Design, MCP), Bambu Studio, Blender | Placa com três furos e três pinos de folgas diferentes, modelada dentro do fatiador, para descobrir qual encaixe a impressora entrega. |
| <img src="docs/img/ex2-braco-45.png" alt="Suporte com o braço girado 45 graus" width="180"> | [**2. Suporte articulado**](docs/exemplos/02-suporte-solidworks.md)<br>intermediário | SolidWorks | Base, braço e pino com mates que giram e desmontam; um arquivo de parâmetros muda as três peças de uma vez. |
| <img src="docs/img/ex3-caixa-aberta.png" alt="Caixa com a placa e a tampa afastada" width="180"> | [**3. Módulo LED**](docs/exemplos/03-modulo-led.md)<br>avançado | KiCad, SolidWorks, Bambu Studio, FlatCAM | Placa com trilhas a 45°, caixa feita em volta do modelo 3D da placa, fatiamento direto do 3MF e G-code de isolação, furação e recorte. |

Cada página tem a animação do exemplo, o passo a passo do agente e como rodar. "Testado" quer dizer que o script rodou num computador com os programas instalados, com conferências numéricas; veja [Limites](#limites-e-segurança). A lista de scripts está em [`examples/`](examples/README.md).

## Como funciona

### Fluxo

```
Você ──► Agente (Claude Code, Codex...) ──► Skill (regras + lições) ──► Interface do programa ──► Programa aberto
                                                                         MCP, API COM ou CLI
```

- **Skill** é um arquivo `SKILL.md` com o passo a passo, as regras de segurança e as **lições**: contornos já testados para as armadilhas de cada API.
- **Interface** é o que o agente usa para mexer no programa. Prefira a CLI ou a API oficial; um MCP dá acesso à sessão aberta.
- **Scripts dos exemplos** são o ponto de partida para seus projetos: cada etapa tem `assert`, então um erro aparece na hora, não na peça impressa.

### Skills

| Skill | Use quando |
|---|---|
| [digital-fabrication](skill/digital-fabrication/SKILL.md) | O pedido cruza programas (CAD → impressão, PCB → caixa → CAM). Ela escolhe a cadeia e chama as outras. |
| [solidworks-agent](skill/solidworks-agent/SKILL.md) | Peças, montagens e desenhos no SolidWorks. |
| [pcb-cam](skill/pcb-cam/SKILL.md) | Projeto eficiente de PCB (trilhas a 45°, sem cantos de 90°), revisão no KiCad, Gerber/Excellon, CAM no FlatCAM. |
| [slicer-fabrication](skill/slicer-fabrication/SKILL.md) | Fatiamento no Orca ou no Bambu e comparação de perfis. |
| [blender-fabrication](skill/blender-fabrication/SKILL.md) | Conferir malhas e renderizar vistas técnicas. |

### Programas e situação

| Etapa | Programa | Interface | Situação |
|---|---|---|---|
| Peças, montagens, equações, mates, interferência | SolidWorks 2025 | MCP local + API COM (pywin32) | Testado (exemplos 2 e 3) |
| Modelagem simples dentro do fatiador | OrcaSlicer nightly | MCP nativo do Orca | Testado (exemplo 1) |
| Fatiamento e estimativas | OrcaSlicer; Bambu Studio | MCP do Orca; CLI do Bambu | Testado, só fatiamento |
| Esquemático, PCB, ERC/DRC, Gerber, STEP | KiCad 10 | `kicad-cli` e Python do KiCad | Testado (exemplo 3) |
| Isolação, furação, recorte, G-code | FlatCAM 8.991 | Tcl | Testado historicamente, sem fresar |
| CAM completo e exportação | FlatCAM Evo 1.12 | CLI/headless Tcl | Fluxo do exemplo 3 executado em 07/12/2026: Gerber/Excellon, geometrias CAM, jobs CNC e oito G-codes exportados. G-code não validado integralmente para execução; sem fresar. [Upstream](https://github.com/MariusAdrian88/FlatCAM_Evo) |
| Malhas, renders e animações | Blender 5.3 | `--background --python` | Testado, só render |
| Envio à CNC | Candle | — | [Roadmap](#roadmap) |
| Impressão em resina | fatiadores de resina | — | [Roadmap](#roadmap) |

## O que o agente precisa saber

Para gerar perfis, escolher folgas e calcular trajetórias, o agente precisa conhecer a sua oficina. Nos exemplos, foi isto:

| Item | Usado nos exemplos | Para que o agente usa |
|---|---|---|
| Impressora 3D e bico | Bambu Lab A1, bico 0,4 mm | perfil de máquina no Orca e no Bambu |
| Filamento | PLA genérico ("Generic PLA @BBL A1") | temperatura, fluxo e peso estimado |
| Processo | camada de 0,2 mm ("0.20mm Standard @BBL A1") | número de camadas e tempo |
| Mesa e adesão | as do perfil de sistema do A1 (informe se usar outra mesa ou cola) | temperatura da mesa e primeira camada |
| Folga de encaixe | 0,4 mm provisório (exemplo 2); o valor real sai do cupom do exemplo 1 depois de impresso | diâmetro de furos e encaixes no CAD |
| Fresadora CNC | TwoTrees TTC450, GRBL 1.1, spindle a 12 000 rpm | pós-processador, alturas e avanços |
| Ferramentas de corte | pontas V de 30° (1 e 3 cortes) e de 15°, ponta de 0,1 mm, corte a −0,2 mm; brocas de 0,3 a 1,2 mm; fresas de topo de 1,6, 2,0 e 2,4 mm | isolação, furação e recorte |
| Placa de cobre | face simples, 2 mm nominal | profundidade do recorte e envelope da caixa |
| Peças de compra | parafusos M2 de ~24 mm, barra de pinos 2,54 mm | furos, torres e aberturas da caixa |

**Os valores acima são de uma oficina específica: meça e troque pelos seus.** Se faltar alguma informação, a skill manda o agente perguntar antes de seguir. Para adaptar:
- **Folgas, materiais e pastas:** seção "Adapte à sua oficina" de cada skill.
- **Impressora:** perfis de sistema do fatiador, ou os seus perfis calibrados.
- **Ferramentas da CNC:** copie [`config/ttc450-ferramentas.json`](config/ttc450-ferramentas.json) e troque pelos valores das suas fresas.
- **Lições:** peça ao agente para registrar cada contorno novo, com o motivo.
- **Depois de atualizar programas:** rode os exemplos de novo para ver o que mudou.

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

### 3. KiCad, FlatCAM, fatiadores e Blender

| Programa | O que instalar | Conferir |
|---|---|---|
| KiCad 10 | instalador oficial | `kicad-cli version` |
| FlatCAM 8.991 | instalador Windows | abre com `--shellfile=script.tcl` |
| FlatCAM Evo 1.12 | Instalador Windows | [GitHub e releases](https://github.com/MariusAdrian88/FlatCAM_Evo) |
| OrcaSlicer | estável para uso; **nightly** para o MCP e a aba Design | inicie com `--mcp-port 13629` em uma pasta de dados separada (`--datadir`) |
| Bambu Studio | instalador oficial | `bambu-studio.exe --help` |
| Blender (só para renders) | instalador oficial | `blender --version` |

O MCP do Orca grava um token em `<datadir>/mcp/server.json`. Não versione nem copie esse arquivo.

### 4. Teste rápido

Com o SolidWorks aberto, peça ao agente:

> Use a skill solidworks-agent. Rode `examples/flange_demo.py` numa pasta nova, mostre as conferências e as imagens.

É um exercício mínimo só de SolidWorks, separado dos três exemplos. A demo faz uma flange com furos, equações e material, um pino, a montagem com checagem de interferência, o desenho em PDF e os arquivos STL/STEP. A saída termina em `ok: tudo gerado em ...`.

## Como pedir ao agente

Seja específico em medida, material, máquina e o que conferir:

> Modele no SolidWorks um suporte para um sensor de 20 × 12 mm, com pivô de pino Ø 6 e folga de 0,4. Deixe as medidas em variáveis globais, monte com mates que deixem o braço girar e confira interferência a 0° e 45°. Exporte STL numa pasta nova.

> Pegue o STEP desta placa do KiCad e faça uma caixa com tampa, parede de 2 mm, janela para o LED e acesso ao conector. Confira a folga para placa de 2 mm e me mostre as imagens.

> Exporte os Gerbers desta PCB pelo kicad-cli, importe no FlatCAM e gere isolação com a ponta V30 da biblioteca. Não envie nada para a máquina; me mostre a trajetória e o relatório do validador.

A skill instrui o agente a mostrar o código antes de rodar algo arbitrário no SolidWorks e a parar se faltar informação. Configure as permissões do seu agente para exigir aprovação; a skill sozinha não bloqueia nada.

## Roadmap

| Próximo passo | O que falta |
|---|---|
| **Operação do Candle (CNC)** | O agente carrega o G-code já validado, mostra a trajetória e confere o estado da máquina; zeramento, movimento e envio ficam só com o operador presente, aprovados passo a passo, com uma única dona da porta serial. |
| **Fatiadores de resina (SLA/MSLA)** | Orientação, suportes, ilhas, espessura de camada, tempo de exposição e volume de resina, num fatiador de resina com CLI ou API, com o mesmo padrão: gerar, conferir, aprovar. |
| **Fabricação real dos exemplos** | Imprimir o cupom e a caixa, fresar a placa e registrar as medidas, para que as lições venham da peça e não só do computador. |
| **Furação por script no FlatCAM** | Hoje a geração e a exportação rodam em dois passos na mesma janela; o objetivo é um passo só. |

## Limites e segurança

- **Nada vai para a máquina pelo agente.** Imprimir, fresar, zerar ou mover eixos exige operador e autorização específica.
- **"Testado" é no computador:** geometria, interferência, trajetória. Não substitui imprimir, medir e testar.
- **`execute_python` do MCP do SolidWorks** roda qualquer código com as suas permissões: revise o trecho antes de aprovar.
- **Um agente por vez em cada programa:** a API do SolidWorks atende uma chamada por vez, e a porta serial da CNC tem um único dono.
- **Segredos:** tokens (como o do MCP do Orca) e credenciais de impressora ficam fora do repositório.
- **Arquivos gerados:** modelos nativos, STL, STEP e G-code ficam fora do Git; o repositório guarda scripts, skills e documentação.

<details>
<summary><b>Problemas conhecidos e contornos</b></summary>

| Onde | Sintoma | Contorno |
|---|---|---|
| SolidWorks, equações | variável global com "mm" no valor é recusada | escrever só o número |
| SolidWorks, `AddMate5` | código de erro 1 parece falha | 1 é sucesso (`swAddMateError_NoError`) |
| SolidWorks, seleção por ponto | pega a face errada | pôr a vista frontal antes de selecionar |
| SolidWorks, STEP do KiCad | entra como montagem, não como peça | tratar como submontagem |
| Janelas modais do SolidWorks | travam a API | fechar antes de continuar |
| Bambu Studio CLI | fecha com STL ou 3MF sem perfil; recusa perfil achatado sem `inherits` | `bambu_fatiar_3mf.py`: perfis completos que apontam para o perfil de sistema |
| FlatCAM 8.991 | `isolate` falha sem mensagem | começar o script com `new` |
| FlatCAM 8.991 | segundo Tcl com `--shellfile=` é recusado | passar só o caminho do Tcl para a janela aberta |
| Conector MCP do KiCad | cai ao iniciar (não acha `pcbnew`) | usar `kicad-cli` |
| MCP do SolidWorks, `create_new_part` | `swFileLoadError` | `NewDocument` com o template padrão do usuário |
| MCP do SolidWorks, `create_sketch` | "Could not select Top Plane" com template em português | selecionar o 1º `RefPlane` da árvore |
| MCP do SolidWorks, `draw_line` + `draw_arc` | pontas não fundidas, perfil aberto | `CreateSketchSlot` e conferir `IsClosed` |
| MCP do SolidWorks, `fillet_edges` | a seleção feita em outra chamada se perde | selecionar e criar a feature na mesma `execute_python` |
| MCP do SolidWorks, `list_features` | lista só o 1º item | percorrer `FirstFeature` / `GetNextFeature` |

Os contornos estão na seção "Lições" de cada skill. Se corrigir algum no servidor, mande para o [projeto original](https://github.com/alisamsam/solidworks-mcp).

</details>

## Mais material

[Habilidades testadas do SolidWorks (PDF)](docs/habilidades-solidworks.pdf), [arquitetura e consumo por outros repositórios](docs/fabricacao-digital.md), [CAD e MCP nativos do Orca](docs/orca-cad-mcp.md).

## Licença

MIT (veja `LICENSE`). SolidWorks é marca da Dassault Systèmes; KiCad, FlatCAM, OrcaSlicer, Bambu Studio e Blender pertencem a seus projetos. Este repositório não tem relação com eles.

## Histórico

<details>
<summary>04/12/2026</summary>

- Publicação inicial: skill do SolidWorks e demo da flange.
- Ampliação para fabricação digital, com três exemplos feitos por agentes e revisados por agentes de outros modelos.
- Placa do exemplo 3 refeita (26 × 18 mm, trilhas retas ou a 45°, polaridade na serigrafia, esquemático com fios); a caixa lê as posições do `design.json`; fatiamento direto do 3MF na CLI do Bambu.
- Uma página por exemplo, render da bancada e animações no Blender; versão em inglês.

</details>
