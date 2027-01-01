# 30 ml vial case

A compact, ribbed case for ten 30 ml vials standing in two rows of five, with a desiccant tray that
snaps into the lid and pulls out by hand. Outside: 161 x 97 x 76 mm over the ribs, hinges and latches.
It needs six M3 x 30 mm socket cap screws and two 116 x 12 mm strips of soft 3 mm foam.

Standing takes less room than lying: about 495 cm3 inside against 510 for two layers of five, and
every vial can be reached. Shell, hinges and latches are those of [rugged_case](../rugged_case/README.md),
with the same assembly.

`cad run src/vial30_case.py` builds it; `uv run python checks.py` in `src/` runs every fit and motion check.

## Print

| File | Quantity | Orientation | Filament |
|---|---|---|---|
| `base` | 1 | open side up | PETG |
| `latch` | 2 | on its side, as exported | PETG, 100% infill |
| `tray` | 1 | floor down | PETG, so the snap tabs flex |
| `lid_print` | 1 | top face down | PETG |

0.4 mm nozzle, 0.2 mm layers, 4 walls, 15% gyroid infill, no supports.

## Desiccant tray

It holds flat packets up to 6.5 mm thick over 100 x 50 mm. Lay them in, then press the tray into the lid, slots
facing the vials, until it clicks. To take it out, hook a fingertip into the notch at either end and pull.
Stick one foam strip along each side of the slots: they hold the vials down. Vials from 60 to 61.5 mm tall, cap on, are
held. The case is not airtight, so change or dry the packets now and then.

## If a fit is off

| What you feel | Change |
|---|---|
| Tray too hard to pull out, or falls out | `SNAP` (0.4) down or up by 0.1 |
| Tray binds in the lid | `TRAY_GAP` (0.3) |
| Vials loose or tight | `POCKET_CLEAR` (0.6) |
| Vials rattle, or hold the lid up | `V30_H` (60.5), the height with the cap on |
