import base64, io, math, os, random, sys
from PIL import Image, ImageOps
"""Draw the animated profile header (light + dark SVG).
Usage: python3 .github/scripts/header.py assets/levi-rizz.gif assets <variant>
"""
src, out = sys.argv[1], sys.argv[2]
only = sys.argv[3] if len(sys.argv) > 3 else None
im = Image.open(src).convert("RGB")
def b64(img, w):
    img = img.resize((w, int(img.height * w / img.width)), Image.LANCZOS)
    buf = io.BytesIO(); img.save(buf, "JPEG", quality=82); return base64.b64encode(buf.getvalue()).decode(), img.size
GRAY = ImageOps.grayscale(im).convert("RGB")
MONO = 'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"'
SANS = 'font-family="Helvetica Neue,Helvetica,Arial,sans-serif"'
HEAVY = 'font-family="Arial Black,Helvetica Neue,Arial,sans-serif" font-weight="900"'
T = {"light": dict(bg="#ffffff", fg="#111111", dim="#777777", mid="#bdbdbd", soft="#ececec"),
     "dark":  dict(bg="#0d1117", fg="#f2f2f2", dim="#8b8b8b", mid="#4a4a4a", soft="#1e232a")}
def svg(w, h, body, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<style>{css}</style>{body}</svg>')

# ======================= 1. CHESS =======================
def chess(theme):
    c = T[theme]; S = 40; ox, oy = 30, 30; W, H = 860, 400
    light_sq, dark_sq = ("#efefef", "#a9a9a9") if theme == "light" else ("#3a3f46", "#22262c")
    VS = "︎"
    # white = Om (hollow glyphs on light theme), black = the engine
    W_G = dict(K="♔", Q="♕", R="♖", B="♗", N="♘", P="♙"); B_G = dict(K="♚", Q="♛", R="♜", B="♝", N="♞", P="♟")
    if theme == "dark": W_G, B_G = B_G, W_G   # filled glyphs read as "white" on a dark page
    back = "RNBQKBNR"
    pieces = {}
    for i, p in enumerate(back):
        pieces[(i, 7)] = ("w", p); pieces[(i, 0)] = ("b", p)
        pieces[(i, 6)] = ("w", "P"); pieces[(i, 1)] = ("b", "P")
    # fool's mate: 1.f3 e5 2.g4 Qh4#
    moves = {(5, 6): ("m1", 0, -1), (4, 1): ("m2", 0, 2), (6, 6): ("m3", 0, -2), (3, 0): ("m4", 4, 4)}
    sq = []
    for f in range(8):
        for r in range(8):
            col = light_sq if (f + r) % 2 == 0 else dark_sq
            sq.append(f'<rect x="{ox+f*S}" y="{oy+r*S}" width="{S}" height="{S}" fill="{col}"/>')
    files = "".join(f'<text x="{ox+f*S+S-4}" y="{oy+8*S-3}" fill="{c["dim"]}" {MONO} font-size="9" text-anchor="end">{"abcdefgh"[f]}</text>' for f in range(8))
    pcs = []
    for (f, r), (side, p) in pieces.items():
        g = (W_G if side == "w" else B_G)[p] + VS
        cls = moves.get((f, r), (None,))[0]
        t = f'<text x="{ox+f*S+S/2}" y="{oy+r*S+S*0.78}" fill="{c["fg"]}" font-family="DejaVu Sans,Segoe UI Symbol,Apple Symbols,sans-serif" font-size="32" text-anchor="middle">{g}</text>'
        pcs.append(f'<g class="{cls}">{t}</g>' if cls else t)
    # check flash on white king (e1)
    king = f'<rect class="chk" x="{ox+4*S+2}" y="{oy+7*S+2}" width="{S-4}" height="{S-4}" fill="none" stroke="{c["fg"]}" stroke-width="3"/>'
    L = ox + 8 * S + 50
    lines = [("1. f3", "college hackathon. trained my first object detector."),
             ("1... e5", "engine: noted."),
             ("2. g4", "robotics engineer. CV on factory edge devices."),
             ("2... Qh4#", "Chess-Engine-RL. built to destroy me. it did.")]
    ml = [f'<text x="{L}" y="52" fill="{c["fg"]}" {MONO} font-size="13" font-weight="700">om (white)  vs  my own engine (black)</text>']
    for i, (mv, note) in enumerate(lines):
        y = 100 + i * 52
        ml.append(f'<g class="l{i+1}"><text x="{L}" y="{y}" fill="{c["fg"]}" {MONO} font-size="16" font-weight="700">{mv}</text>'
                  f'<text x="{L}" y="{y+20}" fill="{c["dim"]}" {MONO} font-size="12.5">{note}</text></g>')
    ml.append(f'<g class="end"><text x="{L}" y="332" fill="{c["fg"]}" {SANS} font-size="40" font-weight="800">0–1</text>'
              f'<text x="{L}" y="356" fill="{c["dim"]}" {MONO} font-size="12">fool\'s mate in 2. rematch loading_</text></g>')
    ml.append(f'<text x="{W-14}" y="{H-12}" fill="{c["dim"]}" {MONO} font-size="11" text-anchor="end">Om Rode · robotics engineer · computer vision</text>')
    D = 14
    css = (f"g{{transform-box:fill-box}}"
           f".m1{{animation:m1 {D}s infinite}}@keyframes m1{{0%,10%{{transform:translate(0,0)}}14%,94%{{transform:translate(0,-{S}px)}}100%{{transform:translate(0,0)}}}}"
           f".m2{{animation:m2 {D}s infinite}}@keyframes m2{{0%,24%{{transform:translate(0,0)}}28%,94%{{transform:translate(0,{2*S}px)}}100%{{transform:translate(0,0)}}}}"
           f".m3{{animation:m3 {D}s infinite}}@keyframes m3{{0%,38%{{transform:translate(0,0)}}42%,94%{{transform:translate(0,-{2*S}px)}}100%{{transform:translate(0,0)}}}}"
           f".m4{{animation:m4 {D}s infinite}}@keyframes m4{{0%,52%{{transform:translate(0,0)}}57%,94%{{transform:translate({4*S}px,{4*S}px)}}100%{{transform:translate(0,0)}}}}"
           + "".join(f".l{i}{{opacity:0;animation:l{i} {D}s infinite}}@keyframes l{i}{{0%,{a}%{{opacity:0}}{a+3}%,94%{{opacity:1}}100%{{opacity:0}}}}" for i, a in [(1, 10), (2, 24), (3, 38), (4, 53)])
           + f".chk{{opacity:0;animation:chk {D}s infinite}}@keyframes chk{{0%,57%{{opacity:0}}60%,64%,68%,72%{{opacity:1}}62%,66%,70%{{opacity:0}}94%{{opacity:1}}100%{{opacity:0}}}}"
           + f".end{{opacity:0;animation:end {D}s infinite}}@keyframes end{{0%,66%{{opacity:0}}70%,94%{{opacity:1}}100%{{opacity:0}}}}")
    body = f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>' + "".join(sq) + files + "".join(pcs) + king + "".join(ml)
    return svg(W, H, body, css)

# ======================= 2. ANIME SKY =======================
def sky(theme):
    c = T[theme]; W, H = 860, 380
    top, bot = ("#d9d9d9", "#ffffff") if theme == "light" else ("#05070a", "#1b2027")
    random.seed(3)
    rain = []
    for i in range(110):
        x = random.uniform(-40, W); l = random.uniform(14, 30); d = random.uniform(0.5, 1.1); dl = random.uniform(0, 1.2)
        rain.append(f'<line class="drop" x1="{x:.0f}" y1="-40" x2="{x-5:.0f}" y2="{-40+l:.0f}" stroke="{c["dim"]}" stroke-width="1" style="animation-duration:{d:.2f}s;animation-delay:-{dl:.2f}s"/>')
    clouds = []
    for i, (cx, cy, rx, ry, dur) in enumerate([(140, 70, 190, 46, 60), (520, 50, 240, 52, 75), (780, 95, 170, 40, 55), (330, 120, 220, 34, 90)]):
        clouds.append(f'<ellipse class="cl" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{c["mid"]}" opacity=".55" filter="url(#blur)" style="animation-duration:{dur}s"/>')
    sparks = []
    for i in range(26):
        x, y = random.uniform(380, 820), random.uniform(60, 320); r = random.uniform(1, 2.4); dl = random.uniform(0, 4)
        sparks.append(f'<circle class="sp" cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{c["fg"]}" style="animation-delay:{dl:.1f}s"/>')
    lv, (lw, lh) = b64(GRAY, 150)
    D = 16
    body = (f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient>'
            f'<radialGradient id="sun" cx="0.72" cy="0.18" r="0.7"><stop offset="0" stop-color="{c["fg"] if theme=="dark" else "#ffffff"}" stop-opacity=".95"/><stop offset=".35" stop-color="{c["fg"] if theme=="dark" else "#ffffff"}" stop-opacity=".25"/><stop offset="1" stop-opacity="0" stop-color="{bot}"/></radialGradient>'
            f'<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>'
            f'<clipPath id="lc"><rect x="{W-200}" y="{H-lh*0+0-230}" width="{lw}" height="190" rx="10"/></clipPath></defs>'
            f'<rect width="{W}" height="{H}" fill="url(#g)"/>'
            f'<g class="sunwrap"><rect width="{W}" height="{H}" fill="url(#sun)"/>'
            + "".join(f'<polygon points="{620+i*30},0 {650+i*30},0 {470+i*70},{H} {420+i*70},{H}" fill="{c["fg"] if theme=="dark" else "#ffffff"}" opacity=".10"/>' for i in range(4))
            + "</g>" + "".join(clouds) + f'<g class="rain">{"".join(rain)}</g><g class="sparks">{"".join(sparks)}</g>'
            f'<image x="{W-200}" y="{H-230}" width="{lw}" height="{lh}" href="data:image/jpeg;base64,{lv}" clip-path="url(#lc)" opacity=".9"/>'
            f'<rect x="{W-200}" y="{H-230}" width="{lw}" height="190" rx="10" fill="none" stroke="{c["fg"]}" stroke-opacity=".35"/>'
            f'<text x="40" y="{H-84}" fill="{c["fg"]}" {SANS} font-size="54" font-weight="300" letter-spacing="2">Om Rode</text>'
            f'<text x="42" y="{H-52}" fill="{c["dim"]}" {SANS} font-size="15" letter-spacing="3">ROBOTICS ENGINEER · COMPUTER VISION</text>'
            )
    css = (f".drop{{animation-name:fall;animation-timing-function:linear;animation-iteration-count:infinite}}@keyframes fall{{from{{transform:translate(0,0)}}to{{transform:translate(-30px,{H+60}px)}}}}"
           f".cl{{animation-name:drift;animation-timing-function:ease-in-out;animation-iteration-count:infinite;animation-direction:alternate}}@keyframes drift{{from{{transform:translateX(-40px)}}to{{transform:translateX(60px)}}}}"
           f".rain{{animation:rain {D}s infinite}}@keyframes rain{{0%,40%{{opacity:1}}55%,92%{{opacity:0}}100%{{opacity:1}}}}"
           f".sunwrap{{animation:sun {D}s infinite}}@keyframes sun{{0%,42%{{opacity:0}}60%,92%{{opacity:1}}100%{{opacity:0}}}}"
           f".sparks{{animation:sun {D}s infinite}}.sp{{animation:tw 3s ease-in-out infinite}}@keyframes tw{{0%,100%{{opacity:.15}}50%{{opacity:.9}}}}")
    return svg(W, H, body, css)

# ======================= 3. MANGA + DETECTION =======================
def manga_detect(theme):
    c = T[theme]; paper, ink = c["bg"], c["fg"]; W, H = 860, 340
    gb, (gw, gh) = b64(GRAY, 270)
    cx, cy = 640, 175
    sl = []
    for i in range(72):
        a = i * 2 * math.pi / 72; r1, r2 = 120 + (i % 3) * 18, 520
        sl.append(f'<line x1="{cx+r1*math.cos(a):.1f}" y1="{cy+r1*math.sin(a):.1f}" x2="{cx+r2*math.cos(a):.1f}" y2="{cy+r2*math.sin(a):.1f}" stroke="{ink}" stroke-width="{1.4 if i%2 else .6}" opacity=".5"/>')
    burst = " ".join(f"{cx+(118 if i%2==0 else 92)*1.55*math.cos(i*2*math.pi/28):.1f},{cy+(118 if i%2==0 else 92)*.8*math.sin(i*2*math.pi/28):.1f}" for i in range(28))
    def box(cls, x, y, w, h, label):
        lw = len(label) * 7.4 + 10
        return (f'<g class="{cls}"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{ink}" stroke-width="2" stroke-dasharray="7 4"/>'
                f'<rect x="{x}" y="{y-18}" width="{lw}" height="18" fill="{ink}"/><text x="{x+5}" y="{y-5}" fill="{paper}" {MONO} font-size="12">{label}</text></g>')
    D = 10
    body = (f'<defs><pattern id="dots" width="7" height="7" patternUnits="userSpaceOnUse"><circle cx="3.5" cy="3.5" r="1.3" fill="{ink}"/></pattern>'
            f'<clipPath id="rp"><rect x="294" y="14" width="{W-308}" height="{H-28}"/></clipPath>'
            f'<clipPath id="lp"><polygon points="18,18 282,18 266,{H-18} 18,{H-18}"/></clipPath></defs>'
            f'<rect width="{W}" height="{H}" fill="{paper}"/>'
            f'<polygon points="14,14 286,14 270,{H-14} 14,{H-14}" fill="{paper}" stroke="{ink}" stroke-width="4"/>'
            f'<image x="14" y="0" width="{gw}" height="{gh}" href="data:image/jpeg;base64,{gb}" clip-path="url(#lp)"/>'
            f'<rect x="294" y="14" width="{W-308}" height="{H-28}" fill="{paper}" stroke="{ink}" stroke-width="4"/>'
            f'<g clip-path="url(#rp)"><g class="lines">{"".join(sl)}</g><rect x="294" y="{H-90}" width="{W-308}" height="80" fill="url(#dots)" opacity=".35"/></g>'
            f'<g class="burst"><polygon points="{burst}" fill="{paper}" stroke="{ink}" stroke-width="3.5"/>'
            f'<text x="{cx}" y="{cy-8}" fill="{ink}" {HEAVY} font-style="italic" font-size="52" text-anchor="middle" transform="rotate(-6 {cx} {cy})">OM</text>'
            f'<text x="{cx}" y="{cy+44}" fill="{ink}" {HEAVY} font-style="italic" font-size="52" text-anchor="middle" transform="rotate(-6 {cx} {cy})">RODE</text></g>'
            f'<rect x="312" y="30" width="190" height="64" fill="{paper}" stroke="{ink}" stroke-width="3"/>'
            f'<text x="407" y="69" fill="{ink}" {HEAVY} font-size="20" text-anchor="middle">CV · ROBOTICS</text>'
            f'<rect x="312" y="{H-72}" width="230" height="40" fill="{ink}"/><text x="427" y="{H-46}" fill="{paper}" {MONO} font-size="13" text-anchor="middle">VOL. 1 · THE ENGINEER</text>'
            f'<rect class="scan" x="14" y="14" width="{W-28}" height="3" fill="{ink}" opacity=".6"/>'
            + box("b1", 34, 50, 222, 270, "captain 1.00") + box("b2", 304, 24, 212, 80, "cv_nerd 0.97")
            + box("b3", 522, 74, 314, 206, "human 0.99") + box("b4", 304, 254, 248, 56, "volume 1/∞"))
    css = (f".scan{{animation:scan {D}s infinite linear}}@keyframes scan{{0%{{transform:translateY(0);opacity:0}}3%{{opacity:.6}}30%{{transform:translateY({H-31}px);opacity:.6}}32%,100%{{opacity:0;transform:translateY({H-31}px)}}}}"
           + "".join(f".b{i}{{opacity:0;animation:b{i} {D}s infinite steps(1)}}@keyframes b{i}{{0%,{a}%{{opacity:0}}{a+1}%,92%{{opacity:1}}93%,100%{{opacity:0}}}}" for i, a in [(1, 8), (2, 14), (3, 20), (4, 26)])
           + f".burst{{transform-box:fill-box;transform-origin:center;animation:pop {D}s infinite}}@keyframes pop{{0%,19%{{transform:scale(1)}}22%{{transform:scale(1.08)}}25%,100%{{transform:scale(1)}}}}")
    return svg(W, H, body, css)

# ======================= 4. MANGA PAGE (4 panels) =======================
def aot_frames(name, y0, n, pw, ph):
    """Grayscale frames from one of the Attack on Titan GIFs in assets/, cropped to a panel."""
    gif = Image.open(os.path.join(os.path.dirname(src), name))
    total = gif.n_frames; out = []
    for k in range(n):
        gif.seek(k * total // n)
        fr = gif.convert("RGB"); w = fr.width; h = round(w * ph / pw)
        fr = ImageOps.grayscale(fr.crop((0, y0, w, y0 + h))).resize((round(pw), round(ph)), Image.LANCZOS)
        buf = io.BytesIO(); fr.save(buf, "JPEG", quality=62); out.append(base64.b64encode(buf.getvalue()).decode())
    return out


def manga_page(theme):
    c = T[theme]; paper, ink, dim = c["bg"], c["fg"], c["dim"]
    W, g, top = 860, 12, 70
    pw, ph = (W - 3 * g) / 2, 227
    H = top + 4 * g + 3 * ph
    P = [(g + col * (pw + g), top + g + row * (ph + g)) for row in range(3) for col in range(2)]
    lv, (lw, lh) = b64(GRAY, 170)
    def panel(x, y, title, inner):
        return (f'<rect x="{x}" y="{y}" width="{pw}" height="{ph}" fill="{paper}"/>'
                f'<svg x="{x}" y="{y}" width="{pw}" height="{ph}">{inner}</svg>'
                f'<rect x="{x}" y="{y}" width="{pw}" height="{ph}" fill="none" stroke="{ink}" stroke-width="3.5"/>'
                f'<rect x="{x}" y="{y}" width="{len(title)*8.2+22}" height="26" fill="{ink}"/>'
                f'<text x="{x+11}" y="{y+18}" fill="{paper}" {MONO} font-size="13" font-weight="700">{title}</text>')
    def bubble(x, y, w, h, text, tx, ty, size=15):
        return (f'<path d="M{x+w*0.3},{y+h} L{tx},{ty} L{x+w*0.5},{y+h} Z" fill="{paper}" stroke="{ink}" stroke-width="2"/>'
                f'<ellipse cx="{x+w/2}" cy="{y+h/2}" rx="{w/2}" ry="{h/2}" fill="{paper}" stroke="{ink}" stroke-width="2"/>'
                f'<rect x="{x+w*0.28}" y="{y+h-6}" width="{w*0.24}" height="8" fill="{paper}"/>'
                f'<text x="{x+w/2}" y="{y+h/2+5}" fill="{ink}" {SANS} font-size="{size}" font-weight="700" text-anchor="middle">{text}</text>')
    def det(x, y, w, h, labels, cls="trk"):
        """A detection box whose label flickers between confidence values; the box jitters like a live tracker."""
        lw_ = max(len(l) for l in labels) * 7.4 + 10
        tags = "".join(f'<text class="cf cf{i}" x="{x+5}" y="{y-5}" fill="{paper}" {MONO} font-size="12">{l}</text>' for i, l in enumerate(labels))
        return (f'<g class="{cls}"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{paper}" stroke-width="4"/>'
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{ink}" stroke-width="2" stroke-dasharray="7 4"/>'
                f'<rect x="{x}" y="{y-18}" width="{lw_}" height="18" fill="{ink}"/>{tags}</g>')
    def frames(imgs, dur):
        n = len(imgs)
        return "".join(f'<image class="fr" x="0" y="0" width="{pw}" height="{ph}" href="data:image/jpeg;base64,{b}" '
                       f'style="animation-duration:{dur}s;animation-delay:-{(n - i) * dur / n:.3f}s"/>' for i, b in enumerate(imgs))

    # hackathon: laptop with first detection
    hack = (f'<g transform="translate(0,-18)"><rect x="120" y="80" width="170" height="105" rx="6" fill="{paper}" stroke="{ink}" stroke-width="3"/>'
            f'<polygon points="100,190 310,190 330,206 80,206" fill="{ink}"/>'
            f'<circle cx="190" cy="140" r="16" fill="none" stroke="{ink}" stroke-width="2.5"/><rect x="172" y="122" width="38" height="38" fill="none" stroke="{ink}" stroke-width="1.5" stroke-dasharray="4 3" class="blink"/>'
            f'<text x="172" y="118" fill="{ink}" {MONO} font-size="10">object 0.51</text>'
            + bubble(250, 30, 150, 46, "it... detects?!", 240, 92) + '</g>'
            + f'<text x="14" y="{ph-14}" fill="{dim}" {MONO} font-size="11">college. pre AI boom. first model, trained by me.</text>')
    # factory: conveyor with defect
    belt = "".join(f'<circle cx="{40+i*46}" cy="170" r="9" fill="none" stroke="{ink}" stroke-width="2"/>' for i in range(8))
    parts = "".join(f'<rect x="{30+i*80}" y="120" width="40" height="34" fill="{paper}" stroke="{ink}" stroke-width="2.5"/>' for i in range(5))
    factory = (f'<rect x="20" y="158" width="{pw-40}" height="24" rx="12" fill="none" stroke="{ink}" stroke-width="2.5"/>{belt}'
               f'<g class="belt">{parts}<line x1="196" y1="124" x2="206" y2="150" stroke="{ink}" stroke-width="2.5"/>'
               f'<rect x="183" y="112" width="54" height="50" fill="none" stroke="{ink}" stroke-width="2" stroke-dasharray="5 3"/><rect x="183" y="96" width="82" height="16" fill="{ink}"/>'
               f'<text x="187" y="108" fill="{paper}" {MONO} font-size="11">defect 0.97</text></g>'
               + f'<text x="14" y="{ph-14}" fill="{dim}" {MONO} font-size="11">now: CV on edge devices. positioning, measurement, defects.</text>'
               + f'<text x="14" y="58" fill="{dim}" {MONO} font-size="11">+ reading engineering drawings.</text>')
    # engine: chess loss + Levi
    engine = (f'<image x="14" y="34" width="{lw*0.9:.0f}" height="{lh*0.9:.0f}" href="data:image/jpeg;base64,{lv}"/>'
              f'<g class="king"><text x="262" y="122" fill="{ink}" font-family="DejaVu Sans,Segoe UI Symbol,Apple Symbols,sans-serif" font-size="64" text-anchor="middle">♔︎</text></g>'
              f'<text x="372" y="110" fill="{ink}" font-family="DejaVu Sans,Segoe UI Symbol,Apple Symbols,sans-serif" font-size="52" text-anchor="middle">♛︎</text>'
              + bubble(170, 30, 120, 40, "tch.", 150, 80, 18)
              + f'<text x="190" y="{ph-30}" fill="{ink}" {MONO} font-size="12" font-weight="700">built an engine to destroy me.</text>'
              + f'<text x="190" y="{ph-14}" fill="{dim}" {MONO} font-size="11">it works. unfortunately.</text>')
    # titans: grayscale GIF frames, detected
    titan1 = (frames(aot_frames("aot-kawaii.gif", 10, 12, pw, ph), 1.75)
              + det(206, 26, 196, 192, ["titan 0.98", "titan 0.97"]) + det(56, 52, 136, 166, ["human 0.88", "human 0.91"], "trk2"))
    titan2 = (frames(aot_frames("attack-on-titan-funny.gif", 8, 12, pw, ph), 1.4)
              + det(18, 40, 290, 186, ["titan 0.99", "titan 0.98"]) + det(322, 22, 86, 176, ["titan 0.86", "titan 0.81"], "trk2"))
    # research: FP32 box steady, INT8 box jittering
    nut = (f'<polygon points="206,80 246,103 246,149 206,172 166,149 166,103" fill="none" stroke="{ink}" stroke-width="3"/>'
           f'<circle cx="206" cy="126" r="18" fill="none" stroke="{ink}" stroke-width="3"/>')
    research = (nut
                + f'<rect x="156" y="70" width="100" height="112" fill="none" stroke="{ink}" stroke-width="2"/>'
                + f'<rect x="156" y="52" width="82" height="18" fill="{ink}"/><text x="161" y="65" fill="{paper}" {MONO} font-size="12">fp32 0.93</text>'
                + f'<g class="q8"><rect x="150" y="76" width="112" height="100" fill="none" stroke="{ink}" stroke-width="2" stroke-dasharray="3 3"/>'
                + f'<rect x="262" y="76" width="82" height="18" fill="none" stroke="{ink}" stroke-width="1.5"/>'
                + f'<text class="cf cf0" x="267" y="89" fill="{ink}" {MONO} font-size="12">int8 0.71</text><text class="cf cf1" x="267" y="89" fill="{ink}" {MONO} font-size="12">int8 0.44</text></g>'
                + f'<text x="14" y="{ph-30}" fill="{ink}" {MONO} font-size="12" font-weight="700">same model. same frame. 4x smaller.</text>'
                + f'<text x="14" y="{ph-14}" fill="{dim}" {MONO} font-size="11">does INT8 break NMS-free detectors differently?</text>')
    head = (f'<rect x="{g}" y="{g}" width="{W-2*g}" height="58" fill="{ink}"/>'
            f'<text x="{g+18}" y="{g+40}" fill="{paper}" {HEAVY} font-size="30">OM RODE</text>'
            f'<text x="{W-g-18}" y="{g+38}" fill="{paper}" {HEAVY} font-size="18" text-anchor="end">ROBOTICS · COMPUTER VISION</text>')
    tiles = [("THE HACKATHON", hack), ("TITAN SPOTTED", titan1), ("TITAN SPOTTED", titan2),
             ("THE FACTORY", factory), ("THE ENGINE", engine), ("NO SAFETY NET", research)]
    body = f'<rect width="{W}" height="{H}" fill="{paper}"/>' + head + "".join(panel(*P[i], t, inner) for i, (t, inner) in enumerate(tiles))
    css = (".fr{opacity:0;animation-name:fr;animation-timing-function:step-end;animation-iteration-count:infinite}"
           "@keyframes fr{0%{opacity:1}8.3333%,100%{opacity:0}}"
           ".trk{animation:trk 1.1s ease-in-out infinite}.trk2{animation:trk 1.4s ease-in-out infinite reverse}"
           "@keyframes trk{0%,100%{transform:translate(0,0)}25%{transform:translate(3px,-2px)}50%{transform:translate(-2px,2px)}75%{transform:translate(2px,1px)}}"
           ".cf1{opacity:0}.cf0{animation:cf0 1.6s steps(1) infinite}.cf1{animation:cf1 1.6s steps(1) infinite}"
           "@keyframes cf0{0%{opacity:1}50%{opacity:0}}@keyframes cf1{0%{opacity:0}50%{opacity:1}}"
           ".q8{animation:q8 .9s steps(1) infinite}@keyframes q8{0%{transform:translate(0,0)}33%{transform:translate(5px,-3px)}66%{transform:translate(-4px,4px)}}"
           ".blink{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
           ".belt{animation:belt 4s linear infinite}@keyframes belt{from{transform:translateX(-80px)}to{transform:translateX(0)}}"
           ".king{transform-box:fill-box;transform-origin:50% 100%;animation:tip 5s ease-in-out infinite}"
           "@keyframes tip{0%,30%{transform:rotate(0)}42%,85%{transform:rotate(80deg)}95%,100%{transform:rotate(0)}}")
    return svg(W, H, body, css)

for t in ("light", "dark"):
    for name, fn in [("chess", chess), ("sky", sky), ("mangadetect", manga_detect), ("mangapage", manga_page)]:
        if only and name != only:
            continue
        open(f"{out}/{name}-{t}.svg", "w").write(fn(t))
