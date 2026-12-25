#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Painter for "One Image: Dog Pretending It Never Touched the Sofa
Cushion".

The scene, in one breath: a living-room sofa with one seat cushion
exploded -- its torn shell slumped open, stuffing everywhere -- and
in the middle of the wreckage, on the rug in front of the sofa,
sits a golden retriever. Chest out, chin up, front paws neat, eyes
wide and round and fixed on the ceiling corner, wearing a hat of
cushion fluff and an expression of total, transparent innocence.

Everything is drawn from fixed coordinates with Pillow; the two
fluff scatters use a fixed-seed generator, so every run of this
program writes a byte-identical PNG. The picture is painted at
four times its final size and downscaled once, which keeps the
edges smooth.

Semi-transparent shading is painted on its own layer and merged
with alpha_composite: in this environment Pillow blends a
translucent colour drawn straight onto an RGB image by replacing
pixels instead of blending them, which ruins soft shadows.

Run it with:  python3 artwork.py [output.png]
"""

import random
import sys

from PIL import Image, ImageDraw

S = 4                      # supersample factor
W = 1024 * S               # canvas size while painting
H = 1024 * S

# ----------------------------------------------------------------
# palette
# ----------------------------------------------------------------
WALL = (243, 228, 203)
WALL_SHADE = (233, 211, 178)
FLOOR = (178, 134, 94)
FLOOR_LINE = (156, 114, 78)
RUG = (168, 74, 66)
RUG_RING = (146, 58, 52)
SOFA = (52, 106, 108)
SOFA_DARK = (38, 82, 86)
SOFA_LIGHT = (74, 130, 132)
SOFA_SEAM = (30, 66, 70)
CUSHION_IN = (96, 152, 150)
FABRIC_SCRAP = (64, 122, 124)
FLUFF = (252, 248, 240)
FLUFF_SHADE = (226, 218, 204)
FLUFF_LINE = (206, 196, 178)
GOLD = (233, 176, 96)
GOLD_DARK = (205, 142, 66)
GOLD_DEEP = (178, 116, 50)
CREAM = (250, 228, 182)
NOSE = (62, 42, 38)
EYE = (52, 34, 24)
TONGUE = (232, 138, 138)
WHITE = (255, 255, 255)


def sc(box):
    """Scale a box or point list from final-image to canvas units."""
    if isinstance(box, (int, float)):
        return box * S
    return tuple(v * S for v in box)


class Painter:
    def __init__(self):
        self.img = Image.new("RGB", (W, H), WALL)
        self.d = ImageDraw.Draw(self.img)
        self.shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.sd = ImageDraw.Draw(self.shade)

    # -- basic shapes on the main layer ---------------------------
    def ell(self, box, fill, outline=None, width=1):
        self.d.ellipse(sc(box), fill=fill, outline=outline,
                       width=max(1, int(width * S)))

    def rect(self, box, fill, outline=None, width=1):
        self.d.rectangle(sc(box), fill=fill, outline=outline,
                         width=max(1, int(width * S)))

    def rrect(self, box, radius, fill, outline=None, width=1):
        self.d.rounded_rectangle(sc(box), radius=radius * S, fill=fill,
                                 outline=outline,
                                 width=max(1, int(width * S)))

    def poly(self, pts, fill, outline=None):
        self.d.polygon([sc(p) for p in pts], fill=fill, outline=outline)

    def line(self, pts, fill, width=3, joint="curve"):
        self.d.line([sc(p) for p in pts], fill=fill,
                    width=max(1, int(width * S)), joint=joint)

    def arc(self, box, start, end, fill, width=3):
        self.d.arc(sc(box), start, end, fill=fill,
                   width=max(1, int(width * S)))

    def pie(self, box, start, end, fill):
        self.d.pieslice(sc(box), start, end, fill=fill)

    # -- soft shadow on the alpha layer ---------------------------
    def soft_ell(self, box, alpha=70):
        self.sd.ellipse(sc(box), fill=(70, 48, 30, alpha))

    def flush(self):
        """Merge the shade layer now, so a shadow painted at this
        point lands under everything drawn afterwards instead of
        over the finished picture."""
        self.img = Image.alpha_composite(self.img.convert("RGBA"),
                                         self.shade).convert("RGB")
        self.d = ImageDraw.Draw(self.img)
        self.shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.sd = ImageDraw.Draw(self.shade)

    def finish(self):
        self.img = Image.alpha_composite(self.img.convert("RGBA"),
                                         self.shade).convert("RGB")
        return self.img.resize((1024, 1024), Image.LANCZOS)


# ----------------------------------------------------------------
# fluff: one puff is a knot of overlapping circles with a shaded
# underside; a mound is several puffs of graded sizes in a row.
# ----------------------------------------------------------------
def puff(p, cx, cy, r, seed_bumps=((-0.55, 0.18, 0.62), (0.0, -0.28, 0.78),
                                  (0.55, 0.14, 0.66), (-0.28, -0.05, 0.7),
                                  (0.3, -0.02, 0.72))):
    # shaded underside first
    p.ell((cx - r, cy - r * 0.45, cx + r, cy + r * 0.75), FLUFF_SHADE)
    for dx, dy, k in seed_bumps:
        p.ell((cx + (dx - k) * r, cy + (dy - k) * r * 0.92,
               cx + (dx + k) * r, cy + (dy + k) * r * 0.92), FLUFF)
    p.ell((cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.3),
          FLUFF)


def mound(p, cx, cy, r):
    puff(p, cx - r * 0.95, cy + r * 0.18, r * 0.62)
    puff(p, cx + r * 0.95, cy + r * 0.18, r * 0.66)
    puff(p, cx, cy, r)


# ----------------------------------------------------------------
# the room
# ----------------------------------------------------------------
def room(p):
    p.rect((0, 0, 1024, 640), WALL)
    p.rect((0, 596, 1024, 640), WALL_SHADE)          # skirting shadow
    p.rect((0, 640, 1024, 1024), FLOOR)
    for x in (128, 384, 640, 896):                    # floorboards
        p.line([(x, 648), (x - 30, 1024)], FLOOR_LINE, 4)
    p.line([(0, 642), (1024, 642)], FLOOR_LINE, 5)
    # rug
    p.ell((92, 742, 932, 1006), RUG_RING)
    p.ell((112, 754, 912, 994), RUG)
    p.ell((212, 796, 812, 962), RUG_RING)
    p.ell((232, 806, 792, 952), RUG)
    # a picture frame on the wall, slightly crooked from the blast
    p.poly([(742, 120), (950, 104), (956, 268), (748, 284)], (196, 158, 110))
    p.poly([(758, 134), (936, 120), (941, 254), (763, 268)], (250, 244, 228))
    p.poly([(763, 240), (820, 168), (872, 214), (906, 150), (938, 252)],
           (168, 196, 168))
    p.ell((792, 152, 824, 184), (246, 205, 105))


# ----------------------------------------------------------------
# the sofa, with its exploded right-hand cushion
# ----------------------------------------------------------------
def sofa(p):
    # ground shadow first, merged before the sofa covers it
    p.soft_ell((120, 690, 920, 760), 60)
    p.flush()
    p.rrect((120, 300, 904, 560), 60, SOFA)                       # backrest
    p.rrect((120, 300, 904, 560), 60, None, SOFA_DARK, 5)
    p.line([(512, 322), (512, 540)], SOFA_SEAM, 5)                # back seam
    p.rrect((84, 470, 218, 700), 52, SOFA)                        # left arm
    p.rrect((806, 470, 940, 700), 52, SOFA)                       # right arm
    p.rrect((84, 470, 218, 700), 52, None, SOFA_DARK, 5)
    p.rrect((806, 470, 940, 700), 52, None, SOFA_DARK, 5)
    p.rrect((150, 560, 874, 700), 30, SOFA_DARK)                  # seat base
    # left cushion: intact but shoved sideways by the blast
    p.rrect((196, 548, 486, 668), 34, SOFA_LIGHT)
    p.rrect((196, 548, 486, 668), 34, None, SOFA_DARK, 4)
    # right cushion: exploded. A deflated shell, split along the top,
    # leaning against the right arm with its insides coming out.
    p.poly([(548, 648), (580, 512), (700, 472), (820, 512),
            (846, 648), (828, 672), (572, 672)], CUSHION_IN)
    p.line([(580, 512), (700, 472), (820, 512)], SOFA_DARK, 6)
    p.line([(548, 648), (572, 672), (828, 672), (846, 648)], SOFA_DARK, 5)
    # one torn flap of shell fabric hanging down the front
    p.poly([(640, 560), (716, 548), (706, 640), (668, 668), (646, 616)],
           FABRIC_SCRAP)
    p.line([(640, 560), (646, 616), (668, 668)], SOFA_DARK, 4)
    # the jagged tear: two fabric lips with zigzag edges
    p.poly([(600, 528), (640, 486), (668, 522), (700, 478), (732, 520),
            (762, 484), (796, 528), (742, 540), (700, 512), (652, 542)],
           FABRIC_SCRAP)
    # fluff bursting out of the tear and spilling down the seat --
    # kept small enough that the torn shell stays readable
    puff(p, 700, 492, 40)
    puff(p, 640, 520, 30)
    puff(p, 762, 522, 32)
    puff(p, 668, 596, 36)
    puff(p, 756, 610, 30)
    puff(p, 706, 644, 34)
    # fluff that landed on the backrest and arms
    puff(p, 300, 330, 40)
    puff(p, 838, 452, 38)
    puff(p, 150, 462, 36)


# ----------------------------------------------------------------
# the dog: a golden retriever sitting very, very innocently
# ----------------------------------------------------------------
def dog(p):
    cx = 472                                     # dog centre line
    # ground shadow first, merged before the dog covers it
    p.soft_ell((cx - 210, 884, cx + 216, 972), 80)
    p.flush()
    # tail, curled round on the rug to the dog's left, fluff on it
    p.poly([(cx - 178, 872), (cx - 268, 856), (cx - 292, 902),
            (cx - 236, 944), (cx - 150, 930)], GOLD_DARK)
    p.ell((cx - 300, 848, cx - 176, 936), GOLD_DARK)
    # haunches
    p.ell((cx - 208, 700, cx - 40, 924), GOLD)
    p.ell((cx + 40, 700, cx + 208, 924), GOLD)
    p.ell((cx - 208, 700, cx - 40, 924), None, GOLD_DEEP, 4)
    p.ell((cx + 40, 700, cx + 208, 924), None, GOLD_DEEP, 4)
    # hind paws, toes out
    p.ell((cx - 224, 884, cx - 96, 950), GOLD)
    p.ell((cx + 96, 884, cx + 224, 950), GOLD)
    for dx in (-176, -140, 140, 176):
        p.line([(cx + dx, 902), (cx + dx, 930)], GOLD_DEEP, 4)
    # body and cream chest
    p.poly([(cx - 128, 560), (cx + 128, 560), (cx + 168, 916),
            (cx - 168, 916)], GOLD)
    p.ell((cx - 130, 500, cx + 130, 720), GOLD)
    p.ell((cx - 92, 560, cx + 92, 918), CREAM)
    # front legs, straight and very proper
    p.rrect((cx - 96, 700, cx - 34, 928), 26, GOLD)
    p.rrect((cx + 34, 700, cx + 96, 928), 26, GOLD)
    # front paws; the right one rests on a scrap of torn cushion
    p.poly([(cx + 84, 922), (cx + 196, 906), (cx + 210, 952),
            (cx + 96, 966)], FABRIC_SCRAP)
    puff(p, cx + 190, 920, 26)
    p.ell((cx - 112, 908, cx - 18, 962), GOLD)
    p.ell((cx + 18, 908, cx + 112, 962), GOLD)
    for dx in (-76, -48, 48, 76):
        p.line([(cx + dx, 922), (cx + dx, 948)], GOLD_DEEP, 4)
    # ears: long, darker, framing the head
    p.ell((cx - 196, 356, cx - 96, 620), GOLD_DARK)
    p.ell((cx + 96, 356, cx + 196, 620), GOLD_DARK)
    p.ell((cx - 196, 356, cx - 96, 620), None, GOLD_DEEP, 4)
    p.ell((cx + 96, 356, cx + 196, 620), None, GOLD_DEEP, 4)
    # head, chin up
    p.ell((cx - 148, 300, cx + 148, 580), GOLD)
    # muzzle
    p.ell((cx - 84, 452, cx + 84, 592), CREAM)
    p.ell((cx - 46, 452, cx + 46, 522), NOSE)
    p.ell((cx - 30, 462, cx - 2, 482), (110, 84, 78))     # nose shine
    p.arc((cx - 40, 500, cx + 40, 566), 20, 160, NOSE, 5)  # small smile
    # raised innocent brow patches
    p.ell((cx - 118, 356, cx - 38, 402), CREAM)
    p.ell((cx + 38, 356, cx + 118, 402), CREAM)
    # eyes: big, round, pupils rolled up -- the classic "who, me?"
    for sgn in (-1, 1):
        ex = cx + sgn * 76
        p.ell((ex - 30, 396, ex + 30, 462), WHITE)
        p.ell((ex - 21, 388, ex + 21, 440), EYE)
        p.ell((ex - 8, 394, ex + 8, 412), WHITE)
        p.ell((ex + 6, 420, ex + 14, 430), WHITE)
    # fluff worn as evidence: a hat, a moustache puff, bits on the ears
    mound(p, cx, 292, 54)
    puff(p, cx - 158, 420, 30)
    puff(p, cx + 160, 402, 26)
    puff(p, cx, 470, 20)
    puff(p, cx - 120, 640, 30)
    puff(p, cx + 128, 700, 26)


# ----------------------------------------------------------------
# the fallout: mounds around the dog, scatters, drifting puffs
# ----------------------------------------------------------------
def fallout(p):
    # mounds the dog is sitting in, and heaps on the rug
    mound(p, 268, 908, 62)
    mound(p, 762, 926, 54)
    mound(p, 838, 852, 46)
    mound(p, 168, 812, 40)
    mound(p, 620, 812, 38)
    # scattered puffs on floor and sofa, fixed seed
    rng = random.Random(20261226)
    for _ in range(26):
        x = rng.uniform(90, 950)
        y = rng.uniform(700, 985)
        r = rng.uniform(14, 30)
        puff(p, x, y, r)
    # puffs still drifting in the air
    for (x, y, r) in ((180, 240, 30), (330, 150, 22), (700, 190, 26),
                      (872, 300, 20), (120, 430, 18), (920, 520, 22),
                      (560, 120, 18), (250, 560, 16)):
        puff(p, x, y, r)


def main():
    p = Painter()
    room(p)
    sofa(p)
    dog(p)
    fallout(p)
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    p.finish().save(out, format="PNG")


if __name__ == "__main__":
    main()
