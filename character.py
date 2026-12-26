"""The stickman rig: views, emotions, outfits and motions.

Proportions are measured from the professor reference picture.
All lengths are fractions of the body height h (top of head to soles).
"""
import math
from .pen import bezier, oval

VIEWS = ["front", "three_quarter_left", "three_quarter_right", "left", "right", "back"]
STYLES = ["channel", "professor", "plain", "kid_cap", "teacher", "caveman", "scientist", "orange_shirt"]

# brows: (inner_dy, outer_dy) in head radii, + is down. eyes and mouth are shape names.
EMOTIONS = {
    "sly":       dict(brows=((.05, -.17), (-.02, -.08)), eyes="dot",    mouth="smirk"),
    "neutral":   dict(brows=((0, 0), (0, 0)),            eyes="dot",    mouth="flat"),
    "happy":     dict(brows=((-.08, -.04), (-.08, -.04)), eyes="dot",   mouth="smile"),
    "grin":      dict(brows=None,                        eyes="dot",    mouth="grin"),
    "laughing":  dict(brows=((-.08, -.04), (-.08, -.04)), eyes="closed_happy", mouth="grin"),
    "sad":       dict(brows=((-.13, .03), (-.13, .03)),  eyes="dot",    mouth="frown"),
    "angry":     dict(brows=((.10, -.14), (.10, -.14)),  eyes="dot",    mouth="frown"),
    "worried":   dict(brows=((-.14, .02), (-.14, .02)),  eyes="dot",    mouth="wavy"),
    "surprised": dict(brows=((-.22, -.18), (-.22, -.18)), eyes="wide",  mouth="o"),
    "thinking":  dict(brows=((-.05, -.05), (-.20, -.15)), eyes="up",    mouth="small_o"),
    "confused":  dict(brows=((.06, -.06), (-.20, -.10)), eyes="dot",    mouth="skew"),
    "bored":     dict(brows=((.02, .02), (.02, .02)),    eyes="half",   mouth="flat"),
    "excited":   dict(brows=((-.15, -.12), (-.15, -.12)), eyes="wide",  mouth="grin"),
    "sleepy":    dict(brows=((0, 0), (0, 0)),            eyes="closed", mouth="small_o"),
}

MOTIONS = ["idle", "explain", "wave", "point", "point_up", "think", "read", "write", "shrug",
           "cheer", "clap", "facepalm", "arms_crossed", "hands_on_hips", "walk", "run", "jump",
           "sit", "sit_jiggle", "sit_write", "sit_think", "sit_read", "sit_spear", "fidget", "dance", "look_around", "nod", "shake_head", "hold_spear"]


def base_pose():
    # arms: offsets from the shoulder point; legs: offsets from the hip. x>0 = screen right.
    return dict(
        l_elbow=(-.078, .125), l_hand=(-.117, .265), r_elbow=(.078, .125), r_hand=(.117, .265),
        l_knee=(-.055, .19), l_foot=(-.115, .365), r_knee=(.055, .19), r_foot=(.115, .365),
        bob=0.0, lean=0.0, head=(0.0, 0.0), seated=False)


def pose_for(motion, t, side=0):
    """side = 0 for front-ish views, +1 facing right, -1 facing left."""
    p = base_pose()
    s = math.sin(2*math.pi*t)
    f = side or 1
    if motion in ("sit_write", "sit_think", "sit_read", "sit_spear"):
        # legs from sitting, arms from the matching standing motion
        p = pose_for(dict(sit_write="write", sit_think="think", sit_read="read", sit_spear="hold_spear")[motion], t, side)
        legs = pose_for("sit_jiggle" if motion == "sit_spear" else "sit", t, side)
        for k in ("seated", "l_knee", "l_foot", "r_knee", "r_foot"):
            p[k] = legs[k]
        if motion == "sit_spear":
            p.update(l_hand=(-.09, .16), l_elbow=(-.14, .11), r_hand=(.14, .06), r_elbow=(.14, .14))
        return p
    if side:
        p.update(l_elbow=(-.045*f, .13), l_hand=(-.06*f, .262), r_elbow=(.015*f, .135), r_hand=(.07*f, .255),
                 l_knee=(-.025*f, .19), l_foot=(-.065*f, .365), r_knee=(.035*f, .19), r_foot=(.065*f, .365))
    if motion == "idle":
        p["bob"] = .004*math.sin(2*math.pi*t*.6)
    elif motion == "explain":
        p.update(r_elbow=(.13*f, .08), r_hand=(.20*f, -.01+.025*s))
        p["head"] = (.004*s*f, 0)
    elif motion == "wave":
        p.update(r_elbow=(.14*f, .0), r_hand=((.18+.04*math.sin(4*math.pi*t))*f, -.14))
    elif motion == "point":
        p.update(r_elbow=(.14*f, .03), r_hand=(.28*f, -.01+.006*s))
    elif motion == "point_up":
        p.update(r_elbow=(.13*f, .02), r_hand=(.16*f, -.17+.008*s))
    elif motion == "think":
        p.update(r_elbow=(.12*f, .10), r_hand=(.05*f, -.02+.006*s), l_elbow=(-.02*f, .15), l_hand=(.09*f, .13))
    elif motion in ("read", "hold_spear", "write"):
        j = .012*math.sin(8*math.pi*t) if motion == "write" else 0
        p.update(l_elbow=(-.11, .12), l_hand=(-.06+.05*side, .12), r_elbow=(.11, .12), r_hand=(.06+.05*side+j, .12))
    elif motion == "shrug":
        u = .02*s
        p.update(l_elbow=(-.11, .11), l_hand=(-.20, .02+u), r_elbow=(.11, .11), r_hand=(.20, .02+u))
    elif motion == "cheer":
        p.update(l_elbow=(-.12, -.02), l_hand=(-.22, -.16+.02*s), r_elbow=(.12, -.02), r_hand=(.22, -.16+.02*s))
    elif motion == "clap":
        g = .015 + .05*abs(math.sin(4*math.pi*t))
        p.update(l_elbow=(-.12, .09), l_hand=(-g, .06), r_elbow=(.12, .09), r_hand=(g, .06))
    elif motion == "facepalm":
        p.update(r_elbow=(.11*f, .09), r_hand=(.05*f, -.13))
    elif motion == "arms_crossed":
        p.update(l_elbow=(-.10, .12), l_hand=(.07, .10), r_elbow=(.10, .12), r_hand=(-.07, .10))
    elif motion == "hands_on_hips":
        p.update(l_elbow=(-.14, .11), l_hand=(-.02, .19), r_elbow=(.14, .11), r_hand=(.02, .19))
    elif motion in ("walk", "run"):
        run = motion == "run"
        a = .13 if run else .085
        for leg, ph in (("l", 0), ("r", math.pi)):
            x = a*math.sin(2*math.pi*t*(1.6 if run else 1.1) + ph)
            lift = max(0, math.cos(2*math.pi*t*(1.6 if run else 1.1) + ph))*(.09 if run else .04)
            p[leg+"_knee"] = (x*.55 + .03*f, .19 - lift*.5)
            p[leg+"_foot"] = (x, .365 - lift)
            p[leg+"_elbow"] = (-x*.6 + (-.04 if leg == "l" else .04)*(not side), .12)
            p[leg+"_hand"] = (-x*1.1 + (-.07 if leg == "l" else .07)*(not side), .17 if run else .245)
        p["bob"] = -abs(math.sin(2*math.pi*t*(1.6 if run else 1.1)))*(.03 if run else .012)
        p["lean"] = (.04 if run else .01)*side
    elif motion == "jump":
        k = max(0, math.sin(2*math.pi*t*.8))
        p.update(bob=-.16*k, l_elbow=(-.12, .02), l_hand=(-.20, -.10*k+.05), r_elbow=(.12, .02), r_hand=(.20, -.10*k+.05),
                 l_knee=(-.09, .17), l_foot=(-.10, .365-.07*k), r_knee=(.09, .17), r_foot=(.10, .365-.07*k))
    elif motion in ("sit", "sit_jiggle"):
        j = .022*math.sin(6*math.pi*t) if motion == "sit_jiggle" else 0
        p.update(seated=True, l_knee=(.01*f, .09), l_foot=(-.02*f, .25), r_knee=(.16*f, .02+j), r_foot=(.17*f, .17+j*1.6),
                 l_elbow=(-.10, .12), l_hand=(-.14, .23), r_elbow=(.10, .12), r_hand=(.14, .23))
    elif motion == "fidget":
        j = math.sin(10*math.pi*t)
        p.update(l_hand=(-.11+.02*j, .22), r_elbow=(.13, .09), r_hand=(.17, .10+.03*j),
                 r_foot=(.14, .345+.018*j), head=(.006*math.sin(4*math.pi*t), 0))
    elif motion == "dance":
        b = math.sin(4*math.pi*t)
        p.update(l_elbow=(-.14, .05+.05*b), l_hand=(-.18, -.06+.10*b), r_elbow=(.14, .05-.05*b), r_hand=(.18, -.06-.10*b),
                 lean=.035*b, bob=-.012*abs(b))
    elif motion == "look_around":
        p["head"] = (.022*math.sin(math.pi*t), 0)
    elif motion == "nod":
        p["head"] = (0, .014*abs(math.sin(3*math.pi*t)))
    elif motion == "shake_head":
        p["head"] = (.016*math.sin(5*math.pi*t), 0)
    return p


def custom_pose(keyframes, t, side=0):
    """Your own motion: [{"l_hand":[x,y],...}, ...] looped, one keyframe per half second."""
    n = len(keyframes)
    i = int(t*2) % n
    u = (t*2) % 1
    out = base_pose()
    a, b = keyframes[i], keyframes[(i+1) % n]
    for k, v in out.items():
        if isinstance(v, tuple):
            def get(kf):
                q = kf.get(k, v)
                try:
                    return (max(-.4, min(.4, float(q[0]))), max(-.4, min(.45, float(q[1]))))
                except (TypeError, ValueError, IndexError):
                    return v
            qa, qb = get(a), get(b)
            out[k] = (qa[0]+(qb[0]-qa[0])*u, qa[1]+(qb[1]-qa[1])*u)
    return out


def draw_person(pen, x, ground, h, style="professor", view="front", emotion=None,
                motion="idle", t=0.0, keyframes=None, shadow=True, blink=True, talk=0.0):
    """(x, ground) = point between the feet. For sit motions, ground is still floor level."""
    emotion = emotion or ("sly" if style == "professor" else "neutral")
    side = 1 if view.endswith("right") else -1 if view.endswith("left") else 0
    profile = view in ("left", "right")
    p = custom_pose(keyframes, t, side) if keyframes else pose_for(motion, t, side if profile else 0)
    lw = max(1.6, h*.021)
    X = lambda dx: x + dx*h
    hip_h = .25 if p["seated"] else .38
    hip = (X(0), ground - hip_h*h + p["bob"]*h)
    sh = (X(p["lean"]), hip[1] - .22*h)
    r = .185*h
    hc = (sh[0] + p["head"][0]*h, hip[1] - .43*h + p["head"][1]*h)
    if shadow and not p["seated"]:
        pen.ellipse(X(0), ground+.012*h, .24*h, .018*h, "shade", 0)

    def arm(k, forearm_only=False):
        pts = [sh, (sh[0]+p[k+"_elbow"][0]*h, sh[1]+p[k+"_elbow"][1]*h),
               (sh[0]+p[k+"_hand"][0]*h, sh[1]+p[k+"_hand"][1]*h)]
        pen.line(pts[1:] if forearm_only else pts, lw)
        hx, hy = sh[0]+p[k+"_hand"][0]*h, sh[1]+p[k+"_hand"][1]*h
        pen.ellipse(hx, hy, .022*h, .030*h, "ink", 0)

    def leg(k):
        foot = (hip[0]+p[k+"_foot"][0]*h, hip[1]+p[k+"_foot"][1]*h)
        pen.line([hip, (hip[0]+p[k+"_knee"][0]*h, hip[1]+p[k+"_knee"][1]*h), foot], lw)
        toe = side*.03 if side else (-.015 if k == "l" else .015)
        big = 1.0 if style in ("professor", "channel") else .55
        if style == "channel":
            pen.ellipse(foot[0]+toe*h, foot[1]-.008*h, .075*h, .038*h, "white", lw*.75, "ink")
            pen.line([(foot[0]-.045*h, foot[1]+.025*h), (foot[0]+.045*h, foot[1]+.025*h)], lw*.55)
        else:
            pen.ellipse(foot[0]+toe*h, foot[1], .065*h*big, .03*h*big, "ink", 0)

    far = "l"
    leg(far); leg("r")
    arm(far)
    neck = (hc[0], hc[1]+r*.9)
    pen.line([neck, sh, hip], lw)
    if view != "back":
        arm("r")
    _outfit(pen, style, sh, hip, neck, h, lw, profile, side)   # clothes cover the upper arms
    if view != "back":
        arm("l", True); arm("r", True)
    # head
    pen.ellipse(hc[0], hc[1], r, r*.99, "white", lw)
    if style == "professor" and view != "back":
        rim = -side or -1
        a0, a1 = (100, 260) if rim < 0 else (-80, 80)
        inner = [(hc[0]+(px-hc[0])*.80 - rim*r*.02, hc[1]+(py-hc[1])*.93) for px, py in oval(hc[0], hc[1], r*.92, r*.92, a0, a1, 24)]
        pen.poly(oval(hc[0], hc[1], r*.92, r*.92, a0, a1, 24) + inner[::-1], "shade", 0)
    if view != "back":
        _face(pen, hc, r, emotion, view, lw, t, blink, talk, style)
    _headgear(pen, style, hc, r, lw, view, side)
    if view == "back":
        arm("r")
    lx, ly = sh[0]+p["l_hand"][0]*h, sh[1]+p["l_hand"][1]*h
    rx, ry = sh[0]+p["r_hand"][0]*h, sh[1]+p["r_hand"][1]*h
    if motion in ("read", "sit_read"):
        mx, my = (lx+rx)/2, (ly+ry)/2
        pen.poly([(mx-.10*h, my-.10*h), (mx+.07*h, my-.09*h), (mx+.09*h, my+.08*h), (mx-.07*h, my+.085*h)], "white", lw*.5)
        for hx, hy in ((lx, ly), (rx, ry)):
            pen.ellipse(hx, hy, .022*h, .026*h, "ink", 0)
    if motion in ("write", "sit_write"):
        pen.line([(rx+.015*h, ry+.015*h), (rx-.015*h, ry-.06*h)], lw*.9, "gold")
    if motion in ("hold_spear", "sit_spear"):
        dx, dy = rx-lx, ry-ly
        d = math.hypot(dx, dy) or 1
        ux, uy = dx/d, dy/d
        tip = (rx+ux*.17*h, ry+uy*.17*h)
        butt = (lx-ux*.17*h, ly-uy*.17*h)
        pen.line([butt, tip], lw*1.7)
        pen.line([butt, tip], lw*.9, "wood")
        pen.poly([(tip[0]-uy*.03*h, tip[1]+ux*.03*h), (tip[0]+ux*.11*h, tip[1]+uy*.11*h), (tip[0]+uy*.03*h, tip[1]-ux*.03*h)], "hut", lw*.6)
        for hx, hy in ((lx, ly), (rx, ry)):
            pen.ellipse(hx, hy, .022*h, .026*h, "ink", 0)
    if style == "professor":
        _bowtie(pen, (neck[0] + side*r*.12, hc[1]+r*1.12), r*(.6 if profile else 1), lw)
    if motion in ("sit_jiggle", "sit_spear"):
        fx, fy = hip[0]+p["r_knee"][0]*h, hip[1]+p["r_knee"][1]*h
        for dx, dy in ((.05, -.06), (.08, -.03), (.09, .01)):
            pen.line([(fx+dx*h*.6, fy+dy*h*.6), (fx+dx*h, fy+dy*h)], lw*.5)


def _outfit(pen, style, sh, hip, neck, h, lw, profile, side):
    k = .55 if profile else 1.0
    fill = {"teacher": "green", "scientist": "suit", "orange_shirt": "shirt", "caveman": "fur"}.get(style)
    if not fill:
        return
    top, bot = neck[1]+.01*h, hip[1]+(.04 if style != "scientist" else 0)*h
    wt, wb = .065*h*k, .095*h*k
    pen.poly([(neck[0]-wt*.5, top), (neck[0]+wt*.5, top), (sh[0]+wt, sh[1]), (hip[0]+wb, bot),
              (hip[0]-wb, bot), (sh[0]-wt, sh[1])], fill, lw*.6)
    if style in ("teacher", "scientist", "caveman"):
        pen.poly([(neck[0]-wt*.45, top), (neck[0]+wt*.45, top), (neck[0]+side*wt*.3, top+.09*h)], "white", lw*.4)
    if style == "teacher":
        for i in range(3):
            pen.dot(sh[0], sh[1]+.05*h+i*.055*h, lw*.35)
    if style == "caveman":
        for dx in (-.4, .0, .4):
            pen.dot(neck[0]+dx*wt, top+.08*h-abs(dx)*.03*h, lw*.9, "necklace")


def _face(pen, hc, r, emotion, view, lw, t, blink, talk=0.0, style="plain"):
    e = EMOTIONS.get(emotion, EMOTIONS["neutral"])
    cx, cy = hc
    side = 1 if view.endswith("right") else -1 if view.endswith("left") else 0
    if view in ("left", "right"):
        eyes = [(side*.55, 0)]           # one eye, near the leading edge
        mx, mw = side*.58, .5
    elif side:
        eyes = [(side*.04, 0), (side*.66, 1)]
        mx, mw = side*.30, .85
    else:
        eyes = [(-.34, 0), (.35, 1)]
        mx, mw = 0.0, 1.0
    lid = e["eyes"]
    if blink and lid in ("dot", "up", "wide") and (t % 3.2) > 3.08:
        lid = "closed"
    for ex, idx in eyes:
        px, py = cx+ex*r, cy-.14*r
        if lid == "dot":
            pen.dot(px, py, r*.065)
        elif lid in ("wide", "up"):
            pen.ellipse(px, py, r*.14, r*.15, "white", lw*.55)
            pen.dot(px + (.04*r if lid == "up" else 0), py - (.06*r if lid == "up" else 0), r*.055)
        elif lid == "half":
            pen.line([(px-.11*r, py-.03*r), (px+.11*r, py-.03*r)], lw*.7)
            pen.dot(px, py+.02*r, r*.055)
        elif lid == "closed":
            pen.line([(px-.09*r, py), (px+.09*r, py)], lw*.7)
        else:
            pen.curve((px-.11*r, py+.04*r), (px, py-.11*r), (px+.11*r, py+.04*r), lw*.7)
        if e["brows"]:
            inner, outer = e["brows"][idx]
            d = 1 if ex < eyes[-1][0] else -1            # direction towards the nose
            if len(eyes) == 1:
                d = side
            pen.line([(px-d*.23*r, py-.24*r+outer*r), (px+d*.20*r, py-.24*r+inner*r)], lw*.95)
    m, mxp, my = e["mouth"], cx+mx*r, cy+.32*r
    w = .39*r*mw
    if talk > 0:
        pen.ellipse(mxp, my+.08*r, r*.20*mw, r*(.05+.17*talk), "book_red", lw*.7)
    elif m == "smirk":
        pen.curve((mxp-w, my-.10*r), (mxp, my+.32*r), (mxp+w, my-.09*r), lw*.95)
        pen.line([(mxp+w-.03*r, my-.14*r), (mxp+w+.02*r, my-.05*r)], lw*.6)
    elif m == "smile":
        pen.curve((mxp-w, my-.04*r), (mxp, my+.30*r), (mxp+w, my-.04*r), lw*.9)
    elif m == "frown":
        pen.curve((mxp-w*.8, my+.12*r), (mxp, my-.10*r), (mxp+w*.8, my+.12*r), lw*.9)
    elif m == "flat":
        pen.line([(mxp-w*.55, my+.04*r), (mxp+w*.55, my+.04*r)], lw*.9)
    elif m == "skew":
        pen.line([(mxp-w*.6, my+.10*r), (mxp+w*.6, my-.02*r)], lw*.9)
    elif m == "wavy":
        pen.line([(mxp-w*.7+i*w*.28, my+.05*r+(.05*r if i % 2 else -.02*r)) for i in range(6)], lw*.75)
    elif m in ("o", "small_o"):
        s = .15 if m == "o" else .08
        pen.ellipse(mxp, my+.08*r, r*s*mw, r*s*1.15, "book_red", lw*.6)
    elif m == "grin":
        top = bezier((mxp-w*1.2, my-.08*r), (mxp, my+.04*r), (mxp+w*1.2, my-.08*r))
        low = bezier((mxp+w*1.2, my-.08*r), (mxp, my+.58*r), (mxp-w*1.2, my-.08*r))
        pen.poly(top+low, "white", lw*.75)
        pen.curve((mxp-w*.95, my+.05*r), (mxp, my+.20*r), (mxp+w*.95, my+.05*r), lw*.45)


def _headgear(pen, style, hc, r, lw, view, side):
    cx, cy = hc
    P = lambda pts: [(cx+a*r, cy+b*r) for a, b in pts]
    profile = view in ("left", "right")
    if style == "channel":
        # Signature three-spike black hairstyle, kept simple and consistent.
        spikes = P([(-.92, -.42), (-.82, -.86), (-.42, -.66),
                    (-.12, -1.20), (.10, -.72), (.48, -1.05),
                    (.70, -.56), (.96, -.38)])
        pen.poly(spikes, "ink", lw*.8)
    elif style == "professor":
        k, sk = (.85 if profile else 1.0), side*.12
        base = P([(-.93*k, -.50), (-.66*k, -1.12), (.0, -1.25), (.68*k, -1.10), (.86*k, -.55)]) + \
               P(bezier((.86*k, -.55), (0, -.98), (-.93*k, -.50)))
        pen.poly(base, "cap_black", lw*.8)
        pen.poly(P([(-.30, -1.16), (.28, -1.16), (.38*k, -.82), (-.42*k, -.80)]), "cap_shine", 0)
        pen.poly(P([(-1.40*k, -1.10), (sk, -1.68), (1.38*k, -1.22), (sk, -.86)]), "cap_black", lw*.8)
        d = -side if side else 1            # tassel hangs behind the head in side views
        tx = 1.14*k*d
        pen.line(P([(.95*k*d, -1.26), (tx, -1.24), (tx+.03*d, -.82)]), lw*.55, "gold")
        pen.dot(cx+(tx+.03*d)*r, cy-.78*r, r*.09, "gold")
        pen.poly(P([(tx-.08, -.70), (tx+.14, -.70), (tx+.22, -.20), (tx-.14, -.20)]), "gold", lw*.55)
    elif style == "kid_cap":
        pen.poly(P([(-.96, -.34)] + [(.96*math.cos(math.radians(a)), -.30+.82*math.sin(math.radians(a))) for a in range(180, 361, 15)] + [(.96, -.34), (0, -.56)]), "red", lw*.7)
        s = side or 1
        pen.poly(P([(.5*s, -.80), (1.45*s, -.98), (1.40*s, -.70), (.80*s, -.55)]), "red", lw*.7)
    elif style in ("teacher", "caveman", "scientist"):
        hair = {"teacher": "hair", "caveman": "hair", "scientist": "ink"}[style]
        if view == "back":
            pen.ellipse(cx, cy, r*.99, r*.98, hair, lw*.7)
        outer = [(1.04*math.cos(math.radians(a)), 1.04*math.sin(math.radians(a))) for a in range(190, 351, 16)]
        if style == "teacher":
            fringe = [(.9, -.2), (.35, -.55), (.0, -.82), (-.4, -.45), (-.95, -.1)]
            pen.ellipse(cx+(-.55*side if side else .45)*r, cy-1.12*r, .34*r, .31*r, hair, lw*.7)
        else:
            fringe = [(1.0, .0), (.72, -.45), (.55, -.30), (.25, -.62), (.05, -.45), (-.3, -.68), (-.55, -.42), (-1.0, .1)]
            outer = [(a*(1.13 if i % 2 else 1.0), b*(1.13 if i % 2 else 1.0)) for i, (a, b) in enumerate(outer)]
        pen.poly(P(outer+fringe), hair, lw*.7)
    else:
        pen.curve(*P([(-.12, -1.0), (.05, -1.14), (.25, -1.08)]), lw*.7)
    if style == "scientist" and view != "back":
        xs = [side*.55] if profile else [-.34, .35]
        for a in xs:
            pen.ellipse(cx+a*r, cy-.02*r, .17*r, .13*r, None, lw*.55)
        if not profile:
            pen.line(P([(-.17, -.05), (.18, -.05)]), lw*.5)


def _bowtie(pen, c, r, lw):
    x, y = c
    for d in (-1, 1):
        pen.poly([(x, y-.07*r), (x+d*.48*r, y-.26*r), (x+d*.52*r, y), (x+d*.46*r, y+.27*r), (x, y+.08*r)], "bow_red", lw*.6)
        pen.line([(x+d*.11*r, y-.01*r), (x+d*.28*r, y-.07*r)], lw*.3)
        pen.line([(x+d*.11*r, y+.03*r), (x+d*.28*r, y+.09*r)], lw*.3)
    pen.ellipse(x, y, .13*r, .14*r, "bow_red", lw*.6)
