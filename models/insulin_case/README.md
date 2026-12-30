# Insulin case

A flip-lid travel case, 158.8 x 122.8 x 31 mm closed (hinge and clip included), for four 10 mL insulin vials
(two Lantus, two Humalog), about six individually wrapped 1 mL syringes and a few alcohol pads. The vials lie
flat, so the case is one vial thick. It does not keep insulin cold.

`src/insulin_case.py` holds the sizes at its top and these models:

| Model | What it is |
|---|---|
| `insulin_case` | The case with its contents, to look at and to open and shut |
| `print_plate` | Base, lid and clip on one 256 x 256 mm bed |
| `print_base`, `print_lid`, `print_clip` | The same parts, one each |
| `fit_gauge` | Rings a step under, at and over each pocket's size, and the notch a cap passes |

The vial heights are measured; their diameters are estimates from a photo, so print `fit_gauge` first. A vial
should drop through its ring freely with little play. The syringe bay is 154 mm long. After changing a size,
run `src/insulin_case.py`, then `src/check_fit.py`, which measures every fit and the lid's swing.

## Print and assemble

PETG, 0.2 mm layers, four walls, no supports, parts as they lie on the plate. The clip bends to open, so print it
solid. The pins are three 27 mm lengths of 1.75 mm filament, straightened: one into each hinge from the end of
the case nearest it, one through the clip from the left. Each is loose until the last boss, where it presses in.

## Choices

- **All vials flat**, rather than standing: a standing Humalog alone makes the case twice as thick.
- **Rows that run opposite ways**: a wide pocket always sits beside a narrow one, which saves 3.5 mm of depth.
- **A separate clip**, rather than one printed with the lid: printed on its side it bends along its layers, not
  across them, and it can be replaced.
