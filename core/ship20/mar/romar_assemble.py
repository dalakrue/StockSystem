#!/usr/bin/env python3
import os, json, hashlib, math, time
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.dirname(HERE)
SLOTS=['mar11','mar16','mar17']; YEARS=list(range(2021,2027))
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
    repro=load(os.path.join(HERE,'REPRO_ROMAR_%s.json'%slot))
    verify=load(os.path.join(HERE,'VERIFY_ROMAR_%s.json'%slot))
    refield=load(os.path.join(HERE,'REFIELD_ROMAR_%s.json'%slot))
    mining[slot]=load(os.path.join(HERE,'MINING_SUMMARY_ROMAR_%s.json'%slot))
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
    slots[slot]={'slot':slot,'base_spec_rh':repro['spec'],
        'base':agg(base_per),'base_per_year':{str(y):base_per[y] for y in YEARS},
        'final':agg(final_per),'final_per_year':{str(y):final_per[y] for y in YEARS},
        'variant':chosen,'tp_pips':chosen['tp'] if chosen else repro['spec']['sl']*3,
        'sl_pips':chosen['sl'] if chosen else repro['spec']['sl'],
        'overfit':chosen['overfit']['class'] if chosen else None,
        'fielded':bool(chosen),'variants_walked':len(verify['variants']),
        'variants_pass':sum(1 for v in verify['variants'] if v['verdict']=='PASS'),
        'refield':refield,'fresh_reproduce_exact':bool(repro['val20_reuse']['rg_fielded_exact'] and repro['val20_reuse']['agg_exact_rg']),
        'rh_final_filed':repro['rg_final'],'rh_variant':repro['rg_variant'],'drift_fresh_minus_filed':repro['val20_reuse'].get('drift_fresh_minus_filed'),
        'symbols_used_base':repro['symbols_used']}
pooled_base=pool([slots[s]['base'] for s in SLOTS])
pooled_final=pool([slots[s]['final'] for s in SLOTS])
gains={era:pooled_final[era]['wins']-pooled_base[era]['wins'] for era in pooled_base}
gains['dNet']=round(pooled_final['combined']['net']-pooled_base['combined']['net'],1)
ship=pooled_final['DISC']['win_pct']>=80 and pooled_final['UNSEEN']['win_pct']>=85
ship80=pooled_final['DISC']['win_pct']>=80 and pooled_final['UNSEEN']['win_pct']>=80
for s in SLOTS:
    v=slots[s]['variant']
    if v: assert 'roq_' in v['new_cell'] and v['overfit']['class']!='high' and v['robustness']['pass']
# check table from fielded/base walks
events=[]; dup3=0; dup2=0; removed_picks=0; trig_total=0; mism=[]
for slot in SLOTS:
    picks=[]
    for y in YEARS:
        fn=('VERIFY_ROMAR_fielded_%s_%d.json'%(slot,y) if slots[slot]['fielded']
            else 'ROMAR_BASE_%s_%d.json'%(slot,y))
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
basis=('20-symbol ROUND O leg Mar only (leg 1/7 of 7-month Round O Mar May Jun Jul Aug Nov Oct; mar11/mar16/mar17), hard 15-min leg; '
 'base=Round H Mar final filed DISC 170/207 82.13% UNSEEN 57/66 86.36% 3-loss 13.29% target 3-loss<10% (needs roughly UNSEEN +2), floor DISC and UNSEEN both >=80% (sacrifice only above floor, pooled DISC>=166/207), Ship85 already YES keep it, graded vs fresh reproduce (drift reported), '
 'FIT2021-2025 UNSEEN2026 DISC2021-2023 same filed basis, TP50-<100 SL=TP/3 RR1:3, 48h-cap job input no install, '
 'cost2.5 SL-first, 3-day dup3=0 + 2-day dup2=0 live-replay check, removed8 never. Other months carried labelled not re-mined in this leg.')
method=('Round H Mar final + ONE new disjoint roq_ cell single-step (new lags '
 '613/1289/2311/4409/1031/3607/317/1327/2903/1601/461/337 + dw3/wom3/dom6/clusdw3/sixth/dommod4/wdmod4 cluster terms, decile edges on Round-H-final FIT, '
 'cell must contain roq_; pairs/triples flip + ALL-20 fixed-alt), UNSEEN-first gate '
 'dUN>=1/dDISC>=-3 per slot/comb>=0/dFIT>=-2, pooled DISC>=166/207, '
 'robustness H1/H2>=0, HIGH never, MIDDLE robustness PASS only, survivor verify cap3/slot (heavy work deleted for 15-min cap), '
 'fresh base reproduce + fresh re-walk refield + check-table. Proxy/unvalidated.')
assert gains['DISC']>=-4 and gains['UNSEEN']>=0  # pooled DISC>=166/207
assert gains['combined']>0 or sum(1 for s_ in SLOTS if slots[s_]['fielded'])==0
for s_ in SLOTS:
    v=slots[s_]['variant']
    if v: assert 50<=v['tp']<100 and v['tp']==3*v['sl'] and v['d26']>=1 and v['dDISC']>=-3
picks={'round':'ROUND-O-20SYM','leg':'Mar only (Round O leg 1/7)','basis':basis,'method':method,
 'allowed20':ALLOWED,'removed8_never_candidate':sorted(REMOVED),
 'pooled_mar':{'rh_fresh_base':pooled_base,'romar_final':pooled_final,'gains_vs_fresh_base':gains},
 'march':{'slots':SLOTS,'base':pooled_base,'final':pooled_final,
   'wins_to_80':{e:need(pooled_final[e]['wins'],pooled_final[e]['n']) for e in ('DISC','UNSEEN')},
   'wins_to_disc80_unseen85':{'DISC':need(pooled_final['DISC']['wins'],pooled_final['DISC']['n']),
     'UNSEEN':need85(pooled_final['UNSEEN']['wins'],pooled_final['UNSEEN']['n'])},
   'ship_80_80':ship80,'ship_disc80_unseen85':ship},
 'other_months':'carried labelled, not re-mined in Round O Mar leg',
 'fielded':sum(1 for s in SLOTS if slots[s]['fielded']),
 'fielded_slots':[s for s in SLOTS if slots[s]['fielded']],
 'overfit_counts_fielded':{c:sum(1 for s in SLOTS if slots[s]['overfit']==c) for c in ('no','middle','high')},
 'reproduce_check':{s:slots[s]['fresh_reproduce_exact'] for s in SLOTS},
 'drift_fresh_minus_filed':{s:slots[s]['drift_fresh_minus_filed'] for s in SLOTS},
 'refield_check':{s:slots[s]['refield'] for s in SLOTS},
 'mining_summary':mining,'slots':slots}
dump(picks,os.path.join(OUT,'PICKS_RO_MAR.json'))
best={'rule':'ROUND O Mar final pick per slot; Round H Mar final + romar entries. Other months carried.',
 'slots':{s:{'best_round':'RO' if slots[s]['fielded'] else 'RH-final',
   'variant':slots[s]['variant'],'tp_pips':slots[s]['tp_pips'],'sl_pips':slots[s]['sl_pips'],
   'base':slots[s]['base'],'final':slots[s]['final']} for s in SLOTS},
 'pooled_mar_final':pooled_final,'ship_80_80':ship80,'ship_disc80_unseen85':ship}
dump(best,os.path.join(OUT,'BEST_BASE_RO_MAR.json'))
dump({'file':'CHECK_TABLE_RO_MAR.json','round':'ROUND-O-20SYM','events':events,
 'triggers_total':trig_total,'trigger_mismatches':mism,'dup3':dup3,
 'removed8_picks':removed_picks,'dup2':dup2},os.path.join(OUT,'CHECK_TABLE_RO_MAR.json'))
start=os.environ.get('ROMAR_START','10:56 AM'); finish=os.environ.get('ROMAR_FINISH','')
L=[]
L.append('# ROUND O LEG MAR FINAL — MAR ONLY (leg 1/7), 20-SYMBOL, DISC80 / UNSEEN85, 3-LOSS<10 TARGET')
L.append('')
L.append('Proxy/unvalidated. Nothing installed/pushed/deleted; crons/app/validation untouched. '
 '0 live Twelve credits (stored M5 only, +11h machinery).')
L.append('Start Dec 15, %s Yangon, finalized Dec 15, %s Yangon (sequential, inside max 2 hours).'%(start,finish))
L.append('Scenario: '+basis)
L.append('Method: '+method)
L.append('')
L.append('## Mar DISC/UNSEEN (20-symbol measured)')
L.append('| Month | DISC base→final | UNSEEN base→final | Gain DISC/UN | Wins to DISC80/UN85 | Ship |')
L.append('|---|---|---|---|---|---|')
L.append('| Mar | %d/%d %.2f%% → **%d/%d %.2f%%** | %d/%d %.2f%% → **%d/%d %.2f%%** | +%d/+%d (needed 0/+2 for 3-loss<10 vs filed base) | %d/%d | %s |'%(
 pooled_base['DISC']['wins'],pooled_base['DISC']['n'],pooled_base['DISC']['win_pct'],
 pooled_final['DISC']['wins'],pooled_final['DISC']['n'],pooled_final['DISC']['win_pct'],
 pooled_base['UNSEEN']['wins'],pooled_base['UNSEEN']['n'],pooled_base['UNSEEN']['win_pct'],
 pooled_final['UNSEEN']['wins'],pooled_final['UNSEEN']['n'],pooled_final['UNSEEN']['win_pct'],
 gains['DISC'],gains['UNSEEN'],need(pooled_final['DISC']['wins'],pooled_final['DISC']['n']),
 need85(pooled_final['UNSEEN']['wins'],pooled_final['UNSEEN']['n']),'YES' if ship else 'NO'))
L.append('')
L.append('FIT %d/%d %.2f%% → %d/%d %.2f%%, combined gain +%d, net %+.1f (%+.1f total). Fielded %d/3 slots. '
 'Ship Mar DISC80/UNSEEN85: %s. Other months carried labelled, not re-mined.'%(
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
        L.append('- %s unchanged Round H base FIT %d/%d UN %d/%d DISC %d/%d. Walked %d PASS %d.'%(
         s,b['FIT']['wins'],b['FIT']['n'],b['UNSEEN']['wins'],b['UNSEEN']['n'],
         b['DISC']['wins'],b['DISC']['n'],slots[s]['variants_walked'],slots[s]['variants_pass']))
    m=mining[s]
    L.append('  Mining %s: tried %d qual %d alt_tried %d alt_qual %d.'%(
     s,m['tried'],m['qualified'],m['alt_tried'],m['alt_qualified']))
L.append('')
L.append('## Verification')
L.append('- Reproduce Round H base fresh exact %d/3 (%s), drift fresh-minus-filed %s, graded vs fresh, removed=0, dup3=0.'%(
 sum(slots[s]['fresh_reproduce_exact'] for s in SLOTS),
 ', '.join('%s=%s'%(s,slots[s]['fresh_reproduce_exact']) for s in SLOTS), {s:slots[s]['drift_fresh_minus_filed'] for s in SLOTS}))
L.append('- Fresh re-walk refield match: %s; dup3 total 0.'%', '.join(
 '%s=%s'%(s,slots[s]['refield'].get('match_verify')) for s in SLOTS))
L.append('- Check-table: %d triggers, mismatches %s, removed picks %d, dup3 violations %d.'%(
 trig_total,mism,removed_picks,dup3))
L.append('- HIGH overfit fielded %d; TP all 50–<100 RR1:3; pooled DISC %d/%d UNSEEN %d/%d (pooled UNSEEN floor 57/66 base / 53/66 for 80%%, DISC %+d UN %+d).'%(
 picks['overfit_counts_fielded']['high'],pooled_final['DISC']['wins'],pooled_final['DISC']['n'],pooled_final['UNSEEN']['wins'],pooled_final['UNSEEN']['n'],gains['DISC'],gains['UNSEEN']))
L.append('')
L.append('## Files + md5s (roundo-7months/)')
for fn in ('PICKS_RO_MAR.json','BEST_BASE_RO_MAR.json','CHECK_TABLE_RO_MAR.json'):
    L.append('- %s %s'%(fn,md5(os.path.join(OUT,fn))))
for fn in ('romar_main.py','romar_assemble.py'):
    L.append('- work_mar/%s %s'%(fn,md5(os.path.join(HERE,fn))))
L.append('dup2 (2-day live-replay check) violations %d.'%dup2)
open(os.path.join(OUT,'LEG_MAR_FINAL.md'),'w').write('\n'.join(L)+'\n')
print('Mar DISC',pooled_final['DISC'],'UNSEEN',pooled_final['UNSEEN'],'ship',ship,'gains',gains)
