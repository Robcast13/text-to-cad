# Bronco console tray

A one-piece tray that hangs in the centre console of a 2025-26 Ford Bronco, 4-door automatic (not
the Sport, the 2-door, the manual or a 2021-24): one open bin in black PETG, half as deep as the
console, a white bucking horse set flush in its floor. It slides on the console's own side shelves:
forward, it still leaves a plug in the USB-C ports its room; back, it opens the way to them.

| Script | Makes |
| --- | --- |
| `src/tray.py` | the tray, and a fit check: its rails, top edge and corners at full depth, thin |
| `src/console.py` | the console as estimated, with plugs in its ports and the tray at both ends |
| `src/check_fit.py` | the checks of the tray against that console; exits 1 on a miss |
| `src/exports.py` | `3MF/bronco_console_tray.3mf` (two filaments), `3MF/bronco_fit_check.3mf`, `STEP/` |

## Where the console's numbers come from

Nobody publishes the opening. The side shelves and the width between the walls are read from
photographs of a first fit check in a 2025 4-door: its known size scales them, to about 1 mm, and
its 174 mm body went in with almost no play. The rest are estimates. **Print the fit check first.**
They come from:

- that fit check: 174 mm between the walls, about 181 mm between the raised strips outside the
  shelves, the shelves about 2 mm below those strips and the front rim about 2 mm above them. Its
  rails, 186.5 mm wide and 4.6 mm thick, rode on the strips and made the lid hard to close;
- a tray sold for this console, 199.9 x 186.9 x 49 mm by its listing. Its photograph, corrected for
  perspective, gives 1.06 to 1.09 for length over width, where the listing's numbers give 1.07;
- photographs of a safe sold for it, whose sizes are published: lid 4.8 x 5.9 in, interior 6.88 x
  7.757 x 4.4 in. Scaled by the lid, three of them give the safe's plate 175 x 197 mm: the published
  interior, 78 mm below the rim. So the bin is wider there than at the rim, and shorter: the USB
  panel and the rear wall both lean in;
- the safe standing on the bin's floor: 78 mm above it and 112 mm inside make about 195 mm of depth;
- the photographs agree within 3 to 5 mm on the narrower rear and the ports.

| Constant | Estimate | If the fit check says otherwise |
| --- | --- | --- |
| `OPENING_WIDTH` | 174 | it binds or rattles from side to side |
| `SHELF_WIDTH`, `SHELF_DEPTH` | 180.8, 4.1 | the rails ride on the strips, or the lid touches them (`LID_GAP`) |
| `SHELF_SPAN`, `TRAVEL` | 14 to 141, 28 | it stops too soon, or reaches a plug |
| `POCKET_WIDTH`, `POCKET_LENGTH`, `LEAN` | 136, 13, 12 | its rear corners touch, at the top or lower down |

## Printing

Floor down, 0.2 mm layers, 4 walls, 100% infill (sparse infill under the horse leaves the white
thin), supports on for the rails: PLA as their interface, with no gap, leaves the faces that slide
smooth. The fit check prints rim down without supports. PLA bonds poorly to PETG, so the horse sits
on a wider key buried under 1 mm of black: it is held by its shape.

Both files open in the middle of a Bambu X2D's plate, PETG on the main nozzle and PLA on the auxiliary.
The prime tower goes in front of or behind the tray, not in the 20 mm the auxiliary nozzle misses.
