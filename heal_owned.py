"""Best Heal Champion today using only items in the Kafra Storage (their real refine, grade, sockets, eternal cards, potential)."""
import sys, json, copy
sys.path.insert(0, r"..\..\esqueminhas")
import save_file as sf, heal_opt as ho, heal_model as hm
d = sf.read_profile()[0]
F = json.load(open('heal_final.json', encoding='utf-8')); target = F['build']; tv = ho.sim(target)
ETER = {c: int(n) for c, n in d['eternal'].items()}
SLOTMAP = {"weapon": "weapon", "shield": "shield", "head": "head", "mid": "mid", "low": "low", "armor": "armor", "garment": "garment", "shoes": "shoes",
           "acc1": "acc", "acc2": "acc", "wings": "wings"}


def owned(slot):
    t = SLOTMAP[slot]; out = []
    for it in d['storage']:
        dd = hm.I.get(it['id'])
        if not dd: continue
        st = 'wings' if dd.get('wings') else dd['slot']
        if st != t: continue
        if t == 'weapon' and it['id'] not in ho.WEAPONS: continue
        x = dict(id=it['id'], slots=int(it.get('slots') or 0), extra_slots=int(it.get('extra_slots') or 0), refine=int(it.get('refine') or 0),
                 grade=int(it.get('grade') or 0), trait=it.get('trait'), hel=bool(it.get('hel')), pot=it.get('pot') or {},
                 fixed=list(it.get('eternal') or []), cards=list(it.get('eternal') or []))
        out.append(x)
    return out


def fill_owned(b, slot):
    it = b['gear'][slot]; n = ho.nsock(it) - len(it['fixed'])
    pool = ho.POOL['wings'] if slot == 'wings' else ho.POOL.get(ho.CARD_TYPE.get(slot), [])
    if hm.I[it['id']].get('face') and slot == 'mid': pool = ho.POOL['head']
    pool = [c for c in pool if ETER.get(c, 0) > 0]
    it['cards'] = list(it['fixed'])
    for _ in range(max(0, n)):
        if not pool: break
        best = max(pool, key=lambda c: (it['cards'].append(c), ho.sim(b), it['cards'].pop())[1]); it['cards'].append(best)


b = copy.deepcopy(target)
b['gear']['soul'] = ho.new_item('soul', 'soul_quadrille')   # buyable: 10 Legend Coins
for slot in SLOTMAP: b['gear'][slot] = None
for rnd in range(2):
    for slot in SLOTMAP:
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
    ho.refine_levels(b)
    print('round', rnd, '%.2f' % ho.sim(b))
print('target %.2f  owned-only %.2f' % (tv, ho.sim(b)))
for s, it in b['gear'].items():
    print(s, it and (it['id'], it['cards'], it.get('trait'), it.get('refine'), it.get('grade')))
print('skills', b['skills'], 'stats', b['stats'])
# value of each missing target piece, added to the owned-only build
for s in ('weapon', 'shield', 'mid', 'acc2', 'acc1', 'wings', 'head', 'armor', 'garment', 'shoes', 'low'):
    c = copy.deepcopy(b); c['gear'][s] = copy.deepcopy(target['gear'][s])
    if ho.legal(c): print('  + target %-8s %-14s %+.2f' % (s, target['gear'][s]['id'], ho.sim(c) - ho.sim(b)))
json.dump(dict(build=b), open('heal_owned.json', 'w'), indent=1, default=str)
