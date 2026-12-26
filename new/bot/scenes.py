"""Backgrounds. Each returns nothing and paints on `back`; `front` is drawn OVER the characters."""
import math, random
from .pen import W, H, bezier, oval

BACKGROUNDS = ["blank", "cave_camp", "office", "classroom", "living_room", "school_yard",
               "park", "world_map", "crowd_grid", "papers_flow", "title_card", "bedroom"]
ICONS = ["none", "dna", "brain", "bulb", "question", "clock", "heart", "papers"]


def cave_camp(back, front, rnd, data):
    back.rect(0, 0, W, 420, "sky", 0)
    back.rect(0, 420, W, H, "ground", 0)
    back.poly([(0, 395), (500, 410), (1100, 385), (1700, 345), (W, 350), (W, 500), (0, 500)], "grass", 3)
    back.rect(0, 500, W, 540, "ground", 0)
    for _ in range(330):
        x, y = rnd.uniform(0, W), rnd.uniform(455, 535)
        back.line([(x, y), (x+rnd.uniform(-9, 9), y-rnd.uniform(18, 48))], 2, "grass_line")
    for cx, base, s in ((660, 560, .9), (1580, 590, 1.05)):
        dome = [(cx-170*s, base)] + bezier((cx-170*s, base-40*s), (cx-110*s, base-290*s), (cx, base-285*s)) + \
               bezier((cx, base-285*s), (cx+130*s, base-280*s), (cx+175*s, base))
        back.poly(dome, "hut", 6)
        back.poly([(cx-70*s, base)] + bezier((cx-70*s, base), (cx-10*s, base-330*s), (cx+55*s, base)), "hut_dark", 5)
        for dx in (-150, -95, 100, 150):
            back.curve((cx+dx*s, base), (cx+dx*s*.75, base-270*s), (cx-dx*.2*s, base-300*s), 9, "hut_dark")
    stones = [(1350, 935), (1430, 975), (1540, 985), (1635, 955), (1665, 900), (1360, 890), (1610, 875)]
    back.ellipse(1510, 930, 150, 55, "hut", 0)
    for sx, sy in stones[5:]:
        back.ellipse(sx, sy, 62, 36, "stone", 5)
    flame = [(1420, 925), (1415, 850), (1455, 865), (1450, 790), (1495, 835), (1520, 720), (1535, 815),
             (1575, 780), (1575, 855), (1610, 835), (1590, 925)]
    back.poly(flame, "fire", 4)
    for sx, sy in stones[:5]:
        back.ellipse(sx, sy, 64, 38, "stone", 5)


def _wall_floor(back, horizon=780, side=190):
    back.rect(0, 0, W, H, "wall", 0)
    back.rect(0, horizon, W, H, "floor", 0)
    if side:
        back.poly([(0, 0), (side, 0), (side, horizon), (0, horizon+70)], "wall_side", 4)
        back.poly([(W-side, 0), (W, 0), (W, horizon+70), (W-side, horizon)], "wall_side", 4)
    back.line([(side, horizon), (W-side, horizon)], 5)
    for i in range(-8, 9):
        back.line([(W/2+i*125, horizon), (W/2+i*230, H)], 3)


def _window(back, x0, y0, x1, y1):
    back.rect(x0, y0, x1, y1, "white", 5)
    back.rect(x0+18, y0+18, x1-18, y1-18, "glass", 4)
    back.line([((x0+x1)/2, y0+18), ((x0+x1)/2, y1-18)], 5)


def office(back, front, rnd, data):
    _wall_floor(back, 760, 0)
    back.poly([(0, 0), (400, 0), (400, 760), (0, 1000)], "wall_side", 5)
    back.rect(-20, -20, 200, 590, "glass", 6)
    back.rect(380, 75, 830, 800, "wood", 7)
    back.rect(400, 95, 810, 780, "wood_dark", 4)
    for row in (250, 430, 610, 770):
        x = 415
        while x < 780:
            bw = rnd.randint(22, 38)
            back.rect(x, row-rnd.randint(105, 140), x+bw, row, rnd.choice(["book_red", "book_green", "book_blue", "book_tan"]), 4)
            x += bw
        back.rect(400, row, 810, row+18, "wood_top", 4)
    front.poly([(310, 860), (430, 760), (1620, 760), (1690, 865)], "wood_top", 7)
    front.rect(310, 860, 1690, 910, "wood", 7)
    front.rect(360, 910, 1640, H+20, "wood", 7)
    for x, base, n in ((450, 850, 17), (640, 790, 21), (1320, 870, 19), (1440, 800, 20)):
        for i in range(n):
            j, y = rnd.uniform(-12, 12), base-i*18
            front.poly([(x+j, y-18), (x+230+j, y-24), (x+238+j, y-4), (x+8+j, y+2)], "white", 3.5)


def classroom(back, front, rnd, data):
    _wall_floor(back, 690, 0)
    back.poly([(0, 0), (690, 0), (690, 660), (0, 860)], "wall_side", 5)
    back.poly([(-10, 70), (545, 90), (545, 460), (-10, 590)], "glass", 7)
    back.rect(930, 80, 1760, 500, "white", 6)
    back.rect(920, 540, 1480, 790, "wood", 6)
    back.rect(920, 520, 1480, 565, "wood_top", 6)
    for x, y in ((470, 760), (990, 830), (1390, 900), (330, 930), (860, 980)):
        front.line([(x-130, y+40), (x-130, H)], 16, "wood_dark")
        front.line([(x+130, y+40), (x+130, H)], 16, "wood_dark")
        front.poly([(x-165, y), (x-95, y-55), (x+180, y-55), (x+150, y)], "wood_top", 6)
        front.rect(x-165, y, x+150, y+45, "wood", 6)
        front.rect(x-250, y+75, x-185, y+150, "wood", 6)
        front.line([(x-245, y+150), (x-245, y+230)], 14, "wood_dark")
        front.line([(x-192, y+150), (x-192, y+230)], 14, "wood_dark")
        front.poly([(x-45, y-15), (x-10, y-42), (x+80, y-40), (x+50, y-12)], "white", 3)


def living_room(back, front, rnd, data):
    _wall_floor(back, 775, 190)
    _window(back, 1050, 115, 1565, 430)
    back.rect(430, 440, 1420, 800, "couch", 7)
    back.rect(310, 610, 480, 870, "couch", 7)
    back.rect(1370, 610, 1540, 870, "couch", 7)
    back.rect(480, 690, 1370, 865, "couch", 7)
    for x in (480, 778, 1076):
        back.rect(x, 680, x+294, 782, "couch", 5)
    back.poly([(800, 430), (900, 420), (1060, 428), (1075, 580), (960, 600), (810, 585)], "cushion", 5)
    back.rect(1550, 685, 1760, 725, "wood", 6)
    for x in (1570, 1720):
        back.rect(x, 725, x+22, 880, "wood", 5)
    back.line([(1630, 685), (1630, 590)], 12, "stone")
    back.poly([(1590, 505), (1670, 505), (1700, 595), (1560, 595)], "cushion", 6)


def school_yard(back, front, rnd, data):
    back.rect(0, 0, W, 310, "sky", 0)
    back.rect(0, 310, W, H, "yard", 0)
    back.line([(1170, 310), (W, 310)], 4)
    for x0, x1, t, b in ((-20, 185, 120, 465), (185, 485, 175, 430), (485, 665, 185, 395), (665, 850, 220, 365), (850, 1170, 240, 340)):
        back.rect(x0, t, x1, b, "brick", 5)
        x = x0+25
        while x+60 < x1:
            for y in (t+40, t+115):
                if y+45 < b-15:
                    back.rect(x, y, x+55, y+42, "window_grey", 3)
            x += 85
    for row in range(13):
        k = (row/12)**1.6
        y, ph = 395 + k*690, 45 + k*340
        x = rnd.uniform(0, ph*.3)
        while x < W:
            if not (x < 1100 and y < 500 - x*.11):
                _mini(back, x, y+rnd.uniform(-8, 8), ph, "white")
            x += ph*.56 + 8


def _mini(pen, x, ground, h, fill, lean=0.0):
    lw = max(1.4, h*.031)
    r, hy = h*.16, ground-h+h*.16
    hip = (x, ground-h*.36)
    neck = (x+lean, hy+r)
    pen.line([neck, hip], lw)
    for d in (-1, 1):
        pen.line([(neck[0], neck[1]+h*.06), (x+d*h*.10+lean, ground-h*.36)], lw)
        pen.line([hip, (x+d*h*.09, ground)], lw)
    pen.ellipse(x+lean, hy, r, r, fill, lw)
    pen.dot(x+lean-r*.3, hy, max(.8, r*.09))
    pen.dot(x+lean+r*.3, hy, max(.8, r*.09))


def park(back, front, rnd, data):
    back.rect(0, 0, W, 700, "sky", 0)
    back.poly([(-10, 720), (400, 660), (950, 705), (1500, 650), (W+10, 700), (W+10, H+10), (-10, H+10)], "land", 5)
    for tx in (220, 1680):
        back.rect(tx-28, 520, tx+28, 780, "wood", 5)
        back.ellipse(tx, 450, 160, 170, "green", 6)
    for cx in (520, 1330):
        for dx, dy, r in ((-70, 10, 48), (0, -15, 68), (75, 10, 50)):
            back.ellipse(cx+dx, 170+dy, r, r*.75, "white", 0)


def bedroom(back, front, rnd, data):
    _wall_floor(back, 790, 190)
    _window(back, 330, 130, 760, 460)
    back.rect(1020, 640, 1700, 870, "wood", 6)
    back.rect(1035, 600, 1690, 760, "couch", 6)
    back.ellipse(1600, 600, 90, 45, "white", 5)
    back.rect(1690, 450, 1740, 900, "wood_dark", 5)


# rough continent outlines as (longitude, latitude)
LAND = [
 [(-168,65),(-140,70),(-95,72),(-80,68),(-62,58),(-55,50),(-70,43),(-80,30),(-81,25),(-84,30),(-97,26),(-97,19),(-87,21),(-83,9),(-95,16),(-106,23),(-117,33),(-124,42),(-135,57),(-152,59),(-166,55)],
 [(-80,9),(-60,11),(-50,0),(-35,-6),(-40,-22),(-57,-37),(-65,-42),(-69,-55),(-75,-48),(-71,-18),(-81,-5)],
 [(-55,60),(-42,60),(-20,70),(-20,80),(-40,83),(-65,80),(-55,70)],
 [(-10,36),(-9,43),(-2,44),(-5,48),(8,54),(10,58),(5,62),(25,71),(60,69),(105,77),(140,73),(180,68),(180,65),(160,61),(160,52),(142,55),(130,42),(122,39),(122,30),(108,21),(105,9),(98,8),(94,17),(80,8),(72,21),(57,25),(60,22),(45,13),(35,30),(36,36),(27,37),(23,37),(19,42),(13,45),(16,38),(8,44),(3,42)],
 [(-17,21),(-5,36),(10,37),(20,31),(32,31),(44,11),(51,11),(40,-4),(40,-15),(32,-29),(19,-35),(12,-17),(9,4),(-8,4),(-17,14)],
 [(113,-22),(130,-12),(137,-12),(142,-11),(153,-27),(146,-39),(135,-34),(115,-34)],
 [(44,-25),(50,-15),(47,-13),(43,-22)],
]


def world_map(back, front, rnd, data):
    back.rect(0, 0, W, H, "white", 0)
    P = lambda lon, lat: (960 + lon*5.15, 640 - lat*6.6)
    for shape in LAND:
        pts = []
        for i, a in enumerate(shape):
            b = shape[(i+1) % len(shape)]
            for k in range(4):
                u = k/4
                j = rnd.uniform(-1.2, 1.2) if k else 0
                pts.append(P(a[0]+(b[0]-a[0])*u+j, a[1]+(b[1]-a[1])*u+j))
        back.poly(pts, "land", 3.5)
    if not data.get("_spotlight"):
        for lon, lat in PINS:
            pin(back, *P(lon, lat))


PINS = ((-100,40),(-58,-12),(10,51),(45,32),(20,8),(90,57),(134,-24))


def pin(pen, x, y):
    pen.poly([(x, y+32)] + oval(x, y-30, 32, 32, 140, 400, 30), "pin", 4)
    pen.ellipse(x, y-32, 12, 12, "white", 3.5)


def hot_person(pen, x, y, lean):
    pen.rect(x-30, y-138, x+30, y+4, "white", 0)
    _mini(pen, x, y, 135, "orange", lean)
    for d in (-1, 1):
        for k in (32, 43):
            pen.curve((x+lean+d*k, y-130), (x+lean+d*(k+8), y-113), (x+lean+d*k, y-96), 2.5)


def crowd_grid(back, front, rnd, data):
    back.rect(0, 0, W, H, "white", 0)
    cells = [(30+c*83+(42 if r % 2 else 0)+rnd.uniform(-12, 12), 165+r*133+rnd.uniform(-14, 14))
             for r in range(8) for c in range(23)]
    try:
        pct = max(0, min(100, float(data.get("highlight_percent", 8))))
    except (TypeError, ValueError):
        pct = 8
    hot = set(rnd.sample(range(len(cells)), int(round(len(cells)*pct/100))))
    order = list(hot)
    rnd.shuffle(order)
    leans = {i: rnd.uniform(-14, 14) for i in order}
    for i, (x, y) in enumerate(cells):
        if i not in hot:
            _mini(back, x, y, 135, "white")
        elif data.get("_spotlight"):
            _mini(back, x, y, 135, "white")        # turns orange later, on cue
        else:
            hot_person(back, x, y, leans[i])
    data["_hot"] = [(*cells[i], leans[i]) for i in order]


def papers_flow(back, front, rnd, data):
    back.rect(0, 0, W, H, "white", 0)

    def sheet(x, y, a):
        c, s = math.cos(a), math.sin(a)
        R = lambda u, v: (x+u*c-v*s, y+u*s+v*c)
        back.poly([R(-55, -33), R(55, -33), R(55, 33), R(-55, 33)], "white", 4)
        for ly in (-14, 2, 18):
            back.line([R(-35+i*9, ly+(3 if i % 2 else -3)) for i in range(9)], 2, "grey_line")
    for side in (-1, 1):
        for gx, gy in ((830, 250), (660, 330), (880, 430), (730, 470), (890, 560), (580, 260), (840, 650), (620, 590), (900, 340), (720, 610)):
            sheet(960+side*gx+rnd.uniform(-20, 20), gy+rnd.uniform(-20, 20), side*rnd.uniform(.1, .7))
        for sx, sy, ex, ey in ((470, 420, 110, 640), (650, 500, 150, 660), (520, 570, 220, 680), (620, 670, 310, 705)):
            pts = bezier((960+side*sx, sy), (960+side*(sx+ex)/2, sy-40), (960+side*ex, ey), 30)
            back.dashed(pts)
            tx, ty = pts[-1]
            back.line([(tx+side*26, ty-6), (tx, ty), (tx+side*6, ty-28)], 4, "grey_line")
    for col in range(3):
        for i in range(12):
            x, y = 660+col*200, 960-i*15
            back.poly([(x, y-15), (x+195, y-18), (x+200, y), (x+4, y+3)], "white", 3.5)
    for x, y in ((700, 760), (850, 735), (900, 790), (1040, 730), (1160, 760), (1060, 800)):
        sheet(x, y, rnd.uniform(-.4, .4))


def title_card(back, front, rnd, data):
    back.rect(0, 0, W, H, "white", 0)


def blank(back, front, rnd, data):
    title_card(back, front, rnd, data)


def icon(pen, name, x, y, s=1.0):
    if name == "dna":
        def strand(ph):
            out = []
            for i in range(61):
                u = i/60
                off = math.sin(u*3*math.pi+ph)*48*s
                out.append((x-90*s+u*180*s+off*.7, y+120*s-u*240*s+off*.7))
            return out
        a, b = strand(0), strand(math.pi)
        for i in range(3, 61, 4):
            pen.line([a[i], b[i]], 11*s)
            pen.line([a[i], b[i]], 6*s, "blue" if i % 8 == 3 else "pink")
        for pts, c in ((a, "pink"), (b, "blue")):
            pen.line(pts, 24*s)
            pen.line(pts, 16*s, c)
    elif name == "brain":
        for dx, dy, r in ((-70,0,70),(0,-45,80),(75,-5,72),(-25,40,70),(50,45,62)):
            pen.ellipse(x+dx*s, y+dy*s, r*s, r*.85*s, "pink", 6)
        pen.curve((x-70*s, y+10*s), (x, y-50*s), (x+80*s, y+15*s), 5)
    elif name == "bulb":
        pen.ellipse(x, y-20*s, 80*s, 85*s, "cushion", 7)
        pen.rect(x-35*s, y+60*s, x+35*s, y+120*s, "stone", 6)
        for a in range(180, 361, 45):
            c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
            pen.line([(x+c*110*s, y-20*s+d*110*s), (x+c*150*s, y-20*s+d*150*s)], 7)
    elif name == "question":
        pen.text("?", x, y, 240*s, "orange", 26*s)
    elif name == "clock":
        pen.ellipse(x, y, 110*s, 110*s, "white", 9)
        pen.line([(x, y-75*s), (x, y), (x+50*s, y+25*s)], 9)
    elif name == "heart":
        pts = [(x+s*6.5*16*math.sin(t)**3, y-s*6.5*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)))
               for t in (i/50*2*math.pi for i in range(50))]
        pen.poly(pts, "pin", 7)
    elif name == "papers":
        for i in range(9):
            pen.poly([(x-100*s, y+80*s-i*20*s), (x+100*s, y+72*s-i*20*s), (x+104*s, y+90*s-i*20*s), (x-96*s, y+98*s-i*20*s)], "white", 4)


def shape(pen, p):
    """A prop built from simple shapes. Positions are fractions of the frame."""
    def n(k, d):
        try:
            return max(-.2, min(1.2, float(p.get(k, d))))
        except (TypeError, ValueError):
            return d
    kind, fill = p.get("shape"), p.get("color", "white")
    x, y, w, h = n("x", .5)*W, n("y", .5)*H, n("w", .1)*W, n("h", .1)*H
    if kind == "rect":
        pen.rect(x-w/2, y-h/2, x+w/2, y+h/2, fill, 5)
    elif kind == "ellipse":
        pen.ellipse(x, y, w/2, h/2, fill, 5)
    elif kind == "line":
        pen.line([(x, y), (n("x2", .6)*W, n("y2", .5)*H)], 7)
    elif kind == "polygon":
        try:
            pts = [(float(a)*W, float(b)*H) for a, b in p["points"]]
            if len(pts) > 2:
                pen.poly(pts, fill, 5)
        except (KeyError, TypeError, ValueError):
            pass
    elif kind == "text":
        pen.text(str(p.get("text", ""))[:40], x, y, max(20, h), p.get("color", "ink"), max_width=W*.9)
