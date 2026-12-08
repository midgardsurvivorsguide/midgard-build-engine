"""Best Heal Champion from Kafra Storage only, keeping each item's uid. Scenario 'now' = owned souls only;
'soul' = Soul of Quadrille bought in game (10 Legend Coins). Cards: free eternal cards the player will socket."""
import sys, json, copy
sys.path.insert(0, r"..\..\esqueminhas")
import save_file as sf, heal_opt as ho, heal_model as hm
d = sf.read_profile()[0]
F = json.load(open('heal_final.json', encoding='utf-8')); target = F['build']
ETER = {c: int(n) for c, n in d['eternal'].items()}
SLOTMAP = {"weapon": "weapon", "shield": "shield", "head": "head", "mid": "mid", "low": "low", "armor": "armor", "garment": "garment", "shoes": "shoes",
           "acc1": "acc", "acc2": "acc", "wings": "wings", "soul": "soul"}
scen = sys.argv[1]


def owned(slot):
    t = SLOTMAP[slot]; out = []
    for it in d['storage']:
        dd = hm.I.get(it['id'])
        if not dd: continue
        st = 'wings' if dd.get('wings') else ('soul' if dd.get('soul_of') else dd['slot'])
        if st != t: continue
        if t == 'soul' and it['id'] not in ho.SOULS: continue
        if t == 'weapon' and it['id'] not in ho.WEAPONS: continue
        out.append(dict(id=it['id'], uid=it['uid'], slots=int(it.get('slots') or 0), extra_slots=int(it.get('extra_slots') or 0),
                        refine=int(it.get('refine') or 0), grade=int(it.get('grade') or 0), trait=it.get('trait'), hel=bool(it.get('hel')),
                        pot=it.get('pot') or {}, fixed=list(it.get('eternal') or []), cards=list(it.get('eternal') or [])))
    return out


def fill_owned(b, slot):
    it = b['gear'][slot]
    if slot == 'soul': return
    n = ho.nsock(it) - len(it['fixed'])
    pool = ho.POOL['wings'] if slot == 'wings' else ho.POOL.get(ho.CARD_TYPE.get(slot), [])
    if hm.I[it['id']].get('face') and slot == 'mid': pool = ho.POOL['head']
    pool = [c for c in pool if ETER.get(c, 0) > 0]
    it['cards'] = list(it['fixed'])
    for _ in range(max(0, n)):
        if not pool: break
        best = max(pool, key=lambda c: (it['cards'].append(c), ho.sim(b), it['cards'].pop())[1]); it['cards'].append(best)


b = copy.deepcopy(target)
for slot in SLOTMAP: b['gear'][slot] = None
if scen == 'soul': b['gear']['soul'] = dict(ho.new_item('soul', 'soul_quadrille'), uid='BUY', fixed=[])
slots = [s for s in SLOTMAP if not (scen == 'soul' and s == 'soul')]
for rnd in range(3):
    for slot in slots:
        best = None
        for it in owned(slot) + [None]:
            keep = b['gear'][slot]; b['gear'][slot] = copy.deepcopy(it)
            if it is not None:
                if not ho.legal(b): b['gear'][slot] = keep; continue
                fill_owned(b, slot)
            v = ho.sim(b)
            if best is None or v > best[0]: best = (v, copy.deepcopy(b['gear'][slot]))
            b['gear'][slot] = keep
        b['gear'][slot] = best[1]
    # album from owned/eternal cards
    for i in range(4):
        def mk(c, i=i):
            x = copy.deepcopy(b); x['album'][i] = c; return x
        opts = [c for c in ho.ALBUM_POOL if (ETER.get(c, 0) > 0 or d['cards'].get(c, 0) > 0) and c not in b['album']]
        bv, bc = ho.sim(b), None
        for c in opts:
            v = ho.sim(mk(c))
            if v > bv + 1e-6: bv, bc = v, c
        if bc: b['album'][i] = bc
    ho.refine_levels(b)
    print('round', rnd, '%.2f' % ho.sim(b)); sys.stdout.flush()
print('RESULT %s %.2f' % (scen, ho.sim(b)))
for s, it in b['gear'].items():
    print(s, it and (it['id'], it.get('uid'), it['cards'], 'fixed', it.get('fixed')))
print('album', b['album'])
json.dump(dict(build=b), open('heal_owned_%s.json' % scen, 'w'), indent=1, default=str)
