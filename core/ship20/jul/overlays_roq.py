#!/usr/bin/env python3
"""overlays_roq.py -- ROUND O Jul leg. Token roq_, disjoint jd79_ (new
m5 lags 1061/1087/1103/1129, h1 lags 359/367/373/379, new binnings).
Inherits jd79 mechanics/features. TP50-<100 SL=TP/3 in driver."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_R9W = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                     "..", "..", "round9-nearest", "work_jul"))
if _R9W not in sys.path: sys.path.insert(0, _R9W)
import overlays_jd79 as O79
import core.pc_score as ENG

class M5FeaturesROQ(O79.M5Features79):
    def roqm5sign1061(self, sym, T):
        r=self._ret(sym,T,1061); return 0 if (r is None or r==0) else (1 if r>0 else -1)
    def roqm5sign1087(self, sym, T):
        r=self._ret(sym,T,1087); return 0 if (r is None or r==0) else (1 if r>0 else -1)
    def roqm5sign1103(self, sym, T):
        r=self._ret(sym,T,1103); return 0 if (r is None or r==0) else (1 if r>0 else -1)
    def roqm5sign1129(self, sym, T):
        r=self._ret(sym,T,1129); return 0 if (r is None or r==0) else (1 if r>0 else -1)

class H1FromM5_ROQ(O79.H1FromM5_79):
    def roqh1sign359(self, sym, T):
        r=self._ret(sym,T,359); return 0 if r is None else (1 if r>0 else (-1 if r<0 else 0))
    def roqh1sign367(self, sym, T):
        r=self._ret(sym,T,367); return 0 if r is None else (1 if r>0 else (-1 if r<0 else 0))
    def roqh1sign373(self, sym, T):
        r=self._ret(sym,T,373); return 0 if r is None else (1 if r>0 else (-1 if r<0 else 0))
    def roqh1sign379(self, sym, T):
        r=self._ret(sym,T,379); return 0 if r is None else (1 if r>0 else (-1 if r<0 else 0))

def ext_cell_vals_roq(row, T, feat=None, m5h1=None):
    v = O79.ext_cell_vals79(row, T, feat=feat, m5h1=m5h1)
    for nm in ("roqm5sign1061","roqm5sign1087","roqm5sign1103","roqm5sign1129"):
        v[nm]=getattr(feat,nm)(row["sym"],T) if (feat is not None and hasattr(feat,nm)) else 0
    for nm in ("roqh1sign359","roqh1sign367","roqh1sign373","roqh1sign379"):
        v[nm]=getattr(m5h1,nm)(row["sym"],T) if (m5h1 is not None and hasattr(m5h1,nm)) else 0
    _epx=row.get("entry_px")
    v["roq_epx41"]=int(round(_epx*10000))%41 if _epx else 0
    v["roq_epx29"]=int(round(_epx*10000))%29 if _epx else 0
    _r16=row.get("ret16") or 0.0
    v["roq_ret16s"]=(0 if _r16<-180 else 1 if _r16<-90 else 2 if _r16<-45 else 3 if _r16<0 else 4 if _r16<45 else 5 if _r16<90 else 6 if _r16<180 else 7)
    _pos=row.get("pos")
    v["roq_pos"]=min(8,int(_pos*9)) if _pos is not None else 0
    _grp={"AUD":1,"USD":3,"EUR":2,"CAD":0,"GBP":3,"NZD":2,"CHF":0,"JPY":1}
    v["roq_cur"]=_grp.get(row["sym"][:3],0)
    v["roq_qcur"]=_grp.get(row["sym"][3:],0)
    v["roq_risk"]=(3 if row["sym"][:3] in ("AUD","NZD") else 0 if row["sym"][3:]=="JPY" else 4 if "CHF" in row["sym"] else 1 if row["sym"][:3] in ("EUR","GBP") else 2)
    _sc=row.get("score")
    import math as _m
    v["roq_score"]=(12 if _sc==float("inf") else 0 if (_sc is None or not _m.isfinite(_sc)) else max(0,min(12,int(_sc*13))))
    import datetime as _dt
    _day=_dt.datetime.utcfromtimestamp(int(T))
    v["roq_dom"]=(int(_day.day)-1)//3
    v["roq_doy"]=int(_day.strftime("%j"))%19
    v["roq_pent"]=(int(_day.day)-1)%9
    v["roq_qtr"]=(int(_day.day)-1)//4
    v["roq_dw"]=int(_day.day)%9
    v["roq_late"]=1 if int(_day.day)>21 else 0
    v["roq_wom"]=(int(_day.day)-1)//7
    return v

def ext_cell_key_roq(row,T,family,feat=None,m5h1=None):
    v=ext_cell_vals_roq(row,T,feat=feat,m5h1=m5h1)
    return tuple(v[f] for f in family)

class LossCellOverlayROQ(O79.LossCellOverlay79):
    def apply(self,cands,order,best_i,T,walker):
        row=cands[best_i]
        if ext_cell_key_roq(row,T,self.family,feat=self.feat,m5h1=self.m5h1) not in self.cells:
            return best_i
        rows_idx=[(r["sym"],r["side01"]) for r in cands]; prev=walker.prev_pick
        if self.action=="flip":
            alt=(row["sym"],1-row["side01"])
            if alt in rows_idx and alt!=prev:
                self.fired+=1; return rows_idx.index(alt)
        nb=ENG._redeal_target(rows_idx,order,best_i,prev,skip=0)
        if nb!=best_i: self.fired+=1
        return nb

def mine_loss_cells_roq(records,family,min_n=2,min_losses=2,max_win_pct=0.0,feat=None,m5h1=None):
    from collections import defaultdict
    agg=defaultdict(lambda:[0,0])
    for r in records:
        if r.get("net") is None: continue
        k=ext_cell_key_roq(r,int(r["T"]),family,feat=feat,m5h1=m5h1)
        agg[k][0]+=1
        if r["net"]>0: agg[k][1]+=1
    return [(k,n,w) for k,(n,w) in sorted(agg.items()) if n>=min_n and (n-w)>=min_losses and (w/n)<=max_win_pct]

class FixedAltOverlayROQ(O79.FixedAltOverlay79):
    def apply(self,cands,order,best_i,T,walker):
        row=cands[best_i]
        if ext_cell_key_roq(row,T,self.family,feat=self.feat,m5h1=self.m5h1) not in self.cells:
            return best_i
        side01=row["side01"] if self.dir_mode=="same" else 1-row["side01"]
        for i,c in enumerate(cands):
            if c["sym"]==self.alt and c["side01"]==side01:
                if i!=best_i: self.fired+=1
                return i
        return best_i
