"""The catalogue: what each model is, what it prints in, and how it lies on the plate."""

from dataclasses import dataclass, field

ITEMS = {}

# The spools: PETG in the main nozzle, one colour to a plate, and white PLA in the auxiliary one.
BLACK, GREY, CLEAR, BLUE, WHITE = "black", "grey", "clear", "blue", "white"
HEX = {BLACK: "#1E1F22", GREY: "#50555B", CLEAR: "#DCE7EC", BLUE: "#1B49C8", WHITE: "#F7F7F4"}
PARTNER = {BLACK: BLUE, GREY: BLUE, CLEAR: BLUE, BLUE: BLACK, WHITE: BLUE}  # what a second part prints in
ROOM = {"Printer & filament": GREY, "Desk & tech": BLACK, "Drawer system": BLUE, "Kitchen": BLUE, "Bath & laundry": CLEAR,
        "Home & plants": GREY, "Garage & tools": BLACK, "Car, travel & pets": BLUE}

# How a model prints. Each is a set of changes to Bambu's own X2D presets; `make.py` holds the values.
PETG, PETG_STRONG, PETG_FAST = "petg", "petg_strong", "petg_fast"
AUX = "aux_support"  # PLA where a support touches the PETG


@dataclass
class Part:
    """One object on the plate, in the pose it prints in. `ink` is what the second nozzle lays into it."""

    name: str
    shape: object
    n: int = 1
    ink: object = None
    plate: int = 1  # parts of different colours part company by themselves
    place: tuple = ()  # (x, y, turn) of each copy from the plate's middle, where packing by itself will not do
    colour: str = ""  # the item's own when not given; ink is always white


@dataclass
class Plate:
    parts: list
    # (shape, role) as used, for the picture. A role is a spool's colour, "body" (the item's own colour),
    # "alt" (its partner), "ink", or for what is not printed "ghost", "metal", "glass", "glow" or "#RRGGBB".
    # "lit" is a printed shade with a lamp behind it.
    scene: list = None
    view: tuple = (-35, 28)  # azimuth and elevation of the picture
    ground: str = "#D9DDE3"  # what it stands on in the picture


@dataclass
class Item:
    number: int
    slug: str
    title: str
    group: str
    recipe: str
    why: str
    how: str
    needs: str
    fits: str
    changes: dict
    make: object
    colour: str = ""
    look: str = ""
    built: object = field(default=None, repr=False)

    @property
    def name(self):
        return f"{self.number:03d}_{self.slug}"

    def plate(self):
        if self.built is None:
            self.built = self.make()
            self._settle(self.built)
        return self.built

    def _settle(self, plate):
        """Gives each part its colour, then each colour its own plate, white last."""
        roles = {r: [s.volume for s, q in plate.scene or [] if q == r] for r in ("body", "alt")}
        like = lambda part, role: any(abs(part.shape.volume - v) < 0.004 * v for v in roles[role])
        for p in plate.parts:
            p.colour = p.colour or (PARTNER[self.colour] if like(p, "alt") and not like(p, "body") else self.colour)
        keys = sorted({(p.colour == WHITE, p.plate, p.colour != self.colour, p.colour) for p in plate.parts})
        for p in plate.parts:
            p.plate = -1 - keys.index((p.colour == WHITE, p.plate, p.colour != self.colour, p.colour))
        for p in plate.parts:
            p.plate = -p.plate

    def spools(self):
        """The colours it needs, the main nozzle's first."""
        parts = sorted(self.plate().parts, key=lambda p: p.plate)
        colours = list(dict.fromkeys(p.colour for p in parts if p.colour != WHITE))
        white = self.recipe == AUX or any(p.ink is not None or p.colour == WHITE for p in parts)
        return colours + [WHITE] * white

    def dye(self, role):
        """The spool colour a scene's role stands for, or None for what is not printed."""
        role = {"body": self.colour, "alt": PARTNER[self.colour], "ink": WHITE, "lit": CLEAR}.get(role, role)
        return role if role in HEX else None


def item(number, title, group, recipe, why, how="", needs="", fits="", colour="", look="", **changes):
    def wrap(make):
        assert number not in ITEMS, number
        ITEMS[number] = Item(number, make.__name__, title, group, recipe, why, how, needs, fits, changes, make, colour or ROOM.get(group, BLACK), look)
        return make

    return wrap


def shown(module):
    """(name, shape) of each of a module's models, its parts in a row, for text-to-cad's viewer."""
    import build123d as bd

    for it in ITEMS.values():
        if it.make.__module__ == module:
            shapes, x = [], 0.0
            for part in it.plate().parts:
                box = part.shape.bounding_box()
                shape = bd.Pos(x - box.min.X, 0, 0) * part.shape
                shape.label, shape.color = part.name, "#2f5fd0"
                shapes.append(shape)
                if part.ink is not None:
                    ink = bd.Pos(x - box.min.X, 0, 0) * part.ink
                    ink.label, ink.color = part.name + "_ink", "#f2f2ee"
                    shapes.append(ink)
                x += box.size.X + 6
            yield it.name, bd.Compound(label=it.slug, children=shapes)
