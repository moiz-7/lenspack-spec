#!/usr/bin/env python3
#
# Copyright (c) 2026 Bubble Labs.
# Licensed under the Apache License, Version 2.0. See LICENSE-TOOLING.md.
#
"""Generates the starter catalogue in packs/: every PNG drawn here in code, every cube computed.

    python3 tools/gen_catalogue.py          # rewrite packs/ for the looks below (needs Pillow)
    python3 tools/build_index.py            # then rebuild dist/ and index.json

Nothing in these packs is traced, sampled or derived from anyone else's art or LUTs, and nothing
depicts a trademarked character: crowns, sparkles, glasses, a halo, a moustache, blush and
confetti are drawn from circles, polygons and gradients below, and the grades are small
original formulas. The packs are dedicated to the public domain (CC0-1.0) except where a look
says otherwise.

The six `@lens/…` face looks are also built into the Lens app (Resources/BundledLooks.bundle),
so the face catalogue is never empty on a fresh install and first run never needs the network;
the app's copies are these folders, byte for byte.

Thumbnails: face looks are drawn on a grey studio head (stickers placed by anchor, triggers shown
fired, face paint mapped onto the face, a blurred backdrop for background blur); colour and film
looks on a small landscape with a low sun, water, foliage, sand and a person in red, with the
grade and the effect nodes applied. Every random choice is seeded, so a rerun is byte-identical.

Pillow is a dependency of this generator only. The validator, the CLI and CI need nothing.
"""
import json
import math
import os
import shutil
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))
sys.path.insert(0, ROOT)
from lenspack import reference as ref  # noqa: E402

PACKS = os.path.join(ROOT, "packs")
SS = 4  # supersampling for every drawing


# ---------------------------------------------------------------------------------------------
# Drawing helpers


def canvas(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def finish(img, w, h):
    return img.resize((w, h), Image.LANCZOS)


def vertical_gradient(w, h, top, bottom):
    g = Image.new("RGBA", (w, h))
    px = g.load()
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(round(top[i] + (bottom[i] - top[i]) * t)) for i in range(4))
        for x in range(w):
            px[x, y] = c
    return g


def fill_with(shape_mask, fill):
    """`fill` (an RGBA image) where `shape_mask` (L) is set."""
    out = Image.new("RGBA", fill.size, (0, 0, 0, 0))
    out.paste(fill, (0, 0), shape_mask)
    return out


def glow(img, radius, strength=1.0):
    blurred = img.filter(ImageFilter.GaussianBlur(radius))
    if strength != 1.0:
        a = blurred.getchannel("A").point(lambda v: min(255, int(v * strength)))
        blurred.putalpha(a)
    return Image.alpha_composite(blurred, img)


# ---------------------------------------------------------------------------------------------
# The art


def crown():
    w, h = 640, 320
    W, H = w * SS, h * SS
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    base, top = H * 0.86, H * 0.18
    pts = [(W * 0.08, base), (W * 0.08, H * 0.42), (W * 0.27, H * 0.58), (W * 0.5, top),
           (W * 0.73, H * 0.58), (W * 0.92, H * 0.42), (W * 0.92, base)]
    d.polygon(pts, fill=255)
    for (x, y) in [(W * 0.08, H * 0.40), (W * 0.5, top - H * 0.02), (W * 0.92, H * 0.40)]:
        r = H * 0.075
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    gold = vertical_gradient(W, H, (255, 226, 140, 255), (196, 132, 40, 255))
    art = fill_with(mask, gold)
    d2 = ImageDraw.Draw(art)
    # A band and three gems.
    d2.rectangle([W * 0.08, H * 0.72, W * 0.92, H * 0.86], fill=(176, 112, 30, 255))
    for i, x in enumerate((0.3, 0.5, 0.7)):
        r = H * 0.045
        cx, cy = W * x, H * 0.79
        colour = [(214, 64, 86, 255), (60, 140, 200, 255), (214, 64, 86, 255)][i]
        d2.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)
        d2.ellipse([cx - r * 0.35, cy - r * 0.55, cx + r * 0.05, cy - r * 0.15], fill=(255, 255, 255, 170))
    # A thin highlight down the left of each spire.
    d2.line([(W * 0.12, H * 0.66), (W * 0.27, H * 0.62)], fill=(255, 245, 210, 200), width=SS * 3)
    d2.line([(W * 0.46, H * 0.30), (W * 0.5, H * 0.22)], fill=(255, 245, 210, 200), width=SS * 3)
    return finish(glow(art, SS * 6, 0.35), w, h)


def sparkle(scale=1.0, turn=0.0):
    w = h = 256
    W, H = w * SS, h * SS
    art = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(art)
    cx, cy = W / 2, H / 2
    pts = []
    for k in range(16):
        ang = turn + k * math.pi / 8
        rad = (W * 0.42 if k % 4 == 0 else W * 0.16 if k % 2 == 0 else W * 0.08) * scale
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, fill=(255, 250, 225, 255))
    r = W * 0.05 * scale
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255))
    for (dx, dy, rr) in [(0.28, -0.22, 0.025), (-0.3, 0.25, 0.02), (0.22, 0.3, 0.015)]:
        x, y, q = cx + W * dx * scale, cy + H * dy * scale, W * rr
        d.ellipse([x - q, y - q, x + q, y + q], fill=(255, 236, 190, 230))
    return finish(glow(art, SS * 8, 0.8), w, h)


def shades():
    w, h = 768, 256
    W, H = w * SS, h * SS
    art = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lens = vertical_gradient(W, H, (40, 70, 80, 235), (110, 70, 60, 215))
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    r = H * 0.40
    centres = [(W * 0.27, H * 0.52), (W * 0.73, H * 0.52)]
    for (x, y) in centres:
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    art = fill_with(mask, lens)
    d2 = ImageDraw.Draw(art)
    rim = (214, 170, 92, 255)
    for (x, y) in centres:
        d2.ellipse([x - r, y - r, x + r, y + r], outline=rim, width=SS * 7)
        # A soft reflection across the top-left of each lens.
        d2.arc([x - r * 0.75, y - r * 0.75, x + r * 0.75, y + r * 0.75], 200, 250,
               fill=(255, 255, 255, 120), width=SS * 6)
    d2.arc([W * 0.42, H * 0.30, W * 0.58, H * 0.60], 200, 340, fill=rim, width=SS * 7)
    d2.line([(W * 0.27 - r, H * 0.45), (W * 0.02, H * 0.38)], fill=rim, width=SS * 7)
    d2.line([(W * 0.73 + r, H * 0.45), (W * 0.98, H * 0.38)], fill=rim, width=SS * 7)
    return finish(art, w, h)


def halo():
    w, h = 768, 256
    W, H = w * SS, h * SS
    art = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(art)
    box = [W * 0.1, H * 0.22, W * 0.9, H * 0.8]
    d.ellipse(box, outline=(255, 226, 170, 255), width=SS * 26)
    inner = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(inner).ellipse([b + (SS * 9 if i < 2 else -SS * 9) for i, b in enumerate(box)],
                                  outline=(255, 252, 238, 255), width=SS * 8)
    art = Image.alpha_composite(art, inner)
    return finish(glow(glow(art, SS * 10, 1.0), SS * 26, 0.9), w, h)


def moustache():
    """Two brush strokes: a circle swept along a curve that sweeps up into a curl, thinning as it
    goes."""
    w, h = 512, 192
    W, H = w * SS, h * SS
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    for side in (-1, 1):
        for k in range(301):
            t = k / 300
            x = 0.5 + side * (0.015 + 0.44 * t)
            y = 0.42 + 0.16 * math.sin(math.pi * min(1.0, t * 1.25)) - 0.32 * max(0.0, t - 0.7) ** 1.5 * 3
            r = (0.17 * (1 - t) ** 0.9 + 0.012) * H
            cx, cy = W * x, H * y
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    paper = vertical_gradient(W, H, (86, 58, 40, 255), (44, 28, 20, 255))
    return finish(fill_with(mask.filter(ImageFilter.GaussianBlur(SS * 0.75)), paper), w, h)


def blush():
    w, h = 256, 192
    W, H = w * SS, h * SS
    art = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(art).ellipse([W * 0.15, H * 0.2, W * 0.85, H * 0.8], fill=(232, 120, 132, 200))
    return finish(art.filter(ImageFilter.GaussianBlur(SS * 22)), w, h)


def confetti(frame):
    w = h = 512
    W, H = w * SS, h * SS
    art = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(art)
    colours = [(242, 92, 84, 255), (247, 192, 66, 255), (88, 178, 154, 255), (96, 140, 222, 255), (230, 230, 240, 255)]
    spread = 0.12 + 0.11 * frame
    for k in range(28):
        ang = k * 2.39996 + frame * 0.15
        dist = spread * (0.45 + 0.55 * ((k * 37) % 11) / 10)
        x, y = W * (0.5 + dist * math.cos(ang)), H * (0.5 + dist * math.sin(ang) + 0.02 * frame * frame)
        s = W * 0.018
        rot = ang * 2 + frame
        quad = [(x + s * math.cos(rot + q * math.pi / 2) * (1.8 if q % 2 else 0.8),
                 y + s * math.sin(rot + q * math.pi / 2) * (1.8 if q % 2 else 0.8)) for q in range(4)]
        d.polygon(quad, fill=colours[k % len(colours)])
    return finish(art, w, h)


# --- Launch catalogue art: the revision-2 face looks ------------------------------------------


def heart_path(cx, cy, size, steps=240):
    """The classic parametric heart, `size` across, point down, centred on (cx, cy)."""
    pts = []
    for k in range(steps):
        t = 2 * math.pi * k / steps
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * size / 34, cy - (y + 2.5) * size / 34))
    return pts


def heart_shades():
    """Heart-shaped sunglasses: rose-tinted lenses you can just see through, a glossy rim."""
    w, h = 768, 320
    W, H = w * SS, h * SS
    size = H * 0.98
    centres = [(W * 0.265, H * 0.5), (W * 0.735, H * 0.5)]
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    for (x, y) in centres:
        d.polygon(heart_path(x, y, size), fill=255)
    lens = vertical_gradient(W, H, (255, 132, 182, 200), (214, 58, 128, 225))
    art = fill_with(mask, lens)
    d2 = ImageDraw.Draw(art)
    rim = (255, 214, 230, 255)
    gloss = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dg = ImageDraw.Draw(gloss)
    for (x, y) in centres:
        path = heart_path(x, y, size)
        d2.line(path + path[:1], fill=rim, width=SS * 7, joint="curve")
        # A soft gloss across the upper lobe of each lens, laid over the tint (not cut into it).
        dg.ellipse([x - size * 0.36, y - size * 0.40, x - size * 0.14, y - size * 0.31], fill=(255, 255, 255, 140))
        dg.ellipse([x + size * 0.15, y - size * 0.38, x + size * 0.22, y - size * 0.33], fill=(255, 255, 255, 110))
    art = Image.alpha_composite(art, gloss)
    d2 = ImageDraw.Draw(art)
    # The bridge and the temples.
    d2.arc([W * 0.44, H * 0.22, W * 0.56, H * 0.52], 200, 340, fill=rim, width=SS * 7)
    d2.line([(W * 0.265 - size * 0.46, H * 0.32), (W * 0.005, H * 0.26)], fill=rim, width=SS * 7)
    d2.line([(W * 0.735 + size * 0.46, H * 0.32), (W * 0.995, H * 0.26)], fill=rim, width=SS * 7)
    return finish(art, w, h)


def wing(d, root, length, angle, roundness, fill):
    """One butterfly wing: an egg shape from `root`, `length` long, pointing along `angle`."""
    pts = []
    for k in range(64):
        t = 2 * math.pi * k / 64
        u = (1 - math.cos(t)) / 2                             # 0 at the root, 1 at the tip
        v = math.sin(t) * roundness * (0.35 + 0.65 * u)       # fuller at the tip than the root
        px, py = u * length, v * length
        pts.append((root[0] + px * math.cos(angle) - py * math.sin(angle),
                    root[1] + px * math.sin(angle) + py * math.cos(angle)))
    d.polygon(pts, fill=fill)


def butterfly(inner, outer, flap=1.0, size=256):
    """A pastel butterfly seen from the front. `flap` (0–1] narrows the wings, as they beat."""
    W = size * SS
    cx = cy = W / 2
    art = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    for side in (-1, 1):
        layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        # Upper and lower wing in the outer colour, each with a flush of the inner colour.
        for (length, ang, rnd) in ((W * 0.44, -0.62, 0.62), (W * 0.30, 0.72, 0.68)):
            a = ang if side > 0 else math.pi - ang
            wing(d, (cx, cy), length, a, rnd, outer)
            wing(d, (cx, cy), length * 0.68, a, rnd * 0.9, inner)
        for (dist, ang, r) in ((0.36, -0.55, 0.022), (0.30, -0.70, 0.014), (0.24, 0.80, 0.016)):
            a = ang if side > 0 else math.pi - ang
            x, y = cx + W * dist * math.cos(a), cy + W * dist * math.sin(a)
            d.ellipse([x - W * r, y - W * r, x + W * r, y + W * r], fill=(255, 255, 255, 230))
        if flap < 1:
            # The beat: squeeze the wing towards the body, as a wing turning edge-on does.
            half = layer.crop((0, 0, int(cx), W) if side < 0 else (int(cx), 0, W, W))
            nw = max(1, int(half.width * flap))
            half = half.resize((nw, W), Image.LANCZOS)
            layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
            layer.paste(half, (int(cx) - nw, 0) if side < 0 else (int(cx), 0))
        art = Image.alpha_composite(art, layer)
    d = ImageDraw.Draw(art)
    body = (74, 52, 70, 255)
    d.ellipse([cx - W * 0.022, cy - W * 0.17, cx + W * 0.022, cy + W * 0.16], fill=body)
    for side in (-1, 1):
        x, y = cx + side * W * 0.10, cy - W * 0.33
        d.line([(cx, cy - W * 0.15), (cx + side * W * 0.07, cy - W * 0.29), (x, y)], fill=body, width=SS * 3,
               joint="curve")
        d.ellipse([x - SS * 5, y - SS * 5, x + SS * 5, y + SS * 5], fill=body)
    return finish(glow(art, SS * 5, 0.45), size, size)


PASTELS = [((255, 214, 236, 255), (236, 128, 186, 255)),   # pink
           ((222, 214, 255, 255), (150, 128, 232, 255)),   # lilac
           ((206, 240, 255, 255), (96, 170, 236, 255)),    # sky
           ((214, 250, 232, 255), (92, 196, 160, 255)),    # mint
           ((255, 244, 206, 255), (240, 186, 90, 255))]    # butter


def butterfly_arc(frame):
    """Seven butterflies on an arc round the top of the head, each beating at its own phase."""
    w, h = 768, 448
    art = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    spots = [(-0.96, 0.62, 0), (-0.78, 0.86, 1), (-0.45, 1.0, 2), (0.0, 1.08, 3), (0.44, 1.0, 0), (0.78, 0.84, 4),
             (0.96, 0.60, 1)]
    for i, (sx, sy, c) in enumerate(spots):
        flap = 1.0 - 0.45 * abs(math.sin(((frame + i * 1.7) % 4) * math.pi / 4))
        s = 150 + 20 * ((i * 5) % 3)
        b = butterfly(*PASTELS[c], flap=flap, size=s).rotate(-sx * 32, resample=Image.BICUBIC)
        x = int(w / 2 + sx * w * 0.38 - s / 2)
        y = int(h * 0.92 - sy * h * 0.66 - s / 2)
        art.alpha_composite(b, (max(0, min(w - s, x)), max(0, min(h - s, y))))
    return art


def petal_shape(cx, cy, length, width, angle, steps=40, round_tip=False):
    """A leaf (pointed at both ends) or, with `round_tip`, a petal: narrow at (cx, cy), full at
    the tip. Either runs outward from (cx, cy) along `angle`."""
    pts = []
    for k in range(steps):
        t = 2 * math.pi * k / steps
        u = (1 - math.cos(t)) / 2
        taper = (0.3 + 0.7 * u) if round_tip else (1 - abs(math.cos(t)) ** 3)
        u, v = u * length, math.sin(t) * width * taper / 2
        pts.append((cx + u * math.cos(angle) - v * math.sin(angle), cy + u * math.sin(angle) + v * math.cos(angle)))
    return pts


def flower(d, cx, cy, r, petals, colour, centre, turn=0.0):
    for k in range(petals):
        a = turn + 2 * math.pi * k / petals
        d.polygon(petal_shape(cx, cy, r, r * 0.95, a, round_tip=True), fill=colour)
    for k in range(petals):  # a paler vein down each petal
        a = turn + 2 * math.pi * k / petals
        light = tuple(min(255, c + 34) for c in colour[:3]) + (255,)
        d.polygon(petal_shape(cx, cy, r * 0.75, r * 0.3, a, round_tip=True), fill=light)
    d.ellipse([cx - r * 0.3, cy - r * 0.3, cx + r * 0.3, cy + r * 0.3], fill=centre)
    d.ellipse([cx - r * 0.12, cy - r * 0.2, cx + r * 0.02, cy - r * 0.08], fill=(255, 255, 255, 110))


FLOWER_PALETTES = {
    "rose": [((246, 150, 176, 255), (250, 214, 120, 255)), ((255, 236, 240, 255), (240, 190, 90, 255))],
    "daisy": [((255, 255, 250, 255), (250, 196, 60, 255)), ((255, 226, 120, 255), (200, 120, 50, 255))],
    "lavender": [((186, 160, 236, 255), (255, 236, 180, 255)), ((236, 226, 255, 255), (220, 170, 230, 255))],
    "sunset": [((255, 150, 90, 255), (120, 70, 40, 255)), ((255, 206, 120, 255), (190, 90, 60, 255))],
}


def flower_crown(palette, leaf=(108, 170, 104, 255)):
    """A band of flowers and leaves, curving over the hairline."""
    w, h = 768, 288
    W, H = w * SS, h * SS
    art = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(art)
    colours = FLOWER_PALETTES[palette]

    def arc(x):
        u = (x - 0.5) / 0.46
        return W * x, H * 0.66 - H * 0.22 * (1 - u * u)
    for k in range(16):  # leaves first, pointing along the band
        x = 0.06 + 0.88 * k / 15
        cx, cy = arc(x)
        tangent = math.atan2(arc(x + 0.01)[1] - cy, W * 0.01)
        a = tangent + (0.7 if k % 2 else -0.7) + (math.pi if k % 4 >= 2 else 0)
        d.polygon(petal_shape(cx, cy, H * 0.3, H * 0.14, a), fill=leaf)
    for k in range(9):
        x = 0.09 + 0.82 * k / 8
        cx, cy = arc(x)
        big = k % 2 == 0
        petal, centre = colours[0] if big else colours[1]
        flower(d, cx, cy, H * (0.25 if big else 0.17), 6 if big else 5, petal, centre, turn=k * 0.7)
    # A soft shadow under the band lifts it off the hair.
    shade = Image.new("RGBA", (W, H), (40, 28, 30, 0))
    shade.putalpha(art.getchannel("A").filter(ImageFilter.GaussianBlur(SS * 6)).point(lambda v: v * 0.45))
    under = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    under.paste(shade, (0, SS * 6))
    art = Image.alpha_composite(under, art)
    # Keep only the rows the band uses (the overlay is placed by its centre, so this sets where
    # the band sits; the offsets in the look allow for it).
    top, bottom = art.getbbox()[1], art.getbbox()[3]
    return finish(art.crop((0, top - SS * 4, W, bottom + SS * 4)), w, (bottom - top + SS * 8) // SS)


def heart_burst(frame, frames=6):
    """Hearts that leave the mouth and float up and out, fading as they go."""
    w = h = 512
    W, H = w * SS, h * SS
    art = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    t = (frame + 1) / frames
    reds = [(248, 72, 120), (255, 120, 160), (236, 52, 96), (255, 168, 198), (255, 96, 140)]
    for k in range(9):
        ang = -math.pi / 2 + (k - 4) * 0.26
        dist = (0.06 + 0.40 * t) * (0.75 + 0.25 * ((k * 7) % 5) / 4)
        x, y = W * 0.5 + W * dist * math.cos(ang), H * 0.86 + H * dist * math.sin(ang) * 1.5
        s = W * (0.06 + 0.07 * t) * (0.8 + 0.4 * ((k * 3) % 4) / 3)
        alpha = int(255 * (1 - 0.3 * max(0.0, t - 0.6) / 0.4))
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(layer)
        dl.polygon(heart_path(x, y, s), fill=reds[k % len(reds)] + (255,))
        light = tuple(min(255, c + 70) for c in reds[k % len(reds)]) + (255,)
        dl.ellipse([x - s * 0.30, y - s * 0.32, x - s * 0.12, y - s * 0.20], fill=light)
        layer.putalpha(layer.getchannel("A").point(lambda v, a=alpha: v * a // 255))
        art = Image.alpha_composite(art, layer.rotate((k - 4) * 6, resample=Image.BICUBIC, center=(x, y)))
    return finish(art, w, h)


def wink_twinkle():
    """Two small pink-white sparkles, one at each outer eye corner."""
    w, h = 768, 256
    art = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    s = sparkle(1.0, 0.2).resize((150, 150), Image.LANCZOS)
    tint = Image.new("RGBA", s.size, (255, 196, 226, 0))
    tint.putalpha(s.getchannel("A"))
    s = Image.blend(s, tint, 0.35)
    art.alpha_composite(s, (8, 30))
    art.alpha_composite(s.resize((110, 110), Image.LANCZOS), (w - 128, 18))
    return art


# Face paint is drawn in the ARKit face mesh's UV space: a frontal unwrap of the face with the
# forehead at the top (v = 0) and the chin at the bottom. These are where the paints below put
# things; a device check confirms them against the real mesh (build notes).
UV_EYES_V, UV_EYE_U = 0.35, (0.30, 0.70)


def freckle_paint():
    """Sun freckles in face-mesh UV space: across the nose bridge and the tops of the cheeks."""
    import random
    n = 1024
    W = n * SS
    art = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(art)
    rng = random.Random(11)
    placed = 0
    while placed < 170:
        u, v = rng.uniform(0.18, 0.82), rng.uniform(0.36, 0.66)
        # Densest on the bridge of the nose and the upper cheeks; never in the eyes.
        bridge = math.exp(-((u - 0.5) / 0.07) ** 2 - ((v - 0.47) / 0.07) ** 2)
        cheeks = max(math.exp(-((u - c) / 0.11) ** 2 - ((v - 0.50) / 0.06) ** 2) for c in (0.31, 0.69))
        eyes = min(((u - c) / 0.10) ** 2 + ((v - UV_EYES_V) / 0.06) ** 2 for c in UV_EYE_U)
        if eyes < 1 or rng.random() > 0.9 * max(bridge, cheeks):
            continue
        r = W * rng.uniform(0.0028, 0.0062)
        x, y = W * u, W * v
        d.ellipse([x - r, y - r * 0.85, x + r, y + r * 0.85], fill=(150, 86, 58, rng.randint(110, 210)))
        placed += 1
    return finish(art.filter(ImageFilter.GaussianBlur(SS * 1.1)), n, n)


def stardust_paint(frame):
    """Iridescent glitter in face-mesh UV space, swept along both cheekbones; it twinkles."""
    import random
    n = 960
    W = n * SS
    art = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(art)
    rng = random.Random(5)
    hues = [(255, 196, 236), (214, 196, 255), (180, 236, 255), (255, 236, 186), (255, 255, 255)]

    def crescent(side, t):
        # Under each eye, curving up towards the temple.
        return 0.5 + side * (0.12 + 0.24 * t), UV_EYES_V + 0.08 + 0.05 * math.sin(math.pi * t) - 0.08 * t * t
    for k in range(420):
        side, t = (-1 if k % 2 else 1), rng.random()
        u, v = crescent(side, t)
        v += rng.gauss(0, 0.018 * (1 - 0.5 * t))
        r = W * rng.uniform(0.0015, 0.0045)
        a = rng.randint(150, 255) if (k + frame * 7) % 3 == 0 else rng.randint(70, 150)
        d.ellipse([W * u - r, W * v - r, W * u + r, W * v + r], fill=hues[k % len(hues)] + (a,))
    out = glow(art, SS * 3, 0.9)
    star = sparkle(1.0, 0.0)
    for k in range(6):  # a few four-point stars that move along the crescent frame to frame
        u, v = crescent(-1 if k % 2 else 1, (k * 0.37 + frame * 0.29) % 1.0)
        s = star.resize((int(W * 0.07),) * 2, Image.LANCZOS)
        out.alpha_composite(s, (int(W * u - s.width / 2), int(W * v - s.height / 2)))
    return finish(out, n, n)


def bunny_ears():
    """Two soft bunny ears, the right one bent over at the tip."""
    w, h = 512, 448
    W, H = w * SS, h * SS
    art = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(art)
    for side, lean, bend in ((-1, -0.22, 0.0), (1, 0.16, 0.75)):
        cx, base = W * (0.5 + side * 0.17), H * 0.98

        def ear(scale):
            pts = []
            for k in range(96):
                t = 2 * math.pi * k / 96
                x, y = math.sin(t) * W * 0.105 * scale, -(1 - math.cos(t)) / 2 * H * 0.86 * scale
                y += H * 0.05 * (1 - scale)
                # Lean the whole ear, then fold everything above 55 % of its height over.
                x, y = x * math.cos(lean) - y * math.sin(lean), x * math.sin(lean) + y * math.cos(lean)
                fy = -H * 0.86 * 0.55
                if bend and y < fy:
                    # A gradual bend: the further above the fold, the further it turns.
                    a = bend * min(1.0, (fy - y) / (H * 0.86 * 0.45))
                    px = fy * -math.sin(lean)
                    dx, dy = x - px, y - fy
                    x, y = px + dx * math.cos(a) - dy * math.sin(a), fy + dx * math.sin(a) + dy * math.cos(a)
                pts.append((cx + x, base + y))
            return pts
        d.polygon(ear(1.0), fill=(250, 246, 244, 255))
        d.polygon(ear(0.66), fill=(255, 184, 202, 255))
    # A soft grey rim inside the silhouette, so white ears read on a white wall.
    alpha = art.getchannel("A")
    inner = alpha.filter(ImageFilter.GaussianBlur(SS * 5))
    rim = Image.new("RGBA", (W, H), (196, 180, 186, 0))
    rim.putalpha(ImageChops.multiply(ImageChops.subtract(alpha, inner).point(lambda v: min(255, v * 3)), alpha))
    return finish(Image.alpha_composite(art, rim), w, h)


def paper_crown():
    """A tissue-paper party crown: five zig-zag points, a folded band, confetti dots."""
    w, h = 640, 300
    W, H = w * SS, h * SS
    pts = [(W * 0.04, H * 0.92)]
    for k in range(5):
        x0 = W * (0.04 + 0.184 * k)
        pts += [(x0, H * 0.34), (x0 + W * 0.092, H * 0.08), (x0 + W * 0.184, H * 0.34)]
    pts += [(W * 0.96, H * 0.92)]
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    art = fill_with(mask, vertical_gradient(W, H, (255, 228, 120, 255), (246, 186, 64, 255)))
    d = ImageDraw.Draw(art)
    d.rectangle([W * 0.04, H * 0.70, W * 0.96, H * 0.92], fill=(240, 170, 52, 255))       # the folded band
    d.line([(W * 0.04, H * 0.70), (W * 0.96, H * 0.70)], fill=(255, 236, 170, 255), width=SS * 3)
    dots = [(236, 92, 132, 255), (72, 176, 176, 255), (130, 110, 220, 255)]
    for k in range(5):
        cx = W * (0.04 + 0.184 * k + 0.092)
        r = H * 0.045
        d.ellipse([cx - r, H * 0.42 - r, cx + r, H * 0.42 + r], fill=dots[k % 3])
    for k in range(14):
        cx = W * (0.08 + 0.064 * k)
        r = H * 0.022
        d.ellipse([cx - r, H * 0.81 - r, cx + r, H * 0.81 + r], fill=dots[(k + 1) % 3])
    return finish(art, w, h)


def backdrop_lights(size):
    """A busy backdrop for the thumbnail of a background-blur look: warm string lights."""
    W = size * SS
    img = vertical_gradient(W, W, (88, 80, 92, 255), (52, 46, 52, 255))
    d = ImageDraw.Draw(img)
    for row in range(4):
        y0 = W * (0.10 + row * 0.17)
        for k in range(14):
            x = W * (k + 0.5 * (row % 2)) / 13
            y = y0 + W * 0.03 * math.sin(k * 1.3 + row)
            r = W * 0.02
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 214, 150, 255) if (k + row) % 3 else (255, 170, 190, 255))
    return img


# ---------------------------------------------------------------------------------------------
# Grades (original formulas, sampled into cubes)


def clamp01(v):
    return min(1.0, max(0.0, v))


def luma(r, g, b):
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def mix(a, b, t):
    return a + (b - a) * t


def s_curve(v, k):
    return clamp01(0.5 + (v - 0.5) * (1 + k) - 4 * k * (v - 0.5) ** 3)


def grade_gold(r, g, b):
    y = luma(r, g, b)
    return [clamp01(s_curve(r, 0.08) * 1.04 + 0.02), clamp01(s_curve(g, 0.08) * 0.99 + 0.01),
            clamp01(mix(s_curve(b, 0.08) * 0.88, y * 0.9, 0.1))]


def grade_lavender(r, g, b):
    return [clamp01(r * 0.97 + 0.03), clamp01(g * 0.95 + 0.025), clamp01(b * 1.0 + 0.05)]


def grade_summer(r, g, b):
    y = luma(r, g, b)
    sat = 1.15
    return [clamp01(y + (r - y) * sat + 0.02), clamp01(y + (g - y) * sat), clamp01(y + (b - y) * sat - 0.02)]


def grade_halo(r, g, b):
    return [clamp01(r * 0.92 + 0.08), clamp01(g * 0.92 + 0.07), clamp01(b * 0.9 + 0.09)]


def grade_paper(r, g, b):
    y = luma(r, g, b)
    return [clamp01(mix(r, y, 0.45) * 0.9 + 0.08), clamp01(mix(g, y, 0.45) * 0.88 + 0.07),
            clamp01(mix(b, y, 0.45) * 0.8 + 0.06)]


def grade_teal(r, g, b):
    y = luma(r, g, b)
    shadow, light = 1 - y, y
    return [clamp01(s_curve(r, 0.12) + 0.06 * light - 0.05 * shadow),
            clamp01(s_curve(g, 0.12) + 0.01 * light + 0.02 * shadow),
            clamp01(s_curve(b, 0.12) - 0.07 * light + 0.07 * shadow)]


def grade_night(r, g, b):
    y = luma(r, g, b)
    return [clamp01(s_curve(r, 0.18) * 1.03 + 0.04 * y), clamp01(s_curve(g, 0.18) * 0.97),
            clamp01(s_curve(b, 0.18) * 0.9 + 0.03 * (1 - y))]


def grade_mono(r, g, b):
    y = s_curve(luma(r, g, b), 0.22)
    return [clamp01(y * 1.01), clamp01(y), clamp01(y * 0.97 + 0.01)]


def grade_log_daylight(r, g, b):
    """Apple Log (BT.2020) → Rec.709: decode, a gentle filmic shoulder, re-encode."""
    to709 = ref.conversion("bt2020", "bt709")
    lin = ref.mat_vec(to709, [ref.apple_log_decode(r), ref.apple_log_decode(g), ref.apple_log_decode(b)])

    def shoulder(x):
        x = max(0.0, x) * 1.6
        return x / (1 + x) * 1.12
    return [clamp01(ref.bt709_encode(clamp01(shoulder(v)))) for v in lin]


def grade_garden(r, g, b):
    """On Display P3 values: lush, slightly cooled greens; warm skin untouched."""
    y = luma(r, g, b)
    green = max(0.0, g - max(r, b))
    return [clamp01(r - 0.04 * green), clamp01(g + 0.08 * green + 0.01), clamp01(b + 0.02 * green + 0.01 * (1 - y))]


# --- Launch catalogue grades ------------------------------------------------------------------


def saturate(rgb, k):
    y = luma(*rgb)
    return [y + (c - y) * k for c in rgb]


def split_tone(rgb, shadow, highlight, amount=1.0):
    """Adds `shadow` to the darks and `highlight` to the lights, weighted by luma."""
    y = luma(*rgb)
    ws, wh = (1 - y) ** 2, y ** 2
    return [c + amount * (ws * s + wh * h) for c, s, h in zip(rgb, shadow, highlight)]


def lift(rgb, black, white=1.0):
    return [black + c * (white - black) for c in rgb]


def grade_pink_glow(r, g, b):
    """Heart Shades: rosy and bright, blacks lifted a touch."""
    rgb = lift([s_curve(c, 0.05) for c in (r, g, b)], 0.03)
    return [clamp01(v) for v in split_tone(rgb, (0.03, 0.0, 0.02), (0.03, 0.0, 0.01))]


def grade_meadow(r, g, b):
    """Butterfly Crown, Bunny Ears: fresh pastel spring light."""
    rgb = saturate(lift([s_curve(c, 0.04) for c in (r, g, b)], 0.035), 0.95)
    return [clamp01(v) for v in split_tone(rgb, (0.0, 0.02, 0.03), (0.02, 0.015, 0.0))]


def grade_sunkissed(r, g, b):
    """Sun Freckles: warm, golden, gentle."""
    rgb = saturate([s_curve(c, 0.06) for c in (r, g, b)], 1.04)
    return [clamp01(v) for v in split_tone(rgb, (0.02, 0.0, -0.02), (0.05, 0.025, -0.03))]


def grade_portrait_glow(r, g, b):
    """Dreamy Portrait: soft contrast, creamy highlights, a warm skin-friendly lift."""
    rgb = saturate(lift([s_curve(c, -0.05) for c in (r, g, b)], 0.04, 0.99), 0.94)
    return [clamp01(v) for v in split_tone(rgb, (0.0, 0.0, 0.02), (0.03, 0.015, 0.0))]


def grade_linen(r, g, b):
    """Linen Bright: airy and clean; whites stay white, colour a little quieter."""
    rgb = [clamp01(c) ** 0.86 for c in (r, g, b)]
    rgb = saturate(lift(rgb, 0.02), 0.86)
    return [clamp01(v) for v in split_tone(rgb, (0.01, 0.0, 0.0), (-0.005, 0.0, 0.012))]


def grade_late_sun(r, g, b):
    """Late Sun: low golden light, amber highlights, soft brown shadows."""
    rgb = saturate([s_curve(c, 0.08) for c in (r, g, b)], 1.06)
    return [clamp01(v) for v in split_tone(rgb, (0.03, 0.0, -0.01), (0.06, 0.03, -0.05))]


def grade_pine(r, g, b):
    """Pine Mood: deep forest greens pulled toward teal, quiet colour, rich shadows."""
    y = luma(r, g, b)
    green = max(0.0, g - max(r, b))
    rgb = [r - 0.10 * green, g - 0.05 * green, b + 0.08 * green]
    rgb = saturate([s_curve(c, 0.16) for c in rgb], 0.74)
    rgb = split_tone(rgb, (-0.02, 0.02, 0.03), (0.02, 0.01, -0.01))
    return [clamp01(v * 0.97 + 0.015 * (1 - y)) for v in rgb]


def grade_blue_hour(r, g, b):
    """Blue Hour: cool, calm dusk; navy shadows, a hint of violet in the mids."""
    rgb = saturate([s_curve(c, 0.1) for c in (r, g, b)], 0.88)
    rgb = split_tone(rgb, (-0.03, 0.0, 0.10), (-0.05, -0.005, 0.06))
    y = luma(r, g, b)
    mid = 4 * y * (1 - y)
    return [clamp01(v) for v in (rgb[0] + 0.02 * mid, rgb[1] - 0.015 * mid, rgb[2] + 0.01 * mid)]


def grade_peach(r, g, b):
    """Peach Fizz: pastel and lifted; mids blush peach, highlights cream."""
    rgb = saturate(lift([s_curve(c, -0.06) for c in (r, g, b)], 0.07, 0.98), 0.88)
    return [clamp01(v) for v in split_tone(rgb, (0.02, 0.0, 0.02), (0.04, 0.015, -0.02))]


def grade_terracotta(r, g, b):
    """Terracotta: sunbaked clay; oranges forward, blues dusty, greens olive."""
    y = luma(r, g, b)
    blue = max(0.0, b - max(r, g))
    green = max(0.0, g - max(r, b))
    rgb = [r + 0.04 * green, g - 0.02 * green - 0.02 * blue, b - 0.06 * green - 0.25 * blue]
    rgb = [mix(c, y, min(1.0, blue * 4) * 0.5) for c in rgb]          # dusty, not grey, skies
    rgb = saturate([s_curve(c, 0.1) for c in rgb], 1.05)
    return [clamp01(v) for v in split_tone(rgb, (0.02, 0.0, -0.01), (0.05, 0.02, -0.04))]


def grade_neon(r, g, b):
    """Neon Rain: city night; teal shadows, magenta highlights, punchy."""
    rgb = saturate([s_curve(c, 0.16) for c in (r, g, b)], 1.2)
    y = luma(r, g, b)
    mid = 4 * y * (1 - y)
    rgb = split_tone(rgb, (-0.05, 0.05, 0.11), (0.07, -0.035, 0.07))
    return [clamp01(v) for v in (rgb[0] + 0.02 * mid, rgb[1] - 0.03 * mid, rgb[2] + 0.03 * mid)]


def grade_expired(r, g, b):
    """Expired Roll: an old roll found in a drawer: faded, magenta lights, green shadows."""
    rgb = lift([s_curve(c, -0.08) for c in (r, g, b)], 0.08, 0.95)
    rgb = saturate(rgb, 0.82)
    return [clamp01(v) for v in split_tone(rgb, (-0.02, 0.04, 0.0), (0.05, -0.02, 0.03))]


def grade_disposable(r, g, b):
    """Disposable: on-camera flash at a party; punchy, warm, slightly green shadows."""
    rgb = saturate([s_curve(c, 0.2) for c in (r, g, b)], 1.12)
    return [clamp01(v) for v in split_tone(rgb, (-0.01, 0.025, -0.01), (0.04, 0.02, -0.03))]


def grade_tungsten(r, g, b):
    """Tungsten Night: daylight-balanced stock under street light, turned cinematic: cyan
    shadows, warm practicals, gentle roll-off."""
    rgb = [s_curve(c, 0.1) for c in (r, g, b)]
    rgb = [c / (1 + 0.15 * c) * 1.15 for c in rgb]                  # a filmic shoulder
    rgb = saturate(rgb, 0.9)
    return [clamp01(v) for v in split_tone(rgb, (-0.04, 0.02, 0.06), (0.05, 0.01, -0.05))]


def grade_pastel_portrait(r, g, b):
    """Pastel Portrait: a portrait film's soft palette: warm skin, pastel greens, creamy
    highlights."""
    green = max(0.0, g - max(r, b))
    rgb = [r + 0.03 * green, g - 0.02 * green, b + 0.03 * green]
    rgb = saturate(lift([s_curve(c, -0.04) for c in rgb], 0.045, 0.97), 0.86)
    return [clamp01(v) for v in split_tone(rgb, (0.0, 0.01, 0.02), (0.035, 0.02, -0.01))]


def grade_home_movie(r, g, b):
    """Home Movie: a faded reel: warm yellow cast, soft blacks, colour gone a little tired."""
    rgb = saturate(lift([s_curve(c, 0.06) for c in (r, g, b)], 0.07, 0.94), 0.8)
    return [clamp01(v) for v in split_tone(rgb, (0.03, 0.02, -0.02), (0.05, 0.035, -0.06))]


def grade_pushed_mono(r, g, b):
    """Pushed Grit: black and white pushed two stops: hard contrast, inky blacks."""
    y = s_curve(clamp01(luma(r, g, b) * 1.06), 0.38)
    y = clamp01((y - 0.03) / 0.97)
    return [y, y, clamp01(y * 0.985 + 0.005)]


def cube(fn, size=17, title="look"):
    return ref.cube_text(size, fn, title)


# ---------------------------------------------------------------------------------------------
# Thumbnails: the look on a neutral reference — a grey studio backdrop and a plain head shape.


def reference_scene(size=256, backdrop=None):
    W = size * SS
    img = backdrop(size) if backdrop else vertical_gradient(W, W, (170, 170, 168, 255), (92, 92, 90, 255))
    d = ImageDraw.Draw(img)
    d.ellipse([W * 0.12, W * 0.78, W * 0.88, W * 1.35], fill=(120, 124, 132, 255))         # shoulders
    d.rectangle([W * 0.42, W * 0.62, W * 0.58, W * 0.84], fill=(196, 170, 150, 255))        # neck
    d.ellipse([W * 0.3, W * 0.2, W * 0.7, W * 0.7], fill=(208, 182, 160, 255))              # face
    d.ellipse([W * 0.28, W * 0.12, W * 0.72, W * 0.42], fill=(70, 56, 48, 255))             # hair
    d.ellipse([W * 0.32, W * 0.24, W * 0.68, W * 0.5], fill=(208, 182, 160, 255))
    for x in (0.42, 0.58):
        d.ellipse([W * (x - 0.025), W * 0.42, W * (x + 0.025), W * 0.46], fill=(60, 48, 44, 255))
    d.arc([W * 0.44, W * 0.52, W * 0.56, W * 0.6], 20, 160, fill=(150, 90, 84, 255), width=SS * 3)
    return img.resize((size, size), Image.LANCZOS)


def person_mask(size):
    """The reference head, hair, neck and shoulders: what a person matte would find."""
    W = size * SS
    mask = Image.new("L", (W, W), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse([W * 0.12, W * 0.78, W * 0.88, W * 1.35], fill=255)
    d.rectangle([W * 0.42, W * 0.62, W * 0.58, W * 0.84], fill=255)
    d.ellipse([W * 0.3, W * 0.2, W * 0.7, W * 0.7], fill=255)
    d.ellipse([W * 0.28, W * 0.12, W * 0.72, W * 0.42], fill=255)
    return mask.resize((size, size), Image.LANCZOS)


def landscape_scene(size=256):
    """The reference for colour and film looks, which a grey head can't show: a low sun in a
    dusk sky (highlights for bloom and halation), blue water, green hills, warm sand, and a
    person in a red top, for skin and a saturated primary."""
    W = size * SS
    img = Image.new("RGBA", (W, W), (0, 0, 0, 255))
    img.paste(vertical_gradient(W, int(W * 0.56), (58, 104, 168, 255), (250, 204, 160, 255)), (0, 0))
    sun = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(sun).ellipse([W * 0.64, W * 0.36, W * 0.76, W * 0.48], fill=(255, 246, 222, 255))
    img = Image.alpha_composite(img, glow(sun, SS * 10, 0.9))
    d = ImageDraw.Draw(img)
    d.polygon([(0, W * 0.52), (W * 0.18, W * 0.44), (W * 0.36, W * 0.50), (W * 0.55, W * 0.45), (W * 0.8, W * 0.52),
               (W, W * 0.48), (W, W * 0.6), (0, W * 0.6)], fill=(96, 116, 132, 255))            # far hills
    img.paste(vertical_gradient(W, int(W * 0.14), (64, 132, 170, 255), (36, 92, 128, 255)), (0, int(W * 0.56)))
    d.polygon([(0, W * 0.66), (W * 0.3, W * 0.62), (W * 0.62, W * 0.68), (W, W * 0.64), (W, W * 0.82),
               (0, W * 0.82)], fill=(70, 128, 64, 255))                                          # green hills
    d.polygon([(0, W * 0.78), (W * 0.5, W * 0.74), (W, W * 0.8), (W, W), (0, W)], fill=(212, 170, 118, 255))  # sand
    # A person, left of centre: hair, face, neck and a red top.
    d.ellipse([W * 0.12, W * 0.70, W * 0.48, W * 1.15], fill=(196, 52, 56, 255))
    d.rectangle([W * 0.26, W * 0.62, W * 0.34, W * 0.74], fill=(200, 150, 120, 255))
    d.ellipse([W * 0.20, W * 0.42, W * 0.40, W * 0.68], fill=(214, 166, 134, 255))
    d.chord([W * 0.19, W * 0.39, W * 0.41, W * 0.62], 180, 360, fill=(52, 38, 32, 255))
    return img.resize((size, size), Image.LANCZOS)


def log_encoded(img):
    """The scene as Apple Log footage would hold it (display → linear → BT.2020 → log)."""
    to2020 = ref.conversion("bt709", "bt2020")
    out = img.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            lin = ref.mat_vec(to2020, [ref.srgb_decode(c / 255) * 0.9 for c in (r, g, b)])
            px[x, y] = tuple(int(round(clamp01(ref.apple_log_encode(v)) * 255)) for v in lin) + (a,)
    return out


def apply_grade(img, grade):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            px[x, y] = tuple(int(round(clamp01(v) * 255)) for v in grade(r / 255, g / 255, b / 255)) + (a,)
    return img


def apply_effects(img, effects):
    """The effect nodes, close enough to SPEC §6 for a 256-pixel thumbnail: per-pixel nodes in
    order, then the spatial ones. Grain is a fixed seed, so thumbnails are reproducible."""
    import random
    size = img.width
    per_pixel = [e for e in effects if e["type"] in ("saturation", "contrast", "temperature", "fade")]
    if per_pixel:
        matrices = {id(e): ref.temperature_matrix(e.get("intensity", 0.5), e.get("params", {}).get("kelvinShift", 0),
                                                  e.get("params", {}).get("tint", 0))
                    for e in per_pixel if e["type"] == "temperature"}

        def node(rgb):
            for e in per_pixel:
                i = e.get("intensity", 0.5)
                if e["type"] == "saturation":
                    rgb = saturate(rgb, i * 2)
                elif e["type"] == "contrast":
                    rgb = [(c - 0.5) * (0.75 + i * 0.5) + 0.5 for c in rgb]
                elif e["type"] == "fade":
                    rgb = [c * (1 - 0.14 * i) + 0.14 * i for c in rgb]
                else:
                    lin = ref.mat_vec(matrices[id(e)], [ref.srgb_decode(clamp01(c)) for c in rgb])
                    rgb = [ref.srgb_encode(clamp01(v)) for v in lin]
            return rgb
        apply_grade(img, lambda r, g, b: node([r, g, b]))
    for e in effects:
        i, p = e.get("intensity", 0.5), e.get("params", {})
        if e["type"] in ("bloom", "halation"):
            t = p.get("threshold", 0.6)
            hi = img.convert("RGB").point(lambda v, t=t: int(255 * clamp01((v / 255 - t) / (1 - t))))
            hi = hi.filter(ImageFilter.GaussianBlur(max(1.0, p.get("radius", 0.02) * size)))
            k = i if e["type"] == "bloom" else 0.6 * i
            tint = (1.0, 1.0, 1.0) if e["type"] == "bloom" else (1.15, 0.85, 0.70)
            hp, px = hi.load(), img.load()
            for y in range(size):
                for x in range(size):
                    c = px[x, y]
                    px[x, y] = tuple(int(round(255 * (1 - (1 - c[j] / 255) * (1 - clamp01(k * tint[j] * hp[x, y][j] / 255)))))
                                     for j in range(3)) + (c[3],)
        elif e["type"] == "vignette":
            m, f = p.get("midpoint", 0.5), p.get("feather", 0.5)
            px = img.load()
            for y in range(size):
                for x in range(size):
                    r = math.hypot(x / size - 0.5, y / size - 0.5) / math.hypot(0.5, 0.5)
                    v = 1 - i * ref.smoothstep(m, m + f * (1 - m) + 0.0001, r)
                    c = px[x, y]
                    px[x, y] = tuple(int(round(c[j] * v)) for j in range(3)) + (c[3],)
        elif e["type"] == "grain":
            rng = random.Random(1)
            amp, chroma = 20 * i, p.get("chroma", 0.0)
            px = img.load()
            for y in range(size):
                for x in range(size):
                    n = rng.gauss(0, 1)
                    c = px[x, y]
                    px[x, y] = tuple(max(0, min(255, int(round(c[j] + amp * ((1 - chroma) * n + chroma * rng.gauss(0, 1))
                                                                     * (1 - abs(c[j] / 127.5 - 1) * 0.6)))))
                                     for j in range(3)) + (c[3],)
    return img


def is_face_look(look):
    return any(look.get(k) for k in ("overlays", "triggers", "facePaint", "background"))


def colour_thumbnail(look, size=256):
    """A colour or film look on the landscape reference: the grade, then the effects. A log look
    is shown split: the flat log footage on the left, the look applied on the right."""
    img = landscape_scene(size)
    if look.get("logInput"):
        flat = log_encoded(img)
        graded = apply_grade(flat.copy(), look["grade"])
        img = flat.copy()
        img.paste(graded.crop((size // 2, 0, size, size)), (size // 2, 0))
        ImageDraw.Draw(img).line([(size // 2, 0), (size // 2, size)], fill=(255, 255, 255, 255), width=2)
        return img
    if look.get("grade"):
        apply_grade(img, look["grade"])
    return apply_effects(img, look.get("effects", []))


def paint_on_face(img, look, size):
    """Face paint, mapped from mesh UV space onto the reference face (UV eye line → the drawn
    eyes, UV mouth → the drawn mouth) and kept inside the face."""
    paint = look["facePaint"]
    frames = [paint["image"]] + paint.get("frames", [])
    art = look["art"][frames[0]]
    box = (0.3, 0.346, 0.7, 0.632)     # where UV [0, 1]² lands on the reference head
    w, h = int(size * (box[2] - box[0])), int(size * (box[3] - box[1]))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    layer.paste(art.resize((w, h), Image.LANCZOS), (int(size * box[0]), int(size * box[1])))
    face = Image.new("L", img.size, 0)
    ImageDraw.Draw(face).ellipse([size * 0.3, size * 0.2, size * 0.7, size * 0.7], fill=255)
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), face))
    a = layer.getchannel("A").point(lambda v, o=paint.get("opacity", 1.0): int(v * o))
    if paint.get("blend") == "multiply":
        blended = ImageChops.multiply(img.convert("RGB"), layer.convert("RGB")).convert("RGBA")
    elif paint.get("blend") == "screen":
        blended = ImageChops.screen(img.convert("RGB"), layer.convert("RGB")).convert("RGBA")
    else:
        blended = layer
    return Image.composite(blended, img, a).convert("RGBA")


# Where each anchor sits on the reference head, as (x, y, face width) in thumbnail fractions.
ANCHOR = {"forehead": (0.5, 0.25), "head": (0.5, 0.13), "eyes": (0.5, 0.44), "mouth": (0.5, 0.56),
          "leftCheek": (0.39, 0.52), "rightCheek": (0.61, 0.52), "face": (0.5, 0.5),
          "leftEye": (0.42, 0.44), "rightEye": (0.58, 0.44), "nose": (0.5, 0.5), "chin": (0.5, 0.68)}
FACE_WIDTH = 0.4


def thumbnail(look, size=256):
    if not is_face_look(look):
        return colour_thumbnail(look, size)
    background = look.get("background")
    img = reference_scene(size, backdrop_lights if background else None)
    if background and background.get("mode") == "blur":
        blurred = img.filter(ImageFilter.GaussianBlur(background["amount"] * 0.03 * size))
        img = Image.composite(img, blurred, person_mask(size))
    if look.get("facePaint"):
        img = paint_on_face(img, look, size)
    grade = look.get("grade")
    if grade and not look.get("logInput"):
        px = img.load()
        for y in range(size):
            for x in range(size):
                r, g, b, a = px[x, y]
                out = grade(r / 255, g / 255, b / 255)
                px[x, y] = tuple(int(round(v * 255)) for v in out) + (a,)
    # Triggers are shown fired, so the thumbnail says what the look does: by default their last
    # frame, or the frame a look names in `thumb_frames` (trigger index → frame index).
    fired = [dict(t["overlay"], image=([t["overlay"]["image"]] + t["overlay"].get("frames", []))[
                 look.get("thumb_frames", {}).get(k, -1)]) for k, t in enumerate(look.get("triggers", []))]
    for ov in look.get("overlays", []) + fired:
        art = look["art"][ov["image"]]
        width = int(size * FACE_WIDTH * ov.get("scale", 1))
        height = max(1, int(art.height * width / art.width))
        sticker = art.resize((width, height), Image.LANCZOS)
        if "opacity" in ov:
            sticker.putalpha(sticker.getchannel("A").point(lambda v, o=ov["opacity"]: int(v * o)))
        ax, ay = ANCHOR.get(ov["anchor"], (0.5, 0.45))
        ay -= ov.get("offsetY", 0) * FACE_WIDTH
        ax += ov.get("offsetX", 0) * FACE_WIDTH
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        layer.paste(sticker, (int(size * ax - width / 2), int(size * ay - height / 2)), sticker)
        if ov.get("behindPerson"):
            # Behind the person: the head is cut out of the layer, as the person matte would.
            mask = Image.new("L", img.size, 0)
            ImageDraw.Draw(mask).ellipse([size * 0.28, size * 0.12, size * 0.72, size * 0.7], fill=255)
            layer.paste((0, 0, 0, 0), (0, 0), mask)
        img = Image.alpha_composite(img, layer)
    return img


# ---------------------------------------------------------------------------------------------
# The catalogue

CC0 = "CC0-1.0"


def looks():
    sparkles = [sparkle(1.0, 0.0), sparkle(0.82, 0.25), sparkle(0.92, 0.5)]
    burst = [confetti(f) for f in range(4)]
    return [
        # ----------------------------------------------------- bundled face looks (@lens)
        dict(id="@lens/gold-leaf-crown", name="Gold Leaf Crown", license=CC0,
             summary="A drawn gold crown, a warm grade and a little glow.",
             localized={"fr": {"name": "Couronne feuille d'or"}, "es": {"name": "Corona de pan de oro"}},
             art={"crown.png": crown()}, grade=grade_gold,
             overlays=[{"image": "crown.png", "anchor": "forehead", "scale": 1.25, "offsetY": 0.12}],
             effects=[{"type": "bloom", "intensity": 0.25}], required=["overlays"]),
        dict(id="@lens/starlit-cheeks", name="Starlit Cheeks", license=CC0,
             summary="Twinkling stars on both cheeks and a soft lavender cast.",
             localized={"fr": {"name": "Joues étoilées"}, "es": {"name": "Mejillas estrelladas"}},
             art={"star1.png": sparkles[0], "star2.png": sparkles[1], "star3.png": sparkles[2]}, grade=grade_lavender,
             overlays=[{"image": "star1.png", "frames": ["star2.png", "star3.png"], "fps": 6, "anchor": "leftCheek",
                        "scale": 0.32, "blend": "screen"},
                       {"image": "star2.png", "frames": ["star3.png", "star1.png"], "fps": 6, "anchor": "rightCheek",
                        "scale": 0.28, "blend": "screen"}],
             effects=[{"type": "grain", "intensity": 0.2, "params": {"size": 0.0012, "roughness": 0.4}}],
             required=["overlays"]),
        dict(id="@lens/round-shades", name="Round Shades", license=CC0,
             summary="Round gold-rimmed sunglasses that turn with your head, on a bright summer grade.",
             localized={"fr": {"name": "Lunettes rondes"}, "es": {"name": "Gafas redondas"}},
             art={"shades.png": shades()}, grade=grade_summer,
             overlays=[{"image": "shades.png", "anchor": "eyes", "scale": 1.05, "pose": "full"}],
             effects=[{"type": "vignette", "intensity": 0.35, "params": {"midpoint": 0.55, "feather": 0.6}}],
             required=["overlays"]),
        dict(id="@lens/soft-halo", name="Soft Halo", license=CC0,
             summary="A glowing ring behind your head, pastel light, skin kept true.",
             localized={"fr": {"name": "Halo doux"}, "es": {"name": "Halo suave"}},
             art={"halo.png": halo()}, grade=grade_halo,
             overlays=[{"image": "halo.png", "anchor": "head", "scale": 1.3, "opacity": 0.9, "blend": "screen",
                        "behindPerson": True}],
             effects=[{"type": "bloom", "intensity": 0.3, "params": {"threshold": 0.7, "radius": 0.02}}],
             skinProtect=0.5, required=["overlays"]),
        # ----------------------------------------------------- gallery face looks
        dict(id="@lenspack-spec/paper-moustache", name="Paper Moustache", license=CC0,
             summary="A cut-paper moustache and a faded, papery grade.",
             localized={"fr": {"name": "Moustache en papier"}},
             art={"moustache.png": moustache()}, grade=grade_paper,
             overlays=[{"image": "moustache.png", "anchor": "mouth", "scale": 0.72, "offsetY": 0.1}],
             effects=[{"type": "grain", "intensity": 0.25}], required=["overlays"]),
        dict(id="@lenspack-spec/rosy-blush", name="Rosy Blush", license=CC0,
             summary="A soft blush on both cheeks — colour, never reshaping.",
             art={"blush.png": blush()}, grade=None,
             overlays=[{"image": "blush.png", "anchor": "leftCheek", "scale": 0.36, "blend": "multiply", "opacity": 0.55},
                       {"image": "blush.png", "anchor": "rightCheek", "scale": 0.36, "blend": "multiply", "opacity": 0.55}],
             effects=[{"type": "fade", "intensity": 0.2}], required=["overlays"]),
        dict(id="@lenspack-spec/confetti-pop", name="Confetti Pop", license=CC0,
             summary="Open your mouth and confetti bursts out, once each time.",
             localized={"fr": {"name": "Pluie de confettis"}},
             art={f"confetti{i}.png": img for i, img in enumerate(burst)}, grade=grade_summer,
             triggers=[{"blendshape": "mouthOpen", "threshold": 0.55, "mode": "once",
                        "overlay": {"image": "confetti0.png", "frames": ["confetti1.png", "confetti2.png", "confetti3.png"],
                                    "fps": 10, "anchor": "mouth", "scale": 2.2}}],
             effects=[{"type": "saturation", "intensity": 0.6}], required=["triggers"]),
        dict(id="@lenspack-spec/party-crown", version="1.1.0", name="Party Crown", license="CC-BY-4.0",
             summary="A crown on every face, with a little bloom and grain.",
             art={"crown.png": paper_crown()}, grade=None,
             overlays=[{"image": "crown.png", "anchor": "forehead", "scale": 1.3, "offsetY": 0.1}],
             effects=[{"type": "bloom", "intensity": 0.35}, {"type": "grain", "intensity": 0.2}],
             required=["overlays"]),
        # ----------------------------------------------------- colour and film looks
        dict(id="@lenspack-spec/harbour-teal", version="1.0.1", name="Harbour Teal", license=CC0,
             summary="Teal shadows, warm highlights, a firm contrast.", grade=grade_teal,
             localized={"fr": {"name": "Port sarcelle"}, "es": {"name": "Puerto turquesa"}},
             effects=[{"type": "grain", "intensity": 0.15, "params": {"size": 0.001, "roughness": 0.5}}],
             required=["lut"]),
        dict(id="@lenspack-spec/paper-matte", version="1.0.1", name="Paper Matte", license=CC0,
             summary="Lifted blacks, low contrast, fine grain, a touch warm.", grade=None,
             effects=[{"type": "fade", "intensity": 0.55}, {"type": "contrast", "intensity": 0.4},
                      {"type": "temperature", "intensity": 0.5, "params": {"kelvinShift": -350}},
                      {"type": "grain", "intensity": 0.35, "params": {"size": 0.0015, "roughness": 0.6, "chroma": 0.15}}],
             required=["effects"]),
        dict(id="@lenspack-spec/night-market", version="1.0.1", name="Night Market", license=CC0,
             summary="Warm neon highlights that bloom and halate; deep, clean shadows.", grade=grade_night,
             effects=[{"type": "bloom", "intensity": 0.45, "params": {"threshold": 0.75, "radius": 0.025}},
                      {"type": "halation", "intensity": 0.4, "params": {"threshold": 0.8, "radius": 0.012}}],
             required=["lut"]),
        dict(id="@lenspack-spec/silver-mono", version="1.0.1", name="Silver Mono", license=CC0,
             summary="Black and white with a silver sheen, fine grain and a feathered vignette.", grade=grade_mono,
             localized={"fr": {"name": "Argent mono"}},
             effects=[{"type": "grain", "intensity": 0.4, "params": {"size": 0.0012, "roughness": 0.55}},
                      {"type": "vignette", "intensity": 0.45, "params": {"midpoint": 0.5, "feather": 0.7}}],
             required=["lut"]),
        dict(id="@lenspack-spec/log-to-daylight", version="1.0.1", name="Log to Daylight", license=CC0,
             summary="For Apple Log footage: a gentle daylight rendering to Rec.709.", grade=grade_log_daylight,
             logInput=True, lut={"input": "apple-log", "output": "rec709-display"}, size=33,
             required=["lut", "lutInput"]),
        dict(id="@lenspack-spec/garden-p3", version="1.0.1", name="Garden P3", license=CC0,
             summary="Lush greens graded in Display P3, skin left alone.", grade=grade_garden,
             lut={"input": "p3-display", "output": "p3-display"}, required=["lut", "lutInput"]),
    ] + launch_looks()


def launch_looks():
    """The launch catalogue (2026-11-30): eight face looks that use the revision-2 vocabulary
    (full pose, behind the person, per-face variants, trigger modes and shapes, face paint,
    background blur), seven colour looks and six film looks. Every film look is described by
    what it does, never by a film stock's name."""
    arc = [butterfly_arc(f) for f in range(4)]
    perch = [butterfly(*PASTELS[2], flap=f, size=256) for f in (1.0, 0.75, 0.55, 0.75)]
    hearts = [heart_burst(f) for f in range(6)]
    twinkle = wink_twinkle()
    pops = [twinkle.resize((int(twinkle.width * k), int(twinkle.height * k)), Image.LANCZOS).resize(twinkle.size)
            for k in (0.5, 1.0)]
    stardust = [stardust_paint(f) for f in range(3)]
    film_grain = {"type": "grain", "intensity": 0.3, "params": {"size": 0.0014, "roughness": 0.55, "chroma": 0.2}}
    return [
        # ----------------------------------------------------- bundled face looks (@lens), cont.
        dict(id="@lens/heart-shades", name="Heart Shades", license=CC0,
             summary="Heart-shaped rose-tint shades that turn with your head, on a soft pink glow.",
             art={"hearts.png": heart_shades()}, grade=grade_pink_glow,
             overlays=[{"image": "hearts.png", "anchor": "eyes", "scale": 1.1, "pose": "full"}],
             effects=[{"type": "bloom", "intensity": 0.2, "params": {"threshold": 0.75, "radius": 0.02}}],
             required=["overlays"]),
        dict(id="@lens/butterfly-crown", indexed=True, name="Butterfly Crown", license=CC0,
             summary="Pastel butterflies flutter in a ring behind your head; one lands in your hair.",
             art=dict({f"ring{i}.png": img for i, img in enumerate(arc)},
                      **{f"perch{i}.png": img for i, img in enumerate(perch)}),
             grade=grade_meadow,
             overlays=[{"image": "ring0.png", "frames": ["ring1.png", "ring2.png", "ring3.png"], "fps": 8,
                        "anchor": "head", "scale": 1.55, "offsetY": -0.2, "behindPerson": True},
                       {"image": "perch0.png", "frames": ["perch1.png", "perch2.png", "perch3.png"], "fps": 8,
                        "anchor": "forehead", "scale": 0.3, "offsetX": 0.34, "offsetY": 0.12}],
             effects=[{"type": "bloom", "intensity": 0.2, "params": {"threshold": 0.8, "radius": 0.02}}],
             required=["overlays"]),
        # ----------------------------------------------------- gallery face looks, revision 2
        dict(id="@lenspack-spec/flower-crowns", indexed=True, name="Flower Crowns", license=CC0,
             summary="A crown of flowers on every face, each person in their own colours.",
             art={"roses.png": flower_crown("rose"), "daisies.png": flower_crown("daisy"),
                  "lavender.png": flower_crown("lavender", leaf=(120, 160, 120, 255)),
                  "marigolds.png": flower_crown("sunset", leaf=(96, 150, 84, 255))},
             grade=grade_meadow,
             overlays=[{"image": "roses.png", "variants": ["daisies.png", "lavender.png", "marigolds.png"],
                        "anchor": "forehead", "scale": 1.3, "offsetY": 0.05}],
             effects=[{"type": "bloom", "intensity": 0.2, "params": {"threshold": 0.8, "radius": 0.02}}],
             required=["overlays"]),
        dict(id="@lenspack-spec/blown-kiss", indexed=True, name="Blown Kiss", license=CC0,
             summary="Pout a kiss and hearts float up; wink and your eyes sparkle.",
             art=dict({f"hearts{i}.png": img for i, img in enumerate(hearts)},
                      **{"twinkle0.png": pops[0], "twinkle1.png": pops[1]}),
             grade=grade_pink_glow,
             triggers=[{"blendshape": "kiss", "threshold": 0.5, "mode": "once",
                        "overlay": {"image": "hearts0.png", "frames": [f"hearts{i}.png" for i in range(1, 6)],
                                    "fps": 12, "anchor": "mouth", "scale": 1.9, "offsetY": 0.68}},
                       {"blendshape": "wink", "threshold": 0.6, "mode": "once",
                        "overlay": {"image": "twinkle0.png", "frames": ["twinkle1.png"], "fps": 8,
                                    "anchor": "eyes", "scale": 1.5, "blend": "screen"}}],
             effects=[{"type": "fade", "intensity": 0.2}], thumb_frames={0: 3},
             required=["triggers", "triggerShapes2", "triggerModes"]),
        dict(id="@lenspack-spec/bunny-ears", indexed=True, name="Bunny Ears", license=CC0,
             summary="Soft bunny ears that rise from behind your head and turn with it, and rosy cheeks.",
             art={"ears.png": bunny_ears(), "blush.png": blush()}, grade=grade_meadow,
             overlays=[{"image": "ears.png", "anchor": "head", "scale": 1.25, "offsetY": 0.2, "pose": "full",
                        "behindPerson": True},
                       {"image": "blush.png", "anchor": "leftCheek", "scale": 0.34, "blend": "multiply", "opacity": 0.4},
                       {"image": "blush.png", "anchor": "rightCheek", "scale": 0.34, "blend": "multiply", "opacity": 0.4}],
             required=["overlays"]),
        dict(id="@lenspack-spec/sun-freckles", name="Sun Freckles", license=CC0,
             summary="Freckles across your nose and cheeks and a warm, sunny grade. The freckles are "
                     "painted on the face mesh, so they need the selfie camera.",
             art={"freckles.png": freckle_paint()}, grade=grade_sunkissed,
             facePaint={"image": "freckles.png", "blend": "multiply", "opacity": 0.75},
             effects=[{"type": "bloom", "intensity": 0.15, "params": {"threshold": 0.8, "radius": 0.02}}],
             required=["facePaint"]),
        dict(id="@lenspack-spec/stardust", name="Stardust", license=CC0,
             summary="Twinkling glitter swept along your cheekbones, on a lavender glow. The glitter is "
                     "painted on the face mesh, so it needs the selfie camera.",
             art={f"dust{i}.png": img for i, img in enumerate(stardust)}, grade=grade_lavender,
             facePaint={"image": "dust0.png", "frames": ["dust1.png", "dust2.png"], "fps": 6, "blend": "screen",
                        "opacity": 0.9},
             effects=[{"type": "bloom", "intensity": 0.3, "params": {"threshold": 0.7, "radius": 0.02}}],
             required=["facePaint"]),
        dict(id="@lenspack-spec/dreamy-portrait", name="Dreamy Portrait", license=CC0,
             summary="Your background melts into a soft blur, highlights glow, skin stays true.",
             grade=grade_portrait_glow, background={"mode": "blur", "amount": 0.7},
             effects=[{"type": "bloom", "intensity": 0.3, "params": {"threshold": 0.7, "radius": 0.03}},
                      {"type": "halation", "intensity": 0.15, "params": {"threshold": 0.8, "radius": 0.012}}],
             skinProtect=0.5, required=["background"]),
        # ----------------------------------------------------- colour looks
        dict(id="@lenspack-spec/linen-bright", name="Linen Bright", license=CC0,
             summary="Airy and clean: brighter mids, white whites, colour a little quieter.", grade=grade_linen,
             required=["lut"]),
        dict(id="@lenspack-spec/late-sun", name="Late Sun", license=CC0,
             summary="Low golden light: amber highlights, soft brown shadows.", grade=grade_late_sun,
             effects=[{"type": "bloom", "intensity": 0.25, "params": {"threshold": 0.8, "radius": 0.025}}],
             required=["lut"]),
        dict(id="@lenspack-spec/pine-mood", name="Pine Mood", license=CC0,
             summary="Deep forest greens pulled toward teal, quiet colour, rich shadows.", grade=grade_pine,
             effects=[{"type": "vignette", "intensity": 0.3, "params": {"midpoint": 0.5, "feather": 0.7}}],
             required=["lut"]),
        dict(id="@lenspack-spec/blue-hour", name="Blue Hour", license=CC0,
             summary="Cool, calm dusk: navy shadows and a hint of violet.", grade=grade_blue_hour,
             required=["lut"]),
        dict(id="@lenspack-spec/peach-fizz", name="Peach Fizz", license=CC0,
             summary="Pastel and lifted: peachy mids, creamy highlights, a fine grain.", grade=grade_peach,
             effects=[{"type": "grain", "intensity": 0.12, "params": {"size": 0.001, "roughness": 0.4}}],
             required=["lut"]),
        dict(id="@lenspack-spec/terracotta", name="Terracotta", license=CC0,
             summary="Sunbaked clay: oranges forward, skies dusty, greens olive.", grade=grade_terracotta,
             required=["lut"]),
        dict(id="@lenspack-spec/neon-rain", name="Neon Rain", license=CC0,
             summary="City night: teal shadows, magenta highlights that glow.", grade=grade_neon,
             effects=[{"type": "bloom", "intensity": 0.35, "params": {"threshold": 0.7, "radius": 0.025}}],
             required=["lut"]),
        # ----------------------------------------------------- film looks
        dict(id="@lenspack-spec/expired-roll", name="Expired Roll", license=CC0,
             summary="An old roll found in a drawer: faded, magenta highlights, green shadows, grain.",
             grade=grade_expired,
             effects=[{"type": "grain", "intensity": 0.4, "params": {"size": 0.0016, "roughness": 0.6, "chroma": 0.35}},
                      {"type": "halation", "intensity": 0.3, "params": {"threshold": 0.75, "radius": 0.012}},
                      {"type": "vignette", "intensity": 0.3, "params": {"midpoint": 0.5, "feather": 0.7}}],
             required=["lut"]),
        dict(id="@lenspack-spec/disposable", name="Disposable", license=CC0,
             summary="On-camera flash at a party: punchy, warm, dark corners, big grain.", grade=grade_disposable,
             effects=[{"type": "bloom", "intensity": 0.15, "params": {"threshold": 0.8, "radius": 0.015}},
                      {"type": "vignette", "intensity": 0.5, "params": {"midpoint": 0.45, "feather": 0.6}},
                      {"type": "grain", "intensity": 0.45, "params": {"size": 0.0018, "roughness": 0.6, "chroma": 0.25}}],
             required=["lut"]),
        dict(id="@lenspack-spec/tungsten-night", name="Tungsten Night", license=CC0,
             summary="Cinema at night: cyan shadows, warm lights that halate red.", grade=grade_tungsten,
             effects=[{"type": "halation", "intensity": 0.55, "params": {"threshold": 0.7, "radius": 0.015}},
                      {"type": "bloom", "intensity": 0.2, "params": {"threshold": 0.8, "radius": 0.02}}, film_grain],
             required=["lut"]),
        dict(id="@lenspack-spec/pastel-portrait", name="Pastel Portrait", license=CC0,
             summary="A portrait film's soft palette: warm skin, pastel greens, creamy highlights.",
             grade=grade_pastel_portrait,
             effects=[{"type": "halation", "intensity": 0.15, "params": {"threshold": 0.8, "radius": 0.01}},
                      {"type": "grain", "intensity": 0.2, "params": {"size": 0.0011, "roughness": 0.4, "chroma": 0.1}}],
             skinProtect=0.3, required=["lut"]),
        dict(id="@lenspack-spec/home-movie", name="Home Movie", license=CC0,
             summary="A faded family reel: warm yellow cast, soft blacks, heavy grain, dark corners.",
             grade=grade_home_movie,
             effects=[{"type": "halation", "intensity": 0.2, "params": {"threshold": 0.75, "radius": 0.015}},
                      {"type": "vignette", "intensity": 0.55, "params": {"midpoint": 0.4, "feather": 0.8}},
                      {"type": "grain", "intensity": 0.6, "params": {"size": 0.0025, "roughness": 0.75, "chroma": 0.3}}],
             required=["lut"]),
        dict(id="@lenspack-spec/pushed-grit", name="Pushed Grit", license=CC0,
             summary="Black and white pushed two stops: hard contrast, inky blacks, clumpy grain.",
             grade=grade_pushed_mono,
             effects=[{"type": "grain", "intensity": 0.6, "params": {"size": 0.0018, "roughness": 0.8}},
                      {"type": "vignette", "intensity": 0.35, "params": {"midpoint": 0.5, "feather": 0.7}}],
             required=["lut"]),
    ]


def write_look(look):
    pid = look["id"]
    folder = os.path.join(PACKS, pid[1:].replace("/", ".") + ".lenspack")
    if os.path.isdir(folder):
        shutil.rmtree(folder)
    os.makedirs(folder)
    author = pid.split("/")[0]
    manifest = {"lenspack": 4, "id": pid, "version": look.get("version", "1.0.0"), "name": look["name"],
                "author": author, "summary": look["summary"], "license": look["license"]}
    if look.get("localized"):
        manifest["localized"] = look["localized"]
    if look.get("required"):
        manifest["required"] = look["required"]
    if look.get("overlays") or look.get("triggers") or look.get("facePaint"):
        manifest["requires"] = ["faceTracking"]
    if look.get("grade"):
        size = look.get("size", 17)
        with open(os.path.join(folder, "look.cube"), "w", encoding="utf-8") as f:
            f.write(f"# {look['name']} — an original LensPack grade, {look['license']}\n")
            f.write(cube(look["grade"], size=size, title=look["name"]))
        manifest["lut"] = dict({"file": "look.cube"}, **look.get("lut", {}))
    for key in ("effects", "overlays", "triggers", "facePaint", "background", "skinProtect"):
        if key in look:
            manifest[key] = look[key]
    for name, img in look.get("art", {}).items():
        if look.get("indexed"):
            # Flat-colour stickers lose nothing visible as a 256-colour palette PNG (with alpha in
            # the palette), at about a fifth of the bytes: what keeps the bundled looks small.
            img = img.quantize(colors=256, method=Image.Quantize.FASTOCTREE)
        img.save(os.path.join(folder, name), optimize=True)
    thumb = thumbnail(look)
    thumb.convert("RGB").save(os.path.join(folder, "thumb.png"), optimize=True)
    manifest["thumbnail"] = "thumb.png"
    with open(os.path.join(folder, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return folder


def main(argv):
    only = set(argv[1:])
    written = [write_look(look) for look in looks() if not only or look["id"] in only]
    print(f"wrote {len(written)} pack(s) to packs/")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
