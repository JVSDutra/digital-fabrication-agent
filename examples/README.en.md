# Examples

[🇧🇷 Português](README.md) · 🇺🇸 English

The three examples from the [README](../README.en.md), run on the computer on 2026-12-04. Nothing was printed or milled. Each script writes only to a new folder and checks its results with `assert`.

| Script | Example | Role | Application | What it does |
|---|---|---|---|---|
| `flange_demo.py` | quick test | quick test | SolidWorks (MCP `execute_python`) | flange with equations, pin, assembly, interference, PDF drawing, STL/STEP |
| `orca_mcp_client.py` | 1 to 3 | support | OrcaSlicer nightly | client for Orca's native MCP, with a closed list of commands and no printer operations |
| `orca_coupon.py`, `orca_complete_coupon.py` | 1 | main | OrcaSlicer (Design tab) | clearance coupon, parametric edit, marks, slicing |
| `compare_bambu.py` | 1 to 3 | support | Bambu Studio CLI | slices a 3MF made in Orca to compare estimates |
| `orca_example_support.py` | 2 (Orca version) | alternative | OrcaSlicer (Design tab) | articulated bracket with two poses and a counterproof |
| `solidworks_suporte_parametrico.py` | 2 | main | SolidWorks (COM) | bracket with a parameter file, mates, rotation, pulled-out pin and two variations |
| `make_indicator_pcb.py` | 3 | main | KiCad 10's Python | generates the 26 × 18 mm PCB (traces at 0°/45°/90°, polarity on the silkscreen), a minimal schematic and the `design.json` used by the enclosure |
| `kicad_esquematico_fios.py` | 3 | main | Python + KiCad 10 | redraws the schematic with wires, +5V/GND and a title block; renames the PCB nets to keep parity |
| `solidworks_caixa_pcb.py` | 3 | main | SolidWorks (COM) | enclosure and lid around the PCB STEP (positions from `design.json`), interference, counterproof and 3MF |
| `bambu_fatiar_3mf.py` | 3 | main | Bambu Studio CLI | slices the SolidWorks 3MFs with complete system profiles and the lid flipped |
| `orca_example_enclosure.py` | 3 (Orca version) | alternative | OrcaSlicer (Design tab) | enclosure made in Orca's CAD; superseded by the SolidWorks one for a 2 mm board |
| `cam/*.py` | 3 | main | FlatCAM 8.991 | Gerber import, CAM with the library in `config/`, traced export and G-code validation |
| `FlatCAM Evo CAM` | 3 | supplemental | FlatCAM Evo 1.12 | Gerber/Excellon, geometry, CNC jobs, and eight G-code files via CLI/headless; toolpaths not fully validated for execution |
| `cam/conferir_gcode.py` | 3 | supplemental | Python 3 | checks GRBL G-code: spindle dwell, rapids, outline outside the board, and skew |
| `cam/girar_face_b.py` | 3 | supplemental | Python 3 | rotates face B G-code when the flipped board sits crooked, keeping skew and zero |
| `render_models.py` | support | support | Blender | technical render and STL envelope |

The CAM parameters in `config/ttc450-ferramentas.json` belong to one specific machine; measure and replace them with yours.

**Role:** *main* is the example's path; *alternative* does the same in another application; *support* serves more than one example (client, check, render).
