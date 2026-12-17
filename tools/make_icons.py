#!/usr/bin/env python3
"""Draws the VM monogram from Vernon Martin Salon's logo (teal V, pink M)
and writes favicon.svg, favicon.ico, favicon-32.png, apple-touch-icon.png
and icon-512.png into site/. Shapes are on a 64 x 64 grid."""
from PIL import Image, ImageDraw
import pathlib
OUT = pathlib.Path(__file__).resolve().parent.parent / "site"
TEAL, PINK, BG = "#04829a", "#eb2c53", "#ffffff"

# Each shape is a polygon in 64x64 units. Proportions follow the logo:
# V = heavy left stroke tapering to a point + hairline right stroke.
# M = heavy left leg, thin diagonals meeting in a shallow high valley, thin right leg.
T, B = 7, 57          # top and bottom of the letters
V = [
    [(6.5, T), (13.5, T), (21.2, B), (18.6, B)],          # thick left arm
    [(26.6, T), (29.8, T), (21.0, B), (18.8, B)],         # thin right arm
]
M = [
    [(33.5, T), (39.5, T), (39.5, B), (33.5, B)],         # thick left leg
    [(35.5, T), (39.0, T), (47.2, 24.0), (44.8, 26.0)],   # left diagonal
    [(53.6, T), (57.0, T), (47.4, 26.0), (45.0, 24.0)],   # right diagonal
    [(54.0, T), (57.4, T), (57.4, B), (54.0, B)],         # thin right leg
]

def svg():
    poly = lambda pts, c: '<polygon fill="%s" points="%s"/>' % (c, " ".join("%g,%g" % p for p in pts))
    body = "".join(poly(p, TEAL) for p in V) + "".join(poly(p, PINK) for p in M)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            '<rect width="64" height="64" rx="13" fill="%s"/>%s</svg>\n' % (BG, body))

def png(size, rounded=True, pad=0.0):
    ss = 8; S = size * ss
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if rounded: d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 13 / 64), fill=BG)
    else: d.rectangle([0, 0, S, S], fill=BG)
    k = S * (1 - 2 * pad) / 64; o = S * pad
    tr = lambda pts: [(o + x * k, o + y * k) for x, y in pts]
    for p in V: d.polygon(tr(p), fill=TEAL)
    for p in M: d.polygon(tr(p), fill=PINK)
    return im.resize((size, size), Image.LANCZOS)

(OUT / "favicon.svg").write_text(svg())
png(32).save(OUT / "favicon-32.png")
png(48).save(OUT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
png(180, rounded=False, pad=0.08).convert("RGB").save(OUT / "apple-touch-icon.png")   # iOS rounds the corners itself
png(512, rounded=False, pad=0.1).convert("RGB").save(OUT / "icon-512.png")
print("icons written")
