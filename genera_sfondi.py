#!/usr/bin/env python3
"""Disegna gli sfondi panoramici di esempio (opera originale, generata da questo codice)."""
import math, random
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter

W, H = 3840, 1080
OUT = Path(__file__).resolve().parent / 'originali'


def noise(rng, size, octaves=6, base=4):
    """Rumore a piu' ottave, ripetibile a parita' di seme."""
    total = Image.new('L', size, 0)
    weight, acc = 1.0, 0.0
    for o in range(octaves):
        w, h = base * 2 ** o * size[0] // size[1], base * 2 ** o
        layer = Image.frombytes('L', (w, h), rng.randbytes(w * h)).resize(size, Image.BICUBIC)
        acc += weight
        total = Image.blend(total, layer, weight / acc)
        weight *= .55
    return total


def vertical(stops):
    column = Image.new('RGB', (1, H))
    for y in range(H):
        t = y / (H - 1)
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= t <= b:
                k = (t - a) / (b - a)
                column.putpixel((0, y), tuple(round(x + (z - x) * k) for x, z in zip(ca, cb)))
    return column.resize((W, H))


def stars(image, rng, count, limit=H):
    d = ImageDraw.Draw(image)
    for _ in range(count):
        x, y, v = rng.randrange(W), rng.randrange(limit), rng.randint(60, 255)
        r = rng.choices([0, 1, 2], [80, 18, 2])[0]
        d.ellipse((x - r, y - r, x + r, y + r), fill=(v, v, min(255, v + 25)))


def clouds(image, rng, color, low=110, strength=2.4):
    mask = noise(rng, (W, H), 7, 3).point(lambda v: min(255, max(0, int((v - low) * strength))))
    image.paste(Image.new('RGB', (W, H), color), (0, 0), mask)


def planet(image, rng, cx, cy, r, dark, light, bands=False, ring=None):
    size = (2 * r, 2 * r)
    texture = noise(rng, size, 6, 4)
    if bands:
        texture = Image.blend(noise(rng, (64, 64), 4, 3).crop((0, 0, 1, 64)).resize(size, Image.BICUBIC), texture, .25)
    surface = Image.composite(Image.new('RGB', size, light), Image.new('RGB', size, dark),
                              texture.point(lambda v: min(255, max(0, (v - 80) * 3))))
    shade = Image.new('L', size, 0)
    ImageDraw.Draw(shade).ellipse((-r * .9, -r * .9, r * 1.75, r * 1.75), fill=255)
    shade = shade.filter(ImageFilter.GaussianBlur(r * .28))
    surface = ImageChops.multiply(surface, Image.merge('RGB', [shade] * 3))
    disc = Image.new('L', (size[0] * 4, size[1] * 4), 0)
    ImageDraw.Draw(disc).ellipse((0, 0, size[0] * 4 - 1, size[1] * 4 - 1), fill=255)
    disc = disc.resize(size, Image.LANCZOS)

    def rings(front):
        layer = Image.new('RGBA', (W, H))
        d = ImageDraw.Draw(layer)
        for i in range(46):
            rx = r * (1.35 + i * .016); ry = rx * .2
            alpha = int(60 + 150 * abs(math.sin(i * .7)))
            d.arc((cx - rx, cy - ry, cx + rx, cy + ry), 0 if front else 180, 180 if front else 360, fill=(*ring, alpha), width=4)
        image.paste(layer, (0, 0), layer)

    if ring:
        rings(False)
    image.paste(surface, (cx - r, cy - r), disc)
    if ring:
        rings(True)


def ridge(image, rng, base, height, color):
    points, y = [(0, H)], 0.0
    for x in range(0, W + 24, 24):
        y = y * .86 + rng.uniform(-1, 1)
        points.append((x, base + y * height / 3))
    ImageDraw.Draw(image).polygon(points + [(W, H)], fill=color)


def nebulosa(rng):
    im = vertical([(0, (3, 6, 18)), (1, (10, 8, 30))])
    clouds(im, rng, (32, 70, 130), 112); clouds(im, rng, (120, 48, 130), 140); clouds(im, rng, (60, 170, 180), 160, 2)
    stars(im, rng, 4200)
    return im


def gigante(rng):
    im = vertical([(0, (2, 4, 12)), (1, (8, 14, 30))])
    clouds(im, rng, (20, 34, 66), 125); stars(im, rng, 3000)
    planet(im, rng, 1500, 540, 360, (120, 78, 46), (232, 196, 140), bands=True, ring=(214, 190, 150))
    planet(im, rng, 2700, 250, 70, (70, 70, 80), (190, 190, 200))
    return im


def luna(rng):
    im = vertical([(0, (1, 2, 8)), (1, (14, 18, 32))])
    stars(im, rng, 2600, 800)
    planet(im, rng, 1050, 330, 190, (14, 62, 140), (190, 220, 245))
    ridge(im, rng, 790, 90, (82, 86, 96)); ridge(im, rng, 900, 60, (54, 57, 66)); ridge(im, rng, 1000, 40, (30, 32, 40))
    return im


def aurora(rng):
    im = vertical([(0, (3, 8, 24)), (.7, (14, 44, 66)), (1, (20, 52, 70))])
    stars(im, rng, 2400, 700)
    for color, phase, level in (((60, 240, 150), 0, 360), ((90, 190, 255), 2.1, 270), ((180, 110, 240), 4.0, 200)):
        veil = Image.new('L', (W, H), 0)
        d = ImageDraw.Draw(veil)
        for x in range(0, W, 6):
            y = level + 90 * math.sin(x / 410 + phase) + 45 * math.sin(x / 137 + phase * 2)
            d.line((x, y - rng.randint(120, 260), x, y), fill=rng.randint(40, 150), width=6)
        im.paste(Image.new('RGB', (W, H), color), (0, 0), veil.filter(ImageFilter.GaussianBlur(14)))
    ridge(im, rng, 800, 150, (16, 34, 52)); ridge(im, rng, 930, 90, (6, 16, 28))
    return im


def alba(rng):
    im = vertical([(0, (2, 4, 14)), (.62, (8, 18, 44)), (1, (10, 22, 50))])
    stars(im, rng, 2600, 700)
    cx, cy, r = 1900, 3900, 3150
    glow = Image.new('L', (W, H), 0)
    ImageDraw.Draw(glow).ellipse((cx - r - 24, cy - r - 24, cx + r + 24, cy + r + 24), fill=255)
    im.paste((90, 180, 255), (0, 0), glow.filter(ImageFilter.GaussianBlur(30)))
    disc = Image.new('L', (W, H), 0)
    ImageDraw.Draw(disc).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    ground = Image.new('RGB', (W, H), (6, 24, 52))
    clouds(ground, rng, (90, 130, 170), 135)
    im.paste(ground, (0, 0), disc)
    sun = Image.new('L', (W, H), 0)
    ImageDraw.Draw(sun).ellipse((2860, 790, 3000, 930), fill=255)
    im = ImageChops.screen(im, Image.merge('RGB', [sun.filter(ImageFilter.GaussianBlur(b)).point(lambda v, k=k: int(v * k))
                                                  for b, k in ((12, 1), (40, .8), (80, .5))]))
    return im


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for number, scene in enumerate((nebulosa, gigante, luna, aurora, alba), 1):
        scene(random.Random(number * 101)).save(OUT / f'{number}.jpg', quality=90, optimize=True)
        print(number, scene.__name__)
