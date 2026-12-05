# Example 1: fit coupon in OrcaSlicer

[← Back to the README](../../README.en.md) · [🇧🇷 Português](01-cupom-orca.md)

| | |
|---|---|
| **What it is** | A 60 × 24 × 3 mm plate with three holes and three Ø 6 mm pins, with clearances of 0.2, 0.4 and 0.6 mm. Once printed, it shows which fit your printer delivers. |
| **Applications** | OrcaSlicer nightly (Design tab, with MCP), Bambu Studio (CLI), Blender (render) |
| **Level** | Simple |
| **Main scripts** | [`orca_coupon.py`](../../examples/orca_coupon.py), [`orca_complete_coupon.py`](../../examples/orca_complete_coupon.py) |
| **Support** | [`orca_mcp_client.py`](../../examples/orca_mcp_client.py) (MCP client), [`compare_bambu.py`](../../examples/compare_bambu.py) (check in Bambu), [`render_models.py`](../../examples/render_models.py) (render) |

> **100% made by AI agents**, operating the applications on the computer; the person only described the request and approved every step. Planning, modeling in Orca and slicing: **Codex**. Render, animation and this page: **Claude**. Review: **Codex**, **Antigravity (Gemini)** and **Qwen**.

![Coupon rendered in Blender](../img/ex1-cupom-render.png)

*Figure 1. Finished coupon, rendered in Blender from the STL: the plate with the three holes and the 1, 2 and 3 marks for each clearance, and the three pins beside it.*

![Animation: the 0.2 and 0.4 mm pins jam (red X) and the 0.6 mm pin goes in (green check)](../img/ex1-anim.gif)

*Figure 2. Blender animation with the coupon meshes: the result the test looks for. Which pin really fits is only known by printing.*

## How the agent did it

The agent modeled the coupon in the CAD built into OrcaSlicer nightly (Design tab), with no other CAD application. It talks to Orca through Orca's own native MCP, on a separate data folder, through a closed list of commands (`orca_mcp_client.py`). The client has no printer command.

1. **Plate:** `solid_extrude` of a 60 × 24 mm rectangle, 3 mm high.
2. **Holes:** three through `solid_hole`s of Ø 6.2, 6.4 and 6.6 mm, 18 mm apart. Clearances are diametral.
3. **Pins:** three sketches with one Ø 6 mm circle each (`sketch_create`, `sketch_draw`), extruded 8 mm as separate bodies.
4. **Check:** `body_mass_properties` returns the volume of the drilled plate, 4,030.28 mm³, equal to the hand calculation (60 × 24 × 3 minus the three holes).
5. **Proof that it is parametric:** `feature_edit` changes the thickness to 4 mm (the volume goes to 5,373.71 mm³, exactly 4/3) and back to 3 mm.
6. **Marks:** on a plane at 2.4 mm, three shallow cuts mark 1, 2 and 3 lines beside each hole. The volume drops 5.76 mm³, as predicted.
7. **Output:** STEP exported, bodies sent to the plate, project saved as 3MF.

![Coupon in OrcaSlicer's Design tab](../img/ex1-cupom-design.png)

*Figure 3. Coupon in OrcaSlicer's Design tab, created by the MCP commands: plate with the three holes and the three pins, each body in a color.*

## Slicing

Bambu Lab A1, 0.4 mm nozzle, PLA, 0.2 mm layer. The agent sliced in Orca and checked again in Bambu Studio, through the CLI, from Orca's 3MF.

![Coupon sliced in OrcaSlicer](../img/ex1-cupom-fatiado.png)

*Figure 4. Coupon sliced in OrcaSlicer: estimate by line type and total (4.08 g, 17 min); 40 layers of 0.2 mm up to 8 mm high.*

## How to run

Open Orca nightly with `--mcp-port 13629` and `--datadir <data-folder>`, on an empty project. The scripts' `--profile` is that same data folder: it is where Orca writes the MCP token. Then:

```powershell
python examples/orca_coupon.py --profile <data-folder> --output C:\path\coupon
python examples/orca_complete_coupon.py --profile <data-folder> --output C:\path\coupon
```

The first script refuses to run if Design is not empty: it never discards or closes anyone's work.

To check in Bambu Studio and render (optional):

```powershell
python examples/compare_bambu.py --executable "C:\Program Files\Bambu Studio\bambu-studio.exe" --input <3MF saved by Orca> --output C:\path\bambu
blender --background --python examples/render_models.py -- --output C:\path\render <coupon STL>
```

## Limits and care

- **The figures and the animation come from the computer:** the coupon has not been printed yet.
- **After printing:** measure which pin fits snugly, loosely or not at all, and write the chosen clearance in the "Adapte à sua oficina" section of the [SolidWorks skill](../../skill/solidworks-agent/SKILL.md). The next models use that value.
