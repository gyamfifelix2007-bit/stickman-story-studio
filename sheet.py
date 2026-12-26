"""Draws the character model sheet: views, emotions, motions."""
import sys
from PIL import Image
from .pen import Pen, SS
from .character import draw_person, VIEWS, EMOTIONS, MOTIONS


def make(path):
    W, H = 2400, 3120
    im = Image.new("RGB", (W*SS, H*SS), "white")
    pen = Pen(im)
    pen.text("PROFESSOR STICKMAN - CHARACTER SHEET", W/2, 60, 56)
    pen.text("VIEWS", W/2, 160, 44, "orange")
    for i, v in enumerate(VIEWS):
        x = 200 + i*400
        draw_person(pen, x, 620, 330, view=v, blink=False)
        pen.text(v.replace("_", " ").replace("three quarter", "3/4"), x, 670, 28)
    pen.text("EMOTIONS - FRONT AND SIDE", W/2, 760, 44, "orange")
    for i, e in enumerate(EMOTIONS):
        x, y = 172 + (i % 7)*343, 1110 + (i//7)*380
        draw_person(pen, x-65, y, 250, emotion=e, blink=False, shadow=False)
        draw_person(pen, x+85, y, 250, view="right", emotion=e, blink=False, shadow=False)
        pen.text(e, x, y+50, 30)
    pen.text("MOTIONS", W/2, 1620, 44, "orange")
    for i, m in enumerate(MOTIONS):
        x, y = 172 + (i % 7)*343, 1990 + (i//7)*345
        side = m in ("walk", "run")
        draw_person(pen, x, y, 210, view="right" if side else "front", motion=m, t=.17, blink=False, shadow=False)
        pen.text(m.replace("_", " "), x, y+40, 26)
    im.resize((W, H), Image.LANCZOS).save(path)


if __name__ == "__main__":
    make(sys.argv[1] if len(sys.argv) > 1 else "character_sheet.png")
