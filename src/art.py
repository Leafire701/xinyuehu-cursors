"""Procedural pixel-art drawings for the Xinyuehu Cursors fan project.

Everything in this module is drawn from primitives with Pillow. No official
game assets, third-party artwork, fonts, or textures are loaded.
Coordinates are expressed on a 64 x 64 logical pixel canvas.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 4                      # supersampling factor for clean 64 px output
SIZE = 64                  # final logical canvas in pixels


def rgb(hex_color: str, alpha: int = 255):
    hex_color = hex_color.lstrip("#")
    return (int(hex_color[0:2], 16), int(hex_color[2:4], 16),
            int(hex_color[4:6], 16), alpha)


# A lacquer-red, moonlight-silver and antique-gold palette.
INK = rgb("#261629")
INK_SOFT = rgb("#4b2341")
WINE = rgb("#6e1d3c")
RED_DARK = rgb("#8f1f3f")
RED = rgb("#c92c50")
RED_HOT = rgb("#f1526d")
ROSE = rgb("#ffa0ad")
BLUSH = rgb("#ffd0d3")
SKIN = rgb("#ffe9dd")
SKIN_SHADE = rgb("#f6c7bc")
HAIR = rgb("#faf6f1")
HAIR_LIGHT = rgb("#fffdf8")
HAIR_SHADE = rgb("#d8cbe2")
HAIR_DEEP = rgb("#b3a1c8")
HAIR_TIP = rgb("#2d2036")
GOLD = rgb("#f2ba59")
GOLD_LIGHT = rgb("#ffe6a2")
GOLD_DARK = rgb("#a66b2e")
CREAM = rgb("#fffaf2")
MOON = rgb("#ffe4a3")
TRANSPARENT = (0, 0, 0, 0)


def new_canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGBA", (SIZE * S, SIZE * S), TRANSPARENT)
    return im, ImageDraw.Draw(im)


def sc(v: float) -> int:
    return int(round(v * S))


def pts(points: Iterable[Sequence[float]]) -> list[tuple[int, int]]:
    return [(sc(x), sc(y)) for x, y in points]


def ellipse(d: ImageDraw.ImageDraw, box, fill=None, outline=None, width=1.0):
    d.ellipse((sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])), fill=fill,
              outline=outline, width=max(1, sc(width)))


def polygon(d: ImageDraw.ImageDraw, points, fill=None, outline=None, width=1.0):
    d.polygon(pts(points), fill=fill)
    if outline is not None:
        p = pts(points + [points[0]])
        d.line(p, fill=outline, width=max(1, sc(width)), joint="curve")


def line(d: ImageDraw.ImageDraw, points, fill, width=1.0):
    d.line(pts(points), fill=fill, width=max(1, sc(width)), joint="curve")


def rounded(d: ImageDraw.ImageDraw, box, radius, fill=None, outline=None, width=1.0):
    d.rounded_rectangle((sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])),
                        radius=sc(radius), fill=fill, outline=outline,
                        width=max(1, sc(width)))


def arc(d: ImageDraw.ImageDraw, box, start, end, fill, width=1.0):
    d.arc((sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])), start, end,
          fill=fill, width=max(1, sc(width)))


def star(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill,
         inner: float = 0.42, points: int = 4, rotation: float = -90):
    poly = []
    for i in range(points * 2):
        ang = math.radians(rotation + i * 180 / points)
        rad = r if i % 2 == 0 else r * inner
        poly.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    polygon(d, poly, fill=fill)


def sparkle(d: ImageDraw.ImageDraw, cx, cy, r, fill=GOLD_LIGHT):
    """A four-pointed glint with long vertical rays."""
    polygon(d, [(cx, cy - r), (cx + r * .35, cy - r * .22), (cx + r, cy),
                (cx + r * .35, cy + r * .22), (cx, cy + r),
                (cx - r * .35, cy + r * .22), (cx - r, cy),
                (cx - r * .35, cy - r * .22)], fill=fill)


def crescent(d: ImageDraw.ImageDraw, cx, cy, r, fill=GOLD, opening="right"):
    """A golden crescent made by punching a transparent circle from a disc."""
    ellipse(d, (cx - r, cy - r, cx + r, cy + r), fill=fill)
    if opening == "right":
        ellipse(d, (cx - r * .38, cy - r * .92, cx + r * 1.22, cy + r * .50), fill=TRANSPARENT)
    elif opening == "left":
        ellipse(d, (cx - r * 1.22, cy - r * .92, cx + r * .38, cy + r * .50), fill=TRANSPARENT)
    elif opening == "upper_right":
        ellipse(d, (cx - r * .20, cy - r * 1.30, cx + r * 1.25, cy + r * .25), fill=TRANSPARENT)
    return d


def gradient_polygon(im: Image.Image, points, top, bottom, y0=None, y1=None):
    """Fill a polygon with a vertical RGBA gradient on the supersampled canvas."""
    w, h = im.size
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon(pts(points), fill=255)
    if y0 is None:
        y0 = min(y for _, y in points)
    if y1 is None:
        y1 = max(y for _, y in points)
    ys = np.arange(h, dtype=np.float32) / S
    t = np.clip((ys - y0) / max(1e-6, y1 - y0), 0, 1)
    t = t * t * (3 - 2 * t)
    top_a = np.array(top, dtype=np.float32)
    bot_a = np.array(bottom, dtype=np.float32)
    rows = (top_a[None, :] * (1 - t[:, None]) + bot_a[None, :] * t[:, None])
    grad = np.repeat(rows[:, None, :], w, axis=1).astype(np.uint8)
    im.paste(Image.fromarray(grad, "RGBA"), (0, 0), mask)


def paste_tile(im: Image.Image, tile: Image.Image, x: float, y: float, size: float):
    """Alpha-composite a 64x64 logical tile at (x, y), scaled to size pixels."""
    w = max(1, sc(size))
    tile_small = tile.resize((w, w), Image.Resampling.LANCZOS)
    im.alpha_composite(tile_small, (sc(x), sc(y)))


def draw_arrow(im: Image.Image, d: ImageDraw.ImageDraw, tip=(4.0, 3.0)):
    """The main lacquer-and-gold pointer arrow (points up-left)."""
    ox, oy = tip
    shape = [(ox, oy), (ox, oy + 37.4), (ox + 10.0, oy + 28.8),
             (ox + 17.0, oy + 48.7), (ox + 26.0, oy + 44.3),
             (ox + 18.5, oy + 25.1), (ox + 32.7, oy + 23.9)]
    gradient_polygon(im, shape, rgb("#ffe39a"), RED, oy, oy + 48)
    # Gilding along the lit inner edge and a lacquer-dark lower flank.
    polygon(d, [(ox + 2.1, oy + 5.4), (ox + 2.1, oy + 29.0),
                (ox + 6.6, oy + 24.3), (ox + 5.5, oy + 9.0)], fill=GOLD_LIGHT)
    polygon(d, [(ox + 3.2, oy + 12.2), (ox + 3.2, oy + 22.5),
                (ox + 4.5, oy + 22.5), (ox + 4.5, oy + 12.8)], fill=CREAM)
    polygon(d, [(ox + 17.8, oy + 45.8), (ox + 24.0, oy + 43.4),
                (ox + 18.4, oy + 29.0), (ox + 16.0, oy + 31.4)], fill=WINE)
    polygon(d, [(ox + 21.0, oy + 25.7), (ox + 29.3, oy + 24.9),
                (ox + 22.3, oy + 28.4)], fill=RED_HOT)
    # A tiny gilded four-point star inlaid into the shaft.
    sparkle(d, ox + 9.6, oy + 22.2, 2.65, fill=GOLD_LIGHT)
    return im


def normal_frame(frame: int = 0, total: int = 16) -> Image.Image:
    """Animated 'Normal Select' pointer: lacquer arrow + blinking fox charm."""
    im, d = new_canvas()
    draw_arrow(im, d)
    blink = frame in (12, 13)
    paste_tile(im, chibi_tile(blink=blink), 27.2, 23.3, 36.5)
    # A little drifting glint keeps the idle loop alive without shifting the hotspot.
    phase = frame % 8
    if phase in (0, 1, 2):
        r = [1.25, 1.85, 1.25][phase]
        sparkle(d, 56.6, 28.2, r, fill=GOLD_LIGHT)
    elif phase == 3:
        ellipse(d, (55.9, 27.5, 57.3, 28.9), fill=GOLD_LIGHT)
    return im


def help_frame(frame: int = 0, total: int = 8) -> Image.Image:
    """Animated 'Help Select': a lacquer arrow and a bobbing fox-eared '?' balloon."""
    im, d = new_canvas()
    draw_arrow(im, d)
    bob = [0.0, -0.55, -0.95, -0.55, 0.0, 0.4, 0.65, 0.4][frame % total]
    cx, cy = 48.0, 46.3 + bob
    # Two small fox ears behind a round cream balloon.
    for side in (1, -1):
        def mx(x):
            return cx + side * (x - 48.0)
        polygon(d, [(mx(39.2), cy - 8.6), (mx(40.4), cy - 17.2), (mx(46.0), cy - 11.7)],
                fill=RED_HOT)
        polygon(d, [(mx(41.0), cy - 10.9), (mx(41.3), cy - 14.3), (mx(44.3), cy - 11.8)],
                fill=ROSE)
    ellipse(d, (cx - 13.1, cy - 13.1, cx + 13.1, cy + 13.1), fill=RED_DARK)
    ellipse(d, (cx - 11.4, cy - 11.4, cx + 11.4, cy + 11.4), fill=CREAM)
    # A thin gold inner rim catches the moonlight.
    arc(d, (cx - 10.4, cy - 10.4, cx + 10.4, cy + 10.4), 194, 326, GOLD, 1.05)

    # Hand-built question mark (no font dependency).
    q = [(-3.1, -3.45), (-2.55, -5.0), (-1.15, -6.05), (0.55, -6.35),
         (2.45, -5.95), (3.95, -4.8), (4.5, -3.05), (3.8, -1.2),
         (2.1, 0.25), (0.85, 1.45), (0.55, 2.95)]
    line(d, [(cx + x, cy + y) for x, y in q], RED_DARK, 2.25)
    # Round the ends of the stroke and add the dot.
    for x, y, r in [(cx + q[0][0], cy + q[0][1], 1.125), (cx + q[-1][0], cy + q[-1][1], 1.125)]:
        ellipse(d, (x - r, y - r, x + r, y + r), fill=RED_DARK)
    ellipse(d, (cx + 0.05, cy + 4.4, cx + 3.2, cy + 7.55), fill=RED_DARK)
    # Gilded glint on the rim.
    tw = [0.75, 1.25, 1.75, 1.25, 0.75, 0.45, 0.45, 0.45][frame % total]
    sparkle(d, 59.4, 33.6, tw, fill=GOLD_LIGHT)
    return im


def appstarting_frame(frame: int = 0, total: int = 8) -> Image.Image:
    """Animated 'Working in Background': arrow plus orbiting fox-fire stars."""
    im, d = new_canvas()
    draw_arrow(im, d)
    cx, cy = 49.4, 48.4
    ellipse(d, (cx - 11.9, cy - 11.9, cx + 11.9, cy + 11.9), fill=GOLD_DARK)
    ellipse(d, (cx - 10.8, cy - 10.8, cx + 10.8, cy + 10.8), fill=GOLD)
    ellipse(d, (cx - 9.3, cy - 9.3, cx + 9.3, cy + 9.3), fill=WINE)
    # A little crescent at the centre.
    crescent(d, cx - .2, cy, 4.65, fill=GOLD_LIGHT, opening="upper_right")
    # Rotating comet trail of eight motes.
    base = -math.pi / 2 + frame * 2 * math.pi / total
    for k in range(8):
        ang = base + k * 2 * math.pi / 8
        rr = 7.15
        px, py = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
        rad = [1.85, 1.65, 1.45, 1.25, 1.05, .9, .78, 1.05][k]
        col = [GOLD_LIGHT, GOLD_LIGHT, GOLD_LIGHT, GOLD, RED_HOT,
               RED_HOT, RED, MOON][k]
        ellipse(d, (px - rad, py - rad, px + rad, py + rad), fill=col)
    return im


def _comet_polygon(cx, cy, angle_deg, arc_deg=88.0, radius=19.4,
                   head_w=4.2, steps=14, t0=0.0, t1=1.0, inset=0.0):
    """Outline of a tapered, curling fox-tail comet from angle head to tail."""
    outer, inner = [], []
    for i in range(steps + 1):
        t = t0 + (t1 - t0) * i / steps
        ang = math.radians(angle_deg - arc_deg * t)
        r = radius - 4.0 * t
        w = (head_w * (1 - t) ** .72 + 0.14) - inset
        w = max(w, 0.04)
        ccx, ccy = cx + r * math.cos(ang), cy + r * math.sin(ang)
        outer.append((ccx + w * math.cos(ang), ccy + w * math.sin(ang)))
        inner.append((ccx - w * math.cos(ang), ccy - w * math.sin(ang)))
    return outer + inner[::-1]


def wait_frame(frame: int = 0, total: int = 12) -> Image.Image:
    """Animated 'Busy': three silver fox-tails chase a crimson moon in a ring."""
    im, d = new_canvas()
    cx = cy = 32.0
    # Three identical tails have 120-degree symmetry, so sweep 120 degrees per
    # loop to get twelve distinct, evenly spaced poses.
    base_angle = -90.0 + frame * 120.0 / total
    # Three tapered tails chase one another. Their tips blush crimson.
    for k in range(3):
        a = base_angle + k * 120.0
        body = _comet_polygon(cx, cy, a)
        polygon(d, body, fill=HAIR)
        # Lavender streak along the inner curl.
        inner_streak = _comet_polygon(cx, cy, a, radius=18.55, head_w=1.35,
                                       steps=10, t0=.02, t1=.67)
        polygon(d, inner_streak, fill=HAIR_SHADE)
        # A soft red gradient at the end of each silver tail.
        for j, (ta, tb, col) in enumerate([(.52, .71, ROSE), (.71, .88, RED_HOT),
                                            (.88, 1.0, RED_DARK)]):
            polygon(d, _comet_polygon(cx, cy, a, steps=9, t0=ta, t1=tb), fill=col)
        px = cx + 19.4 * math.cos(math.radians(a))
        py = cy + 19.4 * math.sin(math.radians(a))
        ellipse(d, (px - 4.1, py - 4.1, px + 4.1, py + 4.1), fill=HAIR_LIGHT)
        # Little gilded wisp-core.
        ellipse(d, (px - 1.25, py - 1.25, px + 1.25, py + 1.25), fill=GOLD_LIGHT)
    # A dark lacquer medallion with a bright gold crescent anchors the swirl.
    ellipse(d, (23.0, 23.0, 41.0, 41.0), fill=RED_DARK)
    ellipse(d, (24.1, 24.1, 39.9, 39.9), fill=WINE)
    crescent(d, 31.7, 32.0, 6.3, fill=GOLD_LIGHT, opening="upper_right")
    ellipse(d, (36.7, 29.1, 38.6, 31.0), fill=GOLD)
    # Twinkling stars complete the night-sky feel.
    twinkle = [2.1, 2.7, 2.1, 1.2][frame % 4]
    sparkle(d, 10.0, 10.0, twinkle, fill=MOON)
    sparkle(d, 54.5, 54.0, [1.25, 2.0, 2.5, 1.6][frame % 4], fill=GOLD_LIGHT)
    sparkle(d, 55.0, 8.2, [2.0, 1.2, 0.85, 1.4][frame % 4], fill=ROSE)
    return im


def crosshair_frame() -> Image.Image:
    """Precision Select: a gilded compass reticle with a ruby centre."""
    im, d = new_canvas()
    cx = cy = 32.0
    # Four tapered rays. The gaps at the edge make the aim point unambiguous.
    line(d, [(5.4, cy), (58.6, cy)], GOLD_LIGHT, 2.05)
    line(d, [(cx, 5.4), (cx, 58.6)], GOLD_LIGHT, 2.05)
    for x, y, sx, sy in [(5.4, cy, -1, 0), (58.6, cy, 1, 0), (cx, 5.4, 0, -1), (cx, 58.6, 0, 1)]:
        # Small diamond-like arrow tips on the four cardinal ends.
        if sx:
            polygon(d, [(x, y), (x - sx * 5.3, y - 3.0), (x - sx * 3.5, y),
                        (x - sx * 5.3, y + 3.0)], fill=RED_HOT)
        else:
            polygon(d, [(x, y), (x - 3.0, y - sy * 5.3), (x, y - sy * 3.5),
                        (x + 3.0, y - sy * 5.3)], fill=RED_HOT)
    ellipse(d, (cx - 13.5, cy - 13.5, cx + 13.5, cy + 13.5), outline=GOLD, width=1.85)
    # A thin crimson inner hairline ring adds a jewellery-like finish.
    ellipse(d, (cx - 10.6, cy - 10.6, cx + 10.6, cy + 10.6), outline=RED_HOT, width=0.72)
    # Ruby four-point star at the exact centre.
    star_points = []
    for i in range(16):
        ang = math.radians(-90 + i * 22.5)
        rad = 7.3 if i % 4 == 0 else (3.0 if i % 2 == 0 else 1.5)
        star_points.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    polygon(d, star_points, fill=RED_DARK)
    star(d, cx, cy, 5.45, fill=RED_HOT, inner=.31, points=4)
    ellipse(d, (cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5), fill=GOLD_LIGHT)
    return im


def ibeam_frame() -> Image.Image:
    """Text Select: a lacquered I-beam shaped like a slender moon sceptre."""
    im, d = new_canvas()
    # Shaft
    rounded(d, (29.8, 7.4, 34.2, 56.6), 2.1, fill=RED)
    line(d, [(30.95, 12.5), (30.95, 51.5)], RED_HOT, .8)
    # Gilded end serifs
    rounded(d, (17.8, 5.2, 46.2, 10.7), 2.4, fill=GOLD_DARK)
    rounded(d, (18.6, 6.0, 45.4, 10.0), 1.9, fill=GOLD)
    rounded(d, (17.8, 53.3, 46.2, 58.8), 2.4, fill=GOLD_DARK)
    rounded(d, (18.6, 54.0, 45.4, 58.0), 1.9, fill=GOLD)
    line(d, [(22.0, 6.85), (33.5, 6.85)], GOLD_LIGHT, .55)
    line(d, [(22.0, 54.65), (33.5, 54.65)], GOLD_LIGHT, .55)
    # A small ruby-and-gold moon seal at the crossing point.
    ellipse(d, (27.3, 27.3, 36.7, 36.7), fill=WINE)
    ellipse(d, (28.5, 28.5, 35.5, 35.5), fill=RED_HOT)
    crescent(d, 31.55, 32.05, 2.8, fill=GOLD_LIGHT, opening="upper_right")
    ellipse(d, (33.0, 30.5, 34.15, 31.65), fill=GOLD)
    return im


def nwpen_frame() -> Image.Image:
    """Handwriting: a silver-tipped, lacquer-handled fox-hair calligraphy brush."""
    im, d = new_canvas()
    # Local brush coordinates: u runs from the ink tip (0) to the pommel (70).
    ax, ay = 6.4, 57.7
    ux, uy = 0.704, -0.710
    nx, ny = 0.710, 0.704

    def tp(u, v):
        return (ax + ux * u + nx * v, ay + uy * u + ny * v)

    def ribbon(samples):
        outer = [tp(u, w) for u, w in samples]
        inner = [tp(u, -w) for u, w in samples]
        return outer + inner[::-1]

    # Brush tuft: a full white fox-hair belly tapering to a needle point.
    tuft = [(0.0, .12), (2.2, .8), (5.5, 1.8), (10.0, 3.05), (16.0, 4.05),
            (22.2, 4.45), (26.0, 4.15)]
    polygon(d, ribbon(tuft), fill=HAIR)
    polygon(d, ribbon([(4.0, .7), (7.0, 1.6), (12.0, 2.7), (18.0, 3.0),
                       (22.0, 2.4), (17.0, 2.6), (11.0, 2.0), (6.0, 1.0)]), fill=HAIR_SHADE)
    # Dipped in cinnabar: the very tip blushes from rose to ruby.
    polygon(d, ribbon([(0.0, .12), (1.5, .65), (4.5, 1.5), (8.6, 2.55),
                       (11.2, 2.9), (9.3, 1.8), (6.3, 1.0), (3.4, .4)]), fill=RED_HOT)
    polygon(d, ribbon([(0.0, .12), (1.1, .45), (3.3, .95), (5.4, 1.45),
                       (4.5, .8), (2.4, .3)]), fill=RED_DARK)
    line(d, [tp(5.3, -.9), tp(13.0, -1.8), tp(21.0, -2.15)], HAIR_LIGHT, .55)

    # Gold ferrule and carved lacquer handle.
    polygon(d, ribbon([(25.8, 4.55), (27.4, 4.7), (29.3, 4.25), (32.4, 4.05)]), fill=GOLD_DARK)
    polygon(d, ribbon([(26.8, 4.65), (27.8, 4.7), (29.0, 4.2), (30.6, 4.1)]), fill=GOLD_LIGHT)
    polygon(d, ribbon([(30.4, 3.5), (37.0, 3.25), (49.0, 2.95), (62.0, 2.65), (67.2, 2.5),
                        (67.2, -2.5), (62.0, -2.65), (49.0, -2.95), (37.0, -3.25), (30.4, -3.5)]),
            fill=WINE)
    polygon(d, ribbon([(31.2, 2.4), (42.0, 2.05), (55.0, 1.55), (65.0, 1.25),
                        (65.0, .35), (55.0, .6), (42.0, .95), (31.2, 1.15)]), fill=RED)
    line(d, [tp(34.0, -1.6), tp(46.0, -1.55), tp(60.0, -1.35)], RED_HOT, .65)
    # Gold bands on the handle.
    for u0, u1, wid in [(33.6, 36.8, 3.72), (53.0, 55.2, 3.22), (64.2, 66.6, 2.85)]:
        polygon(d, ribbon([(u0, wid), ((u0 + u1) / 2, wid + .15), (u1, wid),
                           (u1, -wid), ((u0 + u1) / 2, -wid - .15), (u0, -wid)]), fill=GOLD_DARK)
        polygon(d, ribbon([(u0 + .6, wid - .75), ((u0 + u1) / 2, wid - .55), (u1 - .4, wid - .7),
                           (u1 - .4, -wid + .75), ((u0 + u1) / 2, -wid + .55), (u0 + .6, -wid + .7)]),
                fill=GOLD)
    # Rounded gilded pommel.
    px, py = tp(67.6, 0)
    ellipse(d, (px - 3.25, py - 3.25, px + 3.25, py + 3.25), fill=GOLD_DARK)
    ellipse(d, (px - 2.55, py - 2.55, px + 2.55, py + 2.55), fill=GOLD)
    ellipse(d, (px - 1.75, py - 2.05, px + .25, py - .05), fill=GOLD_LIGHT)
    # A tiny red tassel bead near the ferrule.
    bx, by = tp(31.5, 6.0)
    line(d, [(bx, by), tp(33.0, 8.4)], GOLD_DARK, .85)
    ellipse(d, (bx - 1.7, by - .3, bx + 1.7, by + 3.0), fill=RED_HOT)
    polygon(d, [tp(31.3, 8.5), tp(34.7, 8.2), tp(33.0, 12.0)], fill=RED)
    return im


def no_frame() -> Image.Image:
    """Unavailable: a forbidden lacquer seal framed by white fox ears."""
    im, d = new_canvas()
    cx, cy = 32.0, 35.0
    # White ears behind the disc, with the same black tips as the fox.
    polygon(d, [(11.0, 24.4), (10.0, 5.9), (14.8, 3.8), (26.7, 14.8), (24.0, 25.5)], fill=HAIR)
    polygon(d, [(53.0, 24.4), (54.0, 5.9), (49.2, 3.8), (37.3, 14.8), (40.0, 25.5)], fill=HAIR)
    polygon(d, [(11.3, 9.9), (14.8, 3.8), (18.5, 7.2), (17.2, 12.6), (13.5, 13.5)], fill=HAIR_TIP)
    polygon(d, [(52.7, 9.9), (49.2, 3.8), (45.5, 7.2), (46.8, 12.6), (50.5, 13.5)], fill=HAIR_TIP)
    polygon(d, [(12.6, 15.1), (14.6, 8.3), (21.6, 14.6), (19.2, 19.4)], fill=RED_HOT)
    polygon(d, [(51.4, 15.1), (49.4, 8.3), (42.4, 14.6), (44.8, 19.4)], fill=RED_HOT)
    # Prohibition seal: ruby ring, deep-plum field, diagonal bar.
    ellipse(d, (cx - 20.2, cy - 20.2, cx + 20.2, cy + 20.2), fill=RED)
    ellipse(d, (cx - 18.8, cy - 18.8, cx + 18.8, cy + 18.8), fill=RED_HOT)
    ellipse(d, (cx - 15.9, cy - 15.9, cx + 15.9, cy + 15.9), fill=INK_SOFT)
    # A gold crescent glimmers behind the slash.
    crescent(d, cx - 1.0, cy - .2, 8.8, fill=GOLD, opening="upper_right")
    ellipse(d, (cx + 3.8, cy - 7.0, cx + 7.4, cy - 3.4), fill=GOLD_LIGHT)
    # Diagonal bar across the field.
    vx, vy = math.sqrt(.5), math.sqrt(.5)
    L, w = 14.5, 3.4
    slash = [(cx - vx * L - vy * w, cy - vy * L + vx * w),
             (cx + vx * L - vy * w, cy + vy * L + vx * w),
             (cx + vx * L + vy * w, cy + vy * L - vx * w),
             (cx - vx * L + vy * w, cy - vy * L - vx * w)]
    polygon(d, slash, fill=RED_HOT)
    # Gold rim glints.
    arc(d, (cx - 17.4, cy - 17.4, cx + 17.4, cy + 17.4), 192, 244, GOLD_LIGHT, 1.2)
    arc(d, (cx - 17.4, cy - 17.4, cx + 17.4, cy + 17.4), 294, 316, GOLD_LIGHT, .75)
    return im


def _double_arrow_tile(angle: float = 0.0, with_gem: bool = True) -> Image.Image:
    """A gilded double-headed resize arrow, rotated around the centre."""
    im, d = new_canvas()
    shape = [(4.7, 32.0), (15.7, 19.8), (15.7, 27.9), (48.3, 27.9),
             (48.3, 19.8), (59.3, 32.0), (48.3, 44.2), (48.3, 36.1),
             (15.7, 36.1), (15.7, 44.2)]
    gradient_polygon(im, shape, GOLD_LIGHT, GOLD, 20.0, 44.2)
    # Cream bevels along the pointed heads.
    polygon(d, [(6.1, 31.6), (15.7, 20.7), (15.7, 23.0), (8.2, 31.7)], fill=HAIR_LIGHT)
    polygon(d, [(6.1, 32.4), (15.7, 43.3), (15.7, 41.0), (8.2, 32.3)], fill=GOLD_DARK)
    polygon(d, [(57.9, 31.6), (48.3, 20.7), (48.3, 23.0), (55.8, 31.7)], fill=HAIR_LIGHT)
    polygon(d, [(57.9, 32.4), (48.3, 43.3), (48.3, 41.0), (55.8, 32.3)], fill=GOLD_DARK)
    # Lacquer-red shaft connecting the gilded heads.
    polygon(d, [(17.0, 29.0), (47.0, 29.0), (47.0, 35.0), (17.0, 35.0)], fill=RED_DARK)
    polygon(d, [(17.6, 29.25), (46.4, 29.25), (46.4, 30.45), (17.6, 30.45)], fill=RED_HOT)
    if with_gem:
        # Ruby-and-gold centre boss.
        ellipse(d, (26.9, 26.9, 37.1, 37.1), fill=WINE)
        ellipse(d, (28.0, 28.0, 36.0, 36.0), fill=GOLD)
        ellipse(d, (29.1, 29.1, 34.9, 34.9), fill=RED_HOT)
        ellipse(d, (30.3, 29.8, 32.5, 32.0), fill=GOLD_LIGHT)
    if angle:
        im = im.rotate(angle, resample=Image.Resampling.BICUBIC,
                       center=(32.0 * S, 32.0 * S))
    return im


def resize_frame(angle: float) -> Image.Image:
    return _double_arrow_tile(angle, with_gem=True)


def sizeall_frame() -> Image.Image:
    """Move: four gilded arrowheads around a ruby compass boss."""
    im, d = new_canvas()
    a = _double_arrow_tile(0, with_gem=False)
    b = _double_arrow_tile(90, with_gem=False)
    im = Image.alpha_composite(a, b)
    d = ImageDraw.Draw(im)
    # A round compass medallion fills the centre of the crossing arrows.
    ellipse(d, (19.3, 19.3, 44.7, 44.7), fill=WINE)
    ellipse(d, (20.4, 20.4, 43.6, 43.6), fill=GOLD_DARK)
    ellipse(d, (21.7, 21.7, 42.3, 42.3), fill=RED_DARK)
    ellipse(d, (23.1, 23.1, 40.9, 40.9), fill=WINE)
    ellipse(d, (25.5, 25.5, 38.5, 38.5), outline=GOLD, width=1.05)
    ellipse(d, (27.5, 27.5, 36.5, 36.5), fill=RED_HOT)
    crescent(d, 31.6, 32.0, 3.55, fill=GOLD_LIGHT, opening="upper_right")
    ellipse(d, (33.3, 29.9, 34.8, 31.4), fill=GOLD_LIGHT)
    return im


def uparrow_frame() -> Image.Image:
    """Alternate Select: a single gilded lacquer arrow pointing straight up."""
    im, d = new_canvas()
    shape = [(32.0, 4.6), (54.4, 27.2), (42.6, 27.2), (42.6, 56.5),
             (21.4, 56.5), (21.4, 27.2), (9.6, 27.2)]
    gradient_polygon(im, shape, GOLD_LIGHT, RED, 4.6, 56.5)
    polygon(d, [(32.0, 7.4), (14.2, 25.9), (22.2, 25.9), (26.0, 30.0),
                (26.0, 53.8), (30.4, 53.8), (30.4, 26.6), (32.0, 25.0)], fill=GOLD_LIGHT)
    polygon(d, [(36.0, 28.8), (42.6, 27.2), (42.6, 56.5), (37.0, 56.5)], fill=RED_DARK)
    polygon(d, [(25.0, 29.3), (22.0, 29.3), (22.0, 53.8), (25.0, 53.8)], fill=ROSE)
    # Little crescent and star, the marks of the moon fox.
    crescent(d, 32.2, 41.8, 6.4, fill=GOLD_DARK, opening="upper_right")
    crescent(d, 32.0, 41.5, 5.8, fill=GOLD_LIGHT, opening="upper_right")
    ellipse(d, (36.2, 39.3, 38.7, 41.8), fill=GOLD_LIGHT)
    return im


def _paw_base() -> Image.Image:
    """A white fox-paw glove pointing upward with a red-and-gold cuff."""
    im, d = new_canvas()
    # Palm.
    rounded(d, (20.4, 28.0, 50.2, 55.2), 12.0, fill=HAIR)
    ellipse(d, (25.0, 42.0, 49.1, 54.8), fill=HAIR_SHADE)
    ellipse(d, (23.2, 33.6, 43.2, 51.2), fill=HAIR)
    # Thumb at the left.
    ellipse(d, (15.3, 32.0, 27.8, 45.7), fill=HAIR_LIGHT, outline=HAIR_DEEP, width=.8)
    # Three curled fingers along the right edge.
    rounded(d, (43.0, 32.8, 53.2, 45.6), 4.95, fill=HAIR_SHADE, outline=HAIR_DEEP, width=.72)
    rounded(d, (38.2, 28.0, 49.4, 41.2), 5.4, fill=HAIR, outline=HAIR_DEEP, width=.72)
    rounded(d, (32.8, 23.4, 44.3, 37.4), 5.45, fill=HAIR_LIGHT, outline=HAIR_DEEP, width=.72)
    # The raised pointing finger.
    rounded(d, (21.3, 5.2, 33.3, 39.2), 5.8, fill=HAIR_LIGHT, outline=HAIR_DEEP, width=.75)
    line(d, [(23.7, 11.0), (23.7, 33.0)], CREAM, 1.15)
    line(d, [(31.3, 10.5), (31.3, 35.0)], HAIR_SHADE, .8)
    # A gold crescent embroidered on the back of the glove.
    crescent(d, 31.4, 41.7, 4.45, fill=GOLD_DARK, opening="upper_right")
    crescent(d, 31.2, 41.5, 4.0, fill=GOLD_LIGHT, opening="upper_right")
    ellipse(d, (34.75, 38.85, 36.45, 40.55), fill=GOLD_LIGHT)
    # Red cuff, gilded edges.
    rounded(d, (21.3, 50.4, 51.7, 60.0), 4.0, fill=GOLD_DARK)
    rounded(d, (22.2, 51.2, 50.8, 59.2), 3.4, fill=RED)
    rounded(d, (23.8, 52.4, 49.1, 55.4), 1.4, fill=RED_HOT)
    arc(d, (24.5, 53.2, 47.0, 60.2), 20, 160, GOLD_LIGHT, .8)
    # A tiny gold clasp on the cuff.
    crescent(d, 36.2, 56.15, 2.15, fill=GOLD_LIGHT, opening="upper_right")
    return im


def hand_frame(frame: int = 0, total: int = 8) -> Image.Image:
    """Animated 'Link Select': a soft white paw glove with a pulsing charm."""
    im = _paw_base()
    d = ImageDraw.Draw(im)
    # Keep the glow inside the glove silhouette so it twinkles without adding a halo.
    tw = [1.15, 1.75, 2.35, 1.9, 1.2, .65, .55, .75][frame % total]
    if tw > .6:
        sparkle(d, 36.0, 39.4, tw, fill=GOLD_LIGHT)
    return im


def pin_frame() -> Image.Image:
    """Location Select: a lacquer-red fox-eared map pin with a moon seal."""
    im, d = new_canvas()
    cx = 32.0
    # Fox ears rising behind the head of the pin.
    polygon(d, [(11.3, 20.0), (11.6, 4.6), (16.0, 3.0), (29.0, 13.0), (25.3, 24.7)], fill=HAIR)
    polygon(d, [(52.7, 20.0), (52.4, 4.6), (48.0, 3.0), (35.0, 13.0), (38.7, 24.7)], fill=HAIR)
    polygon(d, [(12.9, 8.9), (16.0, 3.0), (19.4, 6.5), (17.8, 11.6), (14.6, 12.6)], fill=HAIR_TIP)
    polygon(d, [(51.1, 8.9), (48.0, 3.0), (44.6, 6.5), (46.2, 11.6), (49.4, 12.6)], fill=HAIR_TIP)
    polygon(d, [(14.3, 15.0), (15.7, 8.5), (23.0, 14.2), (20.4, 19.6), (15.3, 19.8)], fill=RED_HOT)
    polygon(d, [(49.7, 15.0), (48.3, 8.5), (41.0, 14.2), (43.6, 19.6), (48.7, 19.8)], fill=RED_HOT)
    # Teardrop pin: round jaw above, sharp point at the bottom.
    ellipse(d, (12.2, 7.0, 51.8, 46.6), fill=RED_DARK)
    polygon(d, [(20.7, 36.2), (32.0, 61.2), (43.3, 36.2)], fill=RED_DARK)
    ellipse(d, (13.2, 8.0, 50.8, 45.6), fill=RED)
    polygon(d, [(22.5, 36.8), (32.0, 59.2), (29.0, 40.0)], fill=RED_HOT)
    # Soft highlight along the upper-left edge.
    arc(d, (15.7, 10.6, 48.2, 43.2), 186, 283, ROSE, 1.35)
    # Dark wine moon seal, then a bright crescent and a small garnet star.
    ellipse(d, (19.6, 14.4, 44.4, 39.2), fill=WINE)
    ellipse(d, (20.8, 15.6, 43.2, 38.0), outline=GOLD, width=1.2)
    crescent(d, 31.1, 26.5, 7.2, fill=GOLD_LIGHT, opening="upper_right")
    star(d, 36.65, 23.9, 3.65, fill=GOLD_LIGHT, inner=.33, points=4, rotation=-90)
    ellipse(d, (34.6, 14.2, 41.2, 18.4), fill=RED_HOT)
    return im


def person_frame() -> Image.Image:
    """Person Select: the fox spirit in an ornate moon-and-lacquer cameo."""
    im, d = new_canvas()
    cx = cy = 32.0
    ellipse(d, (1.9, 1.9, 62.1, 62.1), fill=WINE)
    ellipse(d, (2.9, 2.9, 61.1, 61.1), fill=GOLD_DARK)
    ellipse(d, (4.3, 4.3, 59.7, 59.7), fill=WINE)
    ellipse(d, (5.6, 5.6, 58.4, 58.4), fill=RED_DARK)
    ellipse(d, (6.5, 6.5, 57.5, 57.5), fill=WINE)
    # A few subtle golden rays in the background disc.
    for ang in range(0, 360, 30):
        a = math.radians(ang + 15)
        p1 = (cx + 23.0 * math.cos(a), cy + 23.0 * math.sin(a))
        p2 = (cx + 27.5 * math.cos(a), cy + 27.5 * math.sin(a))
        line(d, [p1, p2], GOLD_DARK, .72)
    paste_tile(im, chibi_tile(), 1.4, 1.4, 61.2)
    # Two tiny gold bells on the rim.
    for px, py in [(13.8, 51.4), (50.2, 51.4)]:
        ellipse(d, (px - 1.8, py - 1.8, px + 1.8, py + 1.8), fill=GOLD_DARK)
        ellipse(d, (px - 1.25, py - 1.4, px + 1.25, py + 1.0), fill=GOLD_LIGHT)
    return im


# ---------------------------------------------------------------------------
# Chibi Hsin / Xinyuehu head
# ---------------------------------------------------------------------------

def _mirror_x(points, axis=32):
    return [(2 * axis - x, y) for x, y in points]


def chibi_tile(expression: str = "normal", blink: bool = False) -> Image.Image:
    """Return a 256 x 256 RGBA chibi head on transparency (un-outlined)."""
    im, d = new_canvas()

    # Long, fluffy back hair: a soft silver bell around the face.
    ellipse(d, (9.2, 18.5, 54.8, 60.0), fill=HAIR_SHADE)
    polygon(d, [(14.0, 34.0), (9.0, 44.5), (7.4, 54.5), (10.0, 59.2),
                (15.5, 55.2), (19.8, 47.0), (21.4, 37.5)], fill=HAIR_SHADE)
    polygon(d, [(50.0, 34.0), (55.0, 44.5), (56.6, 54.5), (54.0, 59.2),
                (48.5, 55.2), (44.2, 47.0), (42.6, 37.5)], fill=HAIR_SHADE)
    # A few pale back locks for depth.
    polygon(d, [(11.0, 40.5), (8.3, 51.0), (11.6, 56.0), (13.5, 51.2),
                (15.0, 42.5)], fill=HAIR_DEEP)
    polygon(d, [(53.0, 40.5), (55.7, 51.0), (52.4, 56.0), (50.5, 51.2),
                (49.0, 42.5)], fill=HAIR_DEEP)

    # Big fox ears with dark, almost-black tips.
    for side in (1, -1):
        def m(p):
            return p if side == 1 else _mirror_x(p)
        ear = m([(9.0, 24.5), (11.0, 8.0), (15.2, 4.4), (28.0, 15.2), (24.0, 27.3)])
        polygon(d, ear, fill=HAIR)
        tip = m([(12.6, 9.0), (15.2, 4.4), (18.2, 7.1), (18.8, 11.3),
                 (16.5, 14.8), (13.5, 13.2)])
        polygon(d, tip, fill=HAIR_TIP)
        inner = m([(13.2, 18.7), (15.0, 10.7), (23.2, 17.1), (21.2, 22.8)])
        polygon(d, inner, fill=RED)
        inner_light = m([(15.0, 18.9), (15.8, 13.4), (20.9, 17.8), (19.6, 21.0)])
        polygon(d, inner_light, fill=ROSE)
        # A touch of fluff and a tiny gold bell at the ear root.
        for ox, oy, r in [(17.4, 23.6, 1.2), (19.0, 24.4, 1.0), (21.0, 23.8, .8)]:
            x, y = m([(ox, oy)])[0]
            ellipse(d, (x - r, y - r, x + r, y + r), fill=GOLD_LIGHT)
        bx, by = m([(23.0, 24.4)])[0]
        ellipse(d, (bx - 2.1, by - 2.1, bx + 2.1, by + 2.1), fill=GOLD_DARK)
        ellipse(d, (bx - 1.6, by - 1.8, bx + 1.7, by + 1.5), fill=GOLD)
        ellipse(d, (bx - .7, by - 1.1, bx + .4, by - .1), fill=GOLD_LIGHT)

    # Face.
    ellipse(d, (16.2, 20.2, 47.8, 53.4), fill=SKIN)
    # Soft cheek warmth and a shaded chin.
    ellipse(d, (18.4, 41.6, 26.8, 45.9), fill=BLUSH)
    ellipse(d, (37.2, 41.6, 45.6, 45.9), fill=BLUSH)
    ellipse(d, (26.5, 47.6, 37.5, 53.0), fill=SKIN_SHADE)
    ellipse(d, (25.0, 46.2, 39.0, 51.8), fill=SKIN)

    # Eyes: large crimson jewels, or closed lids for the blink frames.
    for side in (1, -1):
        def m(p):
            return p if side == 1 else _mirror_x(p)
        def mb(box):
            return box if side == 1 else (64 - box[2], box[1], 64 - box[0], box[3])
        if blink:
            lid = m([(20.2, 37.4), (22.2, 39.2), (24.8, 39.7), (27.9, 37.8)])
            line(d, lid, INK, 1.45)
            line(d, m([(19.1, 36.3), (21.4, 38.5)]), INK, 1.0)
        else:
            # whites of the eye
            ellipse(d, mb((20.0, 33.0, 28.9, 42.3)), fill=CREAM)
            # iris, hot lower crescent, pupil and two highlights
            ellipse(d, mb((21.4, 34.2, 27.7, 42.0)), fill=WINE)
            polygon(d, m([(22.0, 38.0), (27.1, 38.0), (26.5, 40.9),
                          (24.5, 41.8), (22.8, 40.5)]), fill=RED_HOT)
            ellipse(d, mb((23.45, 35.2, 25.55, 41.0)), fill=INK)
            ellipse(d, mb((22.1, 35.0, 24.05, 36.95)), fill=HAIR_LIGHT)
            ellipse(d, mb((25.5, 37.5, 26.6, 38.55)), fill=GOLD_LIGHT)
            # bold upper lash that sweeps into a little wing
            lash = m([(19.2, 36.6), (20.8, 34.2), (23.2, 32.4), (25.8, 32.0),
                      (28.4, 33.3), (30.0, 36.1), (28.2, 35.2), (25.8, 33.9),
                      (23.4, 34.1), (21.3, 35.6), (20.2, 37.4)])
            polygon(d, lash, fill=INK)
            polygon(d, m([(19.1, 36.6), (18.3, 34.8), (21.0, 35.1),
                          (22.5, 32.5), (21.0, 36.7)]), fill=INK)
            # ruby eye shadow and lower lash glint
            polygon(d, m([(19.0, 37.2), (20.5, 39.8), (19.9, 40.1),
                          (18.5, 37.6)]), fill=RED)
            line(d, m([(24.8, 42.3), (27.3, 41.2)]), WINE, .55)
            # tiny eyebrow peeking below the fringe
            line(d, m([(21.4, 29.6), (25.5, 28.7)]), HAIR_DEEP, .65)

    # Nose and a small, gently smiling mouth with one tiny fang.
    ellipse(d, (31.25, 42.6, 32.75, 43.55), fill=SKIN_SHADE)
    line(d, [(29.2, 45.2), (30.8, 46.4), (32.0, 45.8)], INK_SOFT, .82)
    line(d, [(32.0, 45.8), (33.3, 46.5), (35.0, 45.0)], INK_SOFT, .82)
    polygon(d, [(33.8, 46.1), (35.1, 45.0), (34.5, 46.9)], fill=CREAM)

    # Front silver fringe. Two sweeping wings meet at the centre part.
    left_bang = [(32.0, 14.8), (24.0, 14.8), (17.0, 18.9), (13.8, 25.4),
                 (12.7, 33.8), (15.1, 38.2), (18.1, 33.3), (20.0, 29.9),
                 (24.7, 28.6), (26.5, 23.7), (30.1, 19.2), (32.0, 18.0)]
    right_bang = _mirror_x(left_bang)
    polygon(d, left_bang, fill=HAIR)
    polygon(d, right_bang, fill=HAIR)

    # Shaded inner strands and bright crest highlights.
    left_shade = [(30.8, 16.4), (22.6, 17.2), (17.2, 22.4), (15.0, 29.5),
                  (16.2, 33.4), (18.7, 29.0), (21.5, 24.4), (26.4, 21.7), (30.4, 18.3)]
    polygon(d, left_shade, fill=HAIR_SHADE)
    polygon(d, _mirror_x(left_shade), fill=HAIR_SHADE)
    left_glint = [(29.4, 16.3), (23.0, 16.7), (18.7, 20.4), (16.1, 26.8),
                  (17.3, 25.5), (21.5, 20.3), (27.4, 17.8)]
    polygon(d, left_glint, fill=HAIR_LIGHT)
    polygon(d, _mirror_x(left_glint), fill=HAIR_LIGHT)

    # Centre wisp and two long side locks framing the cheeks.
    polygon(d, [(32.0, 15.0), (34.9, 19.6), (34.2, 23.2), (32.3, 27.0),
                (30.4, 23.7), (30.1, 19.4)], fill=HAIR)
    polygon(d, [(32.1, 17.1), (33.0, 20.1), (32.4, 23.6), (31.9, 20.4)], fill=HAIR_SHADE)
    left_lock = [(15.5, 24.2), (13.1, 30.4), (11.8, 39.1), (12.1, 47.3),
                 (13.6, 54.9), (16.2, 57.0), (18.3, 55.5), (17.8, 49.0),
                 (18.9, 41.1), (20.9, 33.0), (21.5, 27.4)]
    right_lock = _mirror_x(left_lock)
    polygon(d, left_lock, fill=HAIR)
    polygon(d, right_lock, fill=HAIR)
    polygon(d, [(15.2, 31.0), (13.3, 41.0), (14.6, 52.0), (15.9, 54.9),
                (15.7, 47.1), (16.2, 39.2), (18.1, 32.5)], fill=HAIR_SHADE)
    polygon(d, _mirror_x([(15.2, 31.0), (13.3, 41.0), (14.6, 52.0), (15.9, 54.9),
                           (15.7, 47.1), (16.2, 39.2), (18.1, 32.5)]), fill=HAIR_SHADE)
    polygon(d, [(13.8, 51.8), (14.5, 56.5), (16.2, 57.0), (17.5, 54.4),
                (16.3, 52.1)], fill=HAIR_LIGHT)
    polygon(d, _mirror_x([(13.8, 51.8), (14.5, 56.5), (16.2, 57.0), (17.5, 54.4),
                           (16.3, 52.1)]), fill=HAIR_LIGHT)

    # Crimson forehead flame (a stylised four-point diamond).
    polygon(d, [(32.0, 23.4), (33.2, 25.2), (34.6, 27.5), (33.1, 30.3),
                (32.0, 31.7), (30.9, 30.3), (29.4, 27.5), (30.8, 25.2)], fill=RED_DARK)
    polygon(d, [(32.0, 24.9), (33.0, 26.3), (33.8, 27.7), (32.8, 29.8),
                (32.0, 30.8), (31.2, 29.8), (30.2, 27.7), (31.0, 26.3)], fill=RED_HOT)
    polygon(d, [(32.0, 26.5), (32.75, 27.7), (32.0, 29.45), (31.25, 27.7)], fill=GOLD_LIGHT)

    # Golden crescent hairpin and a little red tassel.
    # Place the crescent on the right fringe using a mask so its opening
    # shows the hair underneath cleanly.
    pin_cx, pin_cy, pin_r = 42.3, 18.6, 4.05
    overlay = Image.new("RGBA", im.size, TRANSPARENT)
    od = ImageDraw.Draw(overlay)
    ellipse(od, (pin_cx - pin_r - .7, pin_cy - pin_r - .7,
                 pin_cx + pin_r + .7, pin_cy + pin_r + .7), fill=GOLD_DARK)
    ellipse(od, (pin_cx - pin_r, pin_cy - pin_r, pin_cx + pin_r, pin_cy + pin_r), fill=GOLD_LIGHT)
    # Carve a circular opening toward the upper-right for a true crescent.
    ellipse(od, (pin_cx - pin_r * .28, pin_cy - pin_r * 1.27,
                 pin_cx + pin_r * 1.18, pin_cy + pin_r * .19), fill=TRANSPARENT)
    ellipse(od, (pin_cx + .1, pin_cy + .6, pin_cx + 1.7, pin_cy + 2.2), fill=RED_HOT)
    im = Image.alpha_composite(im, overlay)
    d = ImageDraw.Draw(im)
    # A small red bead and tassel hanging from the ornament.
    ellipse(d, (44.4, 23.7, 47.2, 26.5), fill=RED_DARK)
    ellipse(d, (44.9, 23.9, 46.6, 25.5), fill=RED_HOT)
    line(d, [(45.8, 26.0), (46.4, 30.4), (47.3, 33.0)], GOLD_DARK, .9)
    line(d, [(45.8, 26.0), (46.2, 30.8), (46.8, 33.0)], GOLD, .55)
    polygon(d, [(46.2, 32.2), (48.1, 31.6), (47.4, 34.3)], fill=RED_HOT)

    return im


def downsample(im: Image.Image) -> Image.Image:
    return im.resize((SIZE, SIZE), Image.Resampling.LANCZOS)


def with_outline(raw: Image.Image, dark_width: int = 1, halo_width: int = 1) -> Image.Image:
    """Add a deep-plum keyline and warm moonlit halo around the silhouette."""
    if raw.size != (SIZE, SIZE):
        raw = downsample(raw)
    alpha = raw.getchannel("A")
    binary = alpha.point(lambda v: 255 if v >= 24 else 0)
    # Dark keyline: one logical pixel outside the antialiased edge.
    dark_mask = binary.filter(ImageFilter.MaxFilter(3 if dark_width == 1 else 5))
    # Cream halo: one further pixel.
    halo_mask = dark_mask.filter(ImageFilter.MaxFilter(3 if halo_width == 1 else 5))
    dark_layer = Image.new("RGBA", (SIZE, SIZE), r"#261629")
    dark_layer.putalpha(dark_mask)
    halo_layer = Image.new("RGBA", (SIZE, SIZE), rgb("#fff8f0"))
    halo_layer.putalpha(halo_mask)
    out = Image.alpha_composite(halo_layer, dark_layer)
    return Image.alpha_composite(out, raw)


def test_preview(path: str | Path):
    raw = chibi_tile()
    pic = with_outline(raw)
    # Upscale for comfortable inspection.
    bg = Image.new("RGBA", (640, 700), rgb("#2a1b35"))
    pic_big = pic.resize((512, 512), Image.Resampling.NEAREST)
    bg.alpha_composite(pic_big, (64, 58))
    bg.convert("RGB").save(path)


if __name__ == "__main__":
    import sys
    test_preview(sys.argv[1] if len(sys.argv) > 1 else "preview/test_chibi.png")
