# Exemplo 3: módulo LED do KiCad à caixa impressa e à fresagem

[← Voltar ao README](../../README.md) · [🇺🇸 English](03-modulo-led.en.md)

| | |
|---|---|
| **O que é** | Um módulo indicador (entrada de 5 V, resistor de 1 kΩ, LED vermelho) com placa de 26 × 18 mm, caixa impressa em PLA e G-code para fresar a placa numa CNC. A mesma geometria passa por quatro programas. |
| **Programas** | KiCad 10 (`kicad-cli` e Python do KiCad), SolidWorks 2025 (API COM), Bambu Studio (CLI), FlatCAM 8.991 (CAM original) e FlatCAM Evo 1.12 (reexecução CAM via CLI/headless) |

| **Nível** | Avançado |
| **Scripts** | [`make_indicator_pcb.py`](../../examples/make_indicator_pcb.py), [`kicad_esquematico_fios.py`](../../examples/kicad_esquematico_fios.py), [`solidworks_caixa_pcb.py`](../../examples/solidworks_caixa_pcb.py), [`bambu_fatiar_3mf.py`](../../examples/bambu_fatiar_3mf.py), [`cam/`](../../examples/cam/) |

> Em 07/12/2026, o fluxo CAM do exemplo 3 também foi executado no FlatCAM Evo 1.12: importação Gerber/Excellon, geometrias, jobs CNC e oito G-codes exportados via CLI/headless. O CAM original desta página foi gerado no FlatCAM 8.991. Os G-codes do Evo não foram validados integralmente para execução e não houve fresagem. [Repositório FlatCAM Evo](https://github.com/MariusAdrian88/FlatCAM_Evo).
>
> **Atenção (22/12/2026):** nessa execução no Evo, o contorno usou `cutout -margin -0.025` e o caminho da fresa ficou dentro da placa. Não use aquele G-code de contorno; veja as [lições do Evo](../../skill/pcb-cam/references/flatcam-evo-dupla-face.md).

> **100% feito por agentes de IA**, operando os programas no computador; a pessoa só descreveu o pedido e aprovou cada etapa. Planejamento e primeira versão do CAM da TTC450: **Codex**. Placa refeita, caixa, fatiamento, CAM final, render, animação e esta página: **Claude**. Revisão: **Codex**, **Antigravity (Gemini)** e **Qwen**.

![Caixa com a PCB e a tampa afastada](../img/ex3-caixa-aberta.png)

*Figura 1. Caixa feita no SolidWorks em volta do modelo 3D da placa exportado do KiCad. Tampa afastada, com as torres dos parafusos, a janela do LED e a abertura do conector.*

![Animação: os fios entram no conector e o LED acende](../img/ex3-anim.gif)

*Animação no Blender com as malhas da montagem do SolidWorks: os jumpers entram no J1 pela abertura da tampa e o LED acende.*

## 1. Placa no KiCad

O agente gera a placa e o esquemático por script, confere tudo pelo KiCad e só depois exporta.

- **Esquemático:** `make_indicator_pcb.py` (no Python do KiCad) gera a PCB e um esquemático mínimo. Depois, `kicad_esquematico_fios.py` troca o esquemático por um desenhado com fios, como num datasheet, e mantém a PCB ligada a ele.
- **Layout eficiente:** trilhas só retas ou a 45°, sem cantos de 90°, e caminho mais curto. O gerador recusa outro ângulo.
- **Resultado:** ERC, DRC e paridade esquemático × PCB sem violações.

| Esquemático | PCB | 3D |
|---|---|---|
| ![Esquemático no KiCad](../img/ex3-kicad-esquematico.png) | ![PCB no KiCad](../img/ex3-kicad-pcb.png) | ![PCB em 3D no KiCad](../img/ex3-kicad-3d.png) |
| *Figura 2. Esquemático com fios: J1 (entrada 5 V), R1 (1 kΩ), D1 (LED), símbolos de +5V e GND e quatro furos M2.* | *Figura 3. PCB de 26 × 18 mm, trilhas só na face de cima, retas ou a 45°, e a polaridade da entrada (+ e −) na serigrafia.* | *Figura 4. Render 3D do KiCad; este modelo, exportado em STEP, entra na caixa do SolidWorks.* |

```powershell
& "C:\Program Files\KiCad\10.0\bin\python.exe" examples/make_indicator_pcb.py --libraries "C:\Program Files\KiCad\10.0\share\kicad" --output C:\caminho\pcb
python examples/kicad_esquematico_fios.py C:\caminho\pcb C:\caminho\pcb-fios
cd C:\caminho\pcb-fios
kicad-cli sch erc --severity-all indicator-demo.kicad_sch
kicad-cli pcb drc --schematic-parity --severity-all indicator-demo.kicad_pcb
kicad-cli pcb export gerbers --output gerbers/ indicator-demo.kicad_pcb
kicad-cli pcb export drill --excellon-separate-th --output drills/ indicator-demo.kicad_pcb
kicad-cli pcb export step --output indicator.step indicator-demo.kicad_pcb
kicad-cli pcb render --side top --rotate "-35,0,25" --quality high --output render3d.png indicator-demo.kicad_pcb
```

## 2. Caixa no SolidWorks

`solidworks_caixa_pcb.py` desenha a caixa em volta da placa: apoios nos quatro furos M2, janela para o LED, abertura para os pinos do conector e tampa com torres que guiam os parafusos. Depois importa o STEP e confere a montagem.

- **Posições:** medidas da placa, furos, LED e J1 vêm do `design.json` que o gerador da PCB grava ao lado do STEP. Se o layout mudar, a caixa acompanha.
- **Arquivos:** saem SLDPRT, STEP, STL e 3MF de caixa e tampa. Por fora, a caixa tem 32 × 24 × 26 mm.

```powershell
python examples/solidworks_caixa_pcb.py C:\caminho\caixa C:\caminho\pcb-fios\indicator.step
```

- **Folga até a tampa:** estimada em 3,8 mm entre o componente mais alto e a tampa, para placa de **2 mm**. O STEP medido tem placa de 1,51 mm; o script soma a diferença.
- **Interferência:** 0. A contraprova, com a placa deslocada 2 mm, acusa 27,34 mm³.
- **Torres da tampa:** param 0,8 mm acima da placa de 2 mm. Antes de imprimir, alongue as torres até ~0,2 mm da placa medida ou prenda a placa com parafusos próprios.
- **Peças de compra:** 4 parafusos M2 de ~24 mm. A abertura de 4 × 6 mm passa os pinos do conector, não um conector fêmea com corpo.

![Caixa fechada](../img/ex3-caixa-fechada.png)

*Figura 5. Caixa fechada com a placa dentro; interferência 0. A vista isométrica do SolidWorks deixa a caixa de lado.*

## 3. Fatiamento no Bambu Studio

Os 3MF do SolidWorks vão direto para a CLI do Bambu Studio:

```powershell
python examples/bambu_fatiar_3mf.py C:\caminho\fatiamento C:\caminho\caixa\Caixa.3MF C:\caminho\caixa\Tampa.3MF
```

O 3MF do SolidWorks leva só a malha, e sem perfil a CLI fecha sozinha. O script:
- monta perfis completos de impressora, processo e filamento a partir dos perfis de sistema da instalação (A1, bico 0,4, "0.20mm Standard", PLA genérico);
- vira a tampa 180° no 3MF, com as torres para cima;
- fatia: 120 camadas, 9,99 g, 28 min 15 s de impressão (35 min 26 s no total).

![Caixa e tampa fatiadas no Bambu Studio](../img/ex3-caixa-fatiada.png)

*Figura 6. Miniatura da mesa gerada pela CLI do Bambu Studio: caixa e tampa virada, com as torres para cima.*

## 4. CAM no FlatCAM

Os Gerbers e o Excellon entram no FlatCAM com nomes claros. A isolação, a furação e o recorte saem da biblioteca de ferramentas da oficina, com um G-code por ferramenta.

![Projeto no FlatCAM](../img/ex3-flatcam.png)

*Figura 7. FlatCAM com o projeto do exemplo.*
- **À esquerda:** os objetos com nomes claros: Gerbers (cobre, contorno, máscaras, serigrafia), Excellon (furos PTH e NPTH), geometrias e os 8 CNC Jobs.
- **Na placa:** recorte com quatro pontes (azul largo), isolação das trilhas (contornos azuis) e a ordem dos furos (amarelo, numerados).

**Ordem dos scripts em `examples/cam/`:**
1. `importar_kicad_flatcam.py`: escreve o Tcl que importa Gerbers e Excellon e leva a placa à origem.
2. `gerar_cam_ttc450.py`: escreve o Tcl do CAM a partir da biblioteca e desse projeto.
3. `exportar_cam_verificado.py`: exporta os programas e registra cada ajuste com hash.
4. `validar_cam_ttc450.py`: confere os G-codes.
5. `sincronizar_parametros_cam.py`: grava no projeto os mesmos parâmetros dos G-codes, para a interface mostrar o que foi usado.

**Validador:** com `--self-test`, roda as fixtures. Confere unidade em mm, coordenadas absolutas, rotação e avanço presentes, Z seguro antes do primeiro deslocamento e ausência de arcos inesperados. Ele **não** simula colisão nem limites da máquina.

## Como rodar a cadeia

| Etapa | Precisa de | Comando |
|---|---|---|
| 1. PCB e esquemático | KiCad 10 (o Python dele) | seção 1 |
| 2. Caixa | SolidWorks aberto, `pywin32` | seção 2 |
| 3. Fatiamento | Bambu Studio instalado | seção 3 |
| 4. CAM | FlatCAM 8.991 aberto | scripts de `examples/cam/`, na ordem da seção 4 |

Cada etapa grava numa pasta nova e lê a saída da anterior.

## Limites e cuidados

- **Furos sem metalização:** a CNC não metaliza furos. Com componentes PTH e trilhas só em cima, solde pelo lado do cobre.
- **FlatCAM 8.991:** a furação por script é assíncrona. A geração e a exportação rodam em dois passos, na mesma janela do FlatCAM.
- **Operador:** envio ao Candle, zeramento e fresagem são dele.
