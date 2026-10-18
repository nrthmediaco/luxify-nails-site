"""Generates the moody placeholder artwork used until real photos are added.

Run once: python3 tools/make_placeholders.py
Each file is a soft-focus study of fingertips in warm light, in black, ivory and gold only.
Replace any of them with a real photo of the same name (or point the content files at a .jpg).
"""
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"

GRAIN = (
    '<filter id="grain" x="0" y="0" width="100%" height="100%">'
    '<feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/>'
    '<feColorMatrix values="0 0 0 0 1  0 0 0 0 .95  0 0 0 0 .88  0 0 0 .55 0"/>'
    "</filter>"
)

# finish = (nail light, nail dark) — all inside the ivory/gold/black family
FINISHES = [
    ("#f3ece2", "#cdb592"),  # milky
    ("#e9dcc7", "#a8875a"),  # nude gold
    ("#d9c3a0", "#7d5f38"),  # deep gold
    ("#faf7f2", "#d8cbb6"),  # porcelain
    ("#2a2420", "#0e0c0a"),  # black lacquer
    ("#efe2cc", "#b39461"),  # champagne
]


def scene(w, h, seed, fingers=4, light=(0.62, 0.38), focus=3.2, finish=None, angle=None):
    rnd = random.Random(seed)
    lx, ly = light
    nail_hi, nail_lo = finish or rnd.choice(FINISHES)
    ang = angle if angle is not None else rnd.uniform(-28, 28)
    cx, cy = w * rnd.uniform(0.42, 0.58), h * rnd.uniform(0.55, 0.7)
    unit = min(w, h) / 9.5
    parts = []
    spread = unit * 1.35
    lengths = [3.6, 4.4, 4.7, 4.2, 3.4][:fingers]
    start = -(fingers - 1) / 2
    for i, ln in enumerate(lengths):
        off = (start + i) * spread
        fl = unit * ln * rnd.uniform(0.95, 1.05)
        fw = unit * rnd.uniform(0.95, 1.08)
        x = off - fw / 2
        y = -fl
        dip = abs(start + i) * unit * 0.55
        g = f'<g transform="translate({off * 0.08:.1f},{dip:.1f})">'
        # finger
        g += (f'<rect x="{x:.1f}" y="{y:.1f}" width="{fw:.1f}" height="{fl + unit * 3:.1f}" '
              f'rx="{fw / 2:.1f}" fill="url(#skin)" opacity=".9"/>')
        # nail
        nw, nh = fw * 0.7, unit * 1.25
        nx, ny = off - nw / 2, y + unit * 0.12
        g += (f'<rect x="{nx:.1f}" y="{ny:.1f}" width="{nw:.1f}" height="{nh:.1f}" '
              f'rx="{nw / 2:.1f}" fill="url(#nail)"/>')
        g += (f'<rect x="{nx + nw * 0.22:.1f}" y="{ny + nh * 0.12:.1f}" width="{nw * 0.16:.1f}" '
              f'height="{nh * 0.5:.1f}" rx="{nw * 0.08:.1f}" fill="#fff" opacity=".55"/>')
        g += "</g>"
        parts.append(g)
    hand = (f'<g filter="url(#soft)" transform="translate({cx:.1f},{cy:.1f}) rotate({ang:.1f})">'
            + "".join(parts) + "</g>")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice">
<defs>
<radialGradient id="warm" cx="{lx}" cy="{ly}" r=".75">
<stop offset="0" stop-color="#6b4f33"/><stop offset=".35" stop-color="#2b2017"/><stop offset="1" stop-color="#0b0a09"/></radialGradient>
<linearGradient id="skin" x1="0" y1="0" x2="1" y2="0">
<stop offset="0" stop-color="#1e1611"/><stop offset=".42" stop-color="#6b5241"/><stop offset=".68" stop-color="#4f3c2f"/><stop offset="1" stop-color="#140f0b"/></linearGradient>
<linearGradient id="nail" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{nail_hi}"/><stop offset="1" stop-color="{nail_lo}"/></linearGradient>
<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{focus}"/></filter>
<filter id="haze" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="{min(w, h) / 9:.0f}"/></filter>
{GRAIN}
</defs>
<rect width="100%" height="100%" fill="url(#warm)"/>
<circle cx="{w * lx:.0f}" cy="{h * ly:.0f}" r="{min(w, h) * 0.22:.0f}" fill="#c9a26b" opacity=".26" filter="url(#haze)"/>
{hand}
<rect width="100%" height="100%" fill="#000" opacity=".12"/>
<rect width="100%" height="100%" filter="url(#grain)" opacity=".22"/>
</svg>'''


def interior(w, h, seed):
    """Abstract salon interior: soft columns of warm light, a long counter line."""
    rnd = random.Random(seed)
    cols = []
    for i in range(7):
        x = w * (0.08 + i * 0.14 + rnd.uniform(-0.02, 0.02))
        cols.append(f'<rect x="{x:.0f}" y="0" width="{w * 0.035:.0f}" height="{h}" fill="#d4b483" '
                    f'opacity="{rnd.uniform(.05, .16):.2f}" filter="url(#blur)"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c1712"/><stop offset=".62" stop-color="#3a2c1f"/><stop offset=".63" stop-color="#b39461"/><stop offset=".635" stop-color="#2a2018"/><stop offset="1" stop-color="#0d0b09"/></linearGradient>
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{w / 60:.0f}"/></filter>
{GRAIN}
</defs>
<rect width="100%" height="100%" fill="url(#bg)"/>
{"".join(cols)}
<ellipse cx="{w * .5:.0f}" cy="{h * .3:.0f}" rx="{w * .35:.0f}" ry="{h * .12:.0f}" fill="#e2c491" opacity=".12" filter="url(#blur)"/>
<rect width="100%" height="100%" filter="url(#grain)" opacity=".18"/>
</svg>'''


def main():
    (IMG / "gallery").mkdir(parents=True, exist_ok=True)
    sizes = {"tall": (900, 1200), "square": (1000, 1000), "wide": (1400, 933)}
    shapes = ["tall", "square", "wide", "tall", "square", "tall", "square", "wide", "tall", "square", "tall", "square"]
    for i, shape in enumerate(shapes, 1):
        w, h = sizes[shape]
        svg = scene(w, h, seed=i * 7, fingers=4 if i % 3 else 3,
                    light=(0.3 + (i % 4) * 0.15, 0.25 + (i % 3) * 0.1),
                    focus=2.2 + (i % 3), finish=FINISHES[i % len(FINISHES)])
        (IMG / "gallery" / f"g{i:02d}.svg").write_text(svg)
    (IMG / "hero.svg").write_text(scene(1800, 1100, seed=3, fingers=4, light=(.66, .34), focus=5,
                                        finish=FINISHES[0], angle=-14))
    (IMG / "house.svg").write_text(scene(1000, 1300, seed=11, fingers=4, light=(.4, .3), focus=3,
                                         finish=FINISHES[1], angle=8))
    (IMG / "etobicoke.svg").write_text(interior(1400, 1000, seed=1))
    (IMG / "north-york.svg").write_text(interior(1400, 1000, seed=2))
    (IMG / "gift.svg").write_text(scene(1200, 900, seed=21, fingers=3, light=(.5, .4), focus=4,
                                        finish=FINISHES[5], angle=-6))
    (IMG / "groups.svg").write_text(scene(1200, 900, seed=31, fingers=5, light=(.35, .45), focus=4,
                                          finish=FINISHES[3], angle=12))
    print("placeholders written")


if __name__ == "__main__":
    main()
