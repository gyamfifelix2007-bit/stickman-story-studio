"""Drawing primitives: flat colour fills, round black pen lines, hand lettering."""
import json, math, random
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
PALETTE = json.loads((ROOT / "palette.json").read_text())
W, H, SS = 1920, 1080, 2          # output size and supersampling (smooth edges)


def col(name):
    """Palette name or #RRGGBB. Unknown names fall back to white so a render never dies."""
    if name is None:
        return None
    s = PALETTE.get(str(name), str(name))
    try:
        return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5)) if s.startswith("#") and len(s) == 7 else (255, 255, 255)
    except ValueError:
        return (255, 255, 255)


def bezier(p0, p1, p2, n=20):
    return [((1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0],
             (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1]) for t in (i/n for i in range(n+1))]


def oval(cx, cy, rx, ry, a0=0, a1=360, n=64):
    return [(cx + rx*math.cos(math.radians(a0 + (a1-a0)*i/n)),
             cy + ry*math.sin(math.radians(a0 + (a1-a0)*i/n))) for i in range(n+1)]


class Pen:
    def __init__(self, image):
        self.im = image
        self.d = ImageDraw.Draw(image)

    def _s(self, pts):
        return [(x*SS, y*SS) for x, y in pts]

    def _c(self, name):
        c = col(name)
        return c + (255,) if c and self.im.mode == "RGBA" else c

    def line(self, pts, w=6, color="ink"):
        if len(pts) < 2:
            return
        p, c, ws = self._s(pts), self._c(color), max(1, int(round(w*SS)))
        self.d.line(p, fill=c, width=ws, joint="curve")
        r = ws/2
        for x, y in (p[0], p[-1]):
            self.d.ellipse([x-r, y-r, x+r, y+r], fill=c)

    def poly(self, pts, fill=None, w=5, outline="ink"):
        if fill:
            self.d.polygon(self._s(pts), fill=self._c(fill))
        if outline and w:
            self.line(list(pts) + [pts[0]], w, outline)

    def rect(self, x0, y0, x1, y1, fill=None, w=5, outline="ink"):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, w, outline)

    def ellipse(self, cx, cy, rx, ry, fill=None, w=5, outline="ink"):
        self.poly(oval(cx, cy, rx, ry), fill, w, outline)

    def dot(self, cx, cy, r, color="ink"):
        self.d.ellipse([(cx-r)*SS, (cy-r)*SS, (cx+r)*SS, (cy+r)*SS], fill=self._c(color))

    def curve(self, p0, p1, p2, w=5, color="ink"):
        self.line(bezier(p0, p1, p2), w, color)

    def dashed(self, pts, w=4, color="grey_line"):
        for i in range(0, len(pts)-1, 3):
            self.line(pts[i:i+3], w, color)

    def text(self, s, cx, cy, size=100, color="ink", w=None, max_width=None, progress=1.0):
        """Hand-lettered capitals, centred on (cx, cy). No font files needed."""
        s = str(s).upper()
        adv = lambda ch: GLYPHS.get(ch, (0.4, []))[0] + 0.16
        total = sum(adv(c) for c in s) - 0.16
        if total <= 0:
            return
        if max_width and total*size > max_width:
            size = max_width/total
        w = w or max(2.0, size*0.075)
        x, rnd = cx - total*size/2, random.Random(s)
        strokes = sum(len(GLYPHS.get(c, (0, []))[1]) for c in s)
        budget = strokes*max(0.0, min(1.0, progress))     # for the "writes itself" effect
        for ch in s:
            dy = rnd.uniform(-0.025, 0.025)*size
            for stroke in GLYPHS.get(ch, (0.4, []))[1]:
                pts = [(x + px*size + rnd.uniform(-.008, .008)*size, cy - size/2 + py*size + dy) for px, py in stroke]
                if budget < 1:
                    pts = pts[:int(len(pts)*max(0, budget))]
                budget -= 1
                self.line(pts, w, color)
            x += adv(ch)*size
        return total*size


def _o(cx, cy, rx, ry, a0=0, a1=360):
    return oval(cx, cy, rx, ry, a0, a1, 20)


# glyph: (width, [strokes]) in a box of height 1
GLYPHS = {
 "A": (.7, [[(0,1),(.35,0),(.7,1)], [(.13,.64),(.57,.64)]]),
 "B": (.55, [[(0,0),(0,1)], [(0,0),(.3,0)]+_o(.3,.25,.2,.25,-90,90)+[(0,.5)], [(0,.5),(.32,.5)]+_o(.32,.75,.23,.25,-90,90)+[(0,1)]]),
 "C": (.6, [_o(.36,.5,.36,.5,45,315)]),
 "D": (.6, [[(0,0),(0,1)], [(0,0),(.15,0)]+_o(.15,.5,.45,.5,-90,90)+[(0,1)]]),
 "E": (.48, [[(.48,0),(0,0),(0,1),(.48,1)], [(0,.5),(.38,.5)]]),
 "F": (.46, [[(.46,0),(0,0),(0,1)], [(0,.5),(.36,.5)]]),
 "G": (.65, [_o(.36,.5,.36,.5,0,315), [(.4,.52),(.72,.52)]]),
 "H": (.55, [[(0,0),(0,1)], [(.55,0),(.55,1)], [(0,.52),(.55,.5)]]),
 "I": (.08, [[(.04,0),(.04,1)]]),
 "J": (.45, [[(.45,0),(.45,.74)]+_o(.23,.74,.22,.26,0,170)]),
 "K": (.52, [[(0,0),(0,1)], [(.5,0),(0,.6)], [(.17,.45),(.52,1)]]),
 "L": (.45, [[(0,0),(0,1),(.45,1)]]),
 "M": (.75, [[(0,1),(.06,0),(.37,.66),(.68,0),(.75,1)]]),
 "N": (.58, [[(0,1),(0,0),(.58,1),(.58,0)]]),
 "O": (.72, [_o(.36,.5,.36,.5)]),
 "P": (.52, [[(0,1),(0,0),(.28,0)]+_o(.28,.27,.24,.27,-90,90)+[(0,.54)]]),
 "Q": (.72, [_o(.36,.5,.36,.5), [(.45,.7),(.76,1.05)]]),
 "R": (.55, [[(0,1),(0,0),(.28,0)]+_o(.28,.27,.24,.27,-90,90)+[(0,.54)], [(.2,.54),(.55,1)]]),
 "S": (.52, [_o(.27,.25,.25,.25,-20,-270)+_o(.26,.75,.26,.25,-90,160)]),
 "T": (.6, [[(0,0),(.6,0)], [(.3,0),(.3,1)]]),
 "U": (.56, [[(0,0),(0,.7)]+_o(.28,.7,.28,.3,180,0)+[(.56,0)]]),
 "V": (.64, [[(0,0),(.32,1),(.64,0)]]),
 "W": (.9, [[(0,0),(.22,1),(.45,.2),(.68,1),(.9,0)]]),
 "X": (.56, [[(0,0),(.56,1)], [(.56,0),(0,1)]]),
 "Y": (.58, [[(0,0),(.29,.5),(.58,0)], [(.29,.5),(.29,1)]]),
 "Z": (.56, [[(0,0),(.56,0),(0,1),(.56,1)]]),
 "0": (.56, [_o(.28,.5,.28,.5)]),
 "1": (.28, [[(0,.22),(.24,0),(.24,1)]]),
 "2": (.52, [_o(.26,.27,.25,.27,180,390)+[(0,1),(.52,1)]]),
 "3": (.5, [_o(.23,.25,.23,.25,200,450)+_o(.23,.75,.27,.25,-90,160)]),
 "4": (.58, [[(.42,1),(.42,0),(0,.68),(.58,.68)]]),
 "5": (.52, [[(.48,0),(.07,0),(.03,.47)]+_o(.24,.68,.28,.32,-130,150)]),
 "6": (.54, [[(.42,0),(.14,.3),(.02,.68)]+_o(.27,.69,.26,.31,180,-180)]),
 "7": (.52, [[(0,0),(.52,0),(.18,1)], [(.14,.52),(.44,.52)]]),
 "8": (.54, [_o(.27,.25,.22,.25,90,450), _o(.27,.75,.27,.25,-90,270)]),
 "9": (.54, [_o(.27,.31,.26,.31)+[(.5,.55),(.3,1)]]),
 "%": (.7, [_o(.14,.2,.13,.2), _o(.56,.8,.13,.2), [(.62,0),(.08,1)]]),
 "?": (.46, [_o(.23,.25,.23,.25,180,450)+[(.23,.72)], [(.23,.97),(.231,.99)]]),
 "!": (.08, [[(.04,0),(.04,.7)], [(.04,.97),(.041,.99)]]),
 ".": (.08, [[(.04,.97),(.041,.99)]]),
 ",": (.12, [[(.08,.94),(.02,1.14)]]),
 "'": (.08, [[(.05,0),(.03,.22)]]),
 "-": (.32, [[(.02,.55),(.3,.55)]]),
 ":": (.08, [[(.04,.3),(.041,.32)], [(.04,.85),(.041,.87)]]),
 "$": (.52, [_o(.27,.3,.24,.2,-20,-270)+_o(.26,.7,.26,.2,-90,160), [(.27,-.05),(.27,1.05)]]),
 "/": (.4, [[(0,1),(.4,0)]]),
 "+": (.44, [[(0,.55),(.44,.55)], [(.22,.33),(.22,.77)]]),
 "&": (.62, [[(.6,1),(.15,.32)]+_o(.27,.18,.15,.18,140,400)+[(.05,.7)]+_o(.25,.78,.22,.22,190,20)+[(.6,.55)]]),
 " ": (.34, []),
}
