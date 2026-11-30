"""Animated line-art figures and scenes for the project cards (pure SMIL).

Every s_* scene fits a 200 x 120 box with its origin at the top-left.
"""
import itertools
import math

CORE, INK, MUTED, EDGE = "#161B22", "#E6EDF3", "#8B949E", "#30363D"
RED, GREEN, BLUE, AMBER = "#F85149", "#3FB950", "#58A6FF", "#D29922"
PAPER, BLACK = "#C9D1D9", "#0d1117"
EASE = "0.45 0 0.55 1"
_ids = itertools.count()


def uid():
    return f"s{next(_ids)}"


def n(x):
    return f"{x:.5g}"


def _kt(kt):
    return f' keyTimes="{";".join(n(k) for k in kt)}"' if kt else ""


def _spline(count, ease):
    return f' calcMode="spline" keySplines="{";".join([EASE] * (count - 1))}"' if ease else ""


def an(attr, vals, dur, begin=0, kt=None, calc=None, ease=False):
    mode = f' calcMode="{calc}"' if calc else _spline(len(vals), ease)
    return (f'<animate attributeName="{attr}" dur="{n(dur)}s" begin="{n(begin)}s" repeatCount="indefinite" '
            f'values="{";".join(str(v) for v in vals)}"{_kt(kt)}{mode}/>')


def at(kind, vals, dur, begin=0, kt=None, ease=True):
    return (f'<animateTransform attributeName="transform" type="{kind}" dur="{n(dur)}s" begin="{n(begin)}s" '
            f'repeatCount="indefinite" values="{";".join(str(v) for v in vals)}"{_kt(kt)}{_spline(len(vals), ease)}/>')


def rot(angles, cx, cy, dur, begin=0, kt=None, ease=True):
    return at("rotate", [f"{n(a)} {n(cx)} {n(cy)}" for a in angles], dur, begin, kt, ease)


def show(t0, t1, dur, peak=1, fade=0.015):
    """Opacity timeline: visible from t0 to t1 (fractions of the loop), hidden otherwise."""
    return an("opacity", [0, 0, peak, peak, 0, 0], dur,
              kt=[0, t0, min(t0 + fade, t1), t1, min(t1 + fade, 1), 1])


def motion(path, dur, begin=0, rotate=False, key=None):
    """Travel along a path; key = (keyPoints, keyTimes) to pause or pace the trip."""
    r = ' rotate="auto"' if rotate else ""
    k = (f' calcMode="linear" keyPoints="{";".join(n(p) for p in key[0])}" keyTimes="{";".join(n(t) for t in key[1])}"'
         if key else "")
    return f'<animateMotion dur="{n(dur)}s" begin="{n(begin)}s" repeatCount="indefinite" path="{path}"{r}{k}/>'


def limb(x1, y1, x2, y2, c, w=6.4):
    a = f'x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke-linecap="round"'
    return f'<line {a} stroke="{c}" stroke-width="{w}"/><line {a} stroke="{CORE}" stroke-width="{n(w - 2.8)}"/>'


def tx(x, y, s, size, fill, anchor="start", weight="normal", mono=True, extra=""):
    cls = ' class="m"' if mono else ""
    return (f'<text x="{n(x)}" y="{n(y)}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}"{cls}{extra}>{s}</text>')


def ground(c, y=104, x1=8, x2=192, speed=None):
    s = f'<path d="M{x1},{y} H{x2}" stroke="{c}" stroke-width="1.2" opacity=".4"/>'
    if speed:
        s += (f'<path d="M{x1},{y + 5} H{x2}" stroke="{c}" stroke-width="1.6" stroke-dasharray="9 15" '
              f'stroke-linecap="round" opacity=".5"><animate attributeName="stroke-dashoffset" from="0" to="24" '
              f'dur="{speed}s" repeatCount="indefinite"/></path>')
    return s


# ───────────────────────────── figures ─────────────────────────────

def humanoid(c, T=1.3):
    """Side view walking towards +x. Hip at the origin, soles at y = 42."""
    def leg(begin):
        return ('<g>' + rot([-24, 24, -24], 0, 0, T, begin) + limb(0, 0, 0, 20, c)
                + '<g>' + rot([0, 0, 46, 0], 0, 20, T, begin, kt=[0, .5, .76, 1]) + limb(0, 20, 0, 38, c, 5.8)
                + f'<path d="M-2,40 h9" stroke="{c}" stroke-width="4" stroke-linecap="round"/></g>'
                + f'<circle cy="20" r="1.5" fill="{c}"/></g>')

    def arm(begin):
        return ('<g>' + rot([22, -22, 22], 0, -27, T, begin) + limb(0, -27, 0, -13, c, 5.8)
                + '<g transform="rotate(-28 0 -13)">' + limb(0, -13, 0, -1.5, c, 5.2)
                + f'<circle cy="0" r="2.5" fill="{c}"/></g></g>')

    body = (f'<rect x="-13.5" y="-28" width="6" height="16" rx="2.5" fill="{CORE}" stroke="{c}" stroke-width="1.3"/>'
            f'<rect x="-9" y="-32" width="18" height="33" rx="6.5" fill="{CORE}" stroke="{c}" stroke-width="1.7"/>'
            f'<rect x="-7" y="-3" width="14" height="8" rx="3.5" fill="{CORE}" stroke="{c}" stroke-width="1.5"/>'
            f'<circle cx="2.5" cy="-21" r="2.6" fill="{c}">' + an("opacity", [1, .3, 1], 1.6) + '</circle>'
            f'<path d="M0,-32 v-3.5" stroke="{c}" stroke-width="3.6"/>'
            f'<rect x="-7" y="-49" width="15.5" height="14" rx="5.5" fill="{CORE}" stroke="{c}" stroke-width="1.7"/>'
            f'<path d="M2,-42.5 h5" stroke="{c}" stroke-width="2.8" stroke-linecap="round"/>'
            f'<rect x="-3.5" y="-52.5" width="8.5" height="3.5" rx="1.5" fill="{c}"/>')
    return ('<g>' + at("translate", ["0,0", "0,-1.3", "0,0", "0,-1.3", "0,0"], T)
            + f'<g opacity=".45"><g transform="rotate(4)">{arm(-T / 2)}</g>{leg(-T / 2)}</g>'
            + leg(0) + f'<g transform="rotate(4)">{body}{arm(0)}</g></g>')


def quadruped(c, T=0.8, walk=True, pitch=None):
    """Side view facing +x. Body centre at the origin, feet at y = 38."""
    def leg(hx, begin):
        sw = rot([-15, 15, -15], hx, 6, T, begin) if walk else ""
        kn = rot([0, 0, -36, 0], hx - 7, 21, T, begin, kt=[0, .5, .76, 1]) if walk else ""
        return ('<g>' + sw + limb(hx, 6, hx - 7, 21, c, 6.2)
                + '<g>' + kn + limb(hx - 7, 21, hx - 1, 35.5, c, 4.8)
                + f'<circle cx="{hx - 1}" cy="36" r="2.1" fill="{c}"/></g>'
                + f'<circle cx="{hx}" cy="6" r="1.8" fill="{c}"/></g>')

    body = (f'<rect x="-34" y="-9" width="66" height="17" rx="7.5" fill="{CORE}" stroke="{c}" stroke-width="1.7"/>'
            f'<path d="M-22,-0.5 h40" stroke="{c}" stroke-width="1.2" opacity=".4"/>'
            f'<rect x="-8" y="-13.5" width="13" height="4.5" rx="2" fill="{c}"/>'
            f'<g transform="rotate(-14 30 -4)"><rect x="26" y="-14" width="21" height="13.5" rx="5.5" fill="{CORE}" '
            f'stroke="{c}" stroke-width="1.7"/><rect x="42.5" y="-10.5" width="3" height="6.5" rx="1.4" fill="{c}"/></g>')
    if pitch:
        body = '<g>' + rot(pitch[0], -23, 6, pitch[1], kt=pitch[2]) + body + '</g>'
    far = '<g opacity=".45">' + leg(-27, -T / 2) + leg(19, 0) + '</g>'
    return far + body + leg(-23, 0) + leg(23, -T / 2)


def _ik(wx, wy, l1, l2):
    """Joint angles (shoulder, elbow, wrist) putting the wrist at (wx, wy) with the tool pointing down."""
    d = min(math.hypot(wx, wy), l1 + l2 - 0.01)
    a = math.atan2(wy, wx)
    b = math.acos((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))
    t1 = min((a - b, a + b), key=math.sin)                       # the higher elbow
    ex, ey = l1 * math.cos(t1), l1 * math.sin(t1)
    rel = (math.degrees(math.atan2(wy - ey, wx - ex) - t1) + 180) % 360 - 180
    t1 = math.degrees(t1) % 360 - 360
    return t1, rel, 90 - t1 - rel


def arm(c, T=6.0, pick=(-44, 6.5), place=(45, -5.5), crate=AMBER):
    """Pick-and-place manipulator. Shoulder at the origin, base plate 12 below it."""
    L1, L2, G = 34, 30, 11
    aP, P = (-pick[0], pick[1] - G - 23), (-pick[0], pick[1] - G)
    aQ, Q = (place[0], place[1] - G - 23), (place[0], place[1] - G)
    kt = [0, .1, .14, .24, .5, .6, .64, .74, 1]
    sh, el, wr = zip(*(_ik(x, y, L1, L2) for x, y in (aP, P, P, aP, aQ, Q, Q, aQ, aP)))
    grip = ["0,0", "0,0", "0,{0}", "0,{0}", "0,0", "0,0"]
    gk = [0, .1, .12, .6, .62, 1]
    box = f'width="11" height="11" rx="2" fill="{crate}" stroke="{BLACK}" stroke-width="1"'
    tool = (f'<rect x="5.5" y="-5.5" {box} opacity="0">' + an("opacity", [0, 0, 1, 1, 0, 0], T, kt=[0, .12, .121, .62, .621, 1]) + '</rect>'
            f'<path d="M4,-8.5 V8.5" stroke="{c}" stroke-width="3.2" stroke-linecap="round"/>'
            + '<g>' + at("translate", [g.format("0.9") for g in grip], T, kt=gk, ease=False)
            + f'<path d="M4,-7.6 H15.5" stroke="{c}" stroke-width="2.4" stroke-linecap="round"/></g>'
            + '<g>' + at("translate", [g.format("-0.9") for g in grip], T, kt=gk, ease=False)
            + f'<path d="M4,7.6 H15.5" stroke="{c}" stroke-width="2.4" stroke-linecap="round"/></g>'
            + f'<circle r="2.7" fill="{CORE}" stroke="{c}" stroke-width="1.5"/>')
    yaw = at("scale", ["-1 1", "-1 1", "1 1", "1 1", "-1 1"], T, kt=[0, .24, .5, .74, 1])
    links = ('<g>' + yaw + '<g>' + rot(sh, 0, 0, T, kt=kt, ease=False) + limb(0, 0, L1, 0, c, 7)
             + f'<g transform="translate({L1},0)"><g>' + rot(el, 0, 0, T, kt=kt, ease=False) + limb(0, 0, L2, 0, c, 6)
             + f'<g transform="translate({L2},0)"><g>' + rot(wr, 0, 0, T, kt=kt, ease=False) + tool + '</g></g>'
             + f'<circle r="2.9" fill="{CORE}" stroke="{c}" stroke-width="1.5"/></g></g></g></g>')
    px, py, qx, qy = pick[0] - 5.5, pick[1] - 5.5, place[0] - 5.5, place[1] - 5.5
    return (f'<rect x="{n(qx - 8)}" y="{n(qy + 11)}" width="27" height="{n(12 - qy - 11)}" rx="2" fill="{CORE}" stroke="{MUTED}" stroke-width="1.3"/>'
            f'<rect x="{n(qx)}" y="{n(qy)}" width="11" height="11" rx="2" fill="none" stroke="{MUTED}" stroke-width="1" stroke-dasharray="2 2"/>'
            f'<rect x="{n(px)}" y="{n(py)}" {box}>' + an("opacity", [1, 1, 0, 0, 1, 1], T, kt=[0, .12, .121, .8, .9, 1]) + '</rect>'
            f'<rect x="{n(qx)}" y="{n(qy)}" {box} opacity="0">' + an("opacity", [0, 0, 1, 1, 0, 0], T, kt=[0, .62, .621, .8, .9, 1]) + '</rect>'
            f'<path d="M-14,12 h28 l-5,-9.5 h-18 Z" fill="{CORE}" stroke="{c}" stroke-width="1.7" stroke-linejoin="round"/>'
            + links + f'<circle r="3.6" fill="{CORE}" stroke="{c}" stroke-width="1.7"/><circle r="1.2" fill="{c}"/>')


def amr(c):
    """Mobile manipulator, side view facing +x. Wheels touch y = 0."""
    def wheel(x):
        return (f'<g transform="translate({x},-7)"><circle r="7" fill="{CORE}" stroke="{c}" stroke-width="1.7"/><g>'
                + at("rotate", ["0", "360"], 1.2, ease=False)
                + f'<path d="M-4.6,0 H4.6 M0,-4.6 V4.6" stroke="{c}" stroke-width="1.2"/></g><circle r="1.6" fill="{c}"/></g>')
    mast = ('<g>' + rot([-12, 10, -12], -8, -25, 4) + limb(-8, -25, -8, -44, c, 5.2)
            + '<g>' + rot([55, 95, 55], -8, -44, 4) + limb(-8, -44, -8, -60, c, 4.6)
            + f'<path d="M-11.5,-62 h7 M-11.5,-62 v-4 M-4.5,-62 v-4" stroke="{c}" stroke-width="1.8" fill="none" stroke-linecap="round"/></g></g>')
    return (mast + f'<rect x="-30" y="-25" width="60" height="16" rx="5" fill="{CORE}" stroke="{c}" stroke-width="1.7"/>'
            f'<rect x="14" y="-30.5" width="11" height="5.5" rx="2" fill="{c}"/>'
            f'<path d="M-22,-17 h20" stroke="{c}" stroke-width="1.2" opacity=".4"/>'
            + wheel(-18) + wheel(18))


def drone(c):
    """Quadrotor, front view. Body centre at the origin."""
    def prop(x):
        return (f'<path d="M{x},-3 V-9" stroke="{c}" stroke-width="2.2" stroke-linecap="round"/>'
                f'<ellipse cx="{x}" cy="-10" rx="13" ry="1.8" fill="{c}" opacity=".8">' + an("rx", [13, 3, 13], 0.16) + '</ellipse>')
    return ('<g>' + at("translate", ["0,0", "0,-4", "0,0"], 2.6)
            + f'<path d="M-26,-2 H26" stroke="{c}" stroke-width="2.6" stroke-linecap="round"/>' + prop(-26) + prop(26)
            + f'<path d="M-8,5 l-5,9 M8,5 l5,9" stroke="{c}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<rect x="-12" y="-7" width="24" height="13" rx="6" fill="{CORE}" stroke="{c}" stroke-width="1.7"/>'
            f'<circle cy="0" r="3" fill="{c}">' + an("opacity", [1, .35, 1], 1.2) + '</circle></g>')


# ───────────────────────────── scenes ─────────────────────────────

def s_grove(c):
    """Humanoid walking, LiDAR sweep, navigation inset."""
    arcs = ""
    for i, r in enumerate((14, 24, 34)):
        dx, dy = r * math.cos(math.radians(30)), r * math.sin(math.radians(30))
        arcs += (f'<path d="M{n(72 + dx)},{n(19 - dy)} A{r},{r} 0 0 1 {n(72 + dx)},{n(19 + dy)}" fill="none" stroke="{c}" '
                 f'stroke-width="1.5" stroke-linecap="round" opacity="0">' + an("opacity", [0, .9, 0], 1.8, begin=i * 0.25) + '</path>')
    route = "M136,52 C146,52 143,34 154,33 S168,44 180,24"
    nav = (f'<rect x="128" y="12" width="62" height="48" rx="5" fill="{CORE}" stroke="{c}" stroke-opacity=".45"/>'
           f'<rect x="138" y="20" width="9" height="13" rx="1.5" fill="{EDGE}"/><rect x="160" y="42" width="14" height="9" rx="1.5" fill="{EDGE}"/>'
           f'<path d="{route}" fill="none" stroke="{c}" stroke-width="1.4" stroke-dasharray="3 3"/>'
           f'<circle cx="180" cy="24" r="2.4" fill="{c}"/><circle cx="180" cy="24" r="3" fill="none" stroke="{c}">'
           + an("r", [3, 8], 1.6) + an("opacity", [.9, 0], 1.6) + '</circle>'
           f'<circle r="2.6" fill="{INK}">' + motion(route, 4) + '</circle>')
    return (ground(c, speed=0.49) + arcs + nav + f'<g transform="translate(62,62)">{humanoid(c)}</g>')


def s_go2(c):
    """Quadruped trotting; zones light up and report rows tick off."""
    T, zones = 6, [(126, 16, 30, 22), (160, 16, 26, 22), (126, 42, 60, 18)]
    out = (ground(c, speed=0.62)
           + f'<path d="M106,51 L122,24 L122,62 Z" fill="{c}" opacity=".16">' + an("opacity", [.08, .22, .08], 1.2) + '</path>'
           + f'<rect x="122" y="12" width="68" height="52" rx="5" fill="{CORE}" stroke="{c}" stroke-opacity=".45"/>')
    for i, (x, y, w, h) in enumerate(zones):
        a, b = i / 3 + 0.02, (i + 1) / 3
        out += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{c}" fill-opacity=".1" stroke="{c}" stroke-opacity=".5" stroke-width=".8"/>'
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{c}" opacity="0">' + show(a, b, T, .42) + '</rect>'
                + tx(x + 3, y + 8, f"Z{i + 1}", 6.5, INK, weight="bold")
                + f'<rect x="{x + w - 11}" y="{y + h - 10}" width="7" height="7" rx="1" fill="none" stroke="{INK}" stroke-width="1.1" opacity="0">'
                + show(a + .12, .96, T) + '</rect>')
        ry = 76 + i * 11
        out += (f'<g opacity="0">' + show(a + .16, .96, T)
                + f'<circle cx="128" cy="{ry}" r="3.4" fill="{c}"/><path d="M126.2,{ry} l1.4,1.5 l2.4,-3" fill="none" stroke="{BLACK}" stroke-width="1.2"/>'
                f'<rect x="136" y="{ry - 2}" width="{(46, 34, 52)[i]}" height="4" rx="2" fill="{MUTED}" opacity=".6"/></g>')
    return out + f'<g transform="translate(60,66)">{quadruped(c)}</g>'


def s_sighthound(c):
    """Quadruped inspecting a ladder rung by rung and filing the protocol."""
    T = 6
    ys = [94, 80, 66, 52, 38, 24]
    rail = lambda y, side: (144 + (104 - y) / 88 * 8) if side < 0 else (178 - (104 - y) / 88 * 8)
    out = (ground(c)
           + f'<polygon fill="{c}" opacity=".18" points="107,49 161,88 161,100">'
           + an("points", ["107,49 161,88 161,100", "107,49 161,16 161,30", "107,49 161,16 161,30", "107,49 161,88 161,100"], T,
                kt=[0, .5, .6, 1], ease=True) + '</polygon>'
           + f'<path d="M144,104 L152,16 M178,104 L170,16" stroke="{MUTED}" stroke-width="2.4" stroke-linecap="round"/>')
    for i, y in enumerate(ys):
        hit = 0.04 + i * 0.085
        bad = i == 3
        out += (f'<path d="M{n(rail(y, -1))},{y} H{n(rail(y, 1))}" stroke="{MUTED}" stroke-width="2.2" stroke-linecap="round">'
                + an("stroke", [MUTED, MUTED, AMBER if bad else GREEN, AMBER if bad else GREEN, MUTED], T, kt=[0, hit, hit + .01, .96, 1], calc="discrete")
                + '</path>')
    out += (f'<circle cx="161" cy="52" r="5" fill="none" stroke="{AMBER}" stroke-width="1.5" opacity="0">' + show(.3, .96, T)
            + an("r", [5, 9, 5], 1.2) + '</circle>')
    card = (f'<rect x="10" y="9" width="96" height="30" rx="5" fill="{CORE}" stroke="{c}" stroke-opacity=".45"/>'
            + tx(17, 20, "SAFETY PROTOCOL", 6.3, MUTED, extra=' letter-spacing=".5"'))
    for i, col in enumerate((GREEN, GREEN, AMBER)):
        card += (f'<circle cx="{20 + i * 10}" cy="30" r="3.2" fill="{EDGE}"/><circle cx="{20 + i * 10}" cy="30" r="3.2" fill="{col}" opacity="0">'
                 + show(.12 + i * .15, .96, T) + '</circle>')
    card += (f'<g opacity="0">' + show(.58, .96, T) + f'<rect x="52" y="24.5" width="48" height="11" rx="5.5" fill="{AMBER}"/>'
             + tx(76, 32.5, "NEEDS REVIEW", 5.8, BLACK, "middle", "bold") + '</g>')
    dog = quadruped(c, walk=False, pitch=([3, -7, -7, 3], T, [0, .5, .6, 1]))
    return out + card + f'<g transform="translate(60,66)">{dog}</g>'


def s_piper(c):
    """Arm picking a detected crate and placing it on a tray."""
    T = 6
    det = (f'<path d="M46,93 v-4 h4 M62,89 h4 v4" fill="none" stroke="{INK}" stroke-width="1.2" opacity="0">'
           + an("opacity", [1, 1, 0, 0, 1, 1], T, kt=[0, .1, .12, .86, .92, 1]) + '</path>'
           + f'<g opacity="0">' + an("opacity", [1, 1, 0, 0, 1, 1], T, kt=[0, .1, .12, .86, .92, 1])
           + tx(56, 84, "crate 0.97", 6.3, INK, "middle") + '</g>')
    hud = (f'<rect x="126" y="12" width="64" height="30" rx="5" fill="{CORE}" stroke="{c}" stroke-opacity=".45"/>'
           + tx(133, 23, "SIM → REAL", 6.3, MUTED, extra=' letter-spacing=".5"')
           + f'<rect x="133" y="29" width="50" height="5" rx="2.5" fill="{EDGE}"/>'
           f'<rect x="133" y="29" width="0" height="5" rx="2.5" fill="{c}">' + an("width", [0, 50, 50, 0], T, kt=[0, .62, .9, 1]) + '</rect>')
    return ground(c) + det + hud + f'<g transform="translate(100,92)">{arm(c, T)}</g>'


def s_whycode(c):
    """Fiducial marker turning in view while the detector holds its ID and pose."""
    T = 5
    unit = 2 * math.pi * 14.5 / 16
    code = " ".join(n(u * unit) for u in (1, 1, 2, 1, 1, 2, 1, 2, 2, 1, 1, 1))
    turn = at("scale", ["1 1", "0.58 1", "1 1"], T)
    marker = ('<g>' + turn + f'<rect x="-35" y="-35" width="70" height="70" rx="5" fill="{PAPER}"/>'
              f'<circle r="29" fill="{BLACK}"/><circle r="18" fill="{PAPER}"/>'
              f'<circle r="14.5" fill="none" stroke="{BLACK}" stroke-width="7" stroke-dasharray="{code}"/></g>')
    fit = ('<g>' + turn + f'<circle r="29" fill="none" stroke="{c}" stroke-width="2" stroke-dasharray="5 4" vector-effect="non-scaling-stroke">'
           + an("stroke-dashoffset", [0, -18], 1, ease=False) + '</circle>'
           f'<path d="M0,0 H27" stroke="{RED}" stroke-width="2.4" stroke-linecap="round" vector-effect="non-scaling-stroke"/></g>'
           f'<path d="M0,0 V-27" stroke="{GREEN}" stroke-width="2.4" stroke-linecap="round"/>'
           f'<path d="M0,0 H0" stroke="{BLUE}" stroke-width="2.4" stroke-linecap="round">'
           + an("d", ["M0,0 H0", "M0,0 H-22", "M0,0 H0"], T, ease=True) + '</path>'
           f'<circle r="2.6" fill="{INK}"/>')
    lock = (f'<path d="M-44,-34 V-44 H-34 M34,-44 H44 V-34 M44,34 V44 H34 M-34,44 H-44 V34" fill="none" stroke="{c}" '
            f'stroke-width="1.8" stroke-linecap="round">' + an("opacity", [1, .35, 1], 1.4) + '</path>')
    read = (f'<rect x="124" y="13" width="66" height="94" rx="6" fill="{CORE}" stroke="{c}" stroke-opacity=".45"/>'
            f'<circle cx="134" cy="26" r="2.6" fill="{GREEN}">' + an("opacity", [1, .25, 1], 1) + '</circle>'
            + tx(141, 28.5, "LOCKED", 7, INK, weight="bold", extra=' letter-spacing=".6"')
            + tx(133, 47, "ID", 7, MUTED) + tx(182, 60, "07", 24, INK, "end", "bold")
            + tx(133, 76, "6-DoF POSE", 6.5, MUTED, extra=' letter-spacing=".4"')
            + tx(133, 91, "1.3 ms", 11, c, weight="bold") + tx(133, 100.5, "PER 720p FRAME", 5.6, MUTED, extra=' letter-spacing=".3"'))
    return read + f'<g transform="translate(64,60)">{marker}{fit}{lock}</g>'


def s_olive(c):
    """Four sensor streams fused into one drift-free trajectory with loop closure."""
    T, L = 5, 251.4
    loop = "M130,26 H174 A12,12 0 0 1 186,38 V82 A12,12 0 0 1 174,94 H130 A12,12 0 0 1 118,82 V38 A12,12 0 0 1 130,26 Z"
    out = ""
    for i, name in enumerate(("LiDAR", "IMU", "CAMERA", "WHEELS")):
        y = 21.5 + i * 25.5
        feed = f"M52,{n(y)} C68,{n(y)} 66,60 79,60"
        out += (f'<rect x="8" y="{n(y - 7.5)}" width="44" height="15" rx="7.5" fill="{CORE}" stroke="{c}" stroke-opacity=".6"/>'
                + tx(30, y + 2.4, name, 6.6, INK, "middle")
                + f'<path d="{feed}" fill="none" stroke="{c}" stroke-opacity=".4" stroke-width="1.2"/>'
                f'<circle r="2" fill="{c}">' + motion(feed, 1.4, i * 0.35) + '</circle>')
    hub = (f'<circle cx="88" cy="60" r="12.5" fill="none" stroke="{c}" stroke-width="1.2" stroke-dasharray="3 4">'
           + at("rotate", ["0 88 60", "360 88 60"], 9, ease=False) + '</circle>'
           f'<circle cx="88" cy="60" r="9" fill="{CORE}" stroke="{c}" stroke-width="1.7"/>'
           f'<path d="M83.5,63 L88,55.5 L92.5,63 Z" fill="none" stroke="{c}" stroke-width="1.1"/>'
           f'<circle cx="83.5" cy="63" r="1.7" fill="{INK}"/><circle cx="88" cy="55.5" r="1.7" fill="{INK}"/><circle cx="92.5" cy="63" r="1.7" fill="{INK}"/>'
           f'<path d="M100.5,60 H117" stroke="{c}" stroke-width="1.2" stroke-opacity=".5"/>')
    nodes = "".join(f'<circle cx="{x}" cy="{y}" r="2.3" fill="{CORE}" stroke="{c}" stroke-width="1.3"/>'
                    for x, y in ((152, 26), (182.5, 29.5), (186, 60), (182.5, 90.5), (152, 94), (121.5, 90.5), (118, 60), (121.5, 29.5)))
    track = (f'<path d="{loop}" fill="none" stroke="{RED}" stroke-width="1.1" stroke-dasharray="2.5 3" opacity=".5" transform="rotate(8 152 60) translate(5,3)"/>'
             f'<path d="{loop}" fill="none" stroke="{c}" stroke-width="1.5" stroke-opacity=".45"/>'
             f'<path d="{loop}" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="36 {n(L - 36)}">'
             + an("stroke-dashoffset", [36, n(36 - L)], T) + '</path>' + nodes
             + f'<circle cx="130" cy="26" r="3" fill="none" stroke="{GREEN}" stroke-width="1.6">'
             + an("r", [3, 12, 12], T, kt=[0, .16, 1]) + an("opacity", [1, 0, 0], T, kt=[0, .16, 1]) + '</circle>'
             + '<g>' + motion(loop, T) + f'<circle r="6" fill="none" stroke="{c}" stroke-width="1.1">' + an("r", [3, 10], 1) + an("opacity", [.9, 0], 1)
             + f'</circle><circle r="3.4" fill="{INK}" stroke="{BLACK}" stroke-width="1"/></g>')
    return out + hub + track


def s_canopy(c):
    """Floor plan filling in as a robot explores; an object is found by name."""
    T = 10
    rooms = [("KITCHEN", 14, 62, 82, 46, 18, 72, .0, [(28, 99), (82, 74)]),
             ("OFFICE", 14, 12, 82, 50, 18, 22, .12, [(34, 31), (80, 24)]),
             ("LAB", 96, 12, 90, 38, 102, 22, .35, [(170, 25)]),
             ("LIVING", 96, 50, 90, 58, 102, 61, .55, [(172, 96), (120, 70)])]
    walk = ("M40,88 C46,78 55,74 55,62 C55,50 52,40 66,37 L96,37 C116,36 136,26 141,40 L141,50 "
            "C141,64 160,70 152,82 C146,90 120,85 96,85 C76,85 52,96 40,88 Z")
    out = ""
    for name, x, y, w, h, lx, ly, t0, pins in rooms:
        out += (f'<g opacity="0">' + an("opacity", [0, 0, 1, 1, 0, 0], T, kt=[0, t0, t0 + .03, .94, .98, 1])
                + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" opacity=".15"/>' + tx(lx, ly, name, 6.3, MUTED, extra=' letter-spacing=".5"'))
        for px, py in pins:
            out += f'<circle cx="{px}" cy="{py}" r="2.5" fill="{c}"/><circle cx="{px}" cy="{py}" r="5" fill="none" stroke="{c}" stroke-opacity=".5"/>'
        out += '</g>'
    walls = (f'<rect x="14" y="12" width="172" height="96" rx="2" fill="none" stroke="{INK}" stroke-width="1.8"/>'
             f'<path d="M96,12 V30 M96,44 V78 M96,92 V108 M14,62 H48 M62,62 H96 M96,50 H134 M148,50 H186" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>')
    find = (f'<g opacity="0">' + show(.64, .93, T)
            + f'<circle cx="34" cy="31" r="6" fill="none" stroke="{INK}" stroke-width="1.6">' + an("r", [5, 9, 5], 1.2) + '</circle>'
            f'<rect x="20" y="40" width="42" height="12" rx="6" fill="{INK}"/>' + tx(41, 48.6, "dustbin", 7, BLACK, "middle", "bold") + '</g>')
    bot = ('<g>' + motion(walk, T, rotate=True) + f'<path d="M0,0 L17,-10 A20,20 0 0 1 17,10 Z" fill="{c}" opacity=".32"/>'
           f'<circle r="3.6" fill="{INK}" stroke="{BLACK}" stroke-width="1"/></g>')
    return out + walls + find + bot


def s_nervros(c):
    """A typed request becomes a behaviour tree, is approved, then ticks through."""
    T, clip = 9, uid()
    chat = (f'<clipPath id="{clip}"><rect x="10" y="12" width="0" height="20">' + an("width", [0, 84, 84, 0], T, kt=[0, .13, .97, 1]) + '</rect></clipPath>'
            f'<rect x="10" y="13" width="84" height="18" rx="9" fill="{c}" fill-opacity=".2" stroke="{c}"/>'
            f'<g clip-path="url(#{clip})">' + tx(19, 25.2, "fetch the mug", 8.2, INK, mono=False) + '</g>')
    dots = "".join(f'<circle cx="{18 + i * 7}" cy="46" r="2" fill="{MUTED}" opacity="0">' + show(.14, .3, T)
                   + an("cy", [46, 43, 46], .7, begin=i * .15) + '</circle>' for i in range(3))
    plan = (f'<g opacity="0">' + show(.3, .96, T) + f'<rect x="10" y="37" width="70" height="18" rx="9" fill="{CORE}" stroke="{EDGE}"/>'
            + tx(19, 49.2, "plan · 3 steps", 7.6, MUTED, mono=False) + '</g>')
    ok = (f'<g opacity="0">' + show(.36, .96, T)
          + f'<rect x="10" y="63" width="62" height="20" rx="10" fill="{GREEN}" fill-opacity="0" stroke="{GREEN}" stroke-width="1.4">'
          + an("fill-opacity", [0, 0, .95, .95], T, kt=[0, .44, .45, 1]) + '</rect>'
          + f'<text x="41" y="76.4" font-size="8.2" text-anchor="middle" font-weight="bold" fill="{GREEN}">'
          + an("fill", [GREEN, GREEN, BLACK, BLACK], T, kt=[0, .44, .45, 1], calc="discrete") + '✓ approve</text>'
          + f'<circle cx="62" cy="73" r="3" fill="none" stroke="{INK}" stroke-width="1.4" opacity="0">'
          + an("r", [3, 3, 13, 13], T, kt=[0, .43, .5, 1]) + an("opacity", [0, 0, 1, 0, 0], T, kt=[0, .43, .44, .5, 1]) + '</circle></g>')
    tree = (f'<path d="M150,29 V42 M118,50 V42 H182 V50 M150,42 V50" fill="none" stroke="{MUTED}" stroke-width="1.3"/>'
            f'<rect x="140" y="12" width="20" height="17" rx="4" fill="{CORE}" stroke="{c}" stroke-width="1.6"/>'
            + tx(150, 24.4, "→", 10, c, "middle", "bold"))
    for i, name in enumerate(("walk", "pick", "place")):
        x, a, b = 118 + i * 32, .48 + i * .15, .48 + (i + 1) * .15
        tree += (f'<rect x="{x - 14}" y="50" width="28" height="17" rx="4" fill="{CORE}" stroke="{c}" stroke-width="1.4"/>'
                 f'<rect x="{x - 14}" y="50" width="28" height="17" rx="4" fill="{c}" opacity="0">' + show(a, b, T, .55, .01) + '</rect>'
                 + tx(x, 61.4, name, 7.2, INK, "middle")
                 + f'<circle cx="{x}" cy="77" r="3.3" fill="{EDGE}"/><g opacity="0">' + show(b - .01, .96, T)
                 + f'<circle cx="{x}" cy="77" r="3.3" fill="{GREEN}"/><path d="M{x - 1.8},77 l1.4,1.5 l2.4,-3" fill="none" stroke="{BLACK}" stroke-width="1.2"/></g>')
    bar = (tx(104, 97, "MISSION", 6.3, MUTED, extra=' letter-spacing=".5"') + f'<rect x="104" y="101" width="92" height="5" rx="2.5" fill="{EDGE}"/>'
           f'<rect x="104" y="101" width="0" height="5" rx="2.5" fill="{GREEN}">' + an("width", [0, 0, 92, 92, 0], T, kt=[0, .48, .93, .97, 1]) + '</rect>')
    return chat + dots + plan + ok + f'<g opacity="0">' + show(.3, .96, T) + tree + bar + '</g>'


# ───────────────────── mobile robots and drones ─────────────────────

def corners(x0, y0, x1, y1, k=6):
    """Path data for four detection-box corner ticks."""
    return (f"M{x0},{y0 + k} V{y0} H{x0 + k} M{x1 - k},{y0} H{x1} V{y0 + k} "
            f"M{x1},{y1 - k} V{y1} H{x1 - k} M{x0 + k},{y1} H{x0} V{y1 - k}")


def mecanum(c):
    """Mecanum base seen from above, facing +x. Centre at the origin."""
    wheels = ""
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        x, y, lean = sx * 13 - 7, sy * 19.5 - 4, sx * sy
        hatch = "".join(f'<path d="M{x + 3 + k * 4},{y + (7 if lean > 0 else 1)} l3,{-6 * lean}" stroke="{c}" stroke-width="1"/>'
                        for k in range(3))
        wheels += f'<rect x="{x}" y="{y}" width="14" height="8" rx="2.5" fill="{CORE}" stroke="{c}" stroke-width="1.4"/>{hatch}'
    return (wheels + f'<rect x="-21" y="-15.5" width="42" height="31" rx="6" fill="{CORE}" stroke="{c}" stroke-width="1.7"/>'
            f'<rect x="13" y="-6" width="5.5" height="12" rx="2" fill="{c}"/>'
            f'<circle cx="-4" r="6" fill="none" stroke="{c}" stroke-width="1.2" opacity=".55"/><circle cx="-4" r="1.7" fill="{c}"/>')


def kiwi(c):
    """Three-wheel kiwi-drive base seen from above. Centre at the origin."""
    wheels = "".join(f'<g transform="rotate({a})"><rect x="-6.5" y="-22" width="13" height="6.5" rx="2.4" fill="{CORE}" stroke="{c}" '
                     f'stroke-width="1.4"/><path d="M-2.2,-22 v6.5 M2.2,-22 v6.5" stroke="{c}" stroke-width=".9"/></g>' for a in (0, 120, 240))
    return (wheels + f'<circle r="15.5" fill="{CORE}" stroke="{c}" stroke-width="1.7"/>'
            f'<circle r="6" fill="none" stroke="{c}" stroke-width="1.2" opacity=".55"/><path d="M0,0 V-11" stroke="{INK}" stroke-width="2" stroke-linecap="round"/>')


def quad_top(c):
    """Quadrotor seen from above. Centre at the origin."""
    def rotor(x, y):
        return (f'<circle cx="{x}" cy="{y}" r="6.5" fill="{CORE}" stroke="{c}" stroke-width="1.3"/><g>'
                + at("rotate", [f"0 {x} {y}", f"360 {x} {y}"], .4, ease=False)
                + f'<path d="M{x - 5},{y} H{x + 5}" stroke="{c}" stroke-width="1.5" stroke-linecap="round"/></g>')
    return (f'<path d="M-9,-9 L9,9 M-9,9 L9,-9" stroke="{c}" stroke-width="2.6" stroke-linecap="round"/>'
            + rotor(-9, -9) + rotor(9, -9) + rotor(-9, 9) + rotor(9, 9)
            + f'<rect x="-4.5" y="-4.5" width="9" height="9" rx="2.5" fill="{CORE}" stroke="{c}" stroke-width="1.5"/><circle r="1.5" fill="{INK}"/>')


def s_r2(c):
    """Mecanum robot strafing to keep a ball in view, silos waiting on the right."""
    T, lag = 5, 0.45
    seen = ('<g>' + at("translate", ["0,36", "0,84", "0,36"], T)
            + f'<circle cx="128" r="6.5" fill="{AMBER}" stroke="{BLACK}"/>'
            f'<path d="{corners(117, -11, 139, 11)}" fill="none" stroke="{INK}" stroke-width="1.3"/>'
            + tx(128, -15, "ball", 6.3, INK, "middle") + '</g>')
    ray = (f'<line x1="72" x2="118" y1="40" y2="36" stroke="{c}" stroke-width="1.2" stroke-dasharray="3 3">'
           + an("y1", [40, 80, 40], T, begin=lag - T, ease=True) + an("y2", [36, 84, 36], T, ease=True) + '</line>')
    silos = ""
    for i, count in enumerate((2, 1, 0)):
        x = 162 + i * 13
        silos += f'<rect x="{x - 5}" y="30" width="10" height="60" rx="3" fill="{CORE}" stroke="{MUTED}" stroke-width="1.3"/>'
        silos += "".join(f'<circle cx="{x}" cy="{84.5 - k * 9}" r="3.6" fill="{AMBER}"/>' for k in range(count))
    silos += (f'<path d="{corners(153, 26, 197, 94, 8)}" fill="none" stroke="{c}" stroke-width="1.3">' + an("opacity", [1, .3, 1], 1.6)
              + '</path>' + tx(175, 21, "silos", 6.3, MUTED, "middle"))
    bot = '<g>' + at("translate", ["50,40", "50,80", "50,40"], T, begin=lag - T) + mecanum(c) + '</g>'
    return silos + ray + seen + bot


def s_agro(c):
    """Lift-and-claw robot plucking detected cotton bolls into its basket."""
    T = 8

    def boll(x, y, anim=""):
        return (f'<g transform="translate({x},{y})">{anim}<circle cx="-3" r="4" fill="{PAPER}"/><circle cx="3" r="4" fill="{PAPER}"/>'
                f'<circle cy="-3.4" r="4" fill="{PAPER}"/><path d="M-3.5,4 l3.5,3 l3.5,-3" fill="none" stroke="{GREEN}" stroke-width="1.5"/></g>')

    def target(x, y, a, b):
        return (f'<g opacity="0">' + show(a, b, T) + f'<path d="{corners(x - 9, y - 11, x + 9, y + 9, 5)}" fill="none" stroke="{INK}" stroke-width="1.2"/>'
                + tx(x, y - 15, "cotton", 6.3, INK, "middle") + '</g>')

    plant = (f'<path d="M163,104 C160,84 165,58 159,26 M161,80 q-4,-5 -7,-6 M161,56 q-6,-6 -11,-8 M162,68 q8,-3 13,-3 M160,42 q7,-4 12,-3" '
             f'fill="none" stroke="{GREEN}" stroke-width="1.8" stroke-linecap="round" opacity=".85"/>'
             f'<path d="M159,26 q-8,-2 -9,-9 q9,0 9,9 M159,26 q8,-3 8,-10 q-8,2 -8,10" fill="{GREEN}" opacity=".5"/>'
             + boll(177, 64) + boll(174, 38)
             + boll(150, 46, an("opacity", [1, 1, 0, 0, 1, 1], T, kt=[0, .12, .121, .92, .97, 1]))
             + boll(154, 72, an("opacity", [1, 1, 0, 0, 1, 1], T, kt=[0, .58, .581, .92, .97, 1])))
    yk, yv = [0, .24, .32, .36, .46, .70, .76, .80, .92, 1], [46, 46, 66, 66, 72, 72, 66, 66, 46, 46]
    ek, ev = [0, .10, .14, .24, .46, .56, .60, .70, 1], [12, 63, 63, 12, 12, 67, 67, 12, 12]
    lift = ('<g>' + at("translate", [f"0,{v}" for v in yv], T, kt=yk)
            + f'<line x1="77" y1="0" x2="89" y2="0" stroke="{c}" stroke-width="3" stroke-linecap="round">'
            + an("x2", [77 + e for e in ev], T, kt=ek, ease=True) + '</line>'
            + '<g>' + at("translate", [f"{e},0" for e in ev], T, kt=ek)
            + boll(87, 0, an("opacity", [0, 0, 1, 1, 0, 0, 1, 1, 0, 0], T, kt=[0, .12, .121, .34, .341, .58, .581, .78, .781, 1]))
            + f'<path d="M84,-5.5 H77 V5.5 H84" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>'
            + f'<rect x="63" y="-6.5" width="14" height="13" rx="3" fill="{CORE}" stroke="{c}" stroke-width="1.6"/></g>')
    wheel = "".join(f'<circle cx="{x}" cy="97.5" r="6.5" fill="{CORE}" stroke="{c}" stroke-width="1.7"/><circle cx="{x}" cy="97.5" r="1.7" fill="{c}"/>'
                    for x in (44, 102))
    base = (f'<rect x="67" y="22" width="6" height="64" rx="2" fill="{CORE}" stroke="{c}" stroke-width="1.4"/>'
            f'<path d="M87,71 v13 h24 v-13" fill="none" stroke="{c}" stroke-width="1.6" stroke-linejoin="round"/>'
            + boll(95, 78, an("opacity", [0, 0, 1, 1, 0, 0], T, kt=[0, .34, .341, .92, .96, 1]))
            + boll(104, 78, an("opacity", [0, 0, 1, 1, 0, 0], T, kt=[0, .78, .781, .92, .96, 1]))
            + f'<rect x="30" y="84" width="86" height="11" rx="4.5" fill="{CORE}" stroke="{c}" stroke-width="1.7"/>' + wheel)
    return ground(c) + plant + target(150, 46, 0, .12) + target(154, 72, .36, .58) + base + lift


def s_omni(c):
    """Kiwi-drive base gliding along a loop while it spins: translation and rotation are independent."""
    T = 8
    loop = "M76,24 C112,24 132,50 112,80 C98,100 54,100 40,80 C20,50 40,24 76,24 Z"
    trail = (f'<path d="{loop}" fill="none" stroke="{c}" stroke-opacity=".35" stroke-width="1.2" stroke-dasharray="3 3"/>'
             f'<path d="{loop}" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round" pathLength="100" stroke-dasharray="14 86">'
             + an("stroke-dashoffset", [14, -86], T) + '</path>')
    bot = ('<g>' + motion(loop, T) + f'<circle r="18" fill="none" stroke="{c}" stroke-width="1.1">' + an("r", [18, 30], 1.4)
           + an("opacity", [.8, 0], 1.4) + '</circle><g>' + at("rotate", ["0", "-360"], 6, ease=False) + kiwi(c) + '</g></g>'
           + '<g>' + motion(loop, T, rotate=True)
           + f'<path d="M24,0 H33 M29,-3.6 L33.5,0 L29,3.6" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g>')
    hud = (f'<rect x="156" y="30" width="38" height="56" rx="5" fill="{CORE}" stroke="{c}" stroke-opacity=".45"/>'
           + tx(161, 42, "TWIST", 6.3, MUTED, extra=' letter-spacing=".5"'))
    for i, (name, d) in enumerate((("vx", 1.9), ("vy", 2.6), ("ω", 3.4))):
        y = 49 + i * 11
        hud += (tx(161, y + 5, name, 6.6, INK) + f'<rect x="172" y="{y}" width="17" height="5" rx="2.5" fill="{EDGE}"/>'
                f'<rect x="172" y="{y}" width="6" height="5" rx="2.5" fill="{c}">' + an("width", [4, 17, 8, 14, 4], d, ease=True) + '</rect>')
    return trail + hud + bot


def s_eyrc(c):
    """Overhead camera tracks a marked robot through a road arena while event sites are classified."""
    T, L = 10, 392
    net = "M24,34 H176 V78 H24 Z M100,34 V78 M100,56 H176"
    lap = "M24,78 V34 H100 V56 H176 V78 Z"
    out = (f'<path d="M100,19 L16,30 M100,19 L184,30" stroke="{c}" stroke-opacity=".5" stroke-dasharray="3 3"/>'
           f'<rect x="91" y="6" width="18" height="10" rx="2.5" fill="{CORE}" stroke="{c}" stroke-width="1.5"/><circle cx="100" cy="17.5" r="2.8" fill="{c}"/>'
           f'<path d="{net}" fill="none" stroke="{EDGE}" stroke-width="7.5" stroke-linejoin="round" stroke-linecap="round"/>'
           f'<path d="{lap}" fill="none" stroke="{c}" stroke-width="1.6" stroke-linejoin="round" stroke-dasharray="5 4">'
           + an("stroke-dashoffset", [0, -18], 1) + '</path>')
    for x, y, s in ((40, 56, 22), (62, 46, 82), (138, 45, 180), (150, 67, 266), (70, 67, 346)):
        f = s / L
        out += (f'<rect x="{x - 6.5}" y="{y - 6.5}" width="13" height="13" rx="2" fill="{CORE}" stroke="{INK}" stroke-width="1.2"/>'
                f'<g opacity="0">' + show(f, .95, T) + f'<rect x="{x - 6.5}" y="{y - 6.5}" width="13" height="13" rx="2" fill="{c}"/>'
                f'<path d="M{x - 3},{y} l2.2,2.4 l4,-5" fill="none" stroke="{BLACK}" stroke-width="1.6"/></g>')
    bot = ('<g>' + motion(lap, T) + f'<rect x="-7" y="-7" width="14" height="14" rx="2" fill="{PAPER}"/><rect x="-5" y="-5" width="10" height="10" fill="{BLACK}"/>'
           f'<rect x="-2.5" y="-2.5" width="2.5" height="2.5" fill="{PAPER}"/><rect x="0" y="0" width="2.5" height="2.5" fill="{PAPER}"/></g>')
    strip = (f'<path d="M20,106 c-5.5,-6 -5,-11.5 0,-11.5 c5,0 5.5,5.5 0,11.5 Z" fill="{c}"/><circle cx="20" cy="99" r="1.6" fill="{BLACK}"/>'
             + tx(30, 103.4, "QGIS · LIVE POSITION", 6.3, MUTED, extra=' letter-spacing=".5"')
             + f'<circle cx="184" cy="101" r="2.6" fill="{GREEN}">' + an("opacity", [1, .2, 1], 1) + '</circle>')
    return out + bot + strip


def s_skynet(c):
    """Small quadrotor mapping a room with its range sensors while it flies to a goal."""
    T = 8
    route = "M32,30 C36,56 54,72 74,68 C98,64 102,34 128,30 C150,27 166,50 166,70"

    def wall(d, t0):
        return (f'<path d="{d}" stroke="{INK}" stroke-width="2.2" stroke-linecap="round" opacity=".15">'
                + an("opacity", [.15, .15, 1, 1, .15], T, kt=[0, t0, t0 + .05, .95, 1]) + '</path>')

    room = (f'<rect x="12" y="10" width="176" height="80" rx="3" fill="none" stroke="{MUTED}" stroke-width="1.4" stroke-opacity=".6"/>'
            + wall("M72,10 V50", .2) + wall("M128,50 V90", .45)
            + f'<path d="{route}" fill="none" stroke="{c}" stroke-opacity=".35" stroke-width="1.2" stroke-dasharray="3 3"/>'
            f'<path d="{route}" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100">'
            + an("stroke-dashoffset", [100, 0, 0, 100], T, kt=[0, .8, .95, 1]) + '</path>'
            f'<circle cx="166" cy="70" r="3" fill="{c}"/><circle cx="166" cy="70" r="4" fill="none" stroke="{c}">'
            + an("r", [4, 10], 1.6) + an("opacity", [.9, 0], 1.6) + '</circle>')
    craft = ('<g>' + motion(route, T, key=([0, 1, 1], [0, .8, 1])) + an("opacity", [1, 1, 0, 0, 1], T, kt=[0, .93, .96, .99, 1])
             + f'<path d="M15,0 H29 M-15,0 H-29 M0,15 V29 M0,-15 V-29" stroke="{c}" stroke-width="1.2" stroke-dasharray="2 3">'
             + an("opacity", [.9, .2, .9], .8) + '</path>' + quad_top(c) + '</g>')
    strip = (f'<rect x="12" y="96" width="52" height="14" rx="7" fill="{CORE}" stroke="{EDGE}"/><circle cx="21" cy="103" r="2.5" fill="{RED}">'
             + an("opacity", [1, .2, 1], 1) + '</circle>' + tx(28, 105.4, "STREAM", 6.3, INK, extra=' letter-spacing=".5"')
             + tx(74, 105.4, "MAP", 6.3, MUTED, extra=' letter-spacing=".5"') + f'<rect x="94" y="100.5" width="94" height="5" rx="2.5" fill="{EDGE}"/>'
             f'<rect x="94" y="100.5" width="0" height="5" rx="2.5" fill="{c}">' + an("width", [0, 94, 94, 0], T, kt=[0, .8, .95, 1]) + '</rect>')
    return room + craft + strip


def s_tello(c):
    """Drone holding a moving ArUco marker in view, a second drone following in formation."""
    T, lag = 6, 0.5
    cells = "".join(f'<rect x="{-7 + 3.5 * j}" y="{-7 + 3.5 * i}" width="3.5" height="3.5" fill="{PAPER}"/>'
                    for i, row in enumerate(("1001", "0110", "1101", "0010")) for j, bit in enumerate(row) if bit == "1")
    tag = ('<g>' + at("translate", ["154,38", "164,60", "150,84", "154,38"], T)
           + f'<rect x="-11" y="-11" width="22" height="22" rx="2" fill="{PAPER}"/><rect x="-8.5" y="-8.5" width="17" height="17" fill="{BLACK}"/>{cells}'
           f'<path d="{corners(-16, -16, 16, 16)}" fill="none" stroke="{c}" stroke-width="1.4">' + an("opacity", [1, .4, 1], 1.2) + '</path>'
           + tx(0, -20, "ID 3", 6.6, INK, "middle", "bold") + '</g>')
    sight = (f'<line x1="84" y1="40" x2="138" y2="38" stroke="{c}" stroke-width="1.2" stroke-dasharray="3 3">'
             + an("x1", [84, 88, 82, 84], T, begin=lag - T, ease=True) + an("y1", [40, 60, 82, 40], T, begin=lag - T, ease=True)
             + an("x2", [138, 148, 134, 138], T, ease=True) + an("y2", [38, 60, 84, 38], T, ease=True) + '</line>')
    lead = '<g>' + at("translate", ["68,40", "72,60", "66,82", "68,40"], T, begin=lag - T) + drone(c) + '</g>'
    wing = ('<g opacity=".5">' + at("translate", ["24,56", "28,74", "22,92", "24,56"], T, begin=2 * lag - T)
            + f'<g transform="scale(.6)">{drone(c)}</g></g>')
    return wing + sight + tag + lead


# ───────────────────── simulation, AI and tooling ─────────────────────

def s_wsim(c):
    """Robot looping a warehouse aisle past rack-mounted markers while the run is recorded."""
    T, L = 9, 290.3
    lap = "M40,52 H160 A8,8 0 0 1 160,68 H40 A8,8 0 0 1 40,52 Z"
    racks = ""
    for y in (10, 86):
        racks += (f'<rect x="14" y="{y}" width="172" height="24" rx="3" fill="{CORE}" stroke="{MUTED}" stroke-opacity=".7" stroke-width="1.3"/>'
                  + "".join(f'<path d="M{x},{y + 2} v20" stroke="{MUTED}" stroke-opacity=".3"/>' for x in range(42, 186, 28)))
    marks = ""
    for i, (x, y, s) in enumerate(((52, 39, 12), (100, 39, 60), (148, 39, 108), (124, 81, 181.1), (76, 81, 229.1))):
        f = s / L
        marks += (f'<circle cx="{x}" cy="{y}" r="5.4" fill="{PAPER}"/><circle cx="{x}" cy="{y}" r="3.6" fill="{BLACK}"/><circle cx="{x}" cy="{y}" r="1.7" fill="{PAPER}"/>'
                  f'<circle cx="{x}" cy="{y}" r="6" fill="none" stroke="{c}" stroke-width="1.5" opacity="0">'
                  + an("r", [6, 6, 13, 13], T, kt=[0, f, f + .06, 1]) + an("opacity", [0, 0, 1, 0, 0], T, kt=[0, f, f + .005, f + .06, 1]) + '</circle>'
                  f'<circle cx="{120 + i * 9}" cy="98" r="3" fill="{EDGE}"/><circle cx="{120 + i * 9}" cy="98" r="3" fill="{GREEN}" opacity="0">'
                  + show(f, .96, T) + '</circle>')
    bot = ('<g>' + motion(lap, T, rotate=True) + f'<path d="M7,0 L27,-11 A26,26 0 0 1 27,11 Z" fill="{c}" opacity=".28"/>'
           f'<rect x="-7" y="-10" width="9" height="3.4" rx="1.5" fill="{c}"/><rect x="-7" y="6.6" width="9" height="3.4" rx="1.5" fill="{c}"/>'
           f'<rect x="-10" y="-7.5" width="20" height="15" rx="4" fill="{CORE}" stroke="{c}" stroke-width="1.6"/><circle cx="5" r="1.8" fill="{INK}"/></g>')
    labels = (f'<circle cx="23" cy="22" r="2.6" fill="{RED}">' + an("opacity", [1, .2, 1], 1) + '</circle>'
              + tx(30, 24.4, "REC · CAMERA + ODOMETRY", 6.3, INK, extra=' letter-spacing=".4"')
              + tx(22, 100.4, "GROUND TRUTH", 6.3, MUTED, extra=' letter-spacing=".5"'))
    return (racks + f'<path d="{lap}" fill="none" stroke="{c}" stroke-opacity=".4" stroke-width="1.2" stroke-dasharray="3 3"/>'
            + marks + labels + bot)


def s_sepsis(c):
    """Research PDFs flowing through an index into an evidence table whose rows point back to their source."""
    T = 8
    pages = "".join(f'<rect x="{14 + i * 4}" y="{30 - i * 4}" width="42" height="56" rx="3" fill="{CORE}" stroke="{MUTED}" stroke-width="1.3"/>'
                    for i in (2, 1, 0))
    pages += "".join(f'<path d="M20,{y} H{x}" stroke="{MUTED}" stroke-width="1.7" stroke-linecap="round" opacity=".7"/>'
                     for y, x in ((40, 50), (47, 44), (61, 50), (68, 40), (75, 47)))
    pages += (f'<path d="M20,54 H50" stroke="{c}" stroke-width="3.4" stroke-linecap="round">' + an("opacity", [1, .45, 1], 1.4) + '</path>'
              + tx(35, 96, "PDF", 6.3, MUTED, "middle", extra=' letter-spacing=".6"'))
    hub = (f'<path d="M56,58 H72 M90,58 H106" stroke="{c}" stroke-opacity=".5" stroke-width="1.2"/>'
           f'<circle cx="81" cy="58" r="9.5" fill="{CORE}" stroke="{c}" stroke-width="1.7"/>'
           f'<path d="M76,54.5 v7 c0,3 10,3 10,0 v-7 M76,58 c0,3 10,3 10,0" fill="none" stroke="{c}" stroke-width="1.1"/>'
           f'<ellipse cx="81" cy="54.5" rx="5" ry="2" fill="none" stroke="{c}" stroke-width="1.1"/>'
           + "".join(f'<circle r="2" fill="{c}">' + motion("M56,58 H72" if k == 0 else "M90,58 H106", 1.2, k * .6) + '</circle>' for k in range(2)))
    table = (f'<rect x="106" y="20" width="84" height="80" rx="4" fill="{CORE}" stroke="{c}" stroke-opacity=".45"/>'
             f'<path d="M106,33 H190" stroke="{c}" stroke-opacity=".45"/>'
             + "".join(f'<rect x="{x}" y="25" width="{w}" height="3.6" rx="1.8" fill="{c}"/>' for x, w in ((112, 16), (136, 22), (166, 12))))
    for i in range(4):
        y, a = 40 + i * 15, .12 + i * .17
        table += (f'<g opacity="0">' + show(a, .95, T)
                  + "".join(f'<rect x="{x}" y="{y}" width="{w}" height="3.6" rx="1.8" fill="{MUTED}" opacity=".75"/>'
                            for x, w in ((112, (15, 12, 17, 13)[i]), (136, (20, 24, 16, 22)[i])))
                  + f'<rect x="164" y="{y - 3.2}" width="20" height="10" rx="5" fill="{c}" fill-opacity=".25" stroke="{c}"/>'
                  + tx(174, y + 4.2, "“ ”", 7.4, INK, "middle", "bold") + '</g>')
    cite = (f'<path d="M50,54 C66,26 92,30 106,42" fill="none" stroke="{c}" stroke-width="1.2" stroke-dasharray="2.5 3">'
            + an("stroke-dashoffset", [0, -11], .9) + '</path>')
    return pages + cite + hub + table


def s_hex(c):
    """Hex board filling in as our chain wins left to right; a pruned search tree beside it."""
    T, R = 9, 7.4

    def centre(i, j):
        return 24 + j * 12.8 + i * 6.4, 27 + i * 11.1

    def cell(x, y, r, attrs):
        pts = " ".join(f"{n(x + r * math.sin(math.radians(60 * k)))},{n(y - r * math.cos(math.radians(60 * k)))}" for k in range(6))
        return f'<polygon points="{pts}" {attrs}/>'

    board = "".join(cell(*centre(i, j), R - .7, f'fill="{CORE}" stroke="{MUTED}" stroke-opacity=".55" stroke-width="1"')
                    for i in range(6) for j in range(6))
    edges = (f'<path d="M14,22 L46,88 M98,22 L130,88" stroke="{c}" stroke-width="2.6" stroke-linecap="round"/>'
             f'<path d="M20,16 H92 M52,94 H124" stroke="{MUTED}" stroke-width="2.6" stroke-linecap="round"/>')
    moves = [(2, 2, 1), (3, 2, 0), (1, 3, 1), (2, 3, 0), (2, 1, 1), (3, 1, 0), (1, 4, 1), (0, 4, 0), (3, 0, 1), (4, 2, 0), (1, 5, 1)]
    stones = ""
    for k, (i, j, ours) in enumerate(moves):
        x, y = centre(i, j)
        stones += (f'<circle cx="{n(x)}" cy="{n(y)}" r="4.6" fill="{c if ours else MUTED}" opacity="0">' + show(.05 + k * .065, .96, T, fade=.01) + '</circle>')
    chain = " ".join(f"{n(centre(i, j)[0])},{n(centre(i, j)[1])}" for i, j in ((3, 0), (2, 1), (2, 2), (1, 3), (1, 4), (1, 5)))
    win = (f'<polyline points="{chain}" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" opacity="0">'
           + show(.8, .96, T) + '</polyline>')
    nodes = {"r": (166, 24), "a": (148, 48), "b": (166, 48), "x": (184, 48), "a1": (140, 72), "a2": (156, 72), "b1": (172, 72)}
    tree = "".join(f'<path d="M{nodes[p][0]},{nodes[p][1]} L{nodes[q][0]},{nodes[q][1]}" stroke="{MUTED}" stroke-width="1.2" '
                   f'opacity="{".3" if q == "x" else "1"}"/>' for p, q in (("r", "a"), ("r", "b"), ("r", "x"), ("a", "a1"), ("a", "a2"), ("b", "b1")))
    tree += (f'<path d="M166,24 L148,48 L156,72" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
             + an("opacity", [.35, 1, .35], 1.8) + '</path>'
             f'<path d="M172.5,33.5 l5,5 M177.5,33.5 l-5,5" stroke="{RED}" stroke-width="1.5" stroke-linecap="round"/>')
    tree += "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="{CORE}" stroke="{c if k in ("r", "a", "a2") else MUTED}" stroke-width="1.5" '
                    f'opacity="{".35" if k == "x" else "1"}"/>' for k, (x, y) in nodes.items())
    tree += tx(162, 96, "α–β search", 6.6, MUTED, "middle")
    return board + edges + stones + win + tree


def s_snake(c):
    """Our snake eating its way round an arena while a rival circles next door."""
    T = 8
    ours, L1 = "M48,27 H113 V53 H74 V79 H113 V92 H35 V27 Z", 364
    rival, L2 = "M139,27 H165 V92 H139 V66 H152 V53 H139 Z", 208
    grid = (f'<rect x="28.5" y="20.5" width="143" height="78" rx="4" fill="{CORE}" stroke="{MUTED}" stroke-opacity=".6"/>'
            + "".join(f'<path d="M{28.5 + k * 13},20.5 v78" stroke="{MUTED}" stroke-opacity=".14"/>' for k in range(1, 11))
            + "".join(f'<path d="M28.5,{20.5 + k * 13} h143" stroke="{MUTED}" stroke-opacity=".14"/>' for k in range(1, 6)))
    body = 'fill="none" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"'
    snakes = (f'<path d="{rival}" {body} stroke="{MUTED}" stroke-dasharray="40 {L2 - 40}">' + an("stroke-dashoffset", [40, 40 - L2], 7) + '</path>'
              '<g>' + motion(rival, 7, rotate=True) + f'<circle r="5.4" fill="{MUTED}"/><circle cx="2" cy="-2.2" r="1" fill="{BLACK}"/><circle cx="2" cy="2.2" r="1" fill="{BLACK}"/></g>'
              f'<path d="{ours}" fill="none" stroke="{c}" stroke-opacity=".3" stroke-width="1.2" stroke-dasharray="3 3"/>')
    for x, y, s in ((87, 27, 39), (74, 66, 143), (61, 92, 260)):
        f = s / L1
        snakes += (f'<circle cx="{x}" cy="{y}" r="3.4" fill="{RED}">' + an("opacity", [1, 1, 0, 0, 1, 1], T, kt=[0, f, f + .001, f + .22, f + .27, 1]) + '</circle>')
    snakes += (f'<path d="{ours}" {body} stroke="{c}" stroke-dasharray="58 {L1 - 58}">' + an("stroke-dashoffset", [58, 58 - L1], T) + '</path>'
               '<g>' + motion(ours, T, rotate=True) + f'<circle r="5.8" fill="{c}" stroke="{BLACK}"/><circle cx="2" cy="-2.3" r="1.1" fill="{BLACK}"/>'
               f'<circle cx="2" cy="2.3" r="1.1" fill="{BLACK}"/></g>')
    return grid + snakes


def s_docker(c):
    """Image layers dropping into a container; the distro list cycles beside it."""
    T, T2 = 8, 7.5
    out = (f'<rect x="16" y="13" width="112" height="95" rx="6" fill="none" stroke="{c}" stroke-opacity=".7" stroke-width="1.3" stroke-dasharray="5 4"/>'
           + tx(24, 25, "CONTAINER", 6.3, MUTED, extra=' letter-spacing=".6"'))
    for i, name in enumerate(("Ubuntu", "CUDA · cuDNN", "ROS", "workspace")):
        y, a = 86 - i * 17, .06 + i * .13
        out += (f'<g opacity="0">' + an("opacity", [0, 0, 1, 1, 0, 0], T, kt=[0, a, a + .05, .92, .97, 1]) + '<g>'
                + at("translate", ["0,-14", "0,-14", "0,0", "0,0"], T, kt=[0, a, a + .07, 1])
                + f'<rect x="24" y="{y}" width="96" height="14" rx="3.5" fill="{CORE}" stroke="{c}" stroke-width="1.4"/>'
                + tx(72, y + 9.7, name, 6.9, INK, "middle") + '</g></g>')
    out += tx(140, 22, "DISTRO", 6.3, MUTED, extra=' letter-spacing=".6"')
    for i, name in enumerate(("noetic", "humble", "jazzy", "kilted", "rolling")):
        y = 28 + i * 13
        out += (f'<rect x="138" y="{y}" width="52" height="11" rx="5.5" fill="{CORE}" stroke="{EDGE}"/>'
                f'<rect x="138" y="{y}" width="52" height="11" rx="5.5" fill="{c}" opacity="0">' + show(i / 5, (i + 1) / 5, T2, .45, .01) + '</rect>'
                + tx(164, y + 8, name, 6.6, INK, "middle"))
    out += (f'<rect x="140" y="96" width="9" height="9" rx="2" fill="{c}">' + an("opacity", [1, .3, 1], 1.1) + '</rect>'
            + tx(154, 103.4, "GPU", 6.6, INK, weight="bold", extra=' letter-spacing=".6"'))
    return out


def s_template(c):
    """Project files scaffolding in, then the editor attaching to its container."""
    T = 8
    out = f'<path d="M17,28 V94" stroke="{MUTED}" stroke-opacity=".5"/>'
    for i, (depth, name) in enumerate(((0, ".devcontainer/"), (0, "docker-compose.yml"), (0, ".env"), (0, "workspace/"), (1, "src/"), (0, "ruff.toml"))):
        x, y = 24 + depth * 10, 26 + i * 13.5
        mark = (f'<path d="M{x},{y - 4.5} h4 l1.5,1.6 h5.5 v6.4 h-11 Z" fill="{c}" fill-opacity=".3" stroke="{c}" stroke-width="1"/>' if name.endswith("/")
                else f'<rect x="{x + 1}" y="{y - 5}" width="8" height="10" rx="1.5" fill="none" stroke="{MUTED}" stroke-width="1"/>')
        out += (f'<g opacity="0">' + show(.04 + i * .07, .95, T) + f'<path d="M17,{y} H{x - 2}" stroke="{MUTED}" stroke-opacity=".5"/>'
                + mark + tx(x + 15, y + 2.5, name, 6.9, INK) + '</g>')
    out += (f'<rect x="118" y="14" width="72" height="46" rx="5" fill="{CORE}" stroke="{c}" stroke-opacity=".5"/>'
            + "".join(f'<circle cx="{125 + k * 5.5}" cy="21" r="1.6" fill="{MUTED}"/>' for k in range(3))
            + "".join(f'<rect x="{126 + d * 6}" y="{29 + k * 6.5}" width="{w}" height="3.2" rx="1.6" fill="{(c, MUTED, MUTED, c)[k]}" opacity=".8"/>'
                      for k, (d, w) in enumerate(((0, 26), (1, 38), (1, 30), (0, 20))))
            + f'<path d="M154,60 V74" stroke="{c}" stroke-width="1.3" stroke-dasharray="2 3"/><circle r="2.2" fill="{c}">' + motion("M154,60 V74", 1) + '</circle>'
            f'<rect x="118" y="74" width="72" height="33" rx="5" fill="none" stroke="{c}" stroke-opacity=".7" stroke-width="1.3" stroke-dasharray="5 4"/>'
            + tx(154, 88, "compose up", 6.9, INK, "middle")
            + f'<circle cx="131" cy="97.5" r="2.8" fill="{EDGE}"/><circle cx="131" cy="97.5" r="2.8" fill="{GREEN}" opacity="0">' + show(.55, .95, T) + '</circle>'
            + tx(138, 99.8, "dev container", 6.3, MUTED))
    return out


SCENES = dict(grove=s_grove, sighthound=s_sighthound, go2=s_go2, piper=s_piper, canopy=s_canopy, nervros=s_nervros,
              whycode=s_whycode, olive=s_olive, wsim=s_wsim, sepsis=s_sepsis, agro=s_agro, r2=s_r2, omni=s_omni, eyrc=s_eyrc,
              skynet=s_skynet, tello=s_tello, hex=s_hex, snake=s_snake, docker=s_docker, template=s_template)
