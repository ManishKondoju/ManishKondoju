#!/usr/bin/env python3
"""Build the pixel-art SVG cards for the profile README from profile.json.

Usage:  python3 generate.py
Edit profile.json, rerun, commit the assets/ folder.
Pillow is only needed to (re)build the avatar from assets/avatar-30.png.
"""
import hashlib
import json
import os
from html import escape

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")

BG = "#0d1117"
CARD = "#161b22"
BORDER = "#30363d"
GREEN = "#3fb950"
TEXT = "#e6edf3"
MUTED = "#8b949e"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

# ---------------------------------------------------------------- pixel font
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    ">": ["#....", ".#...", "..#..", "...#.", "..#..", ".#...", "#...."],
    ".": [".....", ".....", ".....", ".....", ".....", ".....", "..#.."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    ":": [".....", "..#..", ".....", ".....", ".....", "..#..", "....."],
    " ": ["....."] * 7,
}


def pixel_text(text, x, y, scale, fill, extra=""):
    """Render text with the 5x7 bitmap font as a single crisp path."""
    d = []
    cx = x
    for ch in text.upper():
        glyph = FONT.get(ch, FONT[" "])
        for r, row in enumerate(glyph):
            c = 0
            while c < 5:
                if row[c] == "#":
                    run = 1
                    while c + run < 5 and row[c + run] == "#":
                        run += 1
                    d.append(f"M{cx + c*scale} {y + r*scale}h{run*scale}v{scale}h-{run*scale}z")
                    c += run
                else:
                    c += 1
        cx += 6 * scale
    return f'<path d="{"".join(d)}" fill="{fill}" {extra}/>'


def pixel_width(text, scale):
    return len(text) * 6 * scale - scale


def svg(w, h, body, title, style=""):
    style_block = f"<style>{style}</style>" if style else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}" '
            f'shape-rendering="crispEdges"><title>{escape(title)}</title>{style_block}{body}</svg>\n')


def card(w, h):
    return (f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="10" '
            f'fill="{CARD}" stroke="{BORDER}" shape-rendering="geometricPrecision"/>')


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'


def write(name, content):
    with open(os.path.join(ASSETS, name), "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote assets/" + name)


# ---------------------------------------------------------------- banner
def banner(p):
    W, H = 800, 360
    b = []
    b.append(f'<clipPath id="room"><rect width="{W}" height="{H}" rx="14"/></clipPath><g clip-path="url(#room)">')
    # wall with stripes
    b.append(rect(0, 0, W, H, "#1c1f2e"))
    for x in range(0, W, 28):
        b.append(rect(x, 0, 12, 290, "#202436"))
    # window
    b.append(rect(28, 38, 166, 140, "#11131c"))
    for (wx, wy) in [(34, 44), (114, 44), (34, 112), (114, 112)]:
        b.append(rect(wx, wy, 74, 62, "#7cc4ff"))
    sun = ["..###..", ".#####.", "#######", "#######", ".#####.", "..###.."]
    for r, row in enumerate(sun):
        for c, ch in enumerate(row):
            if ch == "#":
                b.append(rect(140 + c*5, 58 + r*5, 5, 5, "#ffd54a"))
    b.append('<clipPath id="glass"><rect x="34" y="44" width="74" height="62"/><rect x="114" y="44" width="74" height="62"/></clipPath>')
    b.append(f'<g clip-path="url(#glass)"><g class="cloud">{rect(40, 70, 30, 8, "#e9f5ff")}{rect(48, 64, 16, 6, "#e9f5ff")}</g></g>')
    b.append(rect(18, 178, 186, 10, "#5c3d2e"))
    # name sign
    name = p["name"].upper()
    scale = 3
    tw = pixel_width(name, scale)
    sx = (W - tw) // 2 - 14
    b.append(rect(sx - 4, 30, tw + 36, 48, "#0b0c10"))
    b.append(rect(sx, 34, tw + 28, 40, "#f3e9d2"))
    b.append(pixel_text(name, sx + 14, 44, scale, "#1a1a1a"))
    # clock
    b.append(f'<circle cx="716" cy="62" r="24" fill="#0b0c10" shape-rendering="geometricPrecision"/>')
    b.append(f'<circle cx="716" cy="62" r="20" fill="#f3e9d2" shape-rendering="geometricPrecision"/>')
    b.append('<line x1="716" y1="62" x2="716" y2="48" stroke="#1a1a1a" stroke-width="3" class="minute"/>')
    b.append('<line x1="716" y1="62" x2="726" y2="62" stroke="#1a1a1a" stroke-width="3"/>')
    # shelves + one book per language
    b.append(rect(604, 156, 150, 8, "#5c3d2e"))
    b.append(rect(604, 214, 150, 8, "#5c3d2e"))
    bx = 610
    for i, lang in enumerate(p["languages"]):
        bh = [32, 28, 36, 30, 26][i % 5]
        b.append(f'<g><title>{escape(lang["name"])}</title>'
                 f'{rect(bx, 156 - bh, 13, bh, lang["color"])}{rect(bx, 156 - bh + 5, 13, 3, "#00000033")}</g>')
        bx += 16
    b.append(rect(700, 196, 30, 18, "#3a7d44"))  # small box on lower shelf
    b.append(rect(700, 196, 30, 4, "#4caf50"))
    # lamp + light cone
    b.append('<polygon points="282,138 314,138 350,232 246,232" fill="#ffe08a" opacity="0.07" class="glow"/>')
    b.append(rect(280, 122, 36, 18, "#f2c14e"))
    b.append(rect(294, 140, 8, 88, "#3b3f4f"))
    # monitor
    b.append(rect(318, 96, 196, 122, "#3b3f4f"))
    b.append(rect(326, 104, 180, 106, "#0c1410"))
    lines = p["commits"]
    lh = 13
    text = []
    for i, line in enumerate(lines + lines):
        text.append(f'<text x="331" y="{117 + i*lh}">{escape(line[:30])}</text>')
    b.append(f'<clipPath id="screen"><rect x="326" y="104" width="180" height="106"/></clipPath>'
             f'<g clip-path="url(#screen)"><g class="scroll" fill="#5df58a" font-family="{MONO}" '
             f'font-size="9.5" shape-rendering="auto">{"".join(text)}</g></g>')
    b.append(rect(326, 104, 180, 106, "url(#scan)"))
    b.append(rect(404, 218, 24, 10, "#3b3f4f"))
    b.append(rect(384, 226, 64, 4, "#2c2f3b"))
    # mug + steam
    b.append(rect(512, 206, 16, 20, "#e8e2d6"))
    b.append(rect(528, 210, 5, 10, "#e8e2d6"))
    b.append(f'<g class="steam" fill="#ffffff">{rect(516, 194, 3, 6, "#ffffff")}{rect(522, 186, 3, 6, "#ffffff")}</g>')
    # desk
    b.append(rect(262, 228, 302, 12, "#6b4630"))
    b.append(rect(262, 240, 302, 4, "#4a3021"))
    b.append(rect(276, 244, 10, 52, "#4a3021"))
    b.append(rect(540, 244, 10, 52, "#4a3021"))
    # chair
    b.append(rect(452, 206, 12, 50, "#2a2d39"))
    b.append(rect(408, 250, 66, 10, "#2a2d39"))
    b.append(rect(434, 260, 10, 36, "#23252f"))
    # plant
    for (lx, ly, lw) in [(176, 212, 8), (184, 218, 22), (160, 230, 22), (184, 238, 20), (166, 250, 18), (178, 224, 6)]:
        b.append(rect(lx, ly, lw, 8, "#2f9e44"))
    b.append(rect(180, 212, 6, 52, "#237032"))
    b.append(rect(166, 262, 46, 8, "#8a4b2f"))
    b.append(rect(170, 270, 38, 28, "#a65a38"))
    # floor
    b.append(rect(0, 290, W, 70, "#3a2a22"))
    b.append(rect(0, 290, W, 6, "#5c3d2e"))
    for i, y in enumerate(range(312, H, 18)):
        b.append(rect(0, y, W, 2, "#2c1f19"))
        off = 90 if i % 2 else 0
        for x in range(off, W, 180):
            b.append(rect(x, y - 16, 2, 16, "#2c1f19"))
    # cat (sleeping, tail flicks)
    b.append(f'<g class="tail">{rect(596, 284, 26, 6, "#d98b45")}</g>')
    b.append(f'<g class="breathe">{rect(618, 276, 56, 22, "#eaa35e")}{rect(618, 292, 56, 6, "#d98b45")}</g>')
    b.append(rect(658, 264, 22, 18, "#eaa35e"))
    b.append(rect(658, 260, 6, 6, "#eaa35e"))
    b.append(rect(674, 260, 6, 6, "#eaa35e"))
    b.append(rect(664, 272, 4, 2, "#5b3a1e"))
    b.append(rect(672, 272, 4, 2, "#5b3a1e"))
    b.append(f'<g class="zzz" fill="{MUTED}" font-family="{MONO}" font-size="10" shape-rendering="auto">'
             f'<text x="686" y="256">z</text><text x="694" y="246">z</text></g>')
    b.append("</g>")
    defs = ('<defs><pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse">'
            '<rect width="4" height="1" fill="#000" opacity="0.25"/></pattern></defs>')
    n = len(lines) * lh
    style = (
        f".scroll{{animation:scroll {len(lines)*2.2}s linear infinite}}"
        f"@keyframes scroll{{from{{transform:translateY(0)}}to{{transform:translateY(-{n}px)}}}}"
        ".steam{animation:steam 3s ease-in-out infinite}"
        "@keyframes steam{0%{opacity:0;transform:translateY(4px)}50%{opacity:.7}100%{opacity:0;transform:translateY(-8px)}}"
        ".tail{transform-origin:622px 287px;animation:tail 4s ease-in-out infinite}"
        "@keyframes tail{0%,80%,100%{transform:rotate(0)}88%{transform:rotate(-14deg)}}"
        ".breathe{transform-origin:646px 298px;animation:breathe 3.5s ease-in-out infinite}"
        "@keyframes breathe{50%{transform:scaleY(1.06)}}"
        ".zzz{animation:zzz 3.5s ease-in-out infinite}"
        "@keyframes zzz{0%{opacity:0}50%{opacity:1}100%{opacity:0;transform:translateY(-6px)}}"
        ".cloud{animation:cloud 20s linear infinite}"
        "@keyframes cloud{from{transform:translateX(-30px)}to{transform:translateX(60px)}}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    )
    title = f"Pixel-art room for {p['name']}: the monitor scrolls recent commits, the shelf holds a book per language."
    write("banner.svg", svg(W, H, defs + "".join(b), title, style))


# ---------------------------------------------------------------- about
def avatar_rects(x, y, block):
    path = os.path.join(ASSETS, "avatar-30.png")
    try:
        from PIL import Image
        im = Image.open(path).convert("RGB")
    except Exception:
        return rect(x, y, 30 * block, 30 * block, "#30363d")
    out = []
    for j in range(im.height):
        for i in range(im.width):
            r, g, bb = im.getpixel((i, j))
            out.append(rect(x + i*block, y + j*block, block, block, f"#{r:02x}{g:02x}{bb:02x}"))
    return "".join(out)


def about(p):
    W, H = 800, 196
    b = [card(W, H)]
    b.append(pixel_text("> ABOUT", 30, 30, 2, GREEN))
    b.append(f'<text x="30" y="88" fill="{TEXT}" font-family="{SANS}" font-size="26" font-weight="700" '
             f'shape-rendering="auto">{escape(p["name"])}</text>')
    for i, line in enumerate(p["bio"]):
        b.append(f'<text x="30" y="{122 + i*22}" fill="#c9d1d9" font-family="{SANS}" font-size="15" '
                 f'shape-rendering="auto">{escape(line)}</text>')
    meta = f'{p["followers"]} followers · {p["repositories"]} repositories · ★ {p["stars"]} stars'
    b.append(f'<text x="30" y="{122 + len(p["bio"])*22 + 8}" fill="{MUTED}" font-family="{MONO}" font-size="12" '
             f'shape-rendering="auto">{escape(meta)}</text>')
    b.append(rect(664, 46, 104, 104, "#f0f6fc"))
    b.append(rect(667, 49, 98, 98, CARD))
    b.append(avatar_rects(671, 53, 3))
    write("about.svg", svg(W, H, "".join(b), f"About {p['name']}: {' '.join(p['bio'])} {meta}"))


# ---------------------------------------------------------------- stats
def stats(p):
    W, H = 800, 76
    s = p["stats"]
    items = [(str(s["commits"]), "COMMITS"), (str(s["pull_reqs"]), "PULL REQS"),
             (str(s["stars"]), "STARS"), (f'{s["best_streak_days"]}D', "BEST STREAK")]
    b = [card(W, H)]
    for i, (val, label) in enumerate(items):
        x = 26 + i * 192
        b.append(pixel_text(val, x, 14, 4, TEXT))
        b.append(pixel_text(label, x, 50, 2, MUTED))
    desc = ", ".join(f"{v} {l.lower()}" for v, l in items)
    write("stats.svg", svg(W, H, "".join(b), desc))


# ---------------------------------------------------------------- section header
def header(name, label):
    W, H = 800, 40
    b = [pixel_text("> " + label, 2, 8, 3, GREEN)]
    x0 = pixel_width("> " + label, 3) + 20
    b.append(f'<line x1="{x0}" y1="19" x2="{W}" y2="19" stroke="{BORDER}" stroke-width="2" stroke-dasharray="4 4"/>')
    write(name, svg(W, H, "".join(b), label.title()))


# ---------------------------------------------------------------- project cards
LANG_COLORS = {"Python": "#3572A5", "JavaScript": "#F1E05A", "TypeScript": "#3178C6",
               "Jupyter Notebook": "#DA5B0B", "HTML": "#E34C26", "CSS": "#563D7C"}


def sprite(seed, x, y, color):
    """Symmetric 9x9 invader generated from the repo name."""
    h = hashlib.sha256(seed.encode()).digest()
    out = [f'<rect x="{x-10}" y="{y-10}" width="82" height="82" rx="6" fill="{color}" fill-opacity="0.18" '
           f'shape-rendering="geometricPrecision"/>']
    for r in range(9):
        for c in range(5):
            bit = (h[(r * 5 + c) // 8] >> ((r * 5 + c) % 8)) & 1
            if r in (0, 8) and c == 0:
                bit = 0
            if bit:
                for cc in {c, 8 - c}:
                    out.append(rect(x + cc*7, y + r*7, 7, 7, color))
    return "".join(out)


def wrap(text, width, max_lines):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= width:
            cur = f"{cur} {w}".strip()
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1][: width - 1].rstrip() + "…"
    return lines


def slug(name):
    return "project-" + "".join(ch if ch.isalnum() else "-" for ch in name.lower()) + ".svg"


def project_card(proj):
    W, H = 396, 136
    color = LANG_COLORS.get(proj["language"], MUTED)
    b = [card(W, H), sprite(proj["name"], 22, 22, color)]
    b.append(f'<text x="114" y="34" fill="{TEXT}" font-family="{MONO}" font-size="13" font-weight="700" '
             f'shape-rendering="auto">{escape(proj["name"])}</text>')
    for i, line in enumerate(wrap(proj["description"], 34, 3)):
        b.append(f'<text x="114" y="{58 + i*17}" fill="{MUTED}" font-family="{SANS}" font-size="12" '
                 f'shape-rendering="auto">{escape(line)}</text>')
    b.append(pixel_text("* " + str(proj["stars"]), 112, 110, 2, GREEN))
    lang = proj["language"]
    tw = len(lang) * 7
    b.append(f'<circle cx="{W - 26 - tw}" cy="116" r="5" fill="{color}" shape-rendering="geometricPrecision"/>')
    b.append(f'<text x="{W - 16}" y="120" text-anchor="end" fill="{MUTED}" font-family="{MONO}" font-size="11" '
             f'shape-rendering="auto">{escape(lang)}</text>')
    write(slug(proj["name"]), svg(W, H, "".join(b),
          f'{proj["name"]}: {proj["description"]} ({lang}, {proj["stars"]} stars)'))


FONT["*"] = ["..#..", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "..#.."]


# ---------------------------------------------------------------- activity
def activity(p):
    W, H = 800, 210
    a = p["activity"]
    c = p["contributions"]
    levels = ["#1f242c", "#0e4429", "#006d32", "#26a641", "#39d353"]
    grid = {(w, d): lvl for w, d, lvl in c["cells"]}
    b = [card(W, H), pixel_text("> ACTIVITY", 30, 30, 2, GREEN)]
    for w in range(c["weeks"]):
        for d in range(7):
            lvl = grid.get((w, d), 0)
            cls = ' class="pulse"' if (w, d) == max(grid, default=None) else ""
            b.append(f'<rect x="{30 + w*15}" y="{66 + d*15}" width="12" height="12" rx="2" '
                     f'fill="{levels[lvl]}"{cls} shape-rendering="geometricPrecision"/>')
    rows = [("CURRENT STREAK", f'{a["current_streak"]} day{"s" if a["current_streak"] != 1 else ""}'),
            ("BEST STREAK", f'{a["best_streak"]} days'),
            ("THIS YEAR", f'{a["this_year"]} contributions')]
    for i, (label, val) in enumerate(rows):
        y = 74 + i * 46
        b.append(f'<text x="450" y="{y}" fill="{MUTED}" font-family="{MONO}" font-size="10" letter-spacing="1.5" '
                 f'shape-rendering="auto">{label}</text>')
        b.append(f'<text x="450" y="{y + 22}" fill="{TEXT}" font-family="{SANS}" font-size="20" font-weight="700" '
                 f'shape-rendering="auto">{escape(val)}</text>')
    style = ".pulse{animation:pulse 2s ease-in-out infinite}@keyframes pulse{50%{opacity:.45}}" \
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    write("activity.svg", svg(W, H, "".join(b),
          f"Activity: current streak {rows[0][1]}, best streak {rows[1][1]}, {rows[2][1]} this year", style))


def main():
    with open(os.path.join(ROOT, "profile.json"), encoding="utf-8") as f:
        p = json.load(f)
    os.makedirs(ASSETS, exist_ok=True)
    banner(p)
    about(p)
    stats(p)
    header("projects-header.svg", "PROJECTS")
    for proj in p["projects"]:
        project_card(proj)
    activity(p)


if __name__ == "__main__":
    main()
