# Insulin case

A rugged flip-lid travel case, 166 x 131 x 33 mm closed (hinges and clips included), for four 10 mL insulin vials
(two Lantus, two Humalog), about six individually wrapped 1 mL syringes and a few alcohol pads. The vials lie
flat, so the case is one vial thick. It does not keep insulin cold, and it has not been drop tested.

`src/insulin_case.py` holds the sizes at its top and these models:

| Model | What it is |
|---|---|
| `insulin_case` | The case with its contents, to look at and to open and shut |
| `print_base`, `print_lid`, `print_clip` | The parts as they print: one base, one lid, two clips |
| `pocket_test` | One pocket of each kind, cut from the base: does a vial snap in, stay and tip out? |
| `fit_gauge` | Rings a step under, at and over each pocket's size, and the collar a cap passes |

The vial heights are measured; the rest of a vial (its width, shoulder and cap) is estimated from a photo, so print
`pocket_test` and `fit_gauge` first. The syringe bay is 154 mm long. After changing a size, run
`src/insulin_case.py`, then `src/check_fit.py`, which measures every fit, that no vial can leave its cell, that it
tips out, and the lid's swing.

## Print and assemble

PETG, 0.2 mm layers, four walls, no supports, parts as they lie. The clips bend to open, so print them solid. Four
M3 x 30 screws: one into each hinge from the end of the case nearest it, one into each clip from between the two.
Each turns freely until the last boss, where it cuts its own thread: stop when the lid or the clip still moves.

## Choices

- **A cell for each vial.** Two springs behind its base push its shoulder into a collar, half in the base and half
  in the lid. They take up a height that is off by 1.5 mm, and give when the vial is tipped out. Past the collar
  each cap has its own walls, so no two can touch.
- **All vials flat**, rather than standing: a standing Humalog alone makes the case twice as thick.
- **Rows that run opposite ways**: a wide pocket always sits beside a narrow one, which saves 3.5 mm of depth.
- **Armor where a fall lands**: 3 mm walls, doubled round the joint, at the corners and in ribs. The ribs beside
  each clip stand nearly as far out as it does.
- **Separate clips**, rather than printed with the lid: printed on their sides they bend along their layers, not
  across them, and can be replaced. Each hook pulls in line with its screw, so a pull on the lid does not open it.
