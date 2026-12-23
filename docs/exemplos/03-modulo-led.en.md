# Example 3: LED module from KiCad to the printed enclosure and milling

[← Back to the README](../../README.en.md) · [🇧🇷 Português](03-modulo-led.md)

| | |
|---|---|
| **What it is** | An indicator module (5 V input, 1 kΩ resistor, red LED) with a 26 × 18 mm board, an enclosure printed in PLA and G-code to mill the board on a CNC. The same geometry goes through four applications. |
| **Applications** | KiCad 10 (`kicad-cli` and KiCad's Python), SolidWorks 2025 (COM API), Bambu Studio (CLI), FlatCAM 8.991 (original CAM) and FlatCAM Evo 1.12 (CAM rerun via CLI/headless) |
| **Level** | Advanced |
| **Scripts** | [`make_indicator_pcb.py`](../../examples/make_indicator_pcb.py), [`kicad_esquematico_fios.py`](../../examples/kicad_esquematico_fios.py), [`solidworks_caixa_pcb.py`](../../examples/solidworks_caixa_pcb.py), [`bambu_fatiar_3mf.py`](../../examples/bambu_fatiar_3mf.py), [`cam/`](../../examples/cam/) |

> On 2026-12-07, the example 3 CAM workflow was also run in FlatCAM Evo 1.12: Gerber/Excellon import, geometry, CNC jobs, and eight G-code files exported via CLI/headless. The original CAM on this page was generated in FlatCAM 8.991. The Evo G-code was not fully validated for execution, and no milling was performed. [FlatCAM Evo repository](https://github.com/MariusAdrian88/FlatCAM_Evo).
>
> **Warning (2026-12-22):** in that Evo run the outline used `cutout -margin -0.025` and the cutter path ran inside the board. Do not use that outline G-code; see the [Evo notes (Portuguese)](../../skill/pcb-cam/references/flatcam-evo-dupla-face.md).

> **100% made by AI agents**, operating the applications on the computer; the person only described the request and approved every step. Planning and first version of the TTC450 CAM: **Codex**. Redone board, enclosure, slicing, final CAM, render, animation and this page: **Claude**. Review: **Codex**, **Antigravity (Gemini)** and **Qwen**.

![Enclosure with the PCB and the lid lifted](../img/ex3-caixa-aberta.png)

*Figure 1. Enclosure made in SolidWorks around the board's 3D model exported from KiCad. Lid lifted, with the screw towers, the LED window and the connector opening.*

![Animation: the wires go into the connector and the LED lights up](../img/ex3-anim.gif)

*Blender animation with the meshes of the SolidWorks assembly: the jumpers go into J1 through the lid opening and the LED lights up.*

## 1. Board in KiCad

The agent generates the board and the schematic by script, checks everything with KiCad and only then exports.

- **Schematic:** `make_indicator_pcb.py` (in KiCad's Python) generates the PCB and a minimal schematic. Then `kicad_esquematico_fios.py` replaces the schematic with one drawn with wires, as in a datasheet, and keeps the PCB linked to it.
- **Efficient layout:** only straight or 45° traces, no 90° corners, and the shortest path. The generator rejects any other angle.
- **Result:** ERC, DRC and schematic × PCB parity with no violations.

| Schematic | PCB | 3D |
|---|---|---|
| ![Schematic in KiCad](../img/ex3-kicad-esquematico.png) | ![PCB in KiCad](../img/ex3-kicad-pcb.png) | ![PCB in 3D in KiCad](../img/ex3-kicad-3d.png) |
| *Figure 2. Schematic with wires: J1 (5 V input), R1 (1 kΩ), D1 (LED), +5V and GND symbols and four M2 holes.* | *Figure 3. 26 × 18 mm PCB, traces only on the top side, straight or at 45°, and the input polarity (+ and −) on the silkscreen.* | *Figure 4. KiCad 3D render; this model, exported as STEP, goes into the SolidWorks enclosure.* |

```powershell
& "C:\Program Files\KiCad\10.0\bin\python.exe" examples/make_indicator_pcb.py --libraries "C:\Program Files\KiCad\10.0\share\kicad" --output C:\path\pcb
python examples/kicad_esquematico_fios.py C:\path\pcb C:\path\pcb-wires
cd C:\path\pcb-wires
kicad-cli sch erc --severity-all indicator-demo.kicad_sch
kicad-cli pcb drc --schematic-parity --severity-all indicator-demo.kicad_pcb
kicad-cli pcb export gerbers --output gerbers/ indicator-demo.kicad_pcb
kicad-cli pcb export drill --excellon-separate-th --output drills/ indicator-demo.kicad_pcb
kicad-cli pcb export step --output indicator.step indicator-demo.kicad_pcb
kicad-cli pcb render --side top --rotate "-35,0,25" --quality high --output render3d.png indicator-demo.kicad_pcb
```

## 2. Enclosure in SolidWorks

`solidworks_caixa_pcb.py` draws the enclosure around the board: supports on the four M2 holes, a window for the LED, an opening for the connector pins and a lid with towers that guide the screws. Then it imports the STEP and checks the assembly.

- **Positions:** board size, holes, LED and J1 come from the `design.json` that the PCB generator writes next to the STEP. If the layout changes, the enclosure follows.
- **Files:** SLDPRT, STEP, STL and 3MF of the enclosure and lid. Outside, the enclosure is 32 × 24 × 26 mm.

```powershell
python examples/solidworks_caixa_pcb.py C:\path\enclosure C:\path\pcb-wires\indicator.step
```

- **Clearance to the lid:** estimated at 3.8 mm between the tallest component and the lid, for a **2 mm** board. The measured STEP has a 1.51 mm board; the script adds the difference.
- **Interference:** 0. The counterproof, with the board shifted 2 mm, reports 27.34 mm³.
- **Lid towers:** stop 0.8 mm above the 2 mm board. Before printing, extend the towers to ~0.2 mm from the measured board or hold the board with its own screws.
- **Purchased parts:** 4 M2 screws of ~24 mm. The 4 × 6 mm opening passes the connector pins, not a female connector with a housing.

![Closed enclosure](../img/ex3-caixa-fechada.png)

*Figure 5. Closed enclosure with the board inside; interference 0. SolidWorks' isometric view shows the enclosure on its side.*

## 3. Slicing in Bambu Studio

The SolidWorks 3MFs go straight to the Bambu Studio CLI:

```powershell
python examples/bambu_fatiar_3mf.py C:\path\slicing C:\path\enclosure\Caixa.3MF C:\path\enclosure\Tampa.3MF
```

The SolidWorks 3MF carries only the mesh, and without a profile the CLI just exits. The script:
- builds complete printer, process and filament profiles from the installation's system profiles (A1, 0.4 nozzle, "0.20mm Standard", generic PLA);
- turns the lid 180° in the 3MF, with the towers up;
- slices: 120 layers, 9.99 g, 28 min 15 s of printing (35 min 26 s in total).

![Enclosure and lid sliced in Bambu Studio](../img/ex3-caixa-fatiada.png)

*Figure 6. Plate thumbnail generated by the Bambu Studio CLI: enclosure and flipped lid, with the towers up.*

## 4. CAM in FlatCAM

The Gerbers and the Excellon go into FlatCAM with clear names. Isolation, drilling and cutout come from the workshop's tool library, with one G-code per tool.

![Project in FlatCAM](../img/ex3-flatcam.png)

*Figure 7. FlatCAM with the example project.*
- **On the left:** the objects with clear names: Gerbers (copper, outline, masks, silkscreen), Excellon (PTH and NPTH holes), geometries and the 8 CNC Jobs.
- **On the board:** cutout with four tabs (wide blue), trace isolation (blue outlines) and the drilling order (yellow, numbered).

**Order of the scripts in `examples/cam/`:**
1. `importar_kicad_flatcam.py`: writes the Tcl that imports the Gerbers and the Excellon and moves the board to the origin.
2. `gerar_cam_ttc450.py`: writes the CAM Tcl from the library and this project.
3. `exportar_cam_verificado.py`: exports the programs and records every adjustment with a hash.
4. `validar_cam_ttc450.py`: checks the G-codes.
5. `sincronizar_parametros_cam.py`: writes the same parameters as the G-codes into the project, so the interface shows what was used.

**Validator:** with `--self-test`, it runs the fixtures. It checks mm units, absolute coordinates, spindle speed and feed present, safe Z before the first move and no unexpected arcs. It does **not** simulate collisions or machine limits.

## How to run the chain

| Step | Needs | Command |
|---|---|---|
| 1. PCB and schematic | KiCad 10 (its Python) | section 1 |
| 2. Enclosure | SolidWorks open, `pywin32` | section 2 |
| 3. Slicing | Bambu Studio installed | section 3 |
| 4. CAM | FlatCAM 8.991 open | scripts in `examples/cam/`, in the order of section 4 |

Each step writes to a new folder and reads the output of the previous one.

## Limits and care

- **Unplated holes:** the CNC does not plate holes. With PTH components and traces only on top, solder on the copper side.
- **FlatCAM 8.991:** scripted drilling is asynchronous. Generation and export run in two steps, in the same FlatCAM window.
- **Operator:** sending to Candle, zeroing and milling are the operator's job.
