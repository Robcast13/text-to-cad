# Rugged vial case

A low, ribbed case for 4x 10 ml and 10x 3 ml vials standing up, one 30 ml vial lying down, about 20
alcohol pads on their long edge and a 150 x 72 mm lane for sealed syringe packages (10 at the full
30 x 12 mm; they nest closer). Outside: 201 x 165 x 61 mm over the ribs, hinges and latches. It needs six
M3 x 30 mm socket cap screws and a 2 mm foam sheet.

Every hole goes down to the floor. A raised block in the lid reaches down to the 3 ml and 30 ml vials.

The look follows the "Peptide Case" by MFP on MakerWorld (model 3366148); the geometry is drawn from
scratch and none of its files are used.

`cad run src/rugged_case.py` builds it; `cad run src/checks.py` runs every fit and motion check.
Every dimension is in the block at the top of `src/rugged_case.py`.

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
2. Pivots: put a latch between each lower pair of front ears, hook up and finger lip outward, and drive a
   screw in from the outer end.
3. Catches: drive a screw through each upper pair of front ears.
4. Stop when each head touches the bottom of its pocket. More torque only strips the plastic.
5. Stick 2 mm foam inside the lid: one piece on the raised block, one over the 10 ml vials (52 x 48 mm)
   and one over the pads (28 x 57 mm). The syringes need none.

Lay the 30 ml vial with its cap towards the front: the bay under it is for your fingers.
Close: swing both latches up until they click. Open: hook a fingertip into the hollow behind the latch's top lip and pull outward.

## If a fit is off

| What you feel | Change |
|---|---|
| 10 ml or 30 ml vial fits hole 1 or 3 of `test_pockets` best | take 0.6 off or add 0.6 to `V10_D` or `V30_D` |
| Latch too stiff to close, or lid not pulled tight | `PRELOAD` (0.2), 0.05 at a time |
| Finger hollow too small or too deep | `GRIP_R` (7) |
| Latch closes but pops open too easily | `CAM_BUMP` (0.2) up |
| Screw will not bite, or is very hard to drive | `THREAD_D` (2.8) down or up by 0.1 |
| Hinge or latch rubs at its sides | `SIDE_GAP` (0.3) |
| Lid tongue binds in its groove | `TONGUE_GAP` (0.3) |
| 3 ml vials rattle, or hold the lid up | `V3_H` (37, with a cap on) down or up |
| Other foam | `FOAM_T` (2.0) |
