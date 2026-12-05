# Example 2: parametric articulated bracket in SolidWorks

[← Back to the README](../../README.en.md) · [🇧🇷 Português](02-suporte-solidworks.md)

| | |
|---|---|
| **What it is** | Base, arm and pin that rotate and come apart like the real part. The main dimensions live in a single parameter file: change one value and all three parts follow. |
| **Applications** | SolidWorks 2025 (COM API, through the MCP or a script) |
| **Level** | Intermediate |
| **Script** | [`solidworks_suporte_parametrico.py`](../../examples/solidworks_suporte_parametrico.py); alternative without SolidWorks, in Orca's CAD: [`orca_example_support.py`](../../examples/orca_example_support.py) |

> **100% made by AI agents**, operating the applications on the computer; the person only described the request and approved every step. Planning, parts, assembly and variations in SolidWorks: **Codex** and **Claude**. Render, animation and this page: **Claude**. Review: **Codex**, **Antigravity (Gemini)** and **Qwen**.

![Arm rotated 45 degrees](../img/ex2-braco-45.png)

*Figure 1. Arm rotated 45° around the pin; interference 0. SolidWorks' isometric view shows the base plate standing up.*

![Animation: bracket mounted on a wall, with a lamp at the tip of the arm rotating on the pin](../img/ex2-anim.gif)

*Figure 2. Simplified application in Blender: the base mounted on a wall and the arm, with a lamp at the tip, rotating on the pin. Meshes exported from the SolidWorks assembly.*

## How the agent did it

1. Created the three parts, the assembly and the `parametros-compartilhados.txt` file, linked to each part's equations.
2. Linked every sketch dimension to a variable.
3. Assembled with mates that let the arm rotate and the pin slide.
4. Checked volumes and interference at 0° and 45°, changed two parameters and checked again.
5. Exported STL and STEP.

### Parameters

```
"Diametro_Pino" = 6
"Folga_Diametral" = 0.4
"Comprimento_Braco" = 43
"Recuo_Furos_Sensor" = 13
"Diametro_Furo" = "Diametro_Pino" + "Folga_Diametral"
"Posicao_Furos_Sensor" = "Comprimento_Braco" - "Recuo_Furos_Sensor"
```

The names are in Portuguese: pin diameter, diametral clearance, arm length, sensor hole offset, hole diameter and sensor hole position.

In SolidWorks, *Tools › Equations* shows the variables coming from the file (link icon). The link stores the file's absolute path: if you move the folder, redo the link. The update was tested with the command that rereads the external file, not by closing and reopening SolidWorks.

![Arm equations window in SolidWorks](../img/ex2-equacoes.png)

*Figure 3. Arm equations. The global variables (gray, with the link box checked) come from the file; the ones below link each dimension to a variable: `D1@Sketch1` is the arm length, `D1@Sketch2` the pivot hole, `D1/D3@Sketch3` the position of the sensor holes.*

### Mates

The arm is concentric to the pin and free to rotate; there is 1 mm between the arm and the lug; the pin slides along its axis. You can rotate the arm and pull out the pin by dragging with the mouse.

![Pin pulled out of the assembly](../img/ex2-pino-retirado.png)

*Figure 4. Pin slid out along the concentric mate; the arm stays aligned with the hole.*

### Two changes, one value each

| Change in the file | What follows on its own | Check |
|---|---|---|
| `Diametro_Pino` 6 → 8 | pivot holes from Ø 6.4 to Ø 8.4 in the base and the arm | volumes recomputed; interference 0 |
| `Comprimento_Braco` 43 → 58 | sensor holes move toward the tip (y 30 → 45) | arm volume 6,483.48 mm³ |

| Ø 8 pin | 58 mm arm |
|---|---|
| ![Variation with an 8 mm pin](../img/ex2-pino-8.png) | ![Variation with a 58 mm arm](../img/ex2-braco-58.png) |
| *Figure 5. `Diametro_Pino` = 8: the base and arm holes become Ø 8.4 on their own.* | *Figure 6. `Comprimento_Braco` = 58: the arm grows 15 mm and the sensor holes follow.* |

## How to run

With SolidWorks open:

```powershell
python examples/solidworks_suporte_parametrico.py C:\path\new-folder
```

The folder must not exist: the script refuses to overwrite.

## Limits and care

- **No rotation stop:** with the base on the table, the arm tip touches the table at about 20°, and its lower face touches the edge of the base at about 23°. These angles are geometric calculations; interference was checked only at 0° and 45°.
- **Pin without a lock:** it falls out if the part is turned over.
- **Horizontal hole:** comes out oval in FDM. Use a teardrop hole or ream it after printing.
- **Ø 8 pin:** only 0.8 mm of wall is left around the arm hole. For larger pins, enlarge the arm head too.
