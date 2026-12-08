"""Compose Midgard Survivors character sprites (body + head + robe + weapon) the way ro_sprite.gd draws them."""
import io, json, os, sys
sys.path.insert(0, r"<project>\esqueminhas")
import game_files as gf
from PIL import Image

_P = None


def packs():
    global _P
    if _P is None:
        _P = gf.Packs(r"<project>\MidgardSurvivors.pck")
    return _P


_PAL = None


def palettes():
    global _PAL
    if _PAL is None:
        _PAL = json.loads(packs().get("assets/ro/palettes.json"))
    return _PAL


def has_part(name, folder="assets/ro/sprites"):
    return f"{folder}/{name}.json" in packs().files


def load_part(name, folder="assets/ro/sprites"):
    """name may carry a palette like the game does: "head_f_7@hair_f_7_3" recolours the indexed pixels."""
    p = packs()
    base, _, pal_id = name.partition("@")
    meta = json.loads(p.get(f"{folder}/{base}.json"))
    raw, _ = p.image(f"{folder}/{meta['sheet']}")
    img = Image.open(io.BytesIO(raw)).convert("RGBA")
    if pal_id and pal_id in palettes():
        iraw, _ = p.image(f"{folder}/{base}.idx.png")
        idx = Image.open(io.BytesIO(iraw)).convert("L")
        if idx.size == img.size:
            pal = bytes.fromhex(palettes()[pal_id])
            px, ids = img.load(), idx.load()
            for y in range(img.height):
                for x in range(img.width):
                    c = ids[x, y]
                    if c:
                        a = px[x, y][3]
                        px[x, y] = (pal[c * 3], pal[c * 3 + 1], pal[c * 3 + 2], a)
    return {"name": name, "meta": meta, "img": img}


def look(body, female=False, hair=2, color=0, weapon=None, robe=None, doram=False):
    """Character parts the way RoAssets.styled_character picks them: gendered body/weapon/robe, hair style and dye."""
    g = "f" if female else "m"
    gend = lambda k: (k + "_f" if female and k and has_part(k + "_f") else k)
    race = "doram_" if doram else ""
    head = f"head_{race}{g}_{hair}"
    if not has_part(head):
        head = f"head_{race}{g}_1" if doram else "head_m"
    elif color and f"hair_{race}{g}_{hair}_{color}" in palettes():
        head += f"@hair_{race}{g}_{hair}_{color}"
    return character(gend(body), head, weapon=gend(weapon), robe=gend(robe))


def _layers(part, frame, offset, out, idx):
    frames = part["meta"]["frames"]
    for L in frame.get("layers", []):
        ref = int(L[2])
        if ref < 0 or ref >= len(frames):
            continue
        x, y, w, h = frames[ref]
        sx = sy = 1.0
        if len(L) >= 10:
            sx, sy = abs(L[8]), abs(L[9])
        size = (round(w * sx), round(h * sy))
        cx, cy = L[0] + offset[0], L[1] + offset[1]
        pos = (int(cx - size[0] / 2 // 1) if False else int((cx - size[0] / 2) // 1), int((cy - size[1] / 2) // 1))
        tint = tuple(int(v) for v in L[4:8]) if len(L) >= 8 else (255, 255, 255, 255)
        out.append(dict(part=idx, rect=(x, y, w, h), mirror=int(L[3]) != 0, pos=pos, size=size, tint=tint))


def draws(parts, action, frame=0):
    """parts[0] = body; others are dicts with optional attach ('anchor'|'origin') and behind (robe)."""
    out, under = [], []
    body = parts[0]
    main = body["meta"]["actions"][action]["frames"][frame]
    _layers(body, main, (0, 0), out, 0)
    for i, part in enumerate(parts[1:], 1):
        acts = part["meta"]["actions"]
        pa = acts[min(action, len(acts) - 1)]
        if not pa["frames"]:
            continue
        off = (0, 0)
        if part.get("attach", "anchor") == "origin":
            pf = pa["frames"][min(frame, len(pa["frames"]) - 1)]
        else:
            if "anchor" not in main:
                continue
            n = len(pa["frames"])
            pf = pa["frames"][(min(frame, 2) * (n // 3)) if (action >> 3) in (0, 2) and n > 3 and n % 3 == 0 else frame % n]
            if "anchor" in pf:
                off = (main["anchor"][0] - pf["anchor"][0], main["anchor"][1] - pf["anchor"][1])
        behind = part.get("behind", False) and (action & 7) not in (3, 4, 5)
        _layers(part, pf, off, under if behind else out, i)
    return under + out


def render(parts, action, frame=0, pad=4):
    ds = draws(parts, action, frame)
    if not ds:
        return None
    minx = min(d["pos"][0] for d in ds); miny = min(d["pos"][1] for d in ds)
    maxx = max(d["pos"][0] + d["size"][0] for d in ds); maxy = max(d["pos"][1] + d["size"][1] for d in ds)
    canvas = Image.new("RGBA", (maxx - minx + 2 * pad, maxy - miny + 2 * pad), (0, 0, 0, 0))
    for d in ds:
        x, y, w, h = d["rect"]
        tile = parts[d["part"]]["img"].crop((x, y, x + w, y + h))
        if d["size"] != (w, h):
            tile = tile.resize(d["size"], Image.NEAREST)
        if d["mirror"]:
            tile = tile.transpose(Image.FLIP_LEFT_RIGHT)
        r, g, b, a = d["tint"]
        if (r, g, b, a) != (255, 255, 255, 255):
            px = tile.load()
            for yy in range(tile.height):
                for xx in range(tile.width):
                    c = px[xx, yy]
                    if c[3]:
                        px[xx, yy] = (c[0] * r // 255, c[1] * g // 255, c[2] * b // 255, c[3] * a // 255)
        canvas.alpha_composite(tile, (d["pos"][0] - minx + pad, d["pos"][1] - miny + pad))
    return canvas


def character(body, head="head_m", weapon=None, robe=None, headgear=None):
    parts = [load_part(body), load_part(head)]
    if headgear:
        parts.append(load_part(headgear))
    if robe:
        r = load_part(robe); r["attach"] = "origin"; r["behind"] = True; parts.append(r)
    if weapon:
        w = load_part(weapon); w["attach"] = "origin"; parts.append(w)
    return parts
