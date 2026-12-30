# x2d_everyday

Two hundred useful things for a Bambu Lab X2D: upgrades and care for the printer itself, the desk, drawers,
the kitchen, the bathroom, storage, games, plants, the garage, the car. The first hundred are plain and
practical; the second hundred are designed, one look to a room. Each becomes a Bambu Studio project with its
settings inside, laid out on the plate where both nozzles reach (x from 20.5 mm), low, flat and, but for three,
without support.

## The spools

Everything prints in four colours of PETG from the main nozzle (black, dark grey, clear, blue) and white PLA
from the auxiliary one. A plate holds one colour of PETG, so the main spool changes only between plates.
PETG and PLA do not stick to each other: white lettering is keyed into the PETG around it (`form.lock`), and
larger white parts have a plate of their own. 67 of the models use both nozzles. 3 (63, 69, 80) use the PLA under
their supports, where it lets go of PETG by hand.

## Make the files

Needs Python 3.11 or later with `build123d`, `trimesh`, `shapely`, `manifold3d` and `bpy`, and Bambu Studio 2.9 or later.
Run `python src/fonts.py` once: it fetches the lettering of the second hundred.

```
python src/pictures.py --out OUT          # OUT/pictures: each model as it is used
python src/make.py --out OUT              # OUT/3mf: the projects, sliced once by Bambu Studio to prove them
python checks/layers.py OUT/stl           # nothing hangs in mid-air, no lettering outside its part
python checks/fits.py                     # parts that go together do not collide
```

Each takes model numbers to work on a few. `cad run src/desk.py` opens a group of the first hundred in the
viewer. Nothing these write is committed.

## Where things are

- `src/lib/catalog.py`: what a model is, the spools, and `@item`, which gives a model its number, words, colour and recipe.
- `src/lib/shapes.py`: the shapes of the first hundred, clearances (0.3 mm for parts that slide, 0.15 mm for a push fit) and printed threads.
- `src/lib/form.py`, `src/lib/kit.py`: sculpted shapes as meshes for the second hundred: skins with reeds, slats or
  quilting, bevels, lettering, contours and the small parts several models share.
- `src/make.py`: the recipes (Bambu's X2D presets and what changes in them) and the slicing.
- One script a group, below.

## The first hundred

- **Printer & filament** (`src/printer.py`): 1 purge catch bin; 2 build plate rack; 3 print-side tool caddy; 4 hex key stand; 5 in-spool desiccant can; 6 desiccant pods; 7 filament end clips, set of 12; 8 filament swatch cards; 9 spool material tags; 10 fit gauge; 11 dry box tube port, set of 4; 12 PTFE tube clips, set of 8; 13 benchtop spool stand; 14 linking spool cradles; 15 sorting tray with spout; 16 spare parts case; 17 print lifter wedges; 18 stick-on tool holster.
- **Desk & tech** (`src/desk.py`): 19 phone dock with cable tunnel; 20 tablet dock; 21 flat-pack tablet and cookbook stand; 22 vertical laptop dock; 23 clamp-on headphone hook; 24 under-desk headphone hook; 25 stick-on cable clips, set of 10; 26 five-cord desk bar; 27 under-desk cable tray; 28 cord name tags; 29 cord winders, set of 4; 30 honeycomb pen cup; 31 forever calendar; 32 USB and memory card stand; 33 under-desk drawer; 34 MagSafe bedside dock; 35 on a call / Come on in sign; 36 two-colour desk ruler.
- **Drawer system** (`src/drawers.py`): 37 drawer grid, 5 x 5; 38 desktop tray base, 4 x 2; 39 small bins, set of 6; 40 label bins, set of 4; 41 four-way bin; 42 long pen tray; 43 AA battery block; 44 AAA battery block; 45 screwdriver bit block; 46 six-way sorting tray; 47 precision tool block; 48 deep bins, set of 2.
- **Kitchen** (`src/kitchen.py`): 49 slide-on bag clips, set of 3; 50 grocery bag handles, pair; 51 bottle and jug opener; 52 draining sponge holder; 53 clean or dirty dishwasher sign; 54 kitchen conversion card; 55 safe cooking temperatures card; 56 tray and cutting board rack; 57 flat-pack spice steps; 58 tea and packet organizer; 59 nesting funnels, set of 3; 60 coasters with caddy.
- **Bath & laundry** (`src/bath.py`): 61 toothbrush and paste caddy; 62 tube squeezers, pair; 63 draining soap dish; 64 stick-on razor and loofah hooks, pair; 65 twist-lid travel jars, set of 3; 66 weekly pill box; 67 over-the-door hooks, pair; 68 hanger cascade links, set of 6; 69 footed catch-all bowl.
- **Home & plants** (`src/home.py`): 70 key and leash rail; 71 strong wall hooks, pair; 72 remote and glasses holder; 73 door wedges, pair; 74 small bottle and vial tray; 75 self-watering planter; 76 herb markers, set of 8; 77 seed starter tray; 78 key tags, set of 8; 79 pet fed tracker; 80 drawer knobs, set of 4; 81 small wall shelf; 82 mini parts cabinet; 83 hanging bin labels, set of 8.
- **Garage & tools** (`src/garage.py`): 84 pegboard hooks, set of 9; 85 pegboard parts bin; 86 screwdriver and plier rack; 87 drill bit index, 1 to 10 mm; 88 straight-hole drill guide; 89 screw and bolt gauge; 90 sanding block with wedges; 91 finger-saver nail holders, pair; 92 clamping squares, set of 4; 93 hose and extension cord hanger.
- **Car, travel & pets** (`src/travel.py`): 94 headrest hooks, pair; 95 sun visor clip; 96 cup holder organizer; 97 screw-lid AirTag fobs, pair; 98 luggage tags, set of 4; 99 carabiners and S-hooks; 100 dog bag dispenser.

## The second hundred

- **Printer care** (`src/samples.py`, `src/care.py`): 101 style sampler; 102 printer care dial; 103 oil and grease dock; 104 rod and screw care wands; 105 square-cut tube jig; 106 tube-end finishing handle; 107 two-plate drying rack; 108 wet-plate handle; 109 hotend dock; 110 spool core weight; 111 purge scrap press; 112 cardboard spool rims; 113 filament splice jig; 114 camera lens wand; 115 plate scraper with sheath; 116 desiccant drum; 117 empty-spool drawers; 118 swatch library; 119 service tray; 120 what's-loaded board.
- **Vials and syringes** (`src/samples.py`, `src/vials.py`): 121 flat case for six 1 ml syringes; 122 two-deck case for six 1 ml syringes; 123 dark fridge box; 124 date dial stands; 125 alcohol pad dispenser; 126 cold travel case.
- **Shelves and storage** (`src/store.py`): 127 hollow book; 128 reeded jar; 129 stacking drawers; 130 small bottle carousel; 131 locking keepsake box; 132 stock board; 133 battery chute; 134 coin roll towers; 135 slim card wallet.
- **Games and gifts** (`src/play.py`): 136 tic-tac-toe box; 137 score dials, pair; 138 tangram tray; 139 three spinning tops and a dish; 140 dominoes in a box; 141 jointed koi; 142 can mug handles, pair.
- **Decor and reading** (`src/decor.py`): 143 slatted sunburst clock; 144 arched photo frame; 145 now-playing record stand; 146 book saddle; 147 page rings, set of three; 148 cuttings bar.
- **Desk and tech** (`src/tech.py`): 149 weighted tape dispenser; 150 flat-pack laptop riser; 151 arch headphone stand; 152 push-button cable winder; 153 geared phone stand; 154 watch and earbud stand; 155 radio catch-all; 156 power strip cover; 157 controller stand; 158 stepped pen block; 159 letter and bill sorter; 160 cable pebbles; 161 gear clicker; 162 focus dial; 201 round cable winder for a 6 ft cable.
- **Kitchen** (`src/cook.py`): 163 wave bag clips; 164 paper towel stand; 165 leaf drying rack; 166 fruit fly trap; 167 one-at-a-time toothpick holder; 168 coffee pod tower; 169 lid and board stand; 170 sunburst napkin holder; 171 woven fruit bowl; 172 reeded utensil crock; 173 terrazzo coasters.
- **Bath and wardrobe** (`src/samples.py`, `src/wash.py`): 174 ratchet tube squeezer; 175 tufted basket; 176 razor stand; 177 toothbrush travel case; 178 ring and jewellery dish; 179 two-watch stand; 180 sunglasses rail; 181 curved hat holders; 182 folding travel hanger.
- **Home, light and plants** (`src/samples.py`, `src/living.py`): 183 slatted lantern lamp; 184 pleated night light; 185 lantern trio; 186 crescent vase; 187 twisted planter; 188 half-moon wall planter; 189 mountain key rail; 190 arch bookends, pair; 191 slatted wall shelf; 192 roll-top box.
- **On the go** (`src/carry.py`): 193 two-card phone stand; 194 gimbal cup holder; 195 gym bench caddy; 196 key organiser; 197 pocket bit case; 198 pack-away dice tower; 199 card deck case; 200 secret box.

## Limits

- The projects slice clean in Bambu Studio 2.9.2; none has been printed yet. Print 10, the fit gauge, and 101, the
  style sampler, first: one shows the gaps this printer needs, the other how white PLA holds in PETG.
- Shelf, wall, door and car hooks state a load reckoned from their section, not tested.
- Printed plastic keeps residue between its layers: nothing here holds bare food for long.
- The syringe cases are for unused, capped syringes. Used ones go in a sharps bin.
