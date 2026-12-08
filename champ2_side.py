import champ2 as c, math
def side(B, boons=11, combo_lv=1, crush=False):
    b,_,_=B.b(); b,k=c.account(b,boons); d=c.dps(b,True)
    S=d['eff']['str']; sph=d['spheres']
    batk=12+.72*(1+6*S)
    bm=1+.07*S+.08*c.lvm(1,5)+.03*sph
    unit=batk*bm*d['dmg_mult']*d['critf']*d['situ']*k   # one basic-atk hit, no Lex
    basic=unit*d['events']
    chain=6.0*c.lvm(combo_lv,5) if combo_lv>=5 else 3.2+.7*(combo_lv-1)
    fin=16.0*c.lvm(combo_lv,5) if combo_lv>=5 else 8+2*(combo_lv-1)
    ch=1+.04*10  # average combo charges ~10
    combo=(3+4*chain+1.6*fin)*ch/1.5*unit
    return basic, combo, unit, d
if __name__=="__main__":
  B=c.page_build()
  for bo in (0,11):
      basic,combo,unit,d=side(B,bo)
      n=c.numbers(B,bo)
      for lexd in (1.0,0.0):
          kk,tot=c.festival(n['hit'],n['T'],no_lex=n['no_lex'],lex_delay=lexd,side_dps=basic+combo)
          print(f"boons {bo} lex_delay {lexd}: basic {basic:.2e}/s combo {combo:.2e}/s asura {n['hit']:.2e} -> {kk} emperiums (score), total {tot:.3e} = {c.emperiums(tot):.1f}")
