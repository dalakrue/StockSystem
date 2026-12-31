#!/usr/bin/env python3
"""cycle_one20 MAIN scorer = Dept R71 (installed 2026-12-31, user order make R71 main).
OVERRIDE recorded plainly: R71 chosen after December 2026 diagnostic replay
holding +440.8 (December-selected, NOT proof). Forward 45.29% +2,521.1 FAIL,
MR5/20 Cluster5/20 recomputed, worse Forward than previous installed combined
(cycle_one20v4) frozen 52.16% +4,171.4 MR11/20 Cluster5/20.
Exact grade (picks ledger): DISC 43.16% +5,079.8 | SEL 48.08% +3,461.6 |
FWD 45.29% +2,521.1, Forward FAIL win<65. Training DISC/FIT only, selection
DISC+SEL, tests never fitted; Forward seen in round report, not untouched.
Design S71 = Z28 + 0.5*zday(ENT) inside the Dept scorer chain below;
TP150/SL50 RR1:3 cap576, 17:30 Yangon all 12 months, 20 symbols,
1 BUY+1 SELL reject 0%. Arrays/context unchanged from combined install
(arrays sha256 3b5b39a6a6a4f5311c2817635bfc65d083dea5f74b09ca93a9d8fba328b2fb9a).
"""
import os, json, datetime
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
def _load_arrays():
    import base64,io,hashlib
    raw=base64.b64decode(open(os.path.join(HERE,'cycle_one20_combined_arrays.b64'),'rb').read())
    assert hashlib.sha256(raw).hexdigest()=='3b5b39a6a6a4f5311c2817635bfc65d083dea5f74b09ca93a9d8fba328b2fb9a', 'combined arrays sha mismatch'
    return np.load(io.BytesIO(raw))
A=_load_arrays()
_CTX=None
def _patbank(month_name):
    global _CTX
    if _CTX is None:
        import base64,io,hashlib
        parts=sorted(os.path.join(HERE,f) for f in os.listdir(HERE) if f.startswith('cycle_one20_context.b64.part'))
        npz=os.path.join(HERE,'cycle_one20_context.npz')
        if os.path.exists(npz): raw=open(npz,'rb').read()
        elif parts: raw=base64.b64decode(b''.join(open(pp,'rb').read() for pp in parts))
        else: raise RuntimeError('cycle_one20 exact pat-bank context missing')
        assert hashlib.sha256(raw).hexdigest()=='d6d71f8d04c4da80506c0e94583d5f0b901b4946ac16f359537764c95fd4d96f', 'context sha mismatch'
        _CTX=np.load(io.BytesIO(raw))
    return _CTX[f'patbank_{month_name}'], _CTX[f'patbank_w_{month_name}']
SYMS="AUDCAD AUDCHF AUDJPY AUDNZD AUDUSD CHFJPY EURAUD EURCAD EURCHF EURGBP EURJPY EURNZD EURUSD GBPJPY GBPUSD NZDCAD NZDUSD USDCAD USDCHF USDJPY".split()
MONTHS=['January','February','March','April','May','June','July','August','September','October','November','December']
def sigmoid(x): return 1/(1+np.exp(-np.clip(x,-30,30)))
def logit(p): p=np.clip(p,1e-4,1-1e-4); return np.log(p/(1-p))
def zday(S): return [(s-s.mean(1,keepdims=True))/(s.std(1,keepdims=True)+1e-9) for s in S]
def rankday(S): return [np.argsort(np.argsort(s,axis=1),axis=1)/39.-0.5 for s in S]
def design(prefix):
    P={k:A[f'{prefix}_{k}'] for k in ['w','mem','memf','side','coef','filt','pat','symf','fsel']}
    P['cal']=float(A[f'{prefix}_cal'][0]); P['pat_a']=float(A[f'{prefix}_pat_a'][0]); return P
BASE=design('base'); MAIN12=design('main12')
def head_h(rec):
    m=rec['month']; X=np.asarray(rec['X'],float); n=X.shape[0]
    return (X.reshape(-1,61)@A[f'month{m}_head_w']+A[f'month{m}_head_ymu']).reshape(n,40,3)
def agree_of(rec):
    if 'agree' in rec: return np.asarray(rec['agree'],float)
    if '_agree' in rec: return rec['_agree']
    mo=MONTHS[rec['month']-1]
    bank,bw=_patbank(mo)
    Xf=np.asarray(rec['X'],float).reshape(-1,61); agree=np.zeros(len(Xf))
    for a in range(0,len(bank),500):
        sim=Xf@np.array(bank[a:a+500],float).T
        agree+=np.einsum('np,p->n',(np.tanh(sim/2.)+1)/2,np.array(bw[a:a+500],float))
    rec['_agree']=agree.reshape(-1,40); return rec['_agree']
def perturb_scores(records,P):
    """Own prob-head scorer, TP141 internal (as in historical chain). P arrays w/coef/pat/symf/fsel/cal/pat_a."""
    out=[]
    for rec in records:
        X=np.asarray(rec['X'],float); n=X.shape[0]; h=head_h(rec); agree=agree_of(rec)
        a_tp,a_sl=A[f"month{rec['month']}_cal"]; cs=float(P['cal'])
        CENTER={1:(0.0639087732531185,0.4933477098286421),2:(0.08203813579038378,0.4972531003445204),3:(0.11556107169267495,0.5413970710285947),4:(0.10356155594247259,0.5138637479278885),5:(0.09088790161001456,0.52358936738959),6:(0.11127189793865874,0.5166896210015114),7:(0.09748924867862525,0.5439883034023889),8:(0.08788120325333278,0.5227465346283615),9:(0.09104460983473288,0.5236206518173097),10:(0.0905408890364469,0.5281781730824969),11:(0.11240339282413328,0.5371795168565817),12:(0.0849833505515804,0.4956182023441251)}
        logit_tp=a_tp+cs*(h[:,:,0]-CENTER[rec['month']][0]); logit_sl=a_sl+cs*(h[:,:,1]-CENTER[rec['month']][1])
        pat_a=float(P['pat_a'])
        if pat_a:
            ps=np.tanh((X.reshape(-1,61)@np.array(P['pat'],float)).reshape(n,40)/3.)
            logit_tp=logit_tp+pat_a*ps; logit_sl=logit_sl-0.7*pat_a*ps
        logit_tp=logit_tp-(agree-.5)*2; logit_sl=logit_sl+0.7*(agree-.5)*2
        vec=np.array(P['w'],float)*np.array(P['fsel'],float); nrm=np.linalg.norm(vec)
        if nrm>0:
            fs=np.tanh((X.reshape(-1,61)@(vec/nrm)).reshape(n,40)); logit_tp=logit_tp+0.8*fs; logit_sl=logit_sl-0.8*fs
        symf=np.array(P['symf'],float)
        if symf.shape==(20,2) and np.any(symf):
            sf=np.concatenate([symf[:,0],symf[:,1]])[None,:]; logit_tp=logit_tp+sf; logit_sl=logit_sl-0.7*sf
        p_tp,p_sl=sigmoid(logit_tp),sigmoid(logit_sl); p_cap=np.clip(1-p_tp-p_sl,.02,.98); tot=p_tp+p_sl+p_cap
        p_tp,p_sl,p_cap=p_tp/tot,p_sl/tot,p_cap/tot
        cap_net=np.clip(h[:,:,2]*141,-47,141); p_cap_pos=p_cap*sigmoid(cap_net/(.25*141))
        expnet=p_tp*141-p_sl*47+p_cap*cap_net; coef=np.array(P['coef'],float)
        out.append(dict(score=-(1.5+coef[1])*logit(p_sl)-coef[3]*p_sl*3+0.5*coef[0]*logit_tp+0.5*coef[2]*expnet/50.
                        +0.6*logit(p_cap_pos)+1.2*logit(1-p_sl)+0.5*logit(p_tp+p_cap_pos),
                        p_tp=p_tp,p_sl=p_sl,p_cap=p_cap,p_cap_pos=p_cap_pos,expnet=expnet,agree=agree,
                        logit_tp=logit_tp,logit_sl=logit_sl))
    return out
def pert_variant(coef0=1.3,patm=1.0,coef_mults=None,fsel_zero=None):
    P={k:(np.array(v,float).copy() if hasattr(v,'__len__') else v) for k,v in MAIN12.items()}
    P['coef']=np.array(P['coef'],float); P['coef'][0]*=coef0
    for idx,m in (coef_mults or {}).items(): P['coef'][idx]*=m
    P['pat_a']=float(P['pat_a'])*patm
    if fsel_zero:
        f=np.array(P['fsel'],float); f[fsel_zero[0]:fsel_zero[1]]=0.0; P['fsel']=f
    return P
def partner_comp(Z):
    """JOINT partner component: for each cand, max opposite-side score excluding same symbol."""
    comp=[]
    for s in Z:
        buy=s[:,:20];sell=s[:,20:];bp=np.zeros_like(s)
        for cand in range(40):
            opp=sell if cand<20 else buy;masked=opp.copy();masked[:,cand%20]=-9;bp[:,cand]=masked.max(1)
        comp.append(bp)
    return comp

def chain(records):
    base=[dict(score=np.asarray(r['score'],float),p_tp=np.asarray(r['p_tp'],float),p_sl=np.asarray(r['p_sl'],float),
               p_cap=np.asarray(r['p_cap'],float),p_cap_pos=np.asarray(r['p_cap_pos'],float),
               expnet=np.asarray(r['expnet'],float),agree=np.asarray(r['agree'],float))
          if 'score' in r else None for r in records]
    if any(b is None for b in base):
        comp=perturb_scores(records,BASE)
        base=[b if b is not None else c for b,c in zip(base,comp)]
    N=len(records)
    lowloss=[-logit(b['p_sl']) for b in base]; pwin=[logit(b['p_tp']+b['p_cap_pos']) for b in base]
    agree_comp=[-(b['agree']-.5)*2 for b in base]; basescore=[b['score'] for b in base]
    def aug(i):
        r=records[i]; n=len(r['dates'])
        prob=np.stack([logit(base[i]['p_sl']),logit(base[i]['p_tp']),logit(base[i]['p_cap_pos']),
                       base[i]['expnet']/50.,agree_comp[i]],axis=2)
        one=np.broadcast_to(np.eye(40),(n,40,40))
        return np.concatenate([np.asarray(r['X'],float),prob,one],axis=2)
    AUG=[aug(i) for i in range(N)]
    ML19=[(AUG[i].reshape(-1,106)@A['ml19_w']+float(A['ml19_mu'][0])).reshape(-1,40) for i in range(N)]
    MLp5=[(AUG[i][:,:,61:66].reshape(-1,5)@A['mlprob5_w']+float(A['mlprob5_mu'][0])).reshape(-1,40) for i in range(N)]
    S19=[0.25*ML19[i]+0.5*basescore[i] for i in range(N)]
    S20=[1.5*basescore[i]+0.5*lowloss[i]+1.0*pwin[i] for i in range(N)]
    S21=[0.5*zday(S19)[i]+1.0*zday(S20)[i] for i in range(N)]; Z21=zday(S21)
    MAIN=[d['score'] for d in perturb_scores(records,MAIN12)]; ZMAIN=zday(MAIN)
    def symfac(s): return np.clip(A['cand_mean']*A['cand_n']/(A['cand_n']+s)/20.,-1,1)[None,:]
    def monthfac(arr):
        out=[]
        for r in records:
            f=np.zeros((len(r['dates']),40)); f[:,:20]=arr[r['month']-1,0]; f[:,20:]=arr[r['month']-1,1]; out.append(f)
        return out
    mf500=monthfac(A['monthfac500']); mf250=monthfac(A['monthfac250'])
    cal=[A['cal_binmean'][np.searchsorted(A['cal_edges'],base[i]['p_sl'])] for i in range(N)]
    S25=[ZMAIN[i]+0.25*symfac(500) for i in range(N)]
    S28=[ZMAIN[i]+0.5*mf500[i] for i in range(N)]
    S29=[ZMAIN[i]+0.25*symfac(250)+0.25*mf250[i] for i in range(N)]
    S31=[ZMAIN[i]+0.25*zday(MLp5)[i] for i in range(N)]
    S32=[ZMAIN[i]-0.5*cal[i]+0.25*symfac(500) for i in range(N)]
    Z25,Z28,Z29,Z31,Z32=zday(S25),zday(S28),zday(S29),zday(S31),zday(S32)
    S34=[Z25[i]+Z28[i]+Z29[i]+Z21[i]+Z31[i]+Z32[i] for i in range(N)]; Z34=zday(S34)
    S45=[Z28[i]+2*Z34[i] for i in range(N)]
    S54=[2*rankday(S28)[i]+1*rankday(S34)[i]+2*rankday(S45)[i] for i in range(N)]; Z54=zday(S54)
    S67=[Z54[i]+1.0*zday([d['score'] for d in perturb_scores(records,pert_variant(1.3))])[i] for i in range(N)]
    S84=[Z54[i]+0.5*zday([d['score'] for d in perturb_scores(records,pert_variant(1.3,patm=0))])[i] for i in range(N)]; Z84=zday(S84)
    S85=[Z54[i]+1.0*zday([d['score'] for d in perturb_scores(records,pert_variant(1.2,coef_mults={1:0.7}))])[i] for i in range(N)]
    mem=A['mem']
    def const_comp(v40): return [np.broadcast_to(np.asarray(v40,float)[None,:],(len(r['dates']),40)).copy() for r in records]
    MEMC=const_comp(np.concatenate([mem[:,1],mem[:,2]]))
    S112=[Z84[i]-0.25*zday(MEMC)[i] for i in range(N)]; Z112=zday(S112)
    S122=[Z84[i]+Z112[i] for i in range(N)]; Z122=zday(S122)
    S107=[2*rankday(S84)[i]+0.5*rankday(S85)[i] for i in range(N)]; Z107=zday(S107)
    S123=[3*rankday(S84)[i]+0.25*rankday(S67)[i]+0.5*rankday(S54)[i] for i in range(N)]; Z123=zday(S123)
    S124=[Z84[i]-0.125*zday(MEMC)[i] for i in range(N)]; Z124=zday(S124)
    S125=[2*rankday(S122)[i]+0.5*rankday(S107)[i]+1*rankday(S84)[i] for i in range(N)]; Z125=zday(S125)
    ENT=[]
    for b in base:
        p=np.clip(np.stack([b['p_tp'],b['p_sl'],b['p_cap']],axis=2),1e-6,1); ENT.append(-(p*np.log(p)).sum(2))
    S148=[Z125[i]+0.25*zday(ENT)[i] for i in range(N)]; Z148=zday(S148)
    S162=[Z122[i]+Z148[i] for i in range(N)]; Z162=zday(S162)
    Z67=zday(S67)
    MEDMEM=[Z123,Z125,Z122,Z124,Z107,Z84,Z67]
    S158=[np.median(np.stack([m[i] for m in MEDMEM]),axis=0)+2*Z122[i] for i in range(N)]
    S161=[3.5*rankday(S84)[i]+0.25*rankday(S54)[i]+0.5*rankday(S85)[i]+0.25*rankday(S122)[i] for i in range(N)]
    MEMCOL1=const_comp(np.concatenate([mem[:,1],mem[:,1]]))
    S169=[Z162[i]-0.0625*zday(MEMCOL1)[i] for i in range(N)]
    S170=[Z162[i]+0.0625*zday(agree_comp)[i] for i in range(N)]; Z170=zday(S170)
    S183=[Z170[i]+0.0625*zday(agree_comp)[i] for i in range(N)]
    S188=[1*rankday(S158)[i]+2*rankday(S161)[i]+1*rankday(S170)[i] for i in range(N)]
    S207=[rankday(S161)[i]+0.5*rankday(S170)[i]+0.5*rankday(S183)[i] for i in range(N)]
    Z188=zday(S188)
    S211=[Z188[i]-0.125*zday(partner_comp(Z188))[i] for i in range(N)]
    S223=[2*rankday(S207)[i]+1*rankday(S211)[i]+0.5*rankday(S158)[i] for i in range(N)]
    MED=[np.median(np.stack([m[i] for m in MEDMEM]),axis=0) for i in range(N)]
    S241=[0.5*rankday(MED)[i]+2*rankday(S207)[i]+1*rankday(S211)[i] for i in range(N)]

    # --- per-symbol combined + extra rounds (exact reconstructions, verified vs filed agg) ---
    Z158=zday(S158); Z161=zday(S161); Z183=zday(S183); Z207=zday(S207); Z211=zday(S211); Z241=zday(S241)
    Z169=zday(S169); S182=[Z162[i]+Z169[i] for i in range(N)]; Z182=zday(S182)
    MEMCOL0=const_comp(np.concatenate([mem[:,0],mem[:,0]]))
    S184=[Z182[i]-0.125*zday(MEMCOL0)[i] for i in range(N)]
    S210=[Z188[i]-0.0625*zday(basescore)[i] for i in range(N)]
    S225=[Z211[i]+0.03125*zday(MEMCOL0)[i] for i in range(N)]
    S248=[Z241[i]-0.0625*zday(partner_comp(Z241))[i] for i in range(N)]
    def calcomp(prefix):
        edges=A[prefix+'_edges']; bm=A[prefix+'_bm']
        return [bm[np.searchsorted(edges,base[i]['p_sl'])] for i in range(N)]
    S97=[Z67[i]-0.25*zday(calcomp('cal97'))[i] for i in range(N)]
    S138=[Z122[i]-0.5*zday(calcomp('cal138'))[i] for i in range(N)]
    S156=[Z123[i]-0.25*zday(calcomp('cal156'))[i] for i in range(N)]
    S66=[Z54[i]-0.5*zday(partner_comp(Z54))[i] for i in range(N)]
    S71=[Z28[i]+0.5*zday(ENT)[i] for i in range(N)]
    S129=[Z107[i]+1.0*zday([d['score'] for d in perturb_scores(records,pert_variant(1.3,patm=0.25,fsel_zero=(35,40)))])[i] for i in range(N)]
    S146=[rankday(S123)[i]-0.125*rankday(MEMC)[i] for i in range(N)]
    ML212=[(AUG[i][:,:,:66].reshape(-1,66)@A['ml212_w']+float(A['ml212_mu'][0])).reshape(-1,40) for i in range(N)]
    S212=[Z188[i]+0.0625*zday(ML212)[i] for i in range(N)]
    TRI26=[np.tanh(np.mean(np.asarray(r['X'],float)[:,:,[0,32,41]],axis=2)) for r in records]
    S26=[ZMAIN[i]+0.5*TRI26[i] for i in range(N)]
    factor17=(A['cand_ds_sum']/(A['cand_ds_n']+3000)/10.*2.0)[None,:]
    S17=[0.5*pwin[i]+factor17 for i in range(N)]
    sym1=(A['cand_ds_sum']/A['cand_ds_n']/20.)[None,:]
    S1=[0.5*lowloss[i]+0.5*pwin[i]+0.25*(base[i]['expnet']/50.)+0.5*agree_comp[i]+2.0*sym1 for i in range(N)]
    ML3=[(np.asarray(records[i]['X'],float).reshape(-1,61)@A['ml3_w']+float(A['ml3_mu'][0])).reshape(-1,40) for i in range(N)]
    S3=[S1[i]+ML3[i] for i in range(N)]
    S7=[ML19[i]+0.25*lowloss[i] for i in range(N)]
    S11=[1.0*(A['cal11_en_means'][np.searchsorted(A['cal11_en_edges'],base[i]['expnet'])]/50.)
         +0.5*(A['cal11_sl_means'][np.searchsorted(A['cal11_sl_edges'],base[i]['p_sl'])]/50.)
         +0.25*agree_comp[i] for i in range(N)]
    out=dict(R223=S223,R241=S241,R183=S183,R161=S161,R188=S188,R207=S207,S211=S211,S158=S158,S170=S170,S122=S122,S84=S84,S54=S54,
             R122=S122,R156=S156,R169=S169,R71=S71,R225=S225,R17=S17,R129=S129,R219=S183,R97=S97,R66=S66,R184=S184,
             R26=S26,R211=S211,R146=S146,R138=S138,R212=S212,R210=S210,R7=S7,R11=S11,
             R248=S248,R84=S84,R107=S107,R21=S21,R182=S182,R67=S67,R1=S1,R3=S3)
    out['COMBINED']=combined_from(out)
    return out
PER_SYMBOL={'USDJPY':'R122','CHFJPY':'R156','EURNZD':'R169','GBPJPY':'R71','EURJPY':'R225','EURCAD':'R17','USDCHF':'R129','GBPUSD':'R219','EURUSD':'R97','USDCAD':'R66','EURGBP':'R184','NZDUSD':'R26','NZDCAD':'R211','AUDJPY':'R146','AUDUSD':'R138','AUDNZD':'R212','EURAUD':'R210','AUDCHF':'R184','AUDCAD':'R7','EURCHF':'R11'}
def combined_from(scores):
    """Per-symbol extraction: each symbol's BUY/SELL columns taken from rankday of its source
    ensemble scorer, then pooled 1BUY+1SELL selection (dup3/corr) on the combined matrix.
    Rankday makes columns comparable in scale only; pooled picks interact via dup/corr and
    side ordering, so combined net is NOT a sum of per-symbol best rows. Forward-selected
    diagnostic plainly, not installable/selectable."""
    RK={k:rankday(v) for k,v in scores.items() if k.startswith('R')}
    N=len(next(iter(scores.values()))); out=[]
    for i in range(N):
        n=RK['R122'][i].shape[0]; s=np.zeros((n,40))
        for si,sym in enumerate(SYMS):
            rk=RK[PER_SYMBOL[sym]][i]; s[:,si]=rk[:,si]; s[:,20+si]=rk[:,20+si]
        out.append(s)
    return out
def select_day(scores,hist,date_ord):
    order=np.argsort(-scores); picks={}
    sides=sorted((0,1),key=lambda d:-max(scores[c] for c in range(40) if (c>=20)==bool(d)))
    hist=list(hist)
    for direc in sides:
        chosen=None
        for cand in order:
            if (cand>=20)!=bool(direc): continue
            sym=SYMS[cand%20]
            if any(date_ord-ago<=3 and hs==sym and hd==direc for ago,hs,hd in hist): continue
            ccys={sym[:3],sym[3:]}
            if sum(1 for ago,hs,hd in hist if date_ord-ago<=3 and hd==direc and ccys&{hs[:3],hs[3:]})>=2: continue
            chosen=int(cand); break
        if chosen is None: chosen=int(next(c for c in order if (c>=20)==bool(direc)))
        picks[direc]=chosen; hist.append((date_ord,SYMS[chosen%20],direc))
    return [picks[0],picks[1]],hist
def picks_for(records,scores):
    """TP150/SL50 cap576 grading is in outcomes supplied by grader; here only selection."""
    out=[]
    for i,rec in enumerate(records):
        hist=[]
        for di,date in enumerate(rec['dates']):
            chosen,hist=select_day(scores[i][di],hist,datetime.date.fromisoformat(str(date)[:10]).toordinal())
            for c in chosen:
                out.append(dict(month=rec['month'],era=rec.get('era'),date=str(date)[:10],sym=SYMS[c%20],
                                side='SELL' if c>=20 else 'BUY',cand=int(c),score=float(scores[i][di,c])))
    return out

def score_batch_r71(X, month, dates):
    rec=[dict(month=int(month),dates=list(dates),X=np.asarray(X,float))]
    scores=chain(rec)['R71'][0][-1]
    base=perturb_scores(rec,BASE)[0]
    return scores, {k:(v[-1] if hasattr(v,'__len__') else v) for k,v in base.items()}

def score_batch_combined(X, month, dates):
    rec=[dict(month=int(month),dates=list(dates),X=np.asarray(X,float))]
    scores=chain(rec)['COMBINED'][0][-1]
    base=perturb_scores(rec,BASE)[0]
    return scores, {k:(v[-1] if hasattr(v,'__len__') else v) for k,v in base.items()}
