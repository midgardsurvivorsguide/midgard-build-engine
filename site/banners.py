"""Pixel-art card banners built from the game's own sprites and effect textures. Output: site/banners/<id>.png (1x pixels, CSS scales them)."""
import io, json, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import sprites as sp

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "banners")
W, H = 400, 128         # native 1x pixels, like the game


def bands(top, bottom, n, w=W, h=H):
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    for i in range(n):
        t = i / (n - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3)) + (255,)
        d.rectangle((0, round(i * h / n), w, round((i + 1) * h / n)), fill=c)
    return im


def shadow(im, x, y, w, alpha=90):
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse((x - w // 2, y - 4, x + w // 2, y + 4), fill=(0, 0, 0, alpha))
    im.alpha_composite(layer)


def foot_x(sprite):
    """Horizontal centre of the feet (bottom 12 rows of opaque pixels), so wings and weapons don't shift the body."""
    a = sprite.split()[3]; w, h = sprite.size
    bottom = a.getbbox()[3]
    xs = [x for y in range(max(0, bottom - 12), bottom) for x in range(w) if a.getpixel((x, y)) > 40]
    return round(sum(xs) / len(xs)) if xs else w // 2


def place(im, sprite, cx, foot, dy=4):
    im.alpha_composite(sprite, (cx - foot_x(sprite), foot - sprite.height + dy))


def put(im, pair, cx, foot, gap=22, sw=28, alpha=110):
    """Male on the left, female on the right, both standing on the same floor line."""
    for dx, c in zip((-gap, gap), pair):
        shadow(im, cx + dx, foot, sw, alpha)
        place(im, c, cx + dx, foot)


def tinted(sprite, rgb, alpha):
    """Translucent, colour-washed copy that keeps the sprite's detail (Mirror Image shadow)."""
    base = sprite.convert("RGB")
    wash = Image.new("RGB", sprite.size, rgb)
    out = Image.blend(base, wash, 0.55).convert("RGBA")
    out.putalpha(sprite.split()[3].point(lambda v: v * alpha // 255))
    return out


def aura_textures():
    p = sp.packs()
    meta = json.loads(p.get("assets/ro/effects/aura.json"))
    raw, _ = p.image("assets/ro/effects/aura.png")
    sheet = Image.open(io.BytesIO(raw)).convert("RGBA")
    return [sheet.crop((x, y, x + w, y + h)) for x, y, w, h in meta["textures"]]


def add_glow(base, tex, center, size, rgb, strength=1.0):
    g = tex.resize((size, size), Image.BILINEAR).convert("RGB")
    g = ImageChops.multiply(g, Image.new("RGB", g.size, rgb))
    if strength != 1.0:
        g = g.point(lambda v: min(255, int(v * strength)))
    layer = Image.new("RGB", base.size, (0, 0, 0))
    layer.paste(g, (center[0] - size // 2, center[1] - size // 2))
    rgb_base = ImageChops.add(base.convert("RGB"), layer)
    out = rgb_base.convert("RGBA"); out.putalpha(255)
    return out


def beginner(pair):
    random.seed(7)
    im = bands((96, 150, 222), (178, 214, 245), 7)
    d = ImageDraw.Draw(im)
    for cx, cy, cw in [(40, 22, 30), (150, 12, 22), (250, 30, 34), (360, 16, 24)]:      # pixel clouds
        d.rectangle((cx, cy, cx + cw, cy + 4), fill=(250, 252, 255, 255))
        d.rectangle((cx + 4, cy - 3, cx + cw - 6, cy), fill=(250, 252, 255, 255))
    d.rectangle((0, 88, W, 96), fill=(108, 170, 84, 255))               # far hills
    for x in range(0, W, 18):
        d.rectangle((x, 84, x + 10, 88), fill=(108, 170, 84, 255))
    d.rectangle((0, 96, W, H), fill=(84, 150, 64, 255))                  # field
    for y in range(98, H, 4):
        for x in range((y * 3) % 7, W, 7):
            d.point((x, y), fill=(70, 128, 52, 255))
    for _ in range(40):                                                  # flowers
        x, y = random.randrange(0, W), random.randrange(98, H - 2)
        d.point((x, y), fill=random.choice([(250, 240, 120, 255), (250, 160, 190, 255), (255, 255, 255, 255)]))
    cx = W - 80; foot = 121
    put(im, pair, cx, foot, sw=30, alpha=90)
    return im


def advanced(pair, tex, ghosts):
    random.seed(11)
    im = bands((28, 10, 22), (88, 18, 30), 8)
    d = ImageDraw.Draw(im)
    for _ in range(110):                                                 # embers
        x, y = random.randrange(0, W), random.randrange(0, 100)
        d.point((x, y), fill=random.choice([(255, 120, 90, 255), (255, 200, 120, 255), (200, 90, 255, 255)]))
    d.rectangle((0, 102, W, H), fill=(36, 14, 22, 255))                  # stone floor
    for x in range(0, W, 14):
        d.line((x, 102, x + 8, H), fill=(52, 20, 30, 255))
    cx = W - 110; foot = 121
    big = next(t for t in tex if t.width == 256)
    im = add_glow(im, big, (cx, foot - 50), 230, (255, 70, 60), 1.0)
    d2 = ImageDraw.Draw(im)
    for _ in range(70):                                                  # aura flames (pixel streaks)
        x = cx + random.randint(-52, 52); h = random.randint(3, 9); y = foot - random.randint(6, 96)
        d2.rectangle((x, y, x, y + h), fill=random.choice([(255, 90, 70, 255), (255, 150, 90, 255), (255, 210, 140, 255)]))
    d = ImageDraw.Draw(im)
    d.ellipse((cx - 58, foot - 7, cx + 58, foot + 7), outline=(255, 90, 80, 255))
    for dx, g in zip((-80, 80), ghosts):                                 # Mirror Image shadows
        place(im, tinted(g, (120, 80, 220), 150), cx + dx, foot, 2)
    put(im, pair, cx, foot, sw=32, alpha=120)
    return im


def intermediate(pair, ghosts):
    """Dusk on the road: the Kagerou has her daggers and two shadows, but no full aura yet."""
    random.seed(17)
    im = bands((44, 34, 88), (236, 132, 92), 9)
    d = ImageDraw.Draw(im)
    d.ellipse((60, 70, 100, 110), fill=(255, 196, 120, 255))             # setting sun
    for x in range(0, W, 3):                                             # far ridge
        h = 10 + int(6 * abs(((x // 40) % 2) - (x % 40) / 40))
        d.rectangle((x, 92 - h, x + 2, 96), fill=(70, 46, 84, 255))
    d.rectangle((0, 96, W, H), fill=(58, 40, 52, 255))                   # road
    for y in range(100, H, 5):
        for x in range((y * 5) % 9, W, 9):
            d.point((x, y), fill=(76, 52, 62, 255))
    for _ in range(36):                                                  # poison motes
        x, y = W - 110 + random.randint(-70, 70), random.randint(30, 115)
        d.point((x, y), fill=random.choice([(150, 230, 110, 255), (190, 120, 240, 255)]))
    cx = W - 110; foot = 121
    for dx, g in zip((-74, 74), ghosts):
        place(im, tinted(g, (120, 80, 220), 130), cx + dx, foot, 2)
    put(im, pair, cx, foot)
    return im


def champion_holy(pair, tex):
    """Quadrille Champion: golden holy burst behind a Champion with a mace and wings."""
    random.seed(23)
    im = bands((24, 16, 40), (120, 84, 40), 8)
    d = ImageDraw.Draw(im)
    for _ in range(120):                                                 # holy motes
        x, y = random.randrange(0, W), random.randrange(0, 100)
        d.point((x, y), fill=random.choice([(255, 236, 160, 255), (255, 250, 220, 255), (255, 200, 110, 255)]))
    d.rectangle((0, 102, W, H), fill=(52, 36, 30, 255))                  # stone floor
    for x in range(0, W, 14):
        d.line((x, 102, x + 8, H), fill=(74, 52, 38, 255))
    cx = W - 90; foot = 121
    big = next(t for t in tex if t.width == 256)
    im = add_glow(im, big, (cx, foot - 48), 240, (255, 210, 110), 1.1)
    d2 = ImageDraw.Draw(im)
    for r in (60, 76):                                                   # holy burst rings
        d2.ellipse((cx - r, foot - 8 - r // 6, cx + r, foot + r // 6 - 4), outline=(255, 236, 170, 255))
    for _ in range(60):                                                  # rising light streaks
        x = cx + random.randint(-60, 60); h = random.randint(4, 12); y = foot - random.randint(8, 100)
        d2.rectangle((x, y, x, y + h), fill=random.choice([(255, 240, 190, 255), (255, 215, 120, 255), (255, 255, 235, 255)]))
    for k in range(4):                                                   # cross sparkles (Signum)
        x, y = cx + random.choice([-72, -58, 58, 72]), foot - random.randint(40, 90)
        d2.line((x - 3, y, x + 3, y), fill=(255, 250, 220, 255)); d2.line((x, y - 4, x, y + 4), fill=(255, 250, 220, 255))
    put(im, pair, cx, foot, sw=32, alpha=120)
    return im


def champion_dusk(pair, tex):
    """Intermediate Champion: Glast Heim at dusk, a softer holy glow, no wings yet (Hell 15 gear)."""
    random.seed(29)
    im = bands((30, 24, 52), (150, 96, 70), 9)
    d = ImageDraw.Draw(im)
    for x in range(0, W, 3):                                             # ruined towers on the horizon
        h = 8 + (18 if (x // 26) % 5 == 0 else 0) + int(5 * abs(((x // 34) % 2) - (x % 34) / 34))
        d.rectangle((x, 94 - h, x + 2, 98), fill=(58, 42, 66, 255))
    d.rectangle((0, 98, W, H), fill=(50, 40, 44, 255))                   # graveyard path
    for y in range(102, H, 5):
        for x in range((y * 7) % 11, W, 11):
            d.point((x, y), fill=(66, 54, 58, 255))
    for _ in range(50):                                                  # faint holy motes
        x, y = W - 90 + random.randint(-60, 60), random.randint(30, 112)
        d.point((x, y), fill=random.choice([(255, 236, 160, 255), (255, 250, 220, 255)]))
    cx = W - 90; foot = 121
    big = next(t for t in tex if t.width == 256)
    im = add_glow(im, big, (cx, foot - 44), 170, (255, 214, 130), 0.7)
    d2 = ImageDraw.Draw(im)
    d2.ellipse((cx - 52, foot - 16, cx + 52, foot + 6), outline=(255, 232, 160, 255))   # one holy ring
    put(im, pair, cx, foot, sw=30, alpha=110)
    return im


# every final class in the game (0.2.7): id, body, head, weapon, sky top, sky bottom, glow
CLASSES = [
    ("lord_knight", "lord_knight", "head_m", "weapon_knight_sword", (22, 26, 48), (110, 48, 40), (255, 120, 80)),
    ("paladin", "paladin", "head_m", "weapon_crusader_sword", (30, 30, 50), (150, 130, 80), (255, 230, 150)),
    ("high_wizard", "high_wizard", "head_m", "weapon_wizard_rod", (14, 16, 50), (60, 40, 130), (120, 140, 255)),
    ("professor", "professor", "head_m", "weapon_sage_rod", (20, 30, 40), (60, 110, 110), (120, 230, 210)),
    ("sniper", "sniper", "head_m", "weapon_hunter_bow", (16, 36, 24), (70, 120, 60), (170, 240, 120)),
    ("clown", "clown", "head_m", "weapon_bard_bow", (40, 16, 48), (140, 60, 110), (255, 140, 220)),
    ("assassin_cross", "assassin_cross", "head_m", "weapon_katar", (20, 10, 30), (80, 30, 90), (200, 90, 255)),
    ("stalker", "stalker", "head_m", "weapon_rogue_dagger", (14, 14, 20), (60, 60, 74), (190, 190, 215)),
    ("high_priest", "high_priest", "head_m", "weapon_priest_mace", (36, 32, 56), (170, 150, 110), (255, 245, 190)),
    ("champion", "champion", "head_m", "weapon_monk_knuckle", (24, 16, 40), (120, 84, 40), (255, 210, 110)),
    ("whitesmith", "whitesmith", "head_m", "weapon_blacksmith_axe", (30, 18, 12), (150, 80, 30), (255, 170, 80)),
    ("creator", "creator", "head_m", "weapon_alchemist_axe", (16, 30, 20), (80, 130, 70), (180, 255, 150)),
    ("rebellion", "rebellion", "head_m", "weapon_rebellion_revolver", (30, 22, 16), (140, 100, 60), (255, 200, 120)),
    ("kagerou", "kagerou", "head_m", "weapon_kagerou_dagger", (28, 10, 22), (88, 18, 30), (255, 70, 60)),
    ("star_gladiator", "star_gladiator", "head_m", None, (20, 10, 40), (70, 40, 120), (255, 220, 120)),
    ("soul_linker", "soul_linker", "head_m", None, (12, 20, 40), (40, 80, 120), (150, 200, 255)),
    ("spirit_handler", "spirit_handler", "head_doram_m", "weapon_spirit_handler_foxtail", (16, 36, 30), (90, 150, 110), (200, 255, 180)),
    ("super_novice", "super_novice", "head_m", "weapon_sn_dagger", (40, 40, 60), (120, 120, 150), (255, 255, 255)),
]


def class_scene(pair, tex, top, bottom, glow, seed):
    """Class card banner: tinted night sky, motes, stone floor, a soft aura and the class sprite."""
    random.seed(seed)
    im = bands(top, bottom, 8)
    d = ImageDraw.Draw(im)
    light = tuple(min(255, c + 60) for c in glow)
    for _ in range(90):
        x, y = random.randrange(0, W), random.randrange(0, 100)
        d.point((x, y), fill=random.choice([glow + (255,), light + (255,), (255, 255, 255, 255)]))
    floor = tuple(max(0, int(c * .45)) for c in bottom)
    d.rectangle((0, 102, W, H), fill=floor + (255,))
    for x in range(0, W, 14):
        d.line((x, 102, x + 8, H), fill=tuple(min(255, int(c * 1.25) + 6) for c in floor) + (255,))
    cx = W - 90; foot = 121
    big = next(t for t in tex if t.width == 256)
    im = add_glow(im, big, (cx, foot - 48), 220, glow, .85)
    d = ImageDraw.Draw(im)
    d.ellipse((cx - 54, foot - 7, cx + 54, foot + 7), outline=glow + (255,))
    put(im, pair, cx, foot)
    return im


def class_chip(top, bottom, glow, seed, w=180, h=40):
    """Small strip for the home class bar: the class banner's sky, motes, floor and glow, without sprites."""
    random.seed(seed)
    im = bands(top, bottom, 5, w, h)
    d = ImageDraw.Draw(im)
    light = tuple(min(255, c + 60) for c in glow)
    for _ in range(26):
        d.point((random.randrange(0, w), random.randrange(0, h - 9)), fill=random.choice([glow + (255,), light + (255,), (255, 255, 255, 255)]))
    floor = tuple(max(0, int(c * .45)) for c in bottom)
    d.rectangle((0, h - 8, w, h), fill=floor + (255,))
    for x in range(0, w, 10):
        d.line((x, h - 8, x + 5, h), fill=tuple(min(255, int(c * 1.25) + 6) for c in floor) + (255,))
    glow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow_layer).ellipse((w - 70, -6, w + 10, h + 6), fill=glow + (70,))
    im.alpha_composite(glow_layer.filter(ImageFilter.GaussianBlur(10)))
    return im


class Looks:
    """Every character gets its own hairstyle (no style repeats across all banners) and a random hair dye."""
    def __init__(self, seed=2026):
        self.rng = random.Random(seed)
        self.left = {}

    def _hair(self, key, top):
        if not self.left.get(key):
            self.left[key] = self.rng.sample(range(1, top + 1), top)
        return self.left[key].pop()

    def spec(self, doram=False):
        """[(female, hair, colour)] for a male + female pair."""
        out = []
        for female in (False, True):
            key = ("doram_" if doram else "") + ("f" if female else "m")
            out.append((female, self._hair(key, 10 if doram else 42), self.rng.randint(1, 8)))
        return out


def pair(spec, body, weapon=None, robe=None, doram=False):
    return [sp.render(sp.look(body, f, h, c, weapon=weapon, robe=robe, doram=doram), 1) for f, h, c in spec]


def main():
    os.makedirs(OUT, exist_ok=True)
    tex = aura_textures()
    lk = Looks()
    beginner(pair(lk.spec(), "kagerou", "weapon_kagerou_dagger")).save(os.path.join(OUT, "kagerou-beginner.png"))
    inter = pair(lk.spec(), "kagerou", "weapon_kagerou_dagger")
    intermediate(inter, inter).save(os.path.join(OUT, "kagerou-intermediate.png"))
    adv = lk.spec()          # same looks for the winged pair and their Mirror Image shadows
    advanced(pair(adv, "kagerou", "weapon_kagerou_dagger", robe="robe_sword_wings_kagerou"), tex,
             pair(adv, "kagerou", "weapon_kagerou_dagger")).save(os.path.join(OUT, "kagerou-advanced.png"))
    champion_holy(pair(lk.spec(), "champion", "weapon_mace", robe="robe_sword_wings_champion"), tex).save(os.path.join(OUT, "champion-advanced.png"))
    for i, (cid, body, head, weapon, top, bottom, glow) in enumerate(CLASSES):
        doram = head.startswith("head_doram")
        class_scene(pair(lk.spec(doram), body, weapon, doram=doram), tex, top, bottom, glow, 100 + i).save(os.path.join(OUT, f"class-{cid}.png"))
    for i, (cid, body, head, weapon, top, bottom, glow) in enumerate(CLASSES):
        class_chip(top, bottom, glow, 300 + i).save(os.path.join(OUT, f"chip-{cid}.png"))
    champion_dusk(pair(lk.spec(), "champion", "weapon_mace"), tex).save(os.path.join(OUT, "champion-intermediate.png"))
    beginner(pair(lk.spec(), "monk", "weapon_mace")).save(os.path.join(OUT, "champion-beginner.png"))   # last, so the others keep their looks
    beginner(pair(lk.spec(), "priest", "weapon_priest_mace")).save(os.path.join(OUT, "high-priest-beginner.png"))
    print("banners:", len(os.listdir(OUT)), "hair styles used:", {k: (10 if "doram" in k else 42) - len(v) for k, v in lk.left.items()})


if __name__ == "__main__":
    main()
