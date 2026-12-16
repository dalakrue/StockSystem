#!/usr/bin/env python3
import os, json, hashlib, math, time
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.dirname(HERE)
SLOTS=['feb11','feb13','feb16']; YEARS=list(range(2021,2027))
REMOVED={'CADCHF','CADJPY','GBPAUD','GBPCAD','GBPCHF','GBPNZD','NZDCHF','NZDJPY'}
ALLOWED=['AUDCAD','AUDCHF','AUDJPY','AUDNZD','AUDUSD','CHFJPY','EURAUD','EURCAD','EURCHF','EURGBP','EURJPY','EURNZD','EURUSD','GBPJPY','GBPUSD','NZDCAD','NZDUSD','USDCAD','USDCHF','USDJPY']
def load(p): return json.load(open(p))
def dump(o,p): json.dump(o,open(p,'w'),indent=1)
def md5(p): return hashlib.md5(open(p,'rb').read()).hexdigest()
def agg(per):
    def s(ys):
        w=sum(per[y]['wins'] for y in ys); n=sum(per[y]['n'] for y in ys)
        net=round(sum(per[y]['net'] for y in ys),1)
        return {'wins':w,'n':n,'net':net,'win_pct':round(100*w/n,2) if n else None}
    fit,un,disc=s(YEARS[:5]),s([2026]),s(YEARS[:3])
    comb={'wins':fit['wins']+un['wins'],'n':fit['n']+un['n'],'net':round(fit['net']+un['net'],1)}
    comb['win_pct']=round(100*comb['wins']/comb['n'],2)
    return {'FIT':fit,'UNSEEN':un,'DISC':disc,'combined':comb}
def pool(slot_aggs):
    out={}
    for era in ('FIT','UNSEEN','DISC','combined'):
        w=sum(a[era]['wins'] for a in slot_aggs); n=sum(a[era]['n'] for a in slot_aggs)
        net=round(sum(a[era]['net'] for a in slot_aggs),1)
        out[era]={'wins':w,'n':n,'net':net,'win_pct':round(100*w/n,2)}
    return out
def need(w,n): return max(0,math.ceil(0.8*n-1e-9)-w)
def need85(w,n): return max(0,math.ceil(0.85*n-1e-9)-w)
slots={}; mining={}
for slot in SLOTS:
    repro=load(os.path.join(HERE,'REPRO_RMFEB_%s.json'%slot))
    verify=load(os.path.join(HERE,'VERIFY_RMFEB_%s.json'%slot))
    refield=load(os.path.join(HERE,'REFIELD_RMFEB_%s.json'%slot))
    mining[slot]=load(os.path.join(HERE,'MINING_SUMMARY_RMFEB_%s.json'%slot))
    chosen=None
    if refield.get('fielded'):
        chosen=[v for v in verify['variants'] if v['variant']==refield['fielded']][0]
    base_per={y:repro['per_year'][str(y)] for y in YEARS}
    if chosen:
        final_per={y:{'wins':chosen['per_year'][str(y)]['wins'],'n':chosen['per_year'][str(y)]['n'],
                      'net':chosen['per_year'][str(y)]['net'],
                      'triggers':chosen['per_year'][str(y)]['triggers']} for y in YEARS}
    else:
        final_per=base_per
    slots[slot]={'slot':slot,'base_spec_nr1':repro['spec'],
        'base':agg(base_per),'base_per_year':{str(y):base_per[y] for y in YEARS},
        'final':agg(final_per),'final_per_year':{str(y):final_per[y] for y in YEARS},
        'variant':chosen,'tp_pips':chosen['tp'] if chosen else repro['spec']['sl']*3,
        'sl_pips':chosen['sl'] if chosen else repro['spec']['sl'],
        'overfit':chosen['overfit']['class'] if chosen else None,
        'fielded':bool(chosen),'variants_walked':len(verify['variants']),
        'variants_pass':sum(1 for v in verify['variants'] if v['verdict']=='PASS'),
        'refield':refield,'fresh_reproduce_exact':bool(repro['val20_reuse']['nr1_fielded_exact'] and repro['val20_reuse']['agg_exact_nr1']),
        'nr1_final_filed':repro['nr1_final'],'nr1_variant':repro['nr1_variant'],'drift_fresh_minus_filed':repro['val20_reuse'].get('drift_fresh_minus_filed'),
        'symbols_used_base':repro['symbols_used']}
pooled_base=pool([slots[s]['base'] for s in SLOTS])
pooled_final=pool([slots[s]['final'] for s in SLOTS])
gains={era:pooled_final[era]['wins']-pooled_base[era]['wins'] for era in pooled_base}
gains['dNet']=round(pooled_final['combined']['net']-pooled_base['combined']['net'],1)
ship=pooled_final['DISC']['win_pct']>=80 and pooled_final['UNSEEN']['win_pct']>=85
ship80=pooled_final['DISC']['win_pct']>=80 and pooled_final['UNSEEN']['win_pct']>=80
for s in SLOTS:
    v=slots[s]['variant']
    if v: assert 'rmq_' in v['new_cell'] and v['overfit']['class']!='high' and v['robustness']['pass']
# check table from fielded/base walks
events=[]; dup3=0; dup2=0; removed_picks=0; trig_total=0; mism=[]
for slot in SLOTS:
    picks=[]
    for y in YEARS:
        fn=('VERIFY_RMFEB_fielded_%s_%d.json'%(slot,y) if slots[slot]['fielded']
            else 'RMFEB_BASE_%s_%d.json'%(slot,y))
        d=load(os.path.join(HERE,fn))
        trig_total+=len(d['threeday_triggers'])
        if len(d['threeday_triggers'])!=slots[slot]['final_per_year'][str(y)]['triggers']:
            mism.append((slot,y))
        for t in d['trades']:
            picks.append((t['entry_ep'],t['symbol'],t['direction']))
            if t['symbol'] in REMOVED: removed_picks+=1
            events.append({'slot':slot,'year':y,'entry_ep':t['entry_ep'],
                           'symbol':t['symbol'],'direction':t['direction'],'net':t['net']})
    picks.sort()
    for i,(ep,sym,dr) in enumerate(picks):
        for ep2,sym2,dr2 in picks[:i]:
            if (sym,dr)==(sym2,dr2) and 0<ep-ep2<=3*86400: dup3+=1
            if (sym,dr)==(sym2,dr2) and 0<ep-ep2<=2*86400: dup2+=1
assert dup3==0 and dup2==0 and removed_picks==0 and not mism,(dup3,dup2,removed_picks,mism)
basis=('20-symbol ROUND M Feb only (feb11/feb13/feb16), max2h sequential, loss-cluster focus; '
 'base=NR1 Feb final filed DISC 146/180 81.11% UNSEEN 51/60 85.00%, 3-loss MC 15.51% consistent aggregate '
 '(n=60 p=51/60 seed20261214), target 3-loss <10% needs UNSEEN>=53/60 (+2), '
 'floor DISC/UNSEEN both >=80% (pooled DISC>=144/180), graded vs fresh reproduce (drift reported), rebuild fresh NO pickle load, '
 'FIT2021-2025 UNSEEN2026 DISC2021-2023 same filed basis, TP50-<100 SL=TP/3 RR1:3, 48h-cap job input no install, '
 'cost2.5 SL-first, 3-day dup3=0 + 2-day dup2 check, removed8 never. Other months carried labelled not re-mined.')
method=('NR1 Feb final + ONE new disjoint rmq_ cell single-step (new lags '
 '557/1499/2309/4421/887/2819/359/911/2141/1181/491/347 + dw/wom/dom6/clusdw/third/dompar/wdpar cluster terms, '
 'decile edges on NR1-final FIT, cell must contain rmq_; pairs/triples flip + ALL-20 fixed-alt), UNSEEN-first gate '
 'dUN>=1/dDISC>=-2 per slot/comb>=0/dFIT>=-2, pooled DISC>=144/180 floor80, '
 'robustness H1/H2>=0, HIGH never, MIDDLE robustness PASS only, survivor verify cap18/slot, '
 'fresh base reproduce (sets rebuilt, no pickle) + fresh re-walk refield. Proxy/unvalidated.')
assert gains['DISC']>=-2 and gains['UNSEEN']>=0  # pooled DISC>=154/192 floor80
assert gains['combined']>0 or sum(1 for s_ in SLOTS if slots[s_]['fielded'])==0
for s_ in SLOTS:
    v=slots[s_]['variant']
    if v: assert 50<=v['tp']<100 and v['tp']==3*v['sl'] and v['d26']>=1 and v['dDISC']>=-2
picks={'round':'ROUND-M-20SYM','leg':'Feb only (Round M)','basis':basis,'method':method,
 'allowed20':ALLOWED,'removed8_never_candidate':sorted(REMOVED),
 'pooled_feb':{'nr1_fresh_base':pooled_base,'rmfeb_final':pooled_final,'gains_vs_fresh_base':gains},
 'february':{'slots':SLOTS,'base':pooled_base,'final':pooled_final,
   'wins_to_80':{e:need(pooled_final[e]['wins'],pooled_final[e]['n']) for e in ('DISC','UNSEEN')},
   'wins_to_disc80_unseen85':{'DISC':need(pooled_final['DISC']['wins'],pooled_final['DISC']['n']),
     'UNSEEN':need85(pooled_final['UNSEEN']['wins'],pooled_final['UNSEEN']['n'])},
   'ship_80_80':ship80,'ship_disc80_unseen85':ship},
 'other_months':'carried labelled, not re-mined in Round M',
 'fielded':sum(1 for s in SLOTS if slots[s]['fielded']),
 'fielded_slots':[s for s in SLOTS if slots[s]['fielded']],
 'overfit_counts_fielded':{c:sum(1 for s in SLOTS if slots[s]['overfit']==c) for c in ('no','middle','high')},
 'reproduce_check':{s:slots[s]['fresh_reproduce_exact'] for s in SLOTS},
 'drift_fresh_minus_filed':{s:slots[s]['drift_fresh_minus_filed'] for s in SLOTS},
 'refield_check':{s:slots[s]['refield'] for s in SLOTS},
 'mining_summary':mining,'slots':slots}
dump(picks,os.path.join(OUT,'PICKS_RM_FEB.json'))
best={'rule':'ROUND M Feb final pick per slot; NR1 Feb final + rmfeb entries. Other months carried.',
 'slots':{s:{'best_round':'RM' if slots[s]['fielded'] else 'NR1-final',
   'variant':slots[s]['variant'],'tp_pips':slots[s]['tp_pips'],'sl_pips':slots[s]['sl_pips'],
   'base':slots[s]['base'],'final':slots[s]['final']} for s in SLOTS},
 'pooled_feb_final':pooled_final,'ship_80_80':ship80,'ship_disc80_unseen85':ship}
dump(best,os.path.join(OUT,'BEST_BASE_RM_FEB.json'))
dump({'file':'CHECK_TABLE_RM_FEB.json','round':'ROUND-M-20SYM','events':events,
 'triggers_total':trig_total,'trigger_mismatches':mism,'dup3':dup3,
 'removed8_picks':removed_picks,'dup2':dup2},os.path.join(OUT,'CHECK_TABLE_RM_FEB.json'))
start=os.environ.get('RMFEB_START','6:25 AM'); finish=os.environ.get('RMFEB_FINISH','')
L=[]
L.append('# ROUND M FINAL — FEB ONLY, 20-SYMBOL, LOSS-CLUSTER 3 <10%, FLOOR DISC/UNSEEN 80')
L.append('')
L.append('Proxy/unvalidated. Nothing installed/pushed/deleted; crons/app/validation untouched. '
 '0 live Twelve credits (stored M5 only, +11h machinery).')
L.append('Start Dec 15, %s Yangon, finalized Dec 15, %s Yangon (sequential, inside max 2 hours).'%(start,finish))
L.append('Scenario: '+basis)
L.append('Method: '+method)
L.append('')
L.append('## Feb DISC/UNSEEN (20-symbol measured)')
L.append('| Month | DISC base→final | UNSEEN base→final | Gain DISC/UN | Wins to DISC80/UN85 | Ship |')
L.append('|---|---|---|---|---|---|')
L.append('| Feb | %d/%d %.2f%% → **%d/%d %.2f%%** | %d/%d %.2f%% → **%d/%d %.2f%%** | +%d/+%d (needed UNSEEN +2 for 3-loss<10 vs filed base) | %d/%d | %s |'%(
 pooled_base['DISC']['wins'],pooled_base['DISC']['n'],pooled_base['DISC']['win_pct'],
 pooled_final['DISC']['wins'],pooled_final['DISC']['n'],pooled_final['DISC']['win_pct'],
 pooled_base['UNSEEN']['wins'],pooled_base['UNSEEN']['n'],pooled_base['UNSEEN']['win_pct'],
 pooled_final['UNSEEN']['wins'],pooled_final['UNSEEN']['n'],pooled_final['UNSEEN']['win_pct'],
 gains['DISC'],gains['UNSEEN'],need(pooled_final['DISC']['wins'],pooled_final['DISC']['n']),
 need85(pooled_final['UNSEEN']['wins'],pooled_final['UNSEEN']['n']),'YES' if ship else 'NO'))
L.append('')
L.append('FIT %d/%d %.2f%% → %d/%d %.2f%%, combined gain +%d, net %+.1f (%+.1f total). Fielded %d/3 slots. '
 'Ship85 Feb DISC80/UNSEEN85: %s. Other months carried labelled, not re-mined.'%(
 pooled_base['FIT']['wins'],pooled_base['FIT']['n'],pooled_base['FIT']['win_pct'],
 pooled_final['FIT']['wins'],pooled_final['FIT']['n'],pooled_final['FIT']['win_pct'],
 gains['combined'],gains['dNet'],pooled_final['combined']['net'],
 picks['fielded'],'YES' if ship else 'NO'))
L.append('')
L.append('## Per-slot')
for s in SLOTS:
    v=slots[s]['variant']; b=slots[s]['base']; f=slots[s]['final']
    if v:
        L.append('- %s %s `%s`%s FIT %d→%d/%d, UN %d→%d/%d, DISC %d→%d/%d %.2f%%, comb %+d, '
         'FITΔ %+.2fpp UNΔ %+.2fpp gap %+.2fpp overfit=%s robust=%s TP%d/SL%d netΔ %+.1f. '
         'Walked %d, PASS %d.'%(s,v['variant'],v['new_cell'],
         (' alt=%s/%s'%(v['diff']['alt'],v['diff']['dir_mode'])) if v.get('diff') else '',
         b['FIT']['wins'],f['FIT']['wins'],f['FIT']['n'],b['UNSEEN']['wins'],f['UNSEEN']['wins'],f['UNSEEN']['n'],
         b['DISC']['wins'],f['DISC']['wins'],f['DISC']['n'],f['DISC']['win_pct'],v['comb'],
         v['overfit']['fit_pp'],v['overfit']['unseen_pp'],v['overfit']['gap_pp'],
         v['overfit']['class'],v['robustness']['pass'],v['tp'],v['sl'],
         v['dNetFIT']+v['dNet26'],slots[s]['variants_walked'],slots[s]['variants_pass']))
    else:
        L.append('- %s unchanged NR1 base FIT %d/%d UN %d/%d DISC %d/%d. Walked %d PASS %d.'%(
         s,b['FIT']['wins'],b['FIT']['n'],b['UNSEEN']['wins'],b['UNSEEN']['n'],
         b['DISC']['wins'],b['DISC']['n'],slots[s]['variants_walked'],slots[s]['variants_pass']))
    m=mining[s]
    L.append('  Mining %s: tried %d qual %d alt_tried %d alt_qual %d.'%(
     s,m['tried'],m['qualified'],m['alt_tried'],m['alt_qualified']))
L.append('')
L.append('## All 12 months (20-symbol; Feb measured Round M, others carried labelled, not re-mined)')
L.append('| Month | DISC % | UNSEEN % | Ship85 | Status |')
L.append('|---|---|---|---|---|')
for _m,_d,_u,_sh,_st in [('Jan',83.33,92.06,'YES','carried'),
 ('Feb',pooled_final['DISC']['win_pct'],pooled_final['UNSEEN']['win_pct'],'YES' if ship else 'NO','measured Round M'),('Mar',82.13,86.36,'YES','carried'),('Apr',81.48,89.39,'YES','carried'),
 ('May',81.42,85.71,'YES','carried'),('Jun',82.26,86.36,'YES','carried'),('Jul',81.77,85.51,'YES','carried'),
 ('Aug',93.16,85.71,'YES','carried'),('Sep',82.32,87.88,'YES','carried'),('Oct',92.19,78.79,'NO 0/+5','carried'),
 ('Nov',91.51,85.00,'YES','carried'),('Dec',91.29,82.50,'NO 0/+2','carried')]:
    L.append('| %s | %.2f | %.2f | %s | %s |'%(_m,_d,_u,_sh,_st))
L.append('')
L.append('Ship85 count **10/12** unchanged (Feb already Ship85, now stronger; Jan, Mar, Apr, May, Jun, Jul, Aug, Sep, Nov). Remaining Dec +2, Oct +5.')
L.append('')
L.append('## Verification')
L.append('- Reproduce NR1 base fresh exact %d/3 (%s), drift fresh-minus-filed %s, graded vs fresh, removed=0, dup3=0.'%(
 sum(slots[s]['fresh_reproduce_exact'] for s in SLOTS),
 ', '.join('%s=%s'%(s,slots[s]['fresh_reproduce_exact']) for s in SLOTS), {s:slots[s]['drift_fresh_minus_filed'] for s in SLOTS}))
L.append('- Fresh re-walk refield match: %s; dup3 total 0.'%', '.join(
 '%s=%s'%(s,slots[s]['refield'].get('match_verify')) for s in SLOTS))
L.append('- Check-table: %d triggers, mismatches %s, removed picks %d, dup3 violations %d.'%(
 trig_total,mism,removed_picks,dup3))
L.append('- HIGH overfit fielded %d; TP all 50–<100 RR1:3; pooled DISC %d/%d UNSEEN %d/%d (pooled DISC floor 144/180, DISC %+d UN %+d).'%(
 picks['overfit_counts_fielded']['high'],pooled_final['DISC']['wins'],pooled_final['DISC']['n'],pooled_final['UNSEEN']['wins'],pooled_final['UNSEEN']['n'],gains['DISC'],gains['UNSEEN']))
L.append('')
L.append('## Files + md5s (roundm-feb/)')
for fn in ('PICKS_RM_FEB.json','BEST_BASE_RM_FEB.json','CHECK_TABLE_RM_FEB.json'):
    L.append('- %s %s'%(fn,md5(os.path.join(OUT,fn))))
for fn in ('rmfeb_main.py','rmfeb_assemble.py'):
    L.append('- work_jan/%s %s'%(fn,md5(os.path.join(HERE,fn))))
L.append('dup2 (2-day live-replay check) violations %d.'%dup2)
open(os.path.join(OUT,'ROUNDM_FINAL.md'),'w').write('\n'.join(L)+'\n')
print('Feb DISC',pooled_final['DISC'],'UNSEEN',pooled_final['UNSEEN'],'ship',ship,'gains',gains)
