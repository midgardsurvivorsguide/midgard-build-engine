import sys, json, copy, time
import champ2 as c
from champ2_side import side
from run_champ import Build, opt
import run_champ as rc
L=int(sys.argv[1]); marks=int(sys.argv[2]); hp=int(sys.argv[3])
t=time.time()
B=opt(Build(L,marks,hp), rounds=3)
b,legs,uni=B.b(); d=c.dps(b,True)
out={}
for bo in (11,20):
    basic,combo,unit,_=side(B,bo)
    n=c.numbers(B,bo)
    k,tot=c.festival(n['hit'],n['T'],no_lex=n['no_lex'],lex_delay=1.0,side_dps=basic+combo)
    out[bo]=dict(score=k, ideal=round(c.emperiums(n['dps_ideal']*60),1))
print(L,marks,hp,out,'%.0fs'%(time.time()-t))
json.dump(dict(L=L,marks=marks,hp=hp,out=out,gear=B.gear,soul=B.soul,cards=B.cards,album=B.album,pet=B.pet,dishes=B.dishes,lv=B.lv,run=B.run,
  detail={k:(round(v,3) if isinstance(v,float) else v) for k,v in d.items()}),open(f'champ2_{L}_{marks}_{hp}.json','w'),indent=1)
