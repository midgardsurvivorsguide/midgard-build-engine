"""Damage skills per class whose cast type has a rule in the engine (py -3.14 -X utf8 calc/coverage.py, from builds/model). Not accuracy: class mechanics, uniques and legends are separate."""
import json,sys,collections
sys.path.insert(0,".")
from calc.engine.caster import DAMAGE_TYPES
G=json.load(open("game_src/data_0215.json",encoding="utf-8"))["game_data"]; S=G["SKILLS"]; EV=G["EVOLUTIONS"]
NAT={"heal","envenom","holy_light","envenom_x"}; COMBO={"chain_crush","chain_crush_x"}
fest={"envenom","holy_light"}
rows=[]; need=collections.defaultdict(set)
for cid,c in G["CLASSES"].items():
    branches=[k for k in("job2","job2_alt") if c.get(k)] or [None]
    for b in branches:
        j=c.get(b) or {}; t=j.get("trans") or {}
        jid=t.get("id") or j.get("id") or cid
        ids=list(c.get("skills",[]))+list(j.get("skills",[]))+list(t.get("skills",[]))
        ids=list(dict.fromkeys(ids)); ids+=[EV[i]["to"] for i in ids if i in EV]
        dm=[i for i in ids if i in S and "damage" in S[i]]
        ok=[i for i in dm if (S[i]["type"] in DAMAGE_TYPES and not (S[i].get("stance") is True and S[i].get("on_hit"))) or i in COMBO]
        miss=[i for i in dm if i not in ok]
        for i in miss: need[S[i]["type"]].add(jid)
        rows.append((jid,len(ok),len(dm),sorted({i.replace("_x","") for i in miss})))
for r in sorted(rows,key=lambda r:r[1]/max(1,r[2])): print("%-16s %2d/%2d  falta: %s"%(r[0],r[1],r[2],", ".join(r[3]) or "-"))
print("total",sum(r[1] for r in rows),sum(r[2] for r in rows))
for t,js in sorted(need.items(),key=lambda x:-len(x[1])): print(t,sorted(js))
