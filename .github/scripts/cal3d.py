"""Animated contribution calendar for the profile README (pure SVG: CSS + SMIL, no JS), light + dark.

Loop (18 s): the flat 2D grid -> the camera rotates and tips it into 3D -> each day rises into a tower ->
a scout flies through the city on ODM gear, grappling the sides of the tallest towers (and passing behind
the ones in front of it) -> lands on the busiest day, where a tracker box locks on -> launches off ->
towers sink -> the camera returns to the flat grid.
"""
import math
from datetime import date

CELL, GAP = 10, 3
PITCH = CELL + GAP
W, H = 860, 340
D = 18.0
T_TILT, T_TILT_END = 2.0, 3.6
T_GROW, T_GROW_END = 3.8, 5.6
T_FLY, T_PERCH, T_LAUNCH, T_FLY_END = 6.0, 12.9, 13.9, 14.4
T_SINK, T_SINK_END = 14.7, 15.9
T_UNTILT, T_UNTILT_END = 16.5, 17.8
WAVE = 0.8
HMAX = 135
YAW, PITCH_ANG, SCALE3D = math.radians(18), math.radians(55), 1.12
SLAB = 8
SC = 1.7                                   # scout drawing scale (screen px per figure unit)

THEMES = {
    "light": {"top": ["#e6e6e6", "#c2c2c2", "#8a8a8a", "#4d4d4d", "#111111"], "text": "#6e6e6e", "ink": "#111111",
              "front": (0.86, 0.66), "side": (0.70, 0.52), "slab": "#d6d6d6", "shop": 0.10, "edge": "#ffffff", "bg": "#ffffff"},
    "dark":  {"top": ["#21262d", "#3f3f3f", "#707070", "#a8a8a8", "#f2f2f2"], "text": "#8b8b8b", "ink": "#f2f2f2",
              "front": (0.78, 0.52), "side": (0.58, 0.40), "slab": "#161b22", "shop": 0.38, "edge": "#ffffff", "bg": "#0d1117"},
}
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
MONO = 'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"'


def shade(hexcol, k):
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % (min(255, int(r * k)), min(255, int(g * k)), min(255, int(b * k)))


def pct(t):
    return f"{100 * t / D:.3f}%"


def ease(t):
    return t * t * (3 - 2 * t)


def pts(*ps):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)


class Camera:
    """Orthographic camera: yaw about the vertical axis, pitch back from top-down, uniform scale."""
    def __init__(self, gw, gh, yaw, pitch, scx, scy, scale=1.0):
        self.cx0, self.cy0 = gw / 2, gh / 2
        self.cy, self.sy, self.cp, self.sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
        self.scx, self.scy, self.k = scx, scy, scale

    def ground_matrix(self):
        k = self.k
        a, c = k * self.cy, -k * self.sy
        b, d = k * self.sy * self.cp, k * self.cy * self.cp
        return a, b, c, d, self.scx - (a * self.cx0 + c * self.cy0), self.scy - (b * self.cx0 + d * self.cy0)

    def p(self, X, Y, Z=0.0):
        a, b, c, d, e, f = self.ground_matrix()
        return a * X + c * Y + e, b * X + d * Y + f - Z * self.sp * self.k

    def depth(self, X, Y):
        return self.sy * (X - self.cx0) + self.cy * (Y - self.cy0)


def render(total, weeks, theme):
    th = THEMES[theme]
    ncols = len(weeks)
    gw, gh = ncols * PITCH - GAP, 7 * PITCH - GAP
    flat_cam = Camera(gw, gh, 0, 0, W / 2, 120)
    cam = Camera(gw, gh, YAW, PITCH_ANG, W / 2 + 4, 196, SCALE3D)

    maxc = max([d["contributionCount"] for w in weeks for d in w] + [1])
    cells = []
    for x, week in enumerate(weeks):
        for day in week:
            y = date.fromisoformat(day["date"]).isoweekday() % 7
            n = day["contributionCount"]
            h = 0.0 if n == 0 else 5 + (HMAX - 5) * math.log1p(n) / math.log1p(maxc)
            cells.append(dict(x=x, y=y, n=n, lvl=LEVELS.index(day["contributionLevel"]), h=h, date=day["date"]))
    for c in cells:
        c["X"], c["Y"] = c["x"] * PITCH, c["y"] * PITCH
        c["depth"] = cam.depth(c["X"] + CELL / 2, c["Y"] + CELL / 2)

    css, defs = [], []
    # ---------- flat layer: the ground plane carried through a real camera move ----------
    flat = "".join(f'<rect x="{c["X"]}" y="{c["Y"]}" width="{CELL}" height="{CELL}" rx="2" fill="{th["top"][c["lvl"]]}"/>' for c in cells)
    def pose(t):
        k = ease(t)
        cm = Camera(gw, gh, YAW * k, PITCH_ANG * k, flat_cam.scx + (cam.scx - flat_cam.scx) * k,
                    flat_cam.scy + (cam.scy - flat_cam.scy) * k, 1 + (SCALE3D - 1) * k)
        return "matrix(%s)" % ",".join(f"{v:.4f}" for v in cm.ground_matrix())
    steps = 12
    kf = [f"0%,{pct(T_TILT)}{{transform:{pose(0)}}}"]
    kf += [f"{pct(T_TILT + (T_TILT_END - T_TILT) * i / steps)}{{transform:{pose(i / steps)}}}" for i in range(1, steps)]
    kf.append(f"{pct(T_TILT_END)},{pct(T_UNTILT)}{{transform:{pose(1)}}}")
    kf += [f"{pct(T_UNTILT + (T_UNTILT_END - T_UNTILT) * i / steps)}{{transform:{pose(1 - i / steps)}}}" for i in range(1, steps)]
    kf.append(f"{pct(T_UNTILT_END)},100%{{transform:{pose(0)}}}")
    css.append(f".flat{{animation:morph {D}s infinite linear}}@keyframes morph{{{''.join(kf)}}}")
    css.append(f".fl{{animation:flo {D}s infinite steps(1)}}@keyframes flo{{0%{{opacity:1}}{pct(T_TILT_END)}{{opacity:0}}{pct(T_UNTILT)}{{opacity:1}}}}")
    css.append(f".solid{{opacity:0;animation:sol {D}s infinite steps(1)}}@keyframes sol{{0%{{opacity:0}}{pct(T_TILT_END)}{{opacity:1}}{pct(T_UNTILT)}{{opacity:0}}}}")

    # ---------- 3D layer ----------
    up = "cubic-bezier(.2,.9,.3,1.15)"
    css.append(f".g{{transform:scaleY(0);animation:grow {D}s infinite both}}@keyframes grow{{0%,{pct(T_GROW)}{{transform:scaleY(0);animation-timing-function:{up}}}"
               f"{pct(T_GROW_END)},{pct(T_SINK)}{{transform:scaleY(1);animation-timing-function:ease-in}}{pct(T_SINK_END)},100%{{transform:scaleY(0)}}}}")
    css.append(f".l{{animation:lift {D}s infinite both}}@keyframes lift{{0%,{pct(T_GROW)}{{transform:translateY(0);animation-timing-function:{up}}}"
               f"{pct(T_GROW_END)},{pct(T_SINK)}{{transform:translateY(-1px);animation-timing-function:ease-in}}{pct(T_SINK_END)},100%{{transform:translateY(0)}}}}")
    css.append(f".sh{{opacity:0;animation:sh {D}s infinite}}@keyframes sh{{0%,{pct(T_GROW)}{{opacity:0}}{pct(T_GROW_END + 0.6)},{pct(T_SINK)}{{opacity:1}}{pct(T_SINK_END)},100%{{opacity:0}}}}")
    # vertical light falloff on tower sides: lighter at the top, darker at the base
    for lvl, col in enumerate(th["top"]):
        for face, (k_hi, k_lo) in (("f", th["front"]), ("s", th["side"])):
            defs.append(f'<linearGradient id="{face}{lvl}-{theme}" x1="0" y1="0" x2="0" y2="1">'
                        f'<stop offset="0" stop-color="{shade(col, k_hi)}"/><stop offset="1" stop-color="{shade(col, k_lo)}"/></linearGradient>')

    g0, g1, g2 = (-2, gh + 2), (gw + 2, gh + 2), (gw + 2, -2)
    floor = pts(cam.p(-2, -2), cam.p(*g2), cam.p(*g1), cam.p(*g0))
    slab = (f'<polygon points="{pts(cam.p(*g0), cam.p(*g1), cam.p(*g1, -SLAB), cam.p(*g0, -SLAB))}" fill="{th["slab"]}"/>'
            f'<polygon points="{pts(cam.p(*g1), cam.p(*g2), cam.p(*g2, -SLAB), cam.p(*g1, -SLAB))}" fill="{shade(th["slab"], 0.8)}"/>'
            f'<polygon points="{floor}" fill="{th["bg"]}"/>')
    ground = "".join(f'<polygon points="{pts(cam.p(c["X"], c["Y"]), cam.p(c["X"] + CELL, c["Y"]), cam.p(c["X"] + CELL, c["Y"] + CELL), cam.p(c["X"], c["Y"] + CELL))}" fill="{th["top"][c["lvl"]]}"/>' for c in cells)
    LX, LY = -0.55, 0.50                                     # light from the right-back
    shadows = []
    for c in cells:
        if c["h"] > 0:
            X0, Y0, sx, sy = c["X"], c["Y"], LX * c["h"] * 0.8, LY * c["h"] * 0.8
            hull = [(X0, Y0), (X0 + CELL, Y0), (X0 + CELL + sx, Y0 + sy), (X0 + CELL + sx, Y0 + CELL + sy), (X0 + sx, Y0 + CELL + sy), (X0, Y0 + CELL)]
            shadows.append(f'<polygon points="{pts(*[cam.p(*q) for q in hull])}"/>')
    shadow_g = (f'<clipPath id="floor-{theme}"><polygon points="{floor}"/></clipPath>'
                f'<g class="sh" clip-path="url(#floor-{theme})" fill="#000" fill-opacity="{th["shop"]}">{"".join(shadows)}</g>')

    sp = cam.sp * cam.k
    def tower_geom(c):
        X0, Y0 = c["X"], c["Y"]
        return cam.p(X0, Y0), cam.p(X0 + CELL, Y0), cam.p(X0 + CELL, Y0 + CELL), cam.p(X0, Y0 + CELL)
    solid = []
    for c in sorted(cells, key=lambda c: c["depth"]):
        if c["h"] <= 0:
            continue
        p00, p10, p11, p01 = tower_geom(c)
        top, poly, hs = th["top"][c["lvl"]], pts(*tower_geom(c)), c["h"] * sp
        delay = f'style="animation-delay:{WAVE * c["x"] / max(1, ncols - 1):.3f}s"'
        def face(a, b, grad):
            Ex, Ey = b[0] - a[0], b[1] - a[1]
            return (f'<g transform="matrix({Ex:.3f},{Ey:.3f},0,{hs:.2f},{a[0]:.2f},{a[1]:.2f})">'
                    f'<rect class="g" {delay} x="0" y="-1" width="1" height="1" fill="url(#{grad})"/></g>')
        lift = (f'<g transform="translate({p01[0]:.2f},{p01[1]:.2f}) scale(1,{hs:.2f})"><g class="l" {delay}>'
                f'<g transform="scale(1,{1/hs:.5f}) translate({-p01[0]:.2f},{-p01[1]:.2f})">'
                f'<polygon points="{poly}" fill="{top}" stroke="{th["edge"]}" stroke-opacity=".2" stroke-width=".6"/>'
                f'<title>{c["date"]}: {c["n"]} contributions</title></g></g></g>')
        solid.append(face(p01, p11, f"f{c['lvl']}-{theme}") + face(p11, p10, f"s{c['lvl']}-{theme}") + lift)

    scout, occluders, finale = scout_layer(cells, cam, th, theme, tower_geom, sp)
    css.append(f".sc{{opacity:0;animation:sco {D}s infinite steps(1)}}@keyframes sco{{0%{{opacity:0}}{pct(T_FLY)}{{opacity:1}}{pct(T_FLY_END)}{{opacity:0}}}}")
    css.append("@media (prefers-reduced-motion: reduce){.fl,.flat,.solid,.sc,.g,.l,.sh{animation:none!important}.solid,.sc{display:none}.flat{transform:"
               + pose(0) + "}}")
    txt = f'<text x="{flat_cam.p(0, 0)[0]:.0f}" y="{H - 10}" fill="{th["text"]}" {MONO} font-size="11">{total} contributions in the last year</text>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<style>{"".join(css)}</style><defs>{"".join(defs)}</defs>'
            f'<g class="fl"><g class="flat">{flat}</g></g>'
            f'<g class="solid">{slab}{ground}{shadow_g}{"".join(solid)}</g>'
            f'{scout}<g class="sc">{occluders}</g>{finale}{txt}</svg>\n')


def scout_layer(cells, cam, th, theme, tower_geom, sp):
    ink = th["ink"]
    tall = [c for c in cells if c["h"] >= 24]
    if len(tall) < 2:
        return "", "", ""
    target = max(cells, key=lambda c: c["h"])
    anchors = []
    for c in sorted(tall, key=lambda c: -c["h"]):
        if c is target:
            continue
        if all(abs(c["x"] - o["x"]) >= 5 for o in anchors) and abs(c["x"] - target["x"]) >= 3:
            anchors.append(c)
        if len(anchors) == 5:
            break
    anchors.sort(key=lambda c: c["x"])

    # ---- build the flight in world space: (X, Y, Z, mode, anchor, fire_target, fire_frac, dt) ----
    S = []
    def add(X, Y, Z, mode, a=-1, f=-1, ff=0.0, dt=0.03):
        S.append(dict(X=X, Y=Y, Z=Z, mode=mode, a=a, f=f, ff=ff, dt=dt))
    V = 210.0                                                # world units / s, cruise speed
    def hop(p, q, lift, fire=-1, n=16):
        dist = math.dist(p[:2], q[:2]) + abs(p[2] - q[2]) * 0.5
        dur = 0.18 + dist / V
        for k in range(1, n + 1):
            t = k / n
            Z = p[2] + (q[2] - p[2]) * t + lift * 4 * t * (1 - t)
            ff = max(0.0, (t - 0.62) / 0.38) if fire >= 0 else 0.0
            add(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, Z, "hop", f=fire if ff > 0 else -1, ff=ff, dt=dur / n)
    a_in, a_out = math.radians(-62), math.radians(70)
    first = anchors[0]
    cur = (first["X"] - 120, first["Y"] + 20, first["h"] + 40)
    add(*cur, "hop")
    for i, c in enumerate(anchors):
        # grapple point: the front face of the tower, just below the roof; swing in front of it
        ax, ay, az = c["X"] + CELL / 2, c["Y"] + CELL, c["h"] - 3
        r = max(12.0, min(c["h"] - 12, 56.0))
        nxt = anchors[i + 1] if i + 1 < len(anchors) else target
        dx, dy = nxt["X"] - c["X"], (nxt["Y"] - c["Y"]) * 0.5
        L = math.hypot(dx, dy) or 1
        dx, dy = dx / L, dy / L
        fy = 7.0                                             # stand-off in front of the face
        def swing_pt(th_):
            return (ax + r * math.sin(th_) * dx, ay + fy + r * math.sin(th_) * dy, az - r * math.cos(th_))
        hop(cur, swing_pt(a_in), 26 if i else 6, fire=i)
        n = 22
        dur = 0.25 + r * (a_out - a_in) / (V * 0.9)
        for k in range(1, n + 1):
            t = k / n
            th_ = a_in + (a_out - a_in) * (0.5 - 0.5 * math.cos(math.pi * t))
            w = 0.6 + 0.8 * math.sin(math.pi * t)            # pendulum: fastest at the bottom
            add(*swing_pt(th_), "swing", a=i, dt=dur / n / w * 0.8)
        cur = (S[-1]["X"], S[-1]["Y"], S[-1]["Z"])
    # land on the busiest tower's roof
    land = (target["X"] + CELL / 2, target["Y"] + CELL / 2, target["h"])
    hop(cur, land, 30, n=18)
    i_land = len(S) - 1
    add(*land, "perch", dt=0.001)
    # (the perch and launch are retimed below to fixed windows)
    i_perch = len(S) - 1
    off = (land[0] + 160, land[1] - 60, land[2] + 120)
    hop(land, off, 20, n=12)

    # ---- timing: fly samples fill [T_FLY, T_PERCH], perch holds, launch fills [T_LAUNCH, T_FLY_END] ----
    fly_dts = [s["dt"] for s in S[:i_land + 1]]
    scale = (T_PERCH - T_FLY) / sum(fly_dts[1:])
    t = T_FLY
    for k, s in enumerate(S):
        if k == 0:
            s["t"] = T_FLY
        elif k <= i_land:
            t += s["dt"] * scale; s["t"] = t
        elif k == i_perch:
            s["t"] = T_LAUNCH
        else:
            j = k - i_perch
            s["t"] = T_LAUNCH + (T_FLY_END - T_LAUNCH) * j / (len(S) - 1 - i_perch)
    n = len(S)
    for s in S:
        s["sx"], s["sy"] = cam.p(s["X"], s["Y"], s["Z"])
        s["depth"] = cam.depth(s["X"], s["Y"])

    # ---- body angle: hang along the rope while swinging, lean into the jump otherwise ----
    A_scr = []
    for c in anchors:
        A_scr.append(cam.p(c["X"] + CELL / 2, c["Y"] + CELL, c["h"] - 3))
    heading = []
    for k, s in enumerate(S):
        if s["mode"] == "swing":
            ax, ay = A_scr[s["a"]]
            ang = math.degrees(math.atan2(ax - s["sx"], -(ay - s["sy"])))     # 0 = rope straight up
        elif s["mode"] == "perch" or k == i_land:
            ang = 0.0
        else:
            a, b = S[max(0, k - 1)], S[min(n - 1, k + 1)]
            ang = math.degrees(math.atan2(b["sy"] - a["sy"], b["sx"] - a["sx"])) * 0.55
        heading.append(max(-70, min(70, ang)))
    for k in range(1, n - 1):                                 # soften the switch between modes
        if S[k]["mode"] != S[k - 1]["mode"]:
            heading[k] = (heading[k - 1] + heading[k + 1]) / 2

    t_all = [s["t"] / D for s in S]
    kt = ";".join(["0"] + [f"{v:.5f}" for v in t_all] + ["1"])
    def vals(seq):
        seq = list(seq)
        return ";".join([seq[0]] + seq + [seq[-1]])
    common = f'dur="{D}s" repeatCount="indefinite" keyTimes="{kt}"'

    def gear(k, side):
        lx, ly = side * 5.2 * SC, 1.6 * SC
        r = math.radians(heading[k])
        return (S[k]["sx"] + lx * math.cos(r) - ly * math.sin(r), S[k]["sy"] + lx * math.sin(r) + ly * math.cos(r))

    # ---- grapple lines from the hip gear ----
    ropes = []
    for i, (ax, ay) in enumerate(A_scr):
        for side, off in ((-1, -2.2), (1, 2.2)):
            g = [gear(k, side) for k in range(n)]
            hx, hy, vis = [], [], []
            for k, s in enumerate(S):
                if s["a"] == i:
                    hx.append(ax + off); hy.append(ay); vis.append(1)
                elif s["f"] == i:
                    hx.append(g[k][0] + (ax + off - g[k][0]) * s["ff"]); hy.append(g[k][1] + (ay - g[k][1]) * s["ff"]); vis.append(1)
                else:
                    hx.append(g[k][0]); hy.append(g[k][1]); vis.append(0)
            ropes.append(f'<line stroke="{ink}" stroke-width=".8" opacity="0" x1="0" y1="0" x2="0" y2="0">'
                         f'<animate attributeName="opacity" values="{vals(map(str, vis))}" {common} calcMode="discrete"/>'
                         f'<animate attributeName="x1" values="{vals(f"{v:.1f}" for v in hx)}" {common}/>'
                         f'<animate attributeName="y1" values="{vals(f"{v:.1f}" for v in hy)}" {common}/>'
                         f'<animate attributeName="x2" values="{vals(f"{q[0]:.1f}" for q in g)}" {common}/>'
                         f'<animate attributeName="y2" values="{vals(f"{q[1]:.1f}" for q in g)}" {common}/></line>')
        # hook marks on the tower face while attached
        vis = vals("1" if s["a"] == i else "0" for s in S)
        ropes.append(f'<g opacity="0"><animate attributeName="opacity" values="{vis}" {common} calcMode="discrete"/>'
                     f'<circle cx="{ax-2.2:.1f}" cy="{ay:.1f}" r="1.3" fill="{ink}"/><circle cx="{ax+2.2:.1f}" cy="{ay:.1f}" r="1.3" fill="{ink}"/></g>')

    # ---- gas: bursts at every release + trailing puffs ----
    bursts = []
    rel = [k for k in range(1, n) if S[k - 1]["mode"] == "swing" and S[k]["mode"] != "swing"] + [i_perch]
    for k in rel:
        tr = t_all[k]; te = min(0.9999, tr + 0.5 / D); tb = tr - 0.0004
        bk = f'dur="{D}s" repeatCount="indefinite" keyTimes="0;{tb:.5f};{tr:.5f};{te:.5f};1"'
        x, y = S[k]["sx"], S[k]["sy"]
        bursts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="0" fill="none" stroke="{ink}" stroke-width="1.1" opacity="0">'
                      f'<animate attributeName="r" values="0;0;2;18;18" {bk}/><animate attributeName="opacity" values="0;0;.55;0;0" {bk}/></circle>'
                      f'<circle cx="{x:.1f}" cy="{y:.1f}" r="0" fill="{ink}" opacity="0">'
                      f'<animate attributeName="r" values="0;0;3;8;8" {bk}/><animate attributeName="opacity" values="0;0;.25;0;0" {bk}/></circle>')
    puffs = []
    for lag, r, op in ((2, 2.6, .28), (4, 2.1, .18), (6, 1.6, .11), (8, 1.1, .06)):
        lp = [S[max(0, k - lag)] for k in range(n)]
        puffs.append(f'<circle r="{r}" fill="{ink}" opacity="{op}"><animateMotion values="{vals(f"{s["sx"]:.1f},{s["sy"]:.1f}" for s in lp)}" {common} calcMode="linear"/></circle>')

    # ---- the scout ----
    legs_straight = "M-2,3 L-4.5,10.5 M2,3 L4,10.5"
    legs_tuck = "M-2,3 L-6.5,6.5 M2,3 L0.5,9"
    legs_stand = "M-2,3 L-3,10.5 M2,3 L3,10.5"
    legs = vals(legs_tuck if s["mode"] == "hop" else legs_stand if s["mode"] == "perch" or k == i_land else legs_straight for k, s in enumerate(S))
    cape_a = "M-1.5,-6 C-9,-4 -15,2 -18,11 C-12,7 -7,8 -3,4 Z"
    cape_b = "M-1.5,-6 C-10,-6 -17,-2 -21,5 C-14,5 -8,6 -3,4 Z"
    figure = (f'<g transform="scale({SC})"><g><animateTransform attributeName="transform" type="rotate" values="{vals(f"{v:.1f}" for v in heading)}" {common}/>'
              f'<path d="{cape_a}" fill="{ink}" opacity=".82"><animate attributeName="d" values="{cape_a};{cape_b};{cape_a}" dur=".34s" repeatCount="indefinite"/></path>'
              f'<rect x="-3.6" y="-3.4" width="7.2" height="2.4" rx="1.1" fill="{ink}" opacity=".7"/>'                   # gas tank
              f'<path d="M-2.2,-5 L2.2,-5 L3,3 L-3,3 Z" fill="{ink}"/>'                                                   # torso
              f'<circle cx="0" cy="-8.2" r="3" fill="{ink}"/>'                                                            # head
              f'<path d="{legs_straight}" stroke="{ink}" stroke-width="1.6" stroke-linecap="round" fill="none">'
              f'<animate attributeName="d" values="{legs}" {common}/></path>'
              f'<path d="M-2.6,-4 L-4.6,2 M2.6,-4 L4.6,2" stroke="{ink}" stroke-width="1.2" stroke-linecap="round" fill="none"/>'  # arms
              f'<path d="M-4.6,2 L-6.8,7.5 M4.6,2 L6.8,7.5" stroke="{ink}" stroke-width=".7" fill="none" opacity=".75"/>'          # blades
              f'<rect x="-7" y="0.2" width="3.2" height="3" rx=".8" fill="{ink}"/><rect x="3.8" y="0.2" width="3.2" height="3" rx=".8" fill="{ink}"/>'  # hip gear
              f'</g></g>')
    scout = (f'<g class="sc">{"".join(ropes)}{"".join(bursts)}{"".join(puffs)}'
             f'<g><animateMotion values="{vals(f"{s["sx"]:.1f},{s["sy"]:.1f}" for s in S)}" {common} calcMode="linear"/>{figure}</g></g>')

    # ---- occlusion: redraw any tower that is in front of the scout while they overlap on screen ----
    occl = []
    for c in cells:
        if c["h"] <= 0:
            continue
        p00, p10, p11, p01 = tower_geom(c)
        hs = c["h"] * sp
        up_ = lambda p: (p[0], p[1] - hs)
        xs = [p[0] for p in (p00, p10, p11, p01)]
        x0, x1 = min(xs) - 12, max(xs) + 12
        y0, y1 = min(p[1] for p in (p00, p10, p11, p01)) - hs - 14, max(p[1] for p in (p00, p10, p11, p01)) + 14
        hit = [k for k, s in enumerate(S) if x0 <= s["sx"] <= x1 and y0 <= s["sy"] <= y1 and c["depth"] > s["depth"] + 4 and s["mode"] != "perch"]
        if not hit or c is target:
            continue
        hits = set()
        for k in hit:
            hits.update((k - 1, k, k + 1))
        vis = vals("1" if k in hits else "0" for k in range(n))
        top, lvl = th["top"][c["lvl"]], c["lvl"]
        occl.append(f'<g opacity="0"><animate attributeName="opacity" values="{vis}" {common} calcMode="discrete"/>'
                    f'<polygon points="{pts(p01, p11, up_(p11), up_(p01))}" fill="url(#f{lvl}-{theme})"/>'
                    f'<polygon points="{pts(p11, p10, up_(p10), up_(p11))}" fill="url(#s{lvl}-{theme})"/>'
                    f'<polygon points="{pts(*map(up_, (p00, p10, p11, p01)))}" fill="{top}" stroke="{th["edge"]}" stroke-opacity=".2" stroke-width=".6"/></g>')

    # ---- finale: tracker box snaps onto the busiest day when the scout lands on it ----
    p00, p10, p11, p01 = tower_geom(target)
    hs = target["h"] * sp
    xs = [p[0] for p in (p00, p10, p11, p01)]
    ys = [p[1] for p in (p00, p10, p11, p01)]
    bx0, bx1 = min(xs) - 7, max(xs) + 7
    by0, by1 = min(ys) - hs - 30, max(ys) + 6                 # room for the scout standing on the roof
    cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
    L = 7
    br = "".join(f'<path d="M{x},{y + sy * L} L{x},{y} L{x + sx * L},{y}" stroke="{ink}" stroke-width="1.6" fill="none"/>'
                 for x, y, sx, sy in ((bx0, by0, 1, 1), (bx1, by0, -1, 1), (bx0, by1, 1, -1), (bx1, by1, -1, -1)))
    side = f'<rect x="{bx0}" y="{by0}" width="{bx1-bx0:.1f}" height="{by1-by0:.1f}" fill="none" stroke="{ink}" stroke-width=".6" stroke-dasharray="2 3" opacity=".7"/>'
    tl = S[i_land]["t"] / D
    tlock = tl + 0.35 / D
    te = T_SINK / D
    snap = (f'<animateTransform attributeName="transform" type="scale" values="1.9;1.9;1;1" keyTimes="0;{tl:.5f};{tlock:.5f};1" '
            f'dur="{D}s" repeatCount="indefinite" calcMode="spline" keySplines="0 0 1 1;.2 .8 .2 1;0 0 1 1"/>')
    label = f'commits {target["n"]} · {target["date"]}'
    lw = len(label) * 6.6 + 10
    lab_x = bx1 - lw if bx1 - lw > 4 else bx0
    finale = (f'<g opacity="0"><animate attributeName="opacity" values="0;1;0;0" keyTimes="0;{tl:.5f};{te:.5f};1" dur="{D}s" repeatCount="indefinite" calcMode="discrete"/>'
              f'<g transform="translate({cx:.1f},{cy:.1f})"><g>{snap}<g transform="translate({-cx:.1f},{-cy:.1f})">{br}{side}</g></g></g>'
              f'<g opacity="0"><animate attributeName="opacity" values="0;1;0;0" keyTimes="0;{tlock:.5f};{te:.5f};1" dur="{D}s" repeatCount="indefinite" calcMode="discrete"/>'
              f'<rect x="{lab_x:.1f}" y="{by0-16:.1f}" width="{lw:.1f}" height="15" fill="{ink}"/>'
              f'<text x="{lab_x+5:.1f}" y="{by0-5:.1f}" fill="{th["bg"]}" {MONO} font-size="10.5">{label}</text></g></g>')
    return scout, "".join(occl), finale
