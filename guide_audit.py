"""Audit: every guide build opens valid in the Build Planner.

For each "Open in planner" build (site/guide_builds.py):
  1. page check   - the items, cards, pet, pacts and dishes in the state are the ones the built guide page shows
  2. planner check - headless Edge opens planner/?test=guides, which loads each state with the planner's own clean() and rules
                     (slot fits the class, legendary/unique caps, sockets, card types, traits, Star Potential, grade, album and
                     Plagiarism caps, priority/banish offered to the class) and compares its totals with planner_audit.build_totals
Run after `py -3.14 site/build.py`:  py -3.14 guide_audit.py
Exit code 0 = every build passes. The temporary _guides_audit.json is removed from the built site afterwards.
"""
import html, json, os, re, socket, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "site")
OUT = os.path.join(HERE, "..", "guides-site")
sys.path.insert(0, SITE); sys.path.insert(0, HERE)
import guide_builds as gb
import planner_audit as pa

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PL = gb.PL
CLS = {c["id"]: c for c in PL["classes"]}
PATH = {"kagerou-beginner": "kagerou/beginner/", "kagerou-intermediate": "kagerou/intermediate/", "kagerou-advanced": "kagerou/advanced/",
        "champion-beginner": "champion/beginner/", "high-priest-beginner": "high_priest/beginner/", "champion-intermediate": "champion/intermediate/", "champion-advanced": "champion/advanced/",
        "high-priest-advanced": "high_priest/advanced/", "paladin-intermediate": "paladin/intermediate/", "whitesmith-intermediate": "whitesmith/intermediate/",
        "assassin-cross-intermediate": "assassin_cross/intermediate/", "spirit-handler-advanced": "spirit_handler/advanced/",
        "assassin-cross-beginner": "assassin_cross/beginner/", "stalker-beginner": "stalker/beginner/", "whitesmith-beginner": "whitesmith/beginner/",
        "creator-beginner": "creator/beginner/"}


def name_of(table, k):
    n = PL[table][k]["n"]
    return re.sub(r"\s+Card$", "", n if isinstance(n, str) else n["en"])


def page_check(gid, st):
    """Things in the state that the guide page never shows (by icon or by English name)."""
    p = os.path.join(OUT, PATH[gid], "index.html")
    if not os.path.exists(p): return ["page not built: " + p]
    page = html.unescape(open(p, encoding="utf-8").read())
    seen = lambda icons, name: any(i in page for i in icons) or (name and name in page)
    miss = []
    for slot, g in st["gear"].items():
        it = PL["items"][g["id"]]
        base = it.get("of") or it.get("base") or g["id"]
        if not seen(["i-item_" + g["id"], "i-item_" + base, "item_" + base], name_of("items", g["id"])):
            miss.append("%s: item %s" % (slot, g["id"]))
        for c in set(g.get("cards") or []):
            if not seen(["i-card_" + c[:-5]], name_of("cards", c)): miss.append("%s: card %s" % (slot, c))
    for c in st["album"]:
        if not seen(["i-card_" + c[:-5]], name_of("cards", c)): miss.append("album: " + c)
    if st["pet"] and not seen(["i-pet_" + st["pet"], "i-card_" + st["pet"]], name_of("pets", st["pet"])): miss.append("pet: " + st["pet"])
    for x in st["pacts"]:
        if not seen(["i-pact_" + x], None): miss.append("pact: " + x)
    for x in st["dishes"]:
        if not seen(["i-dish_" + x], name_of("dishes", x)): miss.append("dish: " + x)
    for x in st["plag"]:
        if not seen(["i-skill_" + x], None) and name_of("plag" if x in PL["plag"] else "skills", x) not in page: miss.append("plagiarism: " + x)
    return miss


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


def planner_check(cases):
    json.dump(cases, open(os.path.join(OUT, "planner", "_guides_audit.json"), "w", encoding="utf-8"))
    port = free_port()
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", OUT],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1.0)
        prof = os.path.join(os.environ.get("TEMP", HERE), "guide_audit_edge")
        dom = subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--user-data-dir=" + prof, "--virtual-time-budget=20000",
                              "--dump-dom", "http://127.0.0.1:%d/planner/?test=guides" % port], capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=180).stdout
    finally:
        srv.terminate()
        try: os.remove(os.path.join(OUT, "planner", "_guides_audit.json"))
        except OSError: pass
    m = re.search(r'data-plguides-out="([^"]*)"', dom)
    if not m: raise SystemExit("planner test did not report (is the site built? Edge output %d chars)" % len(dom))
    return {r["id"]: r for r in json.loads(html.unescape(m.group(1)))}


def main():
    cases, page = [], {}
    for gid, entries in gb.collect().items():
        for e in entries:
            cid = gid + (":" + e["key"] if len(entries) > 1 else "")
            st = e["state"]
            cases.append({"id": cid, "state": st, "expect": pa.build_totals(st, CLS[st["cls"]])})
            page[cid] = page_check(gid, st)
    res = planner_check(cases)
    ok = True
    for c in cases:
        r = res.get(c["id"], {"problems": ["no result"]})
        probs = ["page: " + x for x in page[c["id"]]] + r["problems"]
        ok &= not probs
        print(("PASS " if not probs else "FAIL ") + c["id"] + ("  (%d totals match)" % r.get("totals", 0) if not probs else ""))
        for x in probs: print("   - " + x)
    print("all guide builds valid" if ok else "some guide builds have problems")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
