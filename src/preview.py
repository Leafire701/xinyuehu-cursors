"""Generate the README preview sheet and an animated GIF showcase."""
from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import art
import build
import roles

ROOT = Path(__file__).resolve().parent.parent
PREVIEW = ROOT / "preview"
FONT_DIR = Path(r"C:\Windows\Fonts")


def font(name: str, size: int):
    candidates = [FONT_DIR / name, FONT_DIR / "msyh.ttc", FONT_DIR / "segoeui.ttf"]
    for p in candidates:
        try:
            return ImageFont.truetype(str(p), size)
        except OSError:
            continue
    return ImageFont.load_default()


def vertical_gradient(w: int, h: int, top, bottom) -> Image.Image:
    top_rgb, bottom_rgb = top, bottom
    strip = Image.new("RGB", (1, h))
    pix = strip.load()
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(a + (b - a) * t) for a, b in zip(top_rgb, bottom_rgb))
        pix[0, y] = c
    im = strip.resize((w, h)).convert("RGBA")
    # A soft lunar glow behind the header.
    arr = __import__("numpy").array(im).astype("float32")
    yy, xx = __import__("numpy").mgrid[0:h, 0:w]
    glow = __import__("numpy").exp(-(((xx - w * .86) / 460) ** 2 + ((yy + 70) / 320) ** 2))
    arr[:, :, 0] = __import__("numpy").clip(arr[:, :, 0] + glow * 35, 0, 255)
    arr[:, :, 1] = __import__("numpy").clip(arr[:, :, 1] + glow * 15, 0, 255)
    arr[:, :, 2] = __import__("numpy").clip(arr[:, :, 2] + glow * 15, 0, 255)
    return Image.fromarray(arr.astype("uint8"), "RGBA")


def centered(draw: ImageDraw.ImageDraw, xy, text, fnt, fill):
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((xy[0] - tw / 2 - bbox[0], xy[1] - bbox[1]), text, font=fnt, fill=fill)
    return tw, th


def rounded_panel(base: Image.Image, box, radius, fill, outline=None, width=1, shadow=True):
    x0, y0, x1, y1 = box
    if shadow:
        sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.rounded_rectangle((x0, y0 + 6, x1, y1 + 8), radius=radius, fill=(8, 3, 16, 130))
        base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)
    base.alpha_composite(layer)


def make_sheet() -> Image.Image:
    W, H = 1800, 1575
    bg = vertical_gradient(W, H, (26, 14, 39), (44, 20, 45))
    d = ImageDraw.Draw(bg, "RGBA")
    rng = random.Random(4126080075)
    # Quiet star field.
    for _ in range(150):
        x, y = rng.randint(20, W - 20), rng.randint(20, H - 70)
        # Keep the title area calmer.
        if 80 < x < 1150 and 20 < y < 190 and rng.random() < .75:
            continue
        r = rng.choice([.6, .8, 1.0, 1.2, 1.6])
        alpha = rng.randint(40, 115)
        col = rng.choice([(255, 231, 178), (250, 201, 211), (215, 204, 238)])
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (alpha,))
    for x, y, size in [(1235, 78, 9), (1420, 152, 6), (1695, 162, 7), (105, 88, 5),
                       (1708, 32, 4), (1300, 208, 4), (840, 46, 4)]:
        col = (255, 226, 165, 115)
        pts = []
        for i in range(8):
            a = math.radians(-90 + i * 45)
            rr = size if i % 2 == 0 else size * .24
            pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
        d.polygon(pts, fill=col)

    # Giant translucent crescent in the upper right.
    moon = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(moon)
    mx, my, mr = 1650, 56, 95
    md.ellipse((mx - mr, my - mr, mx + mr, my + mr), fill=(246, 195, 116, 80))
    md.ellipse((mx - mr * .22, my - mr * 1.03, mx + mr * 1.18, my + mr * .37), fill=(0, 0, 0, 0))
    # A few tiny stars along the inner curve.
    md.ellipse((mx + 28, my + 42, mx + 37, my + 51), fill=(255, 231, 169, 130))
    bg.alpha_composite(moon)

    # Header mascot.
    mascot = art.with_outline(art.chibi_tile()).resize((152, 152), Image.Resampling.LANCZOS)
    bg.alpha_composite(mascot, (70, 29))

    f_small = font("segoeuib.ttf", 18)
    f_title = font("msyhbd.ttc", 67)
    f_sub = font("msyh.ttc", 24)
    d.text((245, 31), "XINYUEHU CURSORS   ·   v1.0.0   ·   OPEN SOURCE FAN PROJECT", font=f_small, fill=(242, 190, 115, 255))
    d.text((245, 59), "心月狐鼠标指针", font=f_title, fill=(255, 242, 216, 255))
    d.text((250, 155), "鸣潮同人  ·  17 种 Windows 指针  ·  原创像素绘制  ·  5 个动态角色", font=f_sub, fill=(213, 190, 223, 255))
    d.text((1230, 135), "赤月照夜  银尾逐星", font=font("msyh.ttc", 21), fill=(231, 174, 136, 155))

    # Card grid: 5 / 5 / 4 / 3, centred like a descending moon fan.
    gap_x, gap_y = 21, 17
    cw, ch = 314, 306
    left = (W - (5 * cw + 4 * gap_x)) // 2
    row_counts = [5, 5, 4, 3]
    f_zh = font("msyhbd.ttc", 25)
    f_en = font("segoeuib.ttf", 13)
    f_meta = font("msyh.ttc", 12)
    idx = 0
    for r, count in enumerate(row_counts):
        y = 220 + r * (ch + gap_y)
        row_w = count * cw + (count - 1) * gap_x
        x0 = (W - row_w) // 2
        for c in range(count):
            role = roles.ROLES[idx]
            idx += 1
            x = x0 + c * (cw + gap_x)
            box = (x, y, x + cw, y + ch)
            animated = role.animated
            fill = (42, 23, 52, 244) if not animated else (46, 24, 49, 247)
            outline = (96, 54, 83, 255) if not animated else (142, 90, 63, 255)
            rounded_panel(bg, box, 23, fill, outline, 1, shadow=True)
            # Pick an expressive frame for the still.
            frame_no = 2 if role.registry == "Hand" else 0
            frame = art.with_outline(role.draw(frame_no))
            frame = frame.resize((192, 192), Image.Resampling.NEAREST)
            bg.alpha_composite(frame, (x + (cw - 192) // 2, y + 7))
            centered(d, (x + cw / 2, y + 208), role.zh, f_zh, (252, 239, 226, 255))
            centered(d, (x + cw / 2, y + 246), role.en, f_en, (171, 147, 185, 255))
            if animated:
                meta = f"动态  ·  {role.frames} 帧  ·  ANI"
                mcol = (245, 196, 116, 255)
            else:
                meta = "静态  ·  CUR"
                mcol = (155, 122, 175, 255)
            centered(d, (x + cw / 2, y + 271), meta, f_meta, mcol)
            # A small bit of jewellery: a tiny gold diamond above the label divider.
            d.ellipse((x + cw / 2 - 1.5, y + 200, x + cw / 2 + 1.5, y + 203),
                      fill=(242, 186, 89, 190 if animated else 100))

    f_foot = font("msyh.ttc", 14)
    centered(d, (W / 2, H - 48),
             "非官方同人作品 · 不包含官方美术素材 · 角色「心月狐」版权归库洛游戏《鸣潮》所有 · 代码 MIT / 原创像素素材 CC BY-NC-SA 4.0",
             f_foot, (154, 127, 164, 255))
    return bg.convert("RGB")


def make_hero_gif() -> list[Image.Image]:
    W, H = 960, 560
    base = vertical_gradient(W, H, (27, 14, 39), (48, 21, 43)).convert("RGBA")
    d = ImageDraw.Draw(base, "RGBA")
    rng = random.Random(7)
    for _ in range(55):
        x, y = rng.randint(10, W - 10), rng.randint(10, H - 10)
        r = rng.choice([.6, .8, 1.0, 1.25])
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 225, 180, rng.randint(35, 90)))
    # Left showcase panel.
    rounded_panel(base, (52, 42, 568, 518), 34, (38, 20, 48, 235), (121, 73, 83, 255), 1, True)
    # Right text block.
    f_tag = font("segoeuib.ttf", 16)
    f_big = font("msyhbd.ttc", 61)
    f_mid = font("msyh.ttc", 27)
    f_body = font("msyh.ttc", 19)
    d.text((625, 94), "XINYUEHU CURSORS", font=f_tag, fill=(242, 186, 106, 255))
    d.text((620, 130), "心月狐", font=f_big, fill=(255, 239, 211, 255))
    d.text((624, 222), "正常选择", font=f_mid, fill=(245, 195, 157, 255))
    d.text((625, 265), "Normal Select", font=font("segoeuib.ttf", 19), fill=(172, 147, 185, 255))
    d.line((625, 302, 894, 302), fill=(112, 67, 86, 255), width=1)
    d.text((625, 318), "银发眨眼  ·  星芒轻闪", font=f_body, fill=(219, 197, 226, 255))
    d.text((625, 349), "16 帧  /  116 ms  /  Windows ANI", font=f_body, fill=(219, 197, 226, 255))
    # Chips
    y = 391
    x = 624
    for label in ["开源同人", "原创像素", "免安装软件"]:
        tw = d.textbbox((0, 0), label, font=f_body)[2]
        w = tw + 25
        if x + w > 908:
            break
        d.rounded_rectangle((x, y, x + w, y + 34), radius=17, fill=(88, 37, 61, 255), outline=(141, 89, 77, 255))
        d.text((x + 12, y + 4), label, font=f_body, fill=(255, 220, 198, 255))
        x += w + 8
    d.text((624, 449), "wuthering waves fan cursor theme", font=font("georgiai.ttf", 18), fill=(151, 126, 171, 255))
    d.text((624, 493), "v1.0.0  ·  MIT + CC BY-NC-SA 4.0", font=font("segoeui.ttf", 15), fill=(151, 126, 171, 230))

    role = roles.ROLES[0]
    frames = []
    for i in range(role.frames):
        cur = art.with_outline(role.draw(i)).resize((384, 384), Image.Resampling.NEAREST)
        fr = base.copy()
        # subtle glow underneath in the panel
        panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fd = ImageDraw.Draw(panel)
        fd.ellipse((174, 127, 446, 399), fill=(245, 189, 111, 22))
        fr.alpha_composite(panel.filter(ImageFilter.GaussianBlur(36)))
        fr.alpha_composite(cur, (112, 84))
        # little scene labels inside showcase
        fd = ImageDraw.Draw(fr, "RGBA")
        fd.text((82, 462), "Hover, click, blink.", font=font("georgiai.ttf", 17), fill=(151, 126, 171, 210))
        frames.append(fr.convert("RGB"))
    return frames


def main():
    PREVIEW.mkdir(parents=True, exist_ok=True)
    sheet = make_sheet()
    sheet.save(PREVIEW / "all.png", optimize=True)
    print("saved", PREVIEW / "all.png", sheet.size)
    frames = make_hero_gif()
    frames[0].save(PREVIEW / "xinyuehu.gif", save_all=True, append_images=frames[1:],
                   duration=round(7 * 1000 / 60), loop=0, optimize=True, disposal=2)
    print("saved", PREVIEW / "xinyuehu.gif", len(frames), "frames")


if __name__ == "__main__":
    main()
