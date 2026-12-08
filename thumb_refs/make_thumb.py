"""Beginner video thumbnail (1280x720) from real game assets: Prontera field screenshot, Monk, Baphomet,
Angeling and the official logo. Run: py -3.14 make_thumb.py  (needs Pillow; sprites already exported here)."""
import math, os, random
from PIL import Image, ImageFilter, ImageChops, ImageEnhance, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, n)
W, H = 1280, 720
random.seed(4)


def glow_from_alpha(sprite, rgb, grow, blur, strength=1.0):
    """Soft coloured halo following the sprite's silhouette."""
    pad = grow + blur * 3
    a = Image.new("L", (sprite.width + 2 * pad, sprite.height + 2 * pad), 0)
    a.paste(sprite.split()[3], (pad, pad))
    if grow:
        a = a.filter(ImageFilter.MaxFilter(grow * 2 + 1))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: min(255, int(v * strength)))
    g = Image.new("RGBA", a.size, rgb + (0,)); g.putalpha(a)
    return g, pad


def screen(base, layer, pos):
    """Additive-ish light: screen-blend an RGBA layer onto base."""
    big = Image.new("RGBA", base.size, (0, 0, 0, 0)); big.alpha_composite(layer, pos)
    rgb = Image.new("RGB", base.size, (0, 0, 0))
    rgb.paste(big.convert("RGB"), (0, 0), big.split()[3])
    return Image.merge("RGBA", (*ImageChops.screen(base.convert("RGB"), rgb).split(), Image.new("L", base.size, 255)))


# ---- background: clean field patch from the screenshot ----
shot = Image.open(P("prontera_shot.webp")).convert("RGB")
patch = shot.crop((905, 160, 1005, 380))                      # plain dirt path
m = Image.new("L", patch.size, 0); ImageDraw.Draw(m).rounded_rectangle((8, 8, patch.width - 8, patch.height - 8), 30, fill=255)
shot.paste(patch, (757, 280), m.filter(ImageFilter.GaussianBlur(8)))     # hides the player + the poring next to her
gr = shot.crop((560, 520, 680, 610)); gm = Image.new("L", gr.size, 0); ImageDraw.Draw(gm).ellipse((6, 6, gr.width - 6, gr.height - 6), fill=255)
shot.paste(gr, (455, 620), gm.filter(ImageFilter.GaussianBlur(10)))     # hides the red monster on the grass
bg = shot.crop((330, 150, 1350, 724)).resize((W, H), Image.BILINEAR)
bg = bg.filter(ImageFilter.GaussianBlur(2.2))
bg = ImageEnhance.Brightness(bg).enhance(1.0)
bg = ImageEnhance.Color(bg).enhance(1.25).convert("RGBA")
# vignette
vig = Image.new("L", (W, H), 0); d = ImageDraw.Draw(vig)
for i in range(60):
    t = i / 60; d.rectangle((int(-80 + t * 260), int(-60 + t * 180), int(W + 80 - t * 260), int(H + 60 - t * 180)), fill=int(255 * min(1, t * 1.6)))
vig = vig.filter(ImageFilter.GaussianBlur(70))
bg = Image.composite(bg, Image.new("RGBA", (W, H), (10, 6, 14, 255)), vig)

# ---- Baphomet: huge, dark, red eyes, behind everything ----
bap = Image.open(P("baphomet.png"))                           # exported at 6x
BS = 5.5
bap = bap.resize((int(bap.width / 6 * BS), int(bap.height / 6 * BS)), Image.NEAREST)
dark = Image.new("RGBA", bap.size, (14, 4, 16, 255)); dark.putalpha(bap.split()[3])
bap_dark = Image.blend(bap, dark, 0.84).filter(ImageFilter.GaussianBlur(1.3))
bap_dark.putalpha(bap_dark.split()[3].point(lambda v: v * 94 // 100))
red, rp = glow_from_alpha(bap, (210, 25, 45), 9, 26, 1.7)
bx, by = 620, 95
bg = screen(bg, red, (bx - rp, by - rp))
bg.alpha_composite(bap_dark, (bx, by))
for ex, ey in ((60, 51),):                                     # eye on the 1x sprite (facing left)
    cx, cy = bx + int(ex * BS), by + int(ey * BS)
    eye = Image.new("RGBA", (120, 120), (0, 0, 0, 0)); ImageDraw.Draw(eye).ellipse((40, 48, 80, 72), fill=(255, 40, 40, 255))
    eg = eye.filter(ImageFilter.GaussianBlur(10))
    for _ in range(3): bg = screen(bg, eg, (cx - 60, cy - 60))
    ImageDraw.Draw(bg).rectangle((cx - 8, cy - 4, cx + 8, cy + 4), fill=(255, 150, 140, 255))

# ---- Monk: big, golden aura ----
monk = Image.open(P("monk_m.png"))                            # 6x
mx, my = 115, H - monk.height - 8
# rising flame streaks behind him
fl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fl)
cx0, base = mx + monk.width // 2, my + monk.height - 40
base = my + monk.height // 2
for _ in range(46):
    x = cx0 + random.gauss(0, monk.width * 0.3); top = my - random.randint(-40, 130); w = random.randint(14, 34)
    col = random.choice([(255, 214, 90, 215), (255, 240, 170, 190), (255, 170, 50, 180)])
    fd.polygon([(x - w, base), (x + w, base), (x + random.randint(-12, 12), top)], fill=col)
fl = fl.filter(ImageFilter.GaussianBlur(11))
bg = screen(bg, fl, (0, 0))
bg = screen(bg, fl, (0, 0))
g1, p1 = glow_from_alpha(monk, (255, 200, 70), 26, 34, 1.3)
g2, p2 = glow_from_alpha(monk, (255, 245, 200), 8, 10, 1.6)
bg = screen(bg, g1, (mx - p1, my - p1)); bg = screen(bg, g2, (mx - p2, my - p2))
bg.alpha_composite(monk, (mx, my))
# sparkles
sd = ImageDraw.Draw(bg)
for _ in range(26):
    x = int(cx0 + random.gauss(0, 190)); y = random.randint(my - 60, my + monk.height - 60); r = random.choice([3, 4, 6, 9])
    c = (255, 246, 200, 255)
    sd.polygon([(x, y - r * 2), (x + r // 3, y), (x, y + r * 2), (x - r // 3, y)], fill=c)
    sd.polygon([(x - r * 2, y), (x, y - r // 3), (x + r * 2, y), (x, y + r // 3)], fill=c)

# ---- logo + Angeling on its right ----
logo = Image.open(P("logo_title.png")); lw = 470; logo = logo.resize((lw, logo.height * lw // logo.width), Image.LANCZOS)
lx, ly = 630, 6
bg.alpha_composite(logo, (lx, ly))
ang = Image.open(P("angeling.png")); ang = ang.resize((ang.width // 2, ang.height // 2), Image.NEAREST)   # 3x
ag, ap = glow_from_alpha(ang, (255, 220, 240), 4, 14, 1.0)
ax, ay = lx + lw - 30, ly + 70
bg = screen(bg, ag, (ax - ap, ay - ap)); bg.alpha_composite(ang, (ax, ay))

bg.convert("RGB").save(P("thumbnail_beginner.png"))
print("saved", P("thumbnail_beginner.png"))
