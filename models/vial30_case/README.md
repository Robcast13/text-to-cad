# 30 ml vial case

A compact, ribbed case for ten 30 ml vials standing in two rows of five, with a box for loose
desiccant beads that snaps into the lid and pulls out by hand. Outside: 161 x 97 x 76 mm over the ribs, hinges and latches.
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
| `tray_cover` | 1 | wide face down | PETG |
| `lid_print` | 1 | top face down | PETG |

0.4 mm nozzle, 0.2 mm layers, 4 walls, 15% gyroid infill, no supports.

## Desiccant tray

A closed box for loose silica gel beads, about 20 cm3 (roughly 15 g). To fill it, slide the cover out
at the end with the prongs, pour beads in level with the ledge, slots down, and slide the cover back until it
clicks. Press the tray into the lid, slots facing the vials, until it clicks; in the lid the cover cannot open.
To take it out, hook a fingertip into the notch at either end and pull.

The slots are 1 mm wide, for beads of 1.5 mm and up. Sieve out dust and broken bits first.
Stick one foam strip along each side of the slots: they hold the vials down. Vials from 60 to 61.5 mm tall,
cap on, are held. The case is not airtight, so change or dry the beads now and then.

## If a fit is off

| What you feel | Change |
|---|---|
| Tray too hard to pull out, or falls out | `SNAP` (0.4) down or up by 0.1 |
| Tray cover too stiff, or slides open by itself | `CLICK` (0.25) down or up by 0.1 |
| Tray cover binds in its groove | `COVER_GAP` (0.2) up by 0.05 |
| Beads fall through the slots | `VENT_W` (1.0) |
| Tray binds in the lid | `TRAY_GAP` (0.3) |
| Vials loose or tight | `POCKET_CLEAR` (0.6) |
| Vials rattle, or hold the lid up | `V30_H` (60.5), the height with the cap on |
