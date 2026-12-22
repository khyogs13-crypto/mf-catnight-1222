#!/usr/bin/env python3
"""MOCHI, employee of the month: a sleepy orange cat works the 3 a.m.
shift at a convenience store, scanning his own can of tuna.
Drawn entirely with PIL shapes at 2x and downscaled for smooth edges.
Writes a 1024x1024 PNG to /output/entry.png (falls back to ./entry.png)."""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2                      # supersample factor
W = H = 1024 * S


def C(hexstr):
    h = hexstr.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# palette: deep teal night store, warm lamp glow, orange tabby
WALL_TOP, WALL_BOT = C("#123a4a"), C("#0b2733")
GLOW = C("#1d5a6b")
SHELF = C("#0e2f3d")
SHELF_EDGE = C("#2b7a8c")
COUNTER = C("#14606e")
COUNTER_TOP = C("#e8dcc3")
COUNTER_STRIPE = C("#f2b33d")
FUR = C("#f2994a")
FUR_DARK = C("#d97a2b")
FUR_LIGHT = C("#ffd9ae")
CREAM = C("#fff3e0")
PINK = C("#f28ba8")
INK = C("#20303a")
SHIRT = C("#1b9aaa")
SHIRT_DARK = C("#14707e")
APRON = C("#f4f1e6")
RED = C("#e4572e")
YELLOW = C("#ffd23f")
WHITE = C("#ffffff")


def font(size, bold=True):
    names = ["DejaVuSans-Bold.ttf"] if bold else ["DejaVuSans.ttf"]
    for base in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
        for n in names:
            try:
                return ImageFont.truetype(base + n, size * S)
            except OSError:
                pass
    return ImageFont.load_default()


def rr(d, box, r, **kw):
    d.rounded_rectangle([v * S for v in box], radius=r * S, **kw)


def el(d, box, **kw):
    d.ellipse([v * S for v in box], **kw)


def poly(d, pts, **kw):
    d.polygon([(x * S, y * S) for x, y in pts], **kw)


def line(d, pts, fill, w):
    d.line([(x * S, y * S) for x, y in pts], fill=fill, width=w * S, joint="curve")


def arc(d, box, a0, a1, fill, w):
    d.arc([v * S for v in box], a0, a1, fill=fill, width=w * S)


def text(d, xy, s, size, fill, anchor="mm", bold=True):
    d.text((xy[0] * S, xy[1] * S), s, font=font(size, bold), fill=fill, anchor=anchor)


def snack_shelf(d, x0, x1, seed):
    """Three rows of simple colourful packets/cans on a wall shelf unit."""
    palette = ["#e4572e", "#ffd23f", "#7bc950", "#4ea8de", "#ef6fb0",
               "#f2994a", "#9b5de5", "#00b4a2"]
    rr(d, (x0, 196, x1, 668), 18, fill=SHELF)
    rows = [300, 440, 580]
    for ri, base in enumerate(rows):
        rr(d, (x0 + 10, base, x1 - 10, base + 14), 6, fill=SHELF_EDGE)
        x = x0 + 22
        i = seed + ri * 3
        while x < x1 - 58:
            col = C(palette[i % len(palette)])
            if i % 3 == 2:      # a can
                rr(d, (x, base - 74, x + 44, base), 8, fill=col)
                rr(d, (x, base - 74, x + 44, base - 58), 8, fill=WHITE)
                el(d, (x + 12, base - 42, x + 32, base - 22), fill=WHITE)
                x += 58
            else:               # a packet
                rr(d, (x, base - 92, x + 52, base), 10, fill=col)
                rr(d, (x + 6, base - 78, x + 46, base - 58), 6, fill=WHITE)
                el(d, (x + 16, base - 44, x + 36, base - 24), fill=WHITE)
                x += 66
            i += 1


def draw():
    img = Image.new("RGB", (W, H), WALL_BOT)
    d = ImageDraw.Draw(img, "RGBA")

    # wall gradient + warm glow behind the cat
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)],
               fill=tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                          for i in range(3)))
    for r in range(430, 0, -10):
        a = int(70 * (1 - r / 430))
        el(d, (512 - r, 470 - r, 512 + r, 470 + r), fill=GLOW + (a,))

    # hanging sign + clock at 3 a.m.
    line(d, [(120, 0), (120, 66)], INK, 5)
    line(d, [(300, 0), (300, 66)], INK, 5)
    rr(d, (66, 66, 354, 150), 20, fill=C("#0e2f3d"), outline=YELLOW, width=5 * S)
    text(d, (210, 108), "OPEN 24 H", 46, YELLOW)
    el(d, (764, 36, 920, 192), fill=CREAM, outline=INK, width=9 * S)
    for k in range(12):
        a = math.radians(k * 30)
        x1, y1 = 842 + 60 * math.sin(a), 114 - 60 * math.cos(a)
        x2, y2 = 842 + 70 * math.sin(a), 114 - 70 * math.cos(a)
        line(d, [(x1, y1), (x2, y2)], INK, 6 if k % 3 == 0 else 3)
    line(d, [(842, 114), (842, 66)], INK, 9)           # minute hand up
    line(d, [(842, 114), (888, 114)], RED, 11)         # hour hand on 3
    el(d, (832, 104, 852, 124), fill=INK)

    # shelves of snacks flanking the cat
    snack_shelf(d, 36, 308, 0)
    snack_shelf(d, 716, 988, 5)

    # ---- the cat (behind the counter) ----
    # body in store uniform: teal polo + cream apron
    rr(d, (368, 560, 656, 820), 90, fill=SHIRT)
    poly(d, [(452, 566), (572, 566), (512, 640)], fill=SHIRT_DARK)   # collar V
    rr(d, (428, 648, 596, 820), 26, fill=APRON)
    line(d, [(428, 648), (596, 648)], C("#d8d2bd"), 6)
    rr(d, (462, 700, 540, 762), 12, outline=C("#d8d2bd"), width=5 * S)  # pocket
    line(d, [(522, 700), (522, 668)], RED, 9)          # pen in the pocket
    # name tag pinned on the apron: the whole joke's résumé
    rr(d, (486, 656, 592, 706), 10, fill=WHITE, outline=INK, width=4 * S)
    text(d, (539, 676), "MOCHI", 28, INK)
    text(d, (539, 697), "STAFF", 15, C("#8a8f98"))

    # ears
    poly(d, [(392, 330), (404, 196), (508, 272)], fill=FUR)
    poly(d, [(632, 330), (620, 196), (516, 272)], fill=FUR)
    poly(d, [(412, 306), (420, 232), (478, 276)], fill=PINK)
    poly(d, [(612, 306), (604, 232), (546, 276)], fill=PINK)

    # head
    el(d, (352, 252, 672, 592), fill=FUR)
    el(d, (428, 452, 596, 592), fill=FUR_LIGHT)        # muzzle patch
    # tabby stripes on forehead and cheeks
    for x in (452, 512, 572):
        line(d, [(x, 268), (x, 322)], FUR_DARK, 15)
    line(d, [(362, 420), (414, 432)], FUR_DARK, 12)
    line(d, [(662, 420), (610, 432)], FUR_DARK, 12)

    # tiny store cap, tilted like he has worn it for years
    cap = Image.new("RGBA", (340 * S, 170 * S), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cap)
    cd.pieslice([20 * S, 10 * S, 320 * S, 190 * S], 180, 360, fill=SHIRT_DARK + (255,))
    cd.rounded_rectangle([0, 96 * S, 340 * S, 128 * S], radius=16 * S,
                         fill=SHIRT + (255,))
    cd.ellipse([150 * S, 2 * S, 190 * S, 34 * S], fill=YELLOW + (255,))
    cap = cap.rotate(9, resample=Image.BICUBIC, expand=True)
    img.paste(cap, (int(342 * S), int(146 * S)), cap)
    d = ImageDraw.Draw(img, "RGBA")

    # sleepy professional face: heavy lids, flat mouth, one raised brow
    for cx in (446, 578):
        el(d, (cx - 34, 396, cx + 34, 452), fill=WHITE)
        el(d, (cx - 15, 408, cx + 15, 448), fill=INK)
        el(d, (cx - 5, 412, cx + 7, 426), fill=WHITE)
        # drooping eyelid covering the top half
        d.pieslice([(cx - 38) * S, 386 * S, (cx + 38) * S, 462 * S],
                   180, 360, fill=FUR)
        line(d, [(cx - 38, 424), (cx + 38, 424)], FUR_DARK, 7)
    line(d, [(404, 372), (486, 360)], FUR_DARK, 10)    # brow, unimpressed
    line(d, [(540, 356), (622, 368)], FUR_DARK, 10)
    # under-eye tiredness
    arc(d, (412, 448, 480, 486), 20, 160, FUR_DARK, 5)
    arc(d, (544, 448, 612, 486), 20, 160, FUR_DARK, 5)
    # nose + flat tired mouth + one fang of effort
    poly(d, [(494, 486), (530, 486), (512, 508)], fill=PINK)
    line(d, [(512, 508), (512, 522)], INK, 5)
    line(d, [(478, 530), (546, 530)], INK, 7)
    poly(d, [(528, 532), (544, 532), (536, 552)], fill=WHITE)
    # whiskers + blush
    for dy in (-14, 4, 22):
        line(d, [(420, 500 + dy), (330, 488 + dy * 2)], WHITE, 5)
        line(d, [(604, 500 + dy), (694, 488 + dy * 2)], WHITE, 5)
    el(d, (388, 470, 446, 506), fill=PINK + (110,))
    el(d, (578, 470, 636, 506), fill=PINK + (110,))

    # ---- counter ----
    rr(d, (0, 742, 1024, 1024), 0, fill=COUNTER)
    rr(d, (0, 742, 1024, 786), 0, fill=COUNTER_TOP)
    rr(d, (0, 786, 1024, 806), 0, fill=COUNTER_STRIPE)
    # his hand-written policy, taped to the counter front
    rr(d, (296, 846, 728, 968), 14, fill=CREAM)
    el(d, (318, 862, 342, 886), fill=RED)              # tape dots
    el(d, (682, 862, 706, 886), fill=RED)
    text(d, (512, 900), "NO REFUNDS", 50, INK)
    text(d, (512, 944), "— MOCHI, MANAGER", 27, C("#7a6a4f"))

    # till monitor on his right (viewer's left)
    rr(d, (150, 512, 392, 700), 18, fill=INK)
    rr(d, (168, 530, 374, 664), 10, fill=C("#bfe8d8"))
    text(d, (271, 566), "TUNA", 40, INK)
    text(d, (271, 616), "$1.99", 52, C("#14707e"))
    rr(d, (248, 700, 294, 748), 8, fill=INK)
    rr(d, (196, 740, 346, 758), 8, fill=INK)

    # coffee cup keeping him awake, steam curls
    rr(d, (56, 660, 128, 748), 12, fill=WHITE)
    rr(d, (56, 692, 128, 724), 6, fill=RED)
    rr(d, (50, 648, 134, 668), 8, fill=INK)
    for sx in (78, 106):                               # wavy steam curls
        pts = [(sx + 10 * math.sin((640 - y) / 13.0), y) for y in range(640, 588, -6)]
        line(d, pts, C("#cfe8ef"), 6)

    # scanner bed + the one item on the belt: his own tuna
    rr(d, (618, 716, 884, 762), 14, fill=C("#33424e"))
    rr(d, (668, 724, 834, 754), 8, fill=C("#10181f"))
    for i in range(5):                                  # red laser lines
        x = 688 + i * 32
        line(d, [(x, 726), (x + 14, 752)], RED, 5)
    # tuna can mid-scan
    rr(d, (706, 618, 798, 724), 14, fill=C("#4ea8de"))
    rr(d, (706, 618, 798, 652), 14, fill=C("#d7dee6"))
    el(d, (728, 662, 776, 706), fill=WHITE)             # little fish label
    poly(d, [(738, 684), (760, 670), (760, 698)], fill=C("#4ea8de"))
    poly(d, [(760, 684), (772, 674), (772, 694)], fill=C("#4ea8de"))
    el(d, (744, 678, 752, 686), fill=INK)

    # his paw, flat on top of the can, doing this for years
    line(d, [(636, 640), (716, 624)], FUR, 62)         # arm from sleeve
    rr(d, (596, 596, 668, 686), 30, fill=SHIRT)         # sleeve cuff
    el(d, (688, 578, 816, 648), fill=FUR)               # paw over the can
    for fx in (724, 756, 788):                          # toe beans lines
        line(d, [(fx, 600), (fx, 632)], FUR_DARK, 7)
    # other paw resting on the counter, bored
    line(d, [(396, 660), (420, 736)], FUR, 58)
    el(d, (378, 712, 470, 772), fill=FUR)
    for fx in (404, 430):
        line(d, [(fx, 736), (fx, 762)], FUR_DARK, 7)

    # a single sleepy "z" drifting up — almost asleep on the job
    text(d, (648, 196), "z", 50, C("#9fd8e8"))
    text(d, (694, 150), "z", 38, C("#9fd8e8"))
    text(d, (730, 112), "z", 28, C("#9fd8e8"))

    return img.resize((1024, 1024), Image.LANCZOS)


def main():
    img = draw()
    out = "/output/entry.png"
    try:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        img.save(out, optimize=True)
    except OSError:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
        img.save(out, optimize=True)
    print(f"wrote {out} {img.size[0]}x{img.size[1]} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
