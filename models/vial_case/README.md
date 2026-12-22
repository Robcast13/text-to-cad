# Vial case

A hinged case for 8x 3 ml, 3x 10 ml and 1x 30 ml vials standing upright, about 20 alcohol pads on
edge and 16 sealed syringe packages on edge. Outside: 155.8 x 157.4 x 69 mm, 183.2 mm deep over the
hinges and latches. It needs six M3 x 30 mm socket cap screws and a 2 mm foam sheet, nothing else.

`cad run src/vial_case.py` builds it; `cad run src/checks.py` runs every fit and motion check.
Every dimension is in the block at the top of `src/vial_case.py`.

## Print

| File | Quantity | Orientation |
|---|---|---|
| `test_base`, `test_lid`, `test_pockets`, `latch` | 1 each, **first** | as exported |
| `base` | 1 | open side up |
| `lid_print` | 1 | top face down (already turned) |
| `latch` | 2 | on its side (already turned), so no layer line runs across the hook |

PETG, 0.4 mm nozzle, 0.2 mm layers, 4 walls, 15% gyroid infill (latches 100%), no supports.

## Assemble

1. Hinges: hold the lid on the base and drive one screw into each from the outer end, the one with
   the wide head pocket. The narrow hole at the other end is where the screw cuts its thread.
2. Pivots: put a latch between each lower pair of front ears, hook up and tab outward, and drive a
   screw in from the outer end.
3. Catches: drive a screw through each upper pair of front ears.
4. Stop when each head touches the bottom of its pocket. More torque only strips the plastic.
5. Cut the foam to 150 x 151 mm and stick it inside the lid.

Close: swing both latches up until they click. Open: push the tab outward with a thumb.

## If a fit is off

| What you feel | Change |
|---|---|
| Vials tight or loose in the pockets | `POCKET_CLEAR` (0.6) |
| Latch too stiff to close, or lid not pulled tight | `PRELOAD` (0.3), 0.1 at a time |
| Latch closes but pops open too easily | `CAM_BUMP` (0.2) up |
| Screw will not bite, or is very hard to drive | `THREAD_D` (2.8) down or up by 0.1 |
| Hinge or latch rubs at its sides | `SIDE_GAP` (0.3) |
| Lid lip binds on the base | `LIP_GAP` (0.3) |
| Other foam | `FOAM_T` (2.0) |

A larger vial also needs its centre moved in `POS3`, `POS10` or `POS30`; the wall check says if one is too thin.
