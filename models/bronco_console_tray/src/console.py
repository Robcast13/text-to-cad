"""The console the tray hangs in, as estimated: a block with the opening, for checks and pictures."""

import build123d as bd
import tray as t
from cad import model


def console_body(depth=80.0):
    """The rim is at the tray's own HEIGHT, so the tray sits in it without being moved."""
    rim = t.HEIGHT
    wide, long, pocket = t.OPENING_WIDTH, t.OPENING_LENGTH, t.POCKET_LENGTH

    def cut(width, y0, y1, low, high=rim + 1):
        return bd.Pos(0, (y0 + y1) / 2, (low + high) / 2) * bd.Box(width, y1 - y0, high - low)

    block = bd.Pos(0, 100, rim - depth / 2 - 5) * bd.Box(218, 236, depth + 10)
    block -= cut(wide, pocket, long, rim - depth) + cut(t.POCKET_WIDTH, 0, pocket + 1, rim - depth)
    block -= cut(t.SHELF_WIDTH, *t.SHELF_SPAN, rim - t.SHELF_DEPTH)
    block -= bd.Pos(-5, long, rim - 9) * bd.Box(20, 24, 20)  # the lid latch's slot
    # The USB and 12 V panel leans out of the front wall.
    top, foot = rim - t.PANEL_TOP, rim - depth
    side = [(long + 1, top), (long, top), (long - 15, foot), (long + 1, foot)]
    face = bd.make_face(bd.Polyline(*[(0, y, z) for y, z in side], close=True))
    block += bd.extrude(face, wide / 2 - 4, dir=(1, 0, 0), both=True)
    block.label, block.color = "console_estimate", "#8d9299"
    return block


@model
def bronco_tray_in_console():
    horse = t.horse_body()
    return bd.Compound(label="bronco_tray_in_console", children=[console_body(), t.tray_body(horse), horse])


if __name__ == "__main__":
    bronco_tray_in_console()
