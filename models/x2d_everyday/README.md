# x2d_everyday

One hundred useful things for a Bambu Lab X2D: upgrades for the printer itself, the desk, drawers, the
kitchen, the bathroom, plants, the garage, the car. Each becomes a Bambu Studio project with its settings
inside, laid out on the plate where both nozzles reach (x from 20.5 mm), low, flat and, but for three, without support.

18 of them use the auxiliary nozzle: 15 lay a second colour of PLA into the first, and 3 print in PETG on a
support whose top layers are PLA, which lets go of PETG by hand.

## Make the files

`python src/fonts.py` first fetches the lettering of the style samples.

Needs Python 3.11 or later with `build123d`, `trimesh`, `shapely`, `manifold3d` and `bpy`, and Bambu Studio 2.9 or later.

```
python src/pictures.py --out OUT          # OUT/pictures: each model as it is used
python src/make.py --out OUT              # OUT/3mf: the projects, sliced once by Bambu Studio to prove them
python checks/layers.py OUT/stl           # nothing hangs in mid-air, no lettering outside its part
python checks/fits.py                     # parts that go together do not collide
```

Each takes model numbers to work on a few. `cad run src/desk.py` opens a group in the viewer. Nothing these
write is committed.

## Where things are

- `src/lib/catalog.py`: what a model is, and `@item`, which gives it its number, words and recipe.
- `src/lib/shapes.py`: the shared shapes, clearances (0.3 mm for parts that slide, 0.15 mm for a push fit) and printed threads.
- `src/lib/form.py`: sculpted shapes as meshes: skins with reeds, slats or quilting, bevels, lettering.
- `src/make.py`: the recipes (Bambu's X2D presets and what changes in them) and the slicing.
- One script a group, below.

## The models

- **Printer & filament** (`src/printer.py`): 1 purge catch bin; 2 build plate rack; 3 print-side tool caddy; 4 hex key stand; 5 in-spool desiccant can; 6 desiccant pods; 7 filament end clips, set of 12; 8 filament swatch cards; 9 spool material tags (two colours); 10 fit gauge; 11 dry box tube port, set of 4; 12 PTFE tube clips, set of 8; 13 benchtop spool stand; 14 linking spool cradles; 15 sorting tray with spout; 16 spare parts case; 17 print lifter wedges; 18 stick-on tool holster.
- **Desk & tech** (`src/desk.py`): 19 phone dock with cable tunnel; 20 tablet dock; 21 flat-pack tablet and cookbook stand; 22 vertical laptop dock; 23 clamp-on headphone hook; 24 under-desk headphone hook; 25 stick-on cable clips, set of 10; 26 five-cord desk bar; 27 under-desk cable tray; 28 cord name tags (two colours); 29 cord winders, set of 4; 30 honeycomb pen cup; 31 forever calendar (two colours); 32 USB and memory card stand; 33 under-desk drawer; 34 magSafe bedside dock; 35 on a call / Come on in sign (two colours); 36 two-colour desk ruler (two colours).
- **Drawer system** (`src/drawers.py`): 37 drawer grid, 5 x 5; 38 desktop tray base, 4 x 2; 39 small bins, set of 6; 40 label bins, set of 4; 41 four-way bin; 42 long pen tray; 43 AA battery block; 44 AAA battery block; 45 screwdriver bit block; 46 six-way sorting tray; 47 precision tool block; 48 deep bins, set of 2.
- **Kitchen** (`src/kitchen.py`): 49 slide-on bag clips, set of 3; 50 grocery bag handles, pair; 51 bottle and jug opener; 52 draining sponge holder; 53 clean or dirty dishwasher sign (two colours); 54 kitchen conversion card (two colours); 55 safe cooking temperatures card (two colours); 56 tray and cutting board rack; 57 flat-pack spice steps; 58 tea and packet organizer; 59 nesting funnels, set of 3; 60 coasters with caddy.
- **Bath & laundry** (`src/bath.py`): 61 toothbrush and paste caddy; 62 tube squeezers, pair; 63 draining soap dish (PLA support); 64 stick-on razor and loofah hooks, pair; 65 twist-lid travel jars, set of 3; 66 weekly pill box (two colours); 67 over-the-door hooks, pair; 68 hanger cascade links, set of 6; 69 footed catch-all bowl (PLA support).
- **Home & plants** (`src/home.py`): 70 key and leash rail; 71 strong wall hooks, pair; 72 remote and glasses holder; 73 door wedges, pair; 74 small bottle and vial tray; 75 self-watering planter; 76 herb markers, set of 8 (two colours); 77 seed starter tray; 78 key tags, set of 8 (two colours); 79 pet fed tracker (two colours); 80 drawer knobs, set of 4 (PLA support); 81 small wall shelf; 82 mini parts cabinet; 83 hanging bin labels, set of 8 (two colours).
- **Garage & tools** (`src/garage.py`): 84 pegboard hooks, set of 9; 85 pegboard parts bin; 86 screwdriver and plier rack; 87 drill bit index, 1 to 10 mm; 88 straight-hole drill guide; 89 screw and bolt gauge (two colours); 90 sanding block with wedges; 91 finger-saver nail holders, pair; 92 clamping squares, set of 4; 93 hose and extension cord hanger.
- **Car, travel & pets** (`src/travel.py`): 94 headrest hooks, pair; 95 sun visor clip; 96 cup holder organizer; 97 screw-lid AirTag fobs, pair; 98 luggage tags, set of 4 (two colours); 99 carabiners and S-hooks; 100 dog bag dispenser.

## Style samples (draft)

`src/samples.py` holds six models that settle the look of the next hundred, one for each room: 102 printer care
dial (workshop), 123 case for one 1 ml syringe (apothecary), 148 cold travel case (field), 152 turntable cable
reel (retro), 175 tufted basket (pebble), 183 slatted lantern lamp (slat). An item names its own spools, and
which nozzle feeds each, with `spools=`.

## Limits

- The projects slice clean in Bambu Studio 2.9.2; none has been printed yet. Print 10, the fit gauge, first.
- Wall, door and car hooks state a load reckoned from their section, not tested.
- Printed plastic keeps residue between its layers: nothing here holds bare food for long.
