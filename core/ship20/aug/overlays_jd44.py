#!/usr/bin/env python3
"""jd44 disjoint family: new m5 lags 1567/1579/1591/1603, h1 509/521/523/541."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_R9W=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","round9-nearest","work_oct"))
# jd99 overlays live in rounde-aug/work
_REW=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","rounde-aug","work"))
for p in (_R9W,_REW):
    if p not in sys.path: sys.path.insert(0,p)
import overlays_jd99 as O99
import core.pc_score as ENG
class M5Features99(O99.M5Features99):
    def m5sign2950(self,sym,T):
        r=self._ret(sym,T,1567); return 0 if (r is None or r==0) else (1 if r>0 else -1)
    def m5sign2962(self,sym,T):
        r=self._ret(sym,T,1579); return 0 if (r is None or r==0) else (1 if r>0 else -1)
    def m5sign2974(self,sym,T):
        r=self._ret(sym,T,1591); return 0 if (r is None or r==0) else (1 if r>0 else -1)
    def m5sign2986(self,sym,T):
        r=self._ret(sym,T,1603); return 0 if (r is None or r==0) else (1 if r>0 else -1)
class H1FromM5_99(O99.H1FromM5_99):
    def h1sign905(self,sym,T):
        r=self._ret(sym,T,509); return 0 if r is None else (1 if r>0 else (-1 if r<0 else 0))
    def h1sign907(self,sym,T):
        r=self._ret(sym,T,521); return 0 if r is None else (1 if r>0 else (-1 if r<0 else 0))
    def h1sign911(self,sym,T):
        r=self._ret(sym,T,523); return 0 if r is None else (1 if r>0 else (-1 if r<0 else 0))
    def h1sign913(self,sym,T):
        r=self._ret(sym,T,541); return 0 if r is None else (1 if r>0 else (-1 if r<0 else 0))
def ext_cell_vals99(row,T,feat=None,m5h1=None):
    v=O99.ext_cell_vals99(row,T,feat=feat,m5h1=m5h1)
    for nm in ("m5sign2950","m5sign2962","m5sign2974","m5sign2986"):
        v[nm]=getattr(feat,nm)(row["sym"],T) if (feat is not None and hasattr(feat,nm)) else 0
    for nm in ("h1sign905","h1sign907","h1sign911","h1sign913"):
        v[nm]=getattr(m5h1,nm)(row["sym"],T) if (m5h1 is not None and hasattr(m5h1,nm)) else 0
    return v
def ext_cell_key99(row,T,family,feat=None,m5h1=None):
    v=ext_cell_vals99(row,T,feat=feat,m5h1=m5h1)
    return tuple(v[f] for f in family)
class LossCellOverlay99(O99.LossCellOverlay99):
    def apply(self,cands,order,best_i,T,walker):
        row=cands[best_i]
        if ext_cell_key99(row,T,self.family,feat=self.feat,m5h1=self.m5h1) not in self.cells:
            return best_i
        rows_idx=[(r["sym"],r["side01"]) for r in cands]
        prev=walker.prev_pick
        if self.action=="flip":
            alt=(row["sym"],1-row["side01"])
            if alt in rows_idx and alt!=prev:
                self.fired+=1; return rows_idx.index(alt)
        nb=ENG._redeal_target(rows_idx,order,best_i,prev,skip=0)
        if nb!=best_i: self.fired+=1
        return nb
def mine_loss_cells99(records,family,min_n=2,min_losses=2,max_win_pct=0.0,feat=None,m5h1=None):
    from collections import defaultdict
    agg=defaultdict(lambda:[0,0])
    for r in records:
        if r.get("net") is None: continue
        k=ext_cell_key99(r,int(r["T"]),family,feat=feat,m5h1=m5h1)
        agg[k][0]+=1
        if r["net"]>0: agg[k][1]+=1
    return [(k,n,w) for k,(n,w) in sorted(agg.items()) if n>=min_n and (n-w)>=min_losses and (w/n)<=max_win_pct]
class FixedAltOverlay99(O99.FixedAltOverlay99):
    def apply(self,cands,order,best_i,T,walker):
        row=cands[best_i]
        if ext_cell_key99(row,T,self.family,feat=self.feat,m5h1=self.m5h1) not in self.cells:
            return best_i
        side01=row["side01"] if self.dir_mode=="same" else 1-row["side01"]
        for i,c in enumerate(cands):
            if c["sym"]==self.alt and c["side01"]==side01:
                if i!=best_i: self.fired+=1
                return i
        return best_i
