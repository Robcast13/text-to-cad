"""The catalogue: what each model is, what it prints in, and how it lies on the plate."""

from dataclasses import dataclass, field

ITEMS = {}

# How a model prints. Each is a set of changes to Bambu's own X2D presets; `make.py` holds the values.
PLA, PLA_STRONG, PLA_FAST = "pla", "pla_strong", "pla_fast"
PETG, PETG_STRONG = "petg", "petg_strong"
TWO = "two_colour"  # PLA body in the main nozzle, PLA lettering in the auxiliary one
AUX = "aux_support"  # PETG in the main nozzle, PLA where a support touches it in the auxiliary one


@dataclass
class Part:
    """One object on the plate, in the pose it prints in. `ink` is what the second nozzle lays into it."""

    name: str
    shape: object
    n: int = 1
    ink: object = None
    plate: int = 1
    place: tuple = ()  # (x, y, turn) of each copy from the plate's middle, where packing by itself will not do
    spool: int = 1  # which of the item's spools the body prints in; ink is always spool 2


@dataclass
class Plate:
    parts: list
    # (shape, role) as used, for the picture. A role is "body", "ink", "alt", "ghost", "metal", "glass",
    # "glow", a spool ("1", "2", ...) or a colour ("#RRGGBB").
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
    spools: tuple = ()  # (material, "main" | "aux", colour) of each spool, where the recipe's own will not do
    built: object = field(default=None, repr=False)

    @property
    def name(self):
        return f"{self.number:03d}_{self.slug}"

    def plate(self):
        if self.built is None:
            self.built = self.make()
        return self.built


def item(number, title, group, recipe, why, how="", needs="", fits="", spools=(), **changes):
    def wrap(make):
        assert number not in ITEMS, number
        ITEMS[number] = Item(number, make.__name__, title, group, recipe, why, how, needs, fits, changes, make, spools)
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
