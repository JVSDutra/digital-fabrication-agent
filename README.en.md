# Digital Fabrication Agent

[🇧🇷 Português](README.md) · 🇺🇸 English

**Skills for an AI agent to design, check and prepare digital fabrication: CAD, PCB, CAM and slicing**

![Windows](https://img.shields.io/badge/platform-Windows-blue)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Made by Claude](https://img.shields.io/badge/made%20by-Claude-D97757?logo=claude&logoColor=white)
![Made by Codex](https://img.shields.io/badge/made%20by-Codex-412991?logo=openai&logoColor=white)
![Made by Antigravity](https://img.shields.io/badge/made%20by-Antigravity%20%28Gemini%29-4285F4?logo=googlegemini&logoColor=white)
![Made by Qwen](https://img.shields.io/badge/made%20by-Qwen-615CED)

You describe the part or the module, and the agent runs the work chain: it models, checks dimensions and interferences, exports, slices for 3D printing and prepares the board milling. Every step ends with checked numbers and images. **The agent stops before the machine:** printing, milling or moving a CNC requires a person and a specific authorization.

![The three examples printed on an electronics bench, with the laptop showing the agents working in parallel](docs/img/bancada.jpg)

*The three examples on the bench, rendered in Blender by Claude. On the laptop, the agents running in parallel in T3 Code.*

> **100% made by AI agents.** Models, board, enclosure, slicing, CAM, renders, animations, scripts and this documentation were produced by agents operating the applications open on the computer. The person described what they wanted, gave the machine, tools and filament, and approved every step.

| Agent | Model | What it did |
|---|---|---|
| **Claude** (Claude Code) | Claude Opus 5.5 | redid example 3 (board in KiCad, enclosure in SolidWorks, slicing in Bambu, CAM in FlatCAM), took part in example 2, reviewed the fabrication, made the Blender renders and animations and wrote this documentation |
| **Codex** | Codex GPT models | planned and coordinated the three examples, modeled the coupon in Orca, built the bracket in SolidWorks, the first version of the TTC450 CAM and the FlatCAM tool library, consolidated the reviews and reviewed the README (Codex Luna) |
| **Antigravity** | Gemini 4 Hydrogen | reviewed the digital fabrication and the README organization |
| **Qwen** (Qwen Code) | Qwen4-max | reviewed the digital fabrication and the README organization |

[Examples](#examples) · [How it works](#how-it-works) · [What the agent needs](#what-the-agent-needs-to-know) · [Installation](#installation) · [How to ask](#how-to-ask-the-agent) · [Roadmap](#roadmap) · [Limits](#limits-and-safety)

## Examples

| | Example | Applications | What it is |
|---|---|---|---|
| <img src="docs/img/ex1-cupom-render.png" alt="Fit coupon with three holes and three pins" width="180"> | [**1. Fit coupon**](docs/exemplos/01-cupom-orca.en.md)<br>simple | OrcaSlicer (Design tab, MCP), Bambu Studio, Blender | A plate with three holes and three pins with different clearances, modeled inside the slicer, to find out which fit your printer delivers. |
| <img src="docs/img/ex2-braco-45.png" alt="Bracket with the arm rotated 45 degrees" width="180"> | [**2. Articulated bracket**](docs/exemplos/02-suporte-solidworks.en.md)<br>intermediate | SolidWorks | Base, arm and pin with mates that rotate and come apart; one parameter file changes all three parts at once. |
| <img src="docs/img/ex3-caixa-aberta.png" alt="Enclosure with the board and the lid lifted" width="180"> | [**3. LED module**](docs/exemplos/03-modulo-led.en.md)<br>advanced | KiCad, SolidWorks, Bambu Studio, FlatCAM | Board with 45° traces, enclosure built around the board's 3D model, direct slicing of the 3MF and G-code for isolation, drilling and cutout. |

Each page has the example's animation, the agent's step by step and how to run it. "Tested" means the script ran on a computer with the applications installed, with numerical checks; see [Limits](#limits-and-safety). The script list is in [`examples/`](examples/README.en.md).

## How it works

### Flow

```
You ──► Agent (Claude Code, Codex...) ──► Skill (rules + lessons) ──► Application interface ──► Open application
                                                                        MCP, COM API or CLI
```

- **Skill** is a `SKILL.md` file with the step by step, the safety rules and the **lessons**: tested workarounds for each API's pitfalls.
- **Interface** is what the agent uses to drive the application. Prefer the official CLI or API; an MCP gives access to the open session.
- **Example scripts** are the starting point for your projects: every step has an `assert`, so an error shows up right away, not on the printed part.

### Skills

The skills are written in Portuguese; agents read them in any language.

| Skill | Use when |
|---|---|
| [digital-fabrication](skill/digital-fabrication/SKILL.md) | The request crosses applications (CAD → print, PCB → enclosure → CAM). It picks the chain and calls the others. |
| [solidworks-agent](skill/solidworks-agent/SKILL.md) | Parts, assemblies and drawings in SolidWorks. |
| [pcb-cam](skill/pcb-cam/SKILL.md) | Efficient PCB design (45° traces, no 90° corners), KiCad review, Gerber/Excellon, CAM in FlatCAM. |
| [slicer-fabrication](skill/slicer-fabrication/SKILL.md) | Slicing in Orca or Bambu and profile comparison. |
| [blender-fabrication](skill/blender-fabrication/SKILL.md) | Checking meshes and rendering technical views. |

### Applications and status

| Step | Application | Interface | Status |
|---|---|---|---|
| Parts, assemblies, equations, mates, interference | SolidWorks 2025 | local MCP + COM API (pywin32) | Tested (examples 2 and 3) |
| Simple modeling inside the slicer | OrcaSlicer nightly | Orca's native MCP | Tested (example 1) |
| Slicing and estimates | OrcaSlicer; Bambu Studio | Orca MCP; Bambu CLI | Tested, slicing only |
| Schematic, PCB, ERC/DRC, Gerber, STEP | KiCad 10 | `kicad-cli` and KiCad's Python | Tested (example 3) |
| Isolation, drilling, cutout, G-code | FlatCAM 8.991 | Tcl | Historically tested, not milled |
| Full CAM and export | FlatCAM Evo 1.12 | CLI/headless Tcl | Example 3 workflow run on 2026-12-07: Gerber/Excellon, CAM geometry, CNC jobs and eight G-code files exported. G-code not fully validated for execution; not milled. [Upstream](https://github.com/MariusAdrian88/FlatCAM_Evo) |
| Meshes, renders and animations | Blender 5.3 | `--background --python` | Tested, render only |
| Sending to the CNC | Candle | — | [Roadmap](#roadmap) |
| Resin printing | resin slicers | — | [Roadmap](#roadmap) |

## What the agent needs to know

To generate profiles, choose clearances and compute toolpaths, the agent needs to know your workshop. In the examples, this was it:

| Item | Used in the examples | What the agent uses it for |
|---|---|---|
| 3D printer and nozzle | Bambu Lab A1, 0.4 mm nozzle | machine profile in Orca and Bambu |
| Filament | generic PLA ("Generic PLA @BBL A1") | temperature, flow and estimated weight |
| Process | 0.2 mm layer ("0.20mm Standard @BBL A1") | number of layers and time |
| Bed and adhesion | those of the A1 system profile (say so if you use another plate or glue) | bed temperature and first layer |
| Fit clearance | 0.4 mm provisional (example 2); the real value comes from the example 1 coupon once printed | hole and fit diameters in CAD |
| CNC router | TwoTrees TTC450, GRBL 1.1, spindle at 12,000 rpm | post-processor, heights and feeds |
| Cutting tools | 30° V-bits (1 and 3 flutes) and 15°, 0.1 mm tip, cut at −0.2 mm; drills from 0.3 to 1.2 mm; end mills of 1.6, 2.0 and 2.4 mm | isolation, drilling and cutout |
| Copper board | single-sided, 2 mm nominal | cutout depth and enclosure envelope |
| Purchased parts | M2 screws of ~24 mm, 2.54 mm pin header | holes, towers and openings in the enclosure |

**The values above belong to one specific workshop: measure and replace them with yours.** If information is missing, the skill tells the agent to ask before going on. To adapt:
- **Clearances, materials and folders:** the "Adapte à sua oficina" (adapt to your workshop) section of each skill.
- **Printer:** the slicer's system profiles, or your own calibrated profiles.
- **CNC tools:** copy [`config/ttc450-ferramentas.json`](config/ttc450-ferramentas.json) and replace it with your bits' values.
- **Lessons:** ask the agent to record every new workaround, with the reason.
- **After updating applications:** run the examples again to see what changed.

## Installation

**Requirements:** Windows 10 or 11, Python 3.12 and an agent with skills and MCP support (tested in Claude Code; in Codex, register the MCP in `~/.codex/config.toml`). SolidWorks is commercial and needs a license; the other applications are free. Install only the applications for the steps you will use.

### 1. Skills

Copy the folders in `skill/` to your agent's skills folder. In Claude Code: `%USERPROFILE%\.claude\skills\`.

```powershell
git clone https://github.com/JVSDutra/digital-fabrication-agent
Copy-Item -Recurse .\digital-fabrication-agent\skill\* "$env:USERPROFILE\.claude\skills\"
```

### 2. SolidWorks (MCP)

The server is [alisamsam/solidworks-mcp](https://github.com/alisamsam/solidworks-mcp) (MIT). Read the code before registering it.

```powershell
git clone https://github.com/alisamsam/solidworks-mcp C:\mcps\solidworks-mcp
cd C:\mcps\solidworks-mcp
git checkout ee8f42a1a919af5e0fa8d1dcd24270c9983ce027
py -3.12 -m venv .venv
.\.venv\Scripts\pip install "mcp>=1.0.0,<2" pywin32 python-dotenv
claude mcp add solidworks --scope user -- C:\mcps\solidworks-mcp\.venv\Scripts\python.exe C:\mcps\solidworks-mcp\solidworks_mcp_server.py
```

Examples 2 and 3 also run as a **standalone script** (`python script.py`), connecting to the open SolidWorks through `win32com`, without the MCP. For that, `pip install pywin32` is enough.

### 3. KiCad, FlatCAM, slicers and Blender

| Application | What to install | Check |
|---|---|---|
| KiCad 10 | official installer | `kicad-cli version` |
| FlatCAM 8.991 | Windows installer | opens with `--shellfile=script.tcl` |
| FlatCAM Evo 1.12 | Windows installer | [GitHub and releases](https://github.com/MariusAdrian88/FlatCAM_Evo) |
| OrcaSlicer | stable for use; **nightly** for the MCP and the Design tab | start with `--mcp-port 13629` on a separate data folder (`--datadir`) |
| Bambu Studio | official installer | `bambu-studio.exe --help` |
| Blender (renders only) | official installer | `blender --version` |

Orca's MCP writes a token to `<datadir>/mcp/server.json`. Do not commit or copy that file.

### 4. Quick test

With SolidWorks open, ask the agent:

> Use the solidworks-agent skill. Run `examples/flange_demo.py` in a new folder, show the checks and the images.

It is a minimal SolidWorks-only exercise, separate from the three examples. The demo builds a flange with holes, equations and material, a pin, the assembly with an interference check, the PDF drawing and the STL/STEP files. The output ends with `ok: tudo gerado em ...`.

## How to ask the agent

Be specific about dimensions, material, machine and what to check:

> Model in SolidWorks a bracket for a 20 × 12 mm sensor, with a Ø 6 pin pivot and 0.4 clearance. Keep the dimensions in global variables, assemble with mates that let the arm rotate and check interference at 0° and 45°. Export STL to a new folder.

> Take the STEP of this KiCad board and make an enclosure with a lid, 2 mm walls, a window for the LED and access to the connector. Check the clearance for a 2 mm board and show me the images.

> Export the Gerbers of this PCB with kicad-cli, import them into FlatCAM and generate isolation with the library's V30 bit. Do not send anything to the machine; show me the toolpath and the validator report.

The skill tells the agent to show the code before running anything arbitrary in SolidWorks and to stop if information is missing. Configure your agent's permissions to require approval; the skill alone blocks nothing.

## Roadmap

| Next step | What is missing |
|---|---|
| **Candle operation (CNC)** | The agent loads the already validated G-code, shows the toolpath and checks the machine state; zeroing, motion and sending stay with the operator present, approved step by step, with a single owner of the serial port. |
| **Resin slicers (SLA/MSLA)** | Orientation, supports, islands, layer thickness, exposure time and resin volume, in a resin slicer with a CLI or API, with the same pattern: generate, check, approve. |
| **Real fabrication of the examples** | Print the coupon and the enclosure, mill the board and record the measurements, so the lessons come from the part and not only from the computer. |
| **Scripted drilling in FlatCAM** | Today generation and export run in two steps in the same window; the goal is a single step. |

## Limits and safety

- **Nothing goes to the machine through the agent.** Printing, milling, zeroing or moving axes requires an operator and a specific authorization.
- **"Tested" means on the computer:** geometry, interference, toolpath. It does not replace printing, measuring and testing.
- **The SolidWorks MCP's `execute_python`** runs any code with your permissions: review the snippet before approving.
- **One agent at a time per application:** the SolidWorks API serves one call at a time, and the CNC serial port has a single owner.
- **Secrets:** tokens (such as Orca's MCP token) and printer credentials stay out of the repository.
- **Generated files:** native models, STL, STEP and G-code stay out of Git; the repository keeps scripts, skills and documentation.

<details>
<summary><b>Known problems and workarounds</b></summary>

| Where | Symptom | Workaround |
|---|---|---|
| SolidWorks, equations | a global variable with "mm" in its value is rejected | write only the number |
| SolidWorks, `AddMate5` | error code 1 looks like a failure | 1 is success (`swAddMateError_NoError`) |
| SolidWorks, selection by point | picks the wrong face | set the front view before selecting |
| SolidWorks, KiCad STEP | comes in as an assembly, not a part | treat it as a subassembly |
| SolidWorks modal dialogs | lock the API | close them before continuing |
| Bambu Studio CLI | exits with an STL or 3MF without a profile; rejects a flattened profile without `inherits` | `bambu_fatiar_3mf.py`: complete profiles pointing to the system profile |
| FlatCAM 8.991 | `isolate` fails without a message | start the script with `new` |
| FlatCAM 8.991 | a second Tcl with `--shellfile=` is refused | pass only the Tcl path to the open window |
| KiCad MCP connector | crashes at start (cannot find `pcbnew`) | use `kicad-cli` |
| SolidWorks MCP, `create_new_part` | `swFileLoadError` | `NewDocument` with the user's default template |
| SolidWorks MCP, `create_sketch` | "Could not select Top Plane" with a Portuguese template | select the 1st `RefPlane` in the tree |
| SolidWorks MCP, `draw_line` + `draw_arc` | endpoints not merged, open profile | `CreateSketchSlot` and check `IsClosed` |
| SolidWorks MCP, `fillet_edges` | a selection made in another call is lost | select and create the feature in the same `execute_python` |
| SolidWorks MCP, `list_features` | lists only the 1st item | walk `FirstFeature` / `GetNextFeature` |

The workarounds are in the "Lições" (lessons) section of each skill. If you fix one in the server, send it to the [original project](https://github.com/alisamsam/solidworks-mcp).

</details>

## More material

In Portuguese: [tested SolidWorks skills (PDF)](docs/habilidades-solidworks.pdf), [architecture and use by other repositories](docs/fabricacao-digital.md), [Orca native CAD and MCP](docs/orca-cad-mcp.md).

## License

MIT (see `LICENSE`). SolidWorks is a trademark of Dassault Systèmes; KiCad, FlatCAM, OrcaSlicer, Bambu Studio and Blender belong to their projects. This repository is not affiliated with them.

## History

<details>
<summary>2026-12-04</summary>

- Initial release: SolidWorks skill and flange demo.
- Expansion to digital fabrication, with three examples made by agents and reviewed by agents of other models.
- Example 3 board redone (26 × 18 mm, straight or 45° traces, polarity on the silkscreen, schematic with wires); the enclosure reads positions from `design.json`; direct 3MF slicing in the Bambu CLI.
- One page per example, bench render and Blender animations; English version.

</details>
