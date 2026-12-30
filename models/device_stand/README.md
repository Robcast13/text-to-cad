# device_stand

A 3D-printed stand that clamps to the front edge of a monitor shelf and holds a cased iPad mini 6 in
landscape, or a cased iPhone 18 Pro Max upright with its USB-C cord coming up through the ledge.

| Script | Models |
| --- | --- |
| `src/device_stand.py` | `device_stand` and `device_stand_iphone` (in place, with a mock shelf and device); `stand_print`, `nut_print`, `thumbscrew_print` (as each prints), `print_plate` (all three on one plate) |
| `checks/fit.py` | the fits, measured on the stand's solid; exits 1 on a miss |
| `checks/layers.py` | what a printer would lay in mid-air, layer by layer, in an exported 3MF; exits 1 on a miss |

```bash
cad run src/device_stand.py
cad run checks/fit.py
cad model export <print_plate id> 3MF/print_plate.3mf --tolerance 0.02
cad run checks/layers.py 3MF/print_plate.3mf
```

## What it is built on

- Taped, read from photos: board 15 mm, bar 19 x 19 mm set back 22 mm, iPad in its case 14 mm thick.
- Given: the case's lowest edge 4 in (101.6 mm) below the shelf's top; iPhone in its case about 1/2 in.
- Assumed: bolt heads 3 mm below the bar, the cased iPhone 83 x 169 mm, a USB-C plug body up to
  12.5 x 6.5 mm.

## Choices

- One solid, clamp and backrest, at a fixed 15 degrees: it moves least when the screen is tapped. A
  tilting hinge was the alternative.
- It prints on its end: every layer is the whole side profile, so a load bends the layers and does not
  peel them. The arm, the jaw and the charging hole slope at 45 degrees to print without support. The
  lip above the hole slopes along its height as well: `cad model dfm` passed it square, and Bambu
  Studio found the strip in mid-air.
- The thread is in a separate nut, dropped into the jaw from above, so nut and screw both print with the
  thread upright. Tightening pulls the nut onto the pocket's floor.

## The four that print lying down

`stand_print` failed twice on the owner's printer in the first layers: it is 148 mm tall on 1500 mm2 of
thin outline. `src/flat_stands.py` holds the same devices at the same height with parts that print low,
on broad feet, with no overhang.

| Model | Parts | Tallest as printed |
| --- | --- | --- |
| `hooks` | two brackets that slip over the board, a wedge locks each | 26 mm |
| `cradle` | a 150 mm wide tray hung on one wedged bracket | 37 mm |
| `panel` | the cradle as a ribbed sheet with a curled lip, on a blue arm; `panel_alone` shows it empty | 39 mm |
| `clamps` | two brackets with the thumbscrew and nut above | 42 mm (the screw) |

- `checks/flat_fit.py` measures each in place, with either device; name one to run it alone.
- The wedge takes a board 13 to 16.1 mm thick. The hooks, the cradle and the panel grip the board in front of the bar.
- Keep a clamp's screw off the bar's bolt heads.
- `checks/slice.py` writes a Bambu Studio project of each for an X2D and PETG, two plates, sliced by
  Bambu Studio's own command line. Its docstring says how; the choices of setting are at its top.
- None of the four has been printed yet.
