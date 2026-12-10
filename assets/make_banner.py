"""Render assets/banner.png for the profile README.

Run: python3 assets/make_banner.py   (needs Pillow; macOS for Helvetica Neue)
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent / "banner.png"
S = 2  # supersample
W, H = 1600 * S, 520 * S

FONT = "/System/Library/Fonts/HelveticaNeue.ttc"
BOLD, MEDIUM, REGULAR = 1, 10, 0
FG = (242, 245, 251)
MUTED = (147, 160, 184)
CYAN = (43, 200, 255)
BLUE = (47, 107, 255)
BRAND = (61, 123, 255)
INDIGO = (75, 75, 255)


def font(size, face):
    return ImageFont.truetype(FONT, size * S, index=face)


def lerp(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def gradient(w, h, stops, horizontal=True):
    n = w if horizontal else h
    line = Image.new("RGB", (n, 1) if horizontal else (1, n))
    px = line.load()
    for i in range(n):
        t = i / max(n - 1, 1)
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if t0 <= t <= t1:
                c = lerp(c0, c1, (t - t0) / (t1 - t0))
                break
        px[(i, 0) if horizontal else (0, i)] = c
    return line.resize((w, h))


def glow(canvas, cx, cy, r, color, alpha):
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse((cx - r, cy - r, cx + r, cy + r), fill=color + (alpha,))
    canvas.alpha_composite(layer.filter(ImageFilter.GaussianBlur(r * 0.55)))


def gradient_text(canvas, xy, text, fnt, stops):
    d = ImageDraw.Draw(canvas)
    l, t, r, b = d.textbbox((0, 0), text, font=fnt)
    mask = Image.new("L", (r, b), 0)
    ImageDraw.Draw(mask).text((0, 0), text, font=fnt, fill=255)
    g = gradient(r, b, stops).convert("RGBA")
    g.putalpha(mask)
    canvas.alpha_composite(g, xy)
    return r


def spaced(d, xy, text, fnt, fill, spacing):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=fnt, fill=fill)
        x += d.textlength(ch, font=fnt) + spacing


def main():
    img = gradient(W, H, [(0, (16, 22, 40)), (1, (8, 11, 22))], horizontal=False).convert("RGBA")
    glow(img, int(W * 0.08), int(H * 0.10), 420 * S, CYAN, 70)
    glow(img, int(W * 0.50), int(H * -0.05), 520 * S, BLUE, 90)
    glow(img, int(W * 0.92), int(H * 0.30), 460 * S, INDIGO, 95)

    # Faint dot grid for texture.
    dots = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    step = 34 * S
    for y in range(step // 2, H, step):
        for x in range(step // 2, W, step):
            dd.ellipse((x - S, y - S, x + S, y + S), fill=(255, 255, 255, 14))
    img.alpha_composite(dots)

    # Big "flow" mark on the right: dot + three fading arcs, like the app icons.
    mark = Image.new("RGBA", img.size, (0, 0, 0, 0))
    md = ImageDraw.Draw(mark)
    import math

    cx, cy = int(W * 0.79), H // 2 - 10 * S
    md.ellipse((cx - 28 * S, cy - 28 * S, cx + 28 * S, cy + 28 * S), fill=FG + (240,))
    lw = 24 * S
    for r, a in ((78, 230), (138, 170), (198, 110)):
        r *= S
        md.arc((cx - r, cy - r, cx + r, cy + r), -52, 52, fill=FG + (a,), width=lw)
        for ang in (-52, 52):  # round caps
            ex = cx + (r - lw / 2) * math.cos(math.radians(ang))
            ey = cy + (r - lw / 2) * math.sin(math.radians(ang))
            md.ellipse((ex - lw / 2, ey - lw / 2, ex + lw / 2, ey + lw / 2), fill=FG + (a,))
    halo = mark.filter(ImageFilter.GaussianBlur(28 * S))
    tint = Image.new("RGBA", img.size, CYAN + (0,))
    tint.putalpha(halo.getchannel("A").point(lambda v: v * 0.8))
    img.alpha_composite(tint)
    img.alpha_composite(mark)

    d = ImageDraw.Draw(img)
    x = 110 * S
    spaced(d, (x, 120 * S), "HEY THERE, I'M", font(24, BOLD), CYAN, 6 * S)

    name_f = font(118, BOLD)
    d.text((x, 160 * S), "PsyCho ", font=name_f, fill=FG)
    nx = x + int(d.textlength("PsyCho ", font=name_f))
    gradient_text(img, (nx, 160 * S), "Dev", name_f, [(0, CYAN), (1, BRAND)])

    d = ImageDraw.Draw(img)
    d.text((x, 312 * S), "I build fast, native, privacy-first apps.", font=font(36, REGULAR), fill=MUTED)

    # Tech chips.
    chips = Image.new("RGBA", img.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(chips)
    chip_f = font(22, MEDIUM)
    cxp, cyp, chh = x, 386 * S, 46 * S
    labels = []
    for t in ("Rust", "Kotlin", "TypeScript", "Tauri", "React"):
        cw = int(d.textlength(t, font=chip_f) + 40 * S)
        cd.rounded_rectangle((cxp, cyp, cxp + cw, cyp + chh), chh // 2, fill=(255, 255, 255, 16), outline=BRAND + (150,), width=2 * S)
        labels.append((cxp + cw / 2, cyp + chh / 2, t))
        cxp += cw + 14 * S
    img.alpha_composite(chips)
    d = ImageDraw.Draw(img)
    for lx, ly, t in labels:
        d.text((lx, ly), t, font=chip_f, fill=FG, anchor="mm")

    # Bottom-right signature.
    d.text((W - 80 * S, H - 56 * S), "Founder of NexauraCore  ·  Sri Lanka", font=font(22, MEDIUM), fill=MUTED, anchor="rm")

    # Rounded corners with transparent outside so it sits nicely on GitHub.
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W - 1, H - 1), 36 * S, fill=255)
    img.putalpha(mask)
    img.resize((W // S, H // S), Image.LANCZOS).save(OUT, optimize=True)
    print(f"wrote {OUT.name}")


if __name__ == "__main__":
    main()
