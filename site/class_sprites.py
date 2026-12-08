"""Planner class sprites: the male + female game sprite of each class, with the hairstyle and hair dye picked to match
that class's background art (builds/model/planner_art/<id>.jpg). Output: site/planner/sprites/<id>.png (1x pixels, CSS scales).

Hair = (female, style, dye). Styles: 1..42 for humans, 1..10 for Doram. Dye 0 keeps the style's own colour; 1..8 are the
game's dyes (male: 1 blond, 2 lavender, 3 brown, 4 green, 5 blue, 6 white, 7 dark brown, 8 red;
female: 1 orange-blond, 2 lavender, 3 light brown, 4 green, 5 blue-silver, 6 cream, 7 brown, 8 red).
Change a class's art -> look at it again and update its line here, then run:  py -3.14 class_sprites.py  (needs Pillow)."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import banners as bn, sprites as sp
from PIL import Image

LOOKS = {
    "lord_knight": [(False, 5, 0), (True, 33, 1)],       # blond tousled / blond bob
    "paladin": [(False, 36, 0), (True, 31, 8)],          # long ash-blond / red spiky
    "high_wizard": [(False, 34, 0), (True, 8, 0)],       # pink swept / silver bob
    "professor": [(False, 35, 0), (True, 9, 0)],         # green spiky / long lavender
    "sniper": [(False, 6, 0), (True, 25, 8)],            # red spiky / pink
    "clown": [(False, 2, 0), (True, 15, 0)],             # red spiky / long brown
    "assassin_cross": [(False, 13, 0), (True, 4, 2)],    # dark-blond shaggy / silver-lilac short
    "stalker": [(False, 31, 6), (True, 20, 8)],          # long silver / long wavy pink
    "high_priest": [(False, 16, 0), (True, 18, 8)],      # silver short / long red
    "champion": [(False, 30, 7), (True, 15, 8)],         # dark spiky / auburn long
    "whitesmith": [(False, 19, 3), (True, 12, 7)],       # brown slicked / brown bob
    "creator": [(False, 34, 0), (True, 36, 0)],          # pink spiky / purple long
    "rebellion": [(False, 21, 0), (True, 3, 8)],         # dark blue / coral bob
    "kagerou": [(False, 28, 0), (True, 9, 0)],           # white spiky / long lavender
    "star_gladiator": [(False, 35, 0), (True, 6, 0)],    # green spiky / brown short
    "soul_linker": [(False, 14, 0), (True, 38, 0)],      # light-brown long / red-pink wavy
    "spirit_handler": [(False, 9, 0), (True, 8, 0)],     # cream-orange cat / orange tabby (Doram)
    "super_novice": [(False, 25, 0), (True, 37, 8)],     # silver messy / coral wavy
}


def pair_image(cid, gap=2):
    _, body, head, weapon, *_ = next(c for c in bn.CLASSES if c[0] == cid)
    doram = head.startswith("head_doram")
    a, b = [sp.render(sp.look(body, f, h, c, weapon=weapon, doram=doram), 0, 0, 1) for f, h, c in LOOKS[cid]]
    H = max(a.height, b.height)
    im = Image.new("RGBA", (a.width + b.width + gap, H), (0, 0, 0, 0))
    im.alpha_composite(a, (0, H - a.height)); im.alpha_composite(b, (a.width + gap, H - b.height))
    return im


def main():
    out = os.path.join(HERE, "planner", "sprites"); os.makedirs(out, exist_ok=True)
    for cid in LOOKS:
        pair_image(cid).save(os.path.join(out, cid + ".png"))
    print("class sprites:", len(LOOKS))


if __name__ == "__main__":
    main()
