# Bronco console tray

A one-piece tray that hangs in the centre console of a 2025-26 Ford Bronco, 4-door automatic (not
the Sport, the 2-door, the manual or a 2021-24): one open bin in black PETG, a white bucking horse
set flush in the floor.

| Script | Makes |
| --- | --- |
| `src/tray.py` | the tray, and a fit check: its top edge as a ring, and its side view as a card |
| `src/console.py` | the console as estimated, for checks and pictures |
| `src/check_fit.py` | the checks of the tray against that console; exits 1 on a miss |
| `src/exports.py` | `3MF/bronco_console_tray.3mf` (two filaments), `3MF/bronco_fit_check.3mf`, `STEP/` |

## Where the console's numbers come from

Nobody publishes the opening, so nothing here was measured on a vehicle. **Print the fit check
first.** The constants at the top of `src/tray.py` are estimates from:

- a tray sold for this console, 199.9 x 186.9 x 49 mm by its listing. Its photograph, corrected for
  perspective, gives 1.06 to 1.09 for length over width, where the listing's numbers give 1.07;
- photographs of a safe sold for it, whose lid opening is published (4.8 x 5.9 in). Scaled by the
  tray's width, they give that opening back to about 3%, 78 mm down;
- both photographs agree within 3 to 5 mm on the side shelves, the narrower rear and the latch.

| Constant | Estimate | If the ring says otherwise |
| --- | --- | --- |
| `OPENING_WIDTH`, `OPENING_LENGTH` | 180, 192 | ring binds or slides: change by the gap |
| `SHELF_WIDTH`, `SHELF_DEPTH`, `SHELF_SPAN` | 188, 5, 14 to 141 | rails miss the shelves, or stand above the rim |
| `POCKET_WIDTH`, `POCKET_LENGTH` | 136, 13 | the ring's rear corners touch |
| `PANEL_TOP` | 32 | the card touches the USB panel |

## Printing

Floor down, 0.2 mm layers, 4 walls, 100% infill (sparse infill under the horse leaves the white
thin), supports on for the rails and tabs. PLA bonds poorly to PETG, so the horse sits on a wider key
buried under 1 mm of black: it is held by its shape.
