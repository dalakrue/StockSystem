#!/usr/bin/env python3
"""Assemble APRIL leg of ROUND 10 (20-symbol) outputs into round10-nearest/.
Other months carried labelled (not re-mined here)."""
import hashlib, json, math, os, sys, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
JOBDIR = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(JOBDIR, 'janjun'))
import jj_common as C

SLOTS = ['apr16', 'apr17', 'apr18']
ALLOWED = ['AUDCAD','AUDCHF','AUDJPY','AUDNZD','AUDUSD','CHFJPY','EURAUD',
 'EURCAD','EURCHF','EURGBP','EURJPY','EURNZD','EURUSD','GBPJPY','GBPUSD',
 'NZDCAD','NZDUSD','USDCAD','USDCHF','USDJPY']
REMOVED = ['CADCHF','CADJPY','GBPAUD','GBPCAD','GBPCHF','GBPNZD','NZDCHF','NZDJPY']
START = os.environ.get('R10APR_START', '11:08 AM')
FINISH = os.environ.get('R10APR_FINISH', '')

def load(p):
    with open(p) as f:
        return json.load(f)
def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()
def need(w, n, pct):
    return max(0, math.ceil(pct/100.0*n - 1e-9) - w)
def pct(x):
    return '%.2f%%' % x if x is not None else '-'

def main():
    slots = {}
    for slot in SLOTS:
        repro = load(os.path.join(HERE, 'REPRO_R10APR_%s.json' % slot))
        verify = load(os.path.join(HERE, 'VERIFY_R10APR_%s.json' % slot))
        refield = load(os.path.join(HERE, 'REFIELD_R10APR_%s.json' % slot))
        chosen_name = refield.get('fielded')
        fielded = None
        if chosen_name:
            cand = [v for v in verify['variants']
                    if v['variant'] == chosen_name and v['verdict'] == 'PASS']
            assert cand, (slot, chosen_name)
            # duplicate variant names across targeted passes: match refield per-year
            exact = [v for v in cand if all(
                v['per_year'][y]['wins'] == refield['per'][y]['wins'] and
                abs(v['per_year'][y]['net'] - refield['per'][y]['net']) < 0.05
                for y in refield['per'])]
            assert len(exact) == 1, (slot, chosen_name, len(exact))
            fielded = exact[0]
        base_agg = {k: repro[k] for k in ('FIT','UNSEEN','DISC','combined')}
        if fielded:
            final_agg = fielded['agg']
            final_per = {y: {k: fielded['per_year'][y][k]
                             for k in ('wins','n','net','triggers')}
                         for y in fielded['per_year']}
        else:
            final_agg = base_agg
            final_per = repro['per_year']
        slots[slot] = {
            'slot': slot, 'base_spec_r9': repro['spec'],
            'base': base_agg, 'base_per_year': repro['per_year'],
            'final': final_agg, 'final_per_year': final_per,
            'variant': ({k: fielded.get(k) for k in
                         ('variant','cell','new_cell','sl','tp','dyn','diff',
                          'dFIT','d26','dDISC','comb','dNetFIT','dNet26',
                          'overfit','robustness','gate_vs_r9','gate_path',
                          'verdict')} if fielded else None),
            'tp_pips': fielded['tp'] if fielded else 3*repro['spec']['sl'],
            'sl_pips': fielded['sl'] if fielded else repro['spec']['sl'],
            'overfit': fielded['overfit'] if fielded else None,
            'fielded': bool(fielded),
            'variants_walked': len(verify['variants']),
            'variants_pass': sum(1 for v in verify['variants']
                                 if v['verdict'] == 'PASS'),
            'refield': refield,
            'fresh_reproduce_exact': repro.get('fresh_reproduce_exact'),
            'val20_reuse': repro.get('val20_reuse'),
            'r9_final_filed': repro.get('r9_final'),
            'r9_variant': repro.get('r9_variant'),
            'symbols_used_base': repro.get('symbols_used'),
        }
    def pool(key):
        out = {}
        for era in ('FIT','UNSEEN','DISC','combined'):
            w = sum(slots[s][key][era]['wins'] for s in SLOTS)
            n = sum(slots[s][key][era]['n'] for s in SLOTS)
            net = round(sum(slots[s][key][era]['net'] for s in SLOTS), 1)
            out[era] = {'wins': w, 'n': n, 'net': net,
                        'win_pct': round(100.0*w/n, 2) if n else None}
        return out
    pooled_base, pooled_final = pool('base'), pool('final')
    pooled_filed = {}
    for era in ('FIT','UNSEEN','DISC','combined'):
        w = sum(slots[x]['r9_final_filed'][era]['wins'] for x in SLOTS)
        n = sum(slots[x]['r9_final_filed'][era]['n'] for x in SLOTS)
        net = round(sum(slots[x]['r9_final_filed'][era]['net'] for x in SLOTS), 1)
        pooled_filed[era] = {'wins': w, 'n': n, 'net': net,
                             'win_pct': round(100.0*w/n, 2)}
    drift = {x: {era: slots[x]['base'][era]['wins']
                  - slots[x]['r9_final_filed'][era]['wins']
                 for era in ('FIT','UNSEEN','DISC','combined')} for x in SLOTS}
    gains = {'dFIT': pooled_final['FIT']['wins']-pooled_base['FIT']['wins'],
             'dUNSEEN': pooled_final['UNSEEN']['wins']-pooled_base['UNSEEN']['wins'],
             'dDISC': pooled_final['DISC']['wins']-pooled_base['DISC']['wins'],
             'combined_dW': pooled_final['combined']['wins']-pooled_base['combined']['wins'],
             'dNet': round(pooled_final['combined']['net']-pooled_base['combined']['net'], 1)}
    apr = {'slots': SLOTS, 'base': pooled_base, 'final': pooled_final,
           'wins_to_80': {era: need(pooled_final[era]['wins'],
                                    pooled_final[era]['n'], 80)
                          for era in ('DISC','UNSEEN')},
           'wins_to_80_base': {era: need(pooled_base[era]['wins'],
                                         pooled_base[era]['n'], 80)
                               for era in ('DISC','UNSEEN')},
           'wins_to_85': {era: need(pooled_final[era]['wins'],
                                    pooled_final[era]['n'], 85)
                          for era in ('DISC','UNSEEN')},
           'ship_80_80': (pooled_final['DISC']['win_pct'] >= 80 and
                          pooled_final['UNSEEN']['win_pct'] > 80),
           'unseen_over_80': pooled_final['UNSEEN']['wins'] >= 53}
    assert apr['unseen_over_80'], pooled_final['UNSEEN']
    for s_ in SLOTS:
        if slots[s_]['fielded']:
            assert slots[s_]['final']['UNSEEN']['wins'] >= 17, s_
            assert slots[s_]['overfit']['class'] != 'high', s_
            assert 'r10q_' in (slots[s_]['variant']['new_cell'] or ''), s_
    mining = {}
    for s_ in SLOTS:
        p = os.path.join(HERE, 'MINING_SUMMARY_R10APR_%s.json' % s_)
        if os.path.exists(p):
            mining[s_] = load(p)
    fielded_slots = [s_ for s_ in SLOTS if slots[s_]['fielded']]
    from collections import Counter
    overfit_counts = Counter(slots[s_]['overfit']['class']
                             for s_ in fielded_slots)
    basis = ('20-symbol ROUND 10 April leg only (apr16/apr17/apr18); '
             'base = R9 Apr final chain exact-wrap reproduced fresh first '
             '(filed R9 Apr DISC 150/189 79.37% UNSEEN 58/66 87.88% '
             'FIT 240/321 comb 298/387), graded vs fresh reproduced base '
             'if drift, FIT 2021-2025, UNSEEN 2026, DISC 2021-2023, '
             'TP dynamic 51-99 ladder SL=TP/3 RR1:3, 48h-cap job input '
             'no install, cost 2.5, SL-first, 3-day check table dup3=0. '
             'Other months carried labelled, not re-mined in this leg; '
             'Oct/Feb legs parallel, untouched.')
    method = ('R9 Apr final + ONE new disjoint r10q_ family cell single-step '
              '(decile binning, new lags 307/1151/1877/2711/523/2333/167/'
              '461/1783/1021/263/181, edges mined on R9-final Apr FIT '
              'records, cell must contain an r10q_ term; flip + ALL-20 '
              'fixed-alt fill), DISC-first gate dDISC>=+1/comb>=-4/'
              'UNSEEN-per-slot>=17/22/pooled-UNSEEN>=53/66 (>80%) OR '
              'balanced comb>=+2/dFIT>=0/dUN>=0, DISC-gain ranking first '
              'then combined, adapted robustness H1>=0/H2>=0/UN-floor, '
              'HIGH-overfit never fielded, MIDDLE only robustness PASS, '
              'TP ladder 51-99 on survivors, fresh base reproduce vs R9 '
              'fielded walks + fresh re-walk refield. Proxy/unvalidated.')
    picks = {'round': 'R10-20SYM', 'leg': 'April only',
             'basis': basis, 'method': method,
             'allowed20': ALLOWED, 'removed8_never_candidate': REMOVED,
             'pooled_apr': {'r9_filed': pooled_filed,
                            'r9_fresh_base': pooled_base,
                            'r10apr_final': pooled_final,
                            'base_drift_fresh_minus_filed': drift,
                            'gains_vs_fresh_base': gains},
             'april': apr,
             'other_months': 'carried labelled, not re-mined in Apr leg',
             'fielded': '%d/3' % len(fielded_slots),
             'fielded_slots': fielded_slots,
             'overfit_counts_fielded': dict(overfit_counts),
             'reproduce_check': {s_: bool((slots[s_]['val20_reuse'] or {}).get('r9_fielded_exact')
                                          and (slots[s_]['val20_reuse'] or {}).get('agg_exact_r9'))
                                 for s_ in SLOTS},
             'refield_check': {s_: {'fielded': slots[s_]['refield'].get('fielded'),
                                    'match': slots[s_]['refield'].get('match_verify'),
                                    'dup3': slots[s_]['refield'].get('dup3')}
                               for s_ in SLOTS},
             'mining_summary': mining,
             'slots': slots}
    with open(os.path.join(OUT, 'PICKS_R10_APR.json'), 'w') as f:
        json.dump(picks, f, indent=1)
    best_base = {'rule': 'Round 10 April final pick per slot; R9 Apr final + r10apr entries. Other months carried.',
                 'basis': basis, 'method': method, 'allowed20': ALLOWED,
                 'removed8_never_candidate': REMOVED,
                 'pooled_apr_best_base': pooled_final,
                 'pooled_r9_fresh_base': pooled_base,
                 'pooled_r9_filed': pooled_filed,
                 'april': apr,
                 'slots': {s_: {'slot': s_,
                                'best_round': 'R10APR' if slots[s_]['fielded'] else 'R9-final',
                                'sl_pips': slots[s_]['sl_pips'],
                                'tp_pips': slots[s_]['tp_pips'],
                                'variant': slots[s_]['variant'],
                                'base_spec_r9': slots[s_]['base_spec_r9'],
                                'all_candidates': {
                                    'R9fresh': {**slots[s_]['base'],
                                                'per_year': slots[s_]['base_per_year']},
                                    'R10APR': {**slots[s_]['final'],
                                              'per_year': slots[s_]['final_per_year']}}}
                           for s_ in SLOTS}}
    with open(os.path.join(OUT, 'BEST_BASE_R10_APR.json'), 'w') as f:
        json.dump(best_base, f, indent=1)
    # check table from final walks
    triggers = []; final_syms = set(); n_trades = 0
    for slot in SLOTS:
        slot_trig = 0
        for year in range(2021, 2027):
            if slots[slot]['fielded']:
                p = os.path.join(HERE, 'VERIFY_R10APR_fielded_%s_%d.json' % (slot, year))
            else:
                p = os.path.join(HERE, 'R10APR_BASE_%s_%d.json' % (slot, year))
            d = load(p)
            assert len(d['threeday_triggers']) == slots[slot]['final_per_year'][str(year)]['triggers'], \
                (slot, year)
            slot_trig += len(d['threeday_triggers'])
            for t in d['threeday_triggers']:
                triggers.append({'slot': slot, 'year': year, **t})
            final_syms |= {t['symbol'] for t in d['trades']}
            n_trades += len(d['trades'])
        assert slot_trig == sum(slots[slot]['final_per_year'][str(y)]['triggers']
                                for y in range(2021, 2027)), slot
    assert len(triggers) == sum(slots[s_]['final_per_year'][str(y)]['triggers']
                                for s_ in SLOTS for y in range(2021, 2027))
    assert not (final_syms & set(REMOVED)), final_syms
    assert final_syms <= set(ALLOWED), final_syms
    dup3_total = sum(slots[s_]['refield'].get('dup3') or 0 for s_ in SLOTS)
    # dup3 for unfielded slots: scan base walks
    if len(fielded_slots) < 3:
        for slot in SLOTS:
            if slots[slot]['fielded']:
                continue
            for year in range(2021, 2027):
                d = load(os.path.join(HERE, 'R10APR_BASE_%s_%d.json' % (slot, year)))
                picks_ = [(t['entry_ep'], t['symbol'], t['direction'])
                          for t in d['trades']]
                for i, (ep, sym, dd) in enumerate(picks_):
                    for ep2, sym2, d2 in picks_[:i]:
                        if (sym, dd) == (sym2, d2) and 0 < ep - ep2 <= 3*86400:
                            dup3_total += 1
    assert dup3_total == 0, dup3_total
    with open(os.path.join(OUT, 'CHECK_TABLE_R10_APR.json'), 'w') as f:
        json.dump({'file': 'CHECK_TABLE_R10_APR.json', 'round': 'R10-20SYM',
                   'leg': 'April only', 'total_triggers': len(triggers),
                   'dup3': dup3_total,
                   'trigger_count_assert': 'PASS == sum final_per_year triggers per slot/year/pooled',
                   'triggers': triggers}, f, indent=1)
    # markdown
    L = []
    L.append('# ROUND 10 — 20-SYMBOL — APRIL leg FINAL')
    L.append('')
    L.append('Proxy/unvalidated. No install/push/delete/crons/app/validation. '
             'April only (apr16/apr17/apr18); other months carried labelled, '
             'not re-mined here; Oct/Feb legs parallel, untouched. '
             'Ship target DISC + UNSEEN both 80% (DISC priority, UNSEEN '
             'sacrifice allowed while pooled Apr UNSEEN >80%).')
    L.append('')
    L.append('Base = R9 Apr final chain exact-wrap reproduced fresh first '
             '(removed 8 never candidate). Candidate = R9 Apr final + ONE '
             'new disjoint r10q_ cell single-step (decile binning, new lags, '
             'edges mined on R9-final Apr records, cell must contain an r10q_ '
             'term; flip + ALL-20 fixed-alt fill), TP dynamic 51–99 ladder '
             'SL=TP/3 RR 1:3, FIT 2021–2025, UNSEEN 2026, DISC 2021–2023, '
             '48h-cap job input no install, 3-day check table dup3=0. '
             'Gate: DISC-first dDISC>=+1 / comb>=-4 / UNSEEN per slot '
             '>=17/22 / pooled Apr UNSEEN >=53/66, OR balanced comb>=+2 / '
             'dFIT>=0 / dUN>=0; DISC gain ranking first, then combined. '
             'Adapted robustness H1>=0, H2>=0, UN floor; HIGH-overfit '
             'never fielded, MIDDLE only robustness PASS.')
    L.append('')
    L.append('## April DISC / UNSEEN (20-symbol) vs R9 + wins to 80/80')
    L.append('')
    L.append('| | FIT | UNSEEN | DISC | Combined | Net |')
    L.append('|---|---|---|---|---|---|')
    for label, pool_ in (('R9 filed Apr final', pooled_filed),
                         ('R9 fresh-walk base', pooled_base),
                         ('R10 Apr final', pooled_final)):
        L.append('| %s | %d/%d %s | %d/%d %s | %d/%d %s | %d/%d %s | %+.1f |' % (
            label, pool_['FIT']['wins'], pool_['FIT']['n'], pct(pool_['FIT']['win_pct']),
            pool_['UNSEEN']['wins'], pool_['UNSEEN']['n'], pct(pool_['UNSEEN']['win_pct']),
            pool_['DISC']['wins'], pool_['DISC']['n'], pct(pool_['DISC']['win_pct']),
            pool_['combined']['wins'], pool_['combined']['n'],
            pct(pool_['combined']['win_pct']), pool_['combined']['net']))
    L.append('')
    L.append('Gains vs fresh R9 base: DISC %+d, FIT %+d, UNSEEN %+d, combined %+d wins, '
             'net %+.1f. Fielded %d/3. Overfit fielded: %s.' %
             (gains['dDISC'], gains['dFIT'], gains['dUNSEEN'],
              gains['combined_dW'], gains['dNet'], len(fielded_slots),
              ', '.join('%s %d' % kv for kv in sorted(overfit_counts.items())) or 'none'))
    L.append('')
    L.append('| Month | Base DISC | Base UNSEEN | Final DISC | Final UNSEEN | '
             'Wins to 80 DISC | Wins to 80 UNSEEN | Wins to 85 DISC/UNSEEN | Ship 80/80 |')
    L.append('|---|---|---|---|---|---|---|---|---|')
    L.append('| Apr | %d/%d %s | %d/%d %s | %d/%d %s | %d/%d %s | %d | %d | %d / %d | %s |' % (
        pooled_base['DISC']['wins'], pooled_base['DISC']['n'], pct(pooled_base['DISC']['win_pct']),
        pooled_base['UNSEEN']['wins'], pooled_base['UNSEEN']['n'], pct(pooled_base['UNSEEN']['win_pct']),
        pooled_final['DISC']['wins'], pooled_final['DISC']['n'], pct(pooled_final['DISC']['win_pct']),
        pooled_final['UNSEEN']['wins'], pooled_final['UNSEEN']['n'], pct(pooled_final['UNSEEN']['win_pct']),
        apr['wins_to_80']['DISC'], apr['wins_to_80']['UNSEEN'],
        apr['wins_to_85']['DISC'], apr['wins_to_85']['UNSEEN'],
        'YES' if apr['ship_80_80'] else 'no'))
    L.append('')
    L.append('## Per-slot final')
    L.append('')
    L.append('| Slot | Base DISC | Base UNSEEN | Final FIT | Final UNSEEN | '
             'Final DISC | Final comb | dDISC/dFIT/dUN/comb | TP/SL | '
             'Fielded variant (new cell) | Overfit |')
    L.append('|---|---|---|---|---|---|---|---|---|---|---|')
    for slot in SLOTS:
        s_ = slots[slot]; v = s_['variant']
        L.append('| %s | %d/%d %s | %d/%d %s | %d/%d %s | %d/%d %s | %d/%d %s | '
                 '%d/%d %s | %s | %d/%d | %s | %s |' % (
            slot,
            s_['base']['DISC']['wins'], s_['base']['DISC']['n'], pct(s_['base']['DISC']['win_pct']),
            s_['base']['UNSEEN']['wins'], s_['base']['UNSEEN']['n'], pct(s_['base']['UNSEEN']['win_pct']),
            s_['final']['FIT']['wins'], s_['final']['FIT']['n'], pct(s_['final']['FIT']['win_pct']),
            s_['final']['UNSEEN']['wins'], s_['final']['UNSEEN']['n'], pct(s_['final']['UNSEEN']['win_pct']),
            s_['final']['DISC']['wins'], s_['final']['DISC']['n'], pct(s_['final']['DISC']['win_pct']),
            s_['final']['combined']['wins'], s_['final']['combined']['n'], pct(s_['final']['combined']['win_pct']),
            ('%+d/%+d/%+d/%+d' % (v['dDISC'], v['dFIT'], v['d26'], v['comb'])) if v else '0/0/0/0',
            s_['tp_pips'], s_['sl_pips'],
            ('%s (%s%s)' % (v['variant'], v['new_cell'],
                            (' alt=%s/%s' % (v['diff']['alt'], v['diff']['dir_mode']))
                            if v.get('diff') else '')) if v else '— (R9 base kept)',
            s_['overfit']['class'] if s_['overfit'] else '—'))
    L.append('')
    L.append('Mining per slot: ' + '; '.join(
        '%s tried %s qual %s alt_tried %s alt_qual %s walked %d PASS %d' % (
            s_, mining.get(s_, {}).get('tried'), mining.get(s_, {}).get('qualified'),
            mining.get(s_, {}).get('alt_tried'), mining.get(s_, {}).get('alt_qualified'),
            slots[s_]['variants_walked'], slots[s_]['variants_pass'])
        for s_ in SLOTS) + '.')
    L.append('')
    L.append('## Ship verdict: %s' % ('YES — Apr DISC and UNSEEN both over 80%' if apr['ship_80_80'] else 'NO'))
    L.append('Apr DISC %d/%d %s (wins to 80: %d), UNSEEN %d/%d %s (wins to 80: %d, pooled >80%% %s).' % (
        pooled_final['DISC']['wins'], pooled_final['DISC']['n'], pct(pooled_final['DISC']['win_pct']),
        apr['wins_to_80']['DISC'], pooled_final['UNSEEN']['wins'], pooled_final['UNSEEN']['n'],
        pct(pooled_final['UNSEEN']['win_pct']), apr['wins_to_80']['UNSEEN'],
        'kept' if apr['unseen_over_80'] else 'LOST'))
    L.append('')
    L.append('## Verification')
    L.append('')
    nexact = sum(1 for s_ in SLOTS if picks['reproduce_check'][s_])
    L.append('- Fresh R9 Apr base reproduce exact vs R9 fielded walks: %d/3 (%s). '
             'Drift fresh-minus-filed: %s.' % (
        nexact, ', '.join('%s=%s' % (s_, picks['reproduce_check'][s_]) for s_ in SLOTS),
        ', '.join('%s comb %+d DISC %+d UN %+d' % (x, drift[x]['combined'],
                                                   drift[x]['DISC'], drift[x]['UNSEEN'])
                  for x in SLOTS if drift[x]['combined'] or drift[x]['DISC']
                  or drift[x]['UNSEEN']) or 'none'))
    L.append('- Fresh re-walk refield match (fielded): %s; dup3 total %d.' % (
        ', '.join('%s=%s' % (s_, slots[s_]['refield'].get('match_verify'))
                  for s_ in fielded_slots) or 'none fielded', dup3_total))
    L.append('- Check-table triggers (final walks): %d; trigger-count assert PASS '
             '(== sum final_per_year triggers per slot/year/pooled). dup3=0.' % len(triggers))
    L.append('- Removed 8 in final walks: none (%d trades, 20 symbols only, '
             'asserted in assemble). Fielded cells all contain an r10q_ term; '
             'UNSEEN per fielded slot >=17/22, pooled Apr UNSEEN %d/66 %s (>80%%).' %
             (n_trades, pooled_final['UNSEEN']['wins'], pct(pooled_final['UNSEEN']['win_pct'])))
    L.append('- Stored M5 only, 0 live credits. RAM law: sequential small '
             'chunks, mmap exact f64 bars (28-symbol bars for cross-symbol '
             'features like R9 — walk/candidates 20 only, removed 8 never '
             'candidate), Oct/Feb legs parallel untouched.')
    L.append('')
    L.append('## Speed / wall')
    L.append('')
    L.append('- Start %s Yangon, finish %s Yangon (Dec 14, 2026).' % (START, FINISH or 'see file mtime'))
    L.append('')
    L.append('## Files + md5s')
    L.append('')
    for fn in ('PICKS_R10_APR.json', 'BEST_BASE_R10_APR.json', 'CHECK_TABLE_R10_APR.json'):
        L.append('- %s md5 %s' % (fn, md5(os.path.join(OUT, fn))))
    for fn in ('r10apr_main.py', 'r10apr_assemble.py'):
        L.append('- work_apr/%s md5 %s' % (fn, md5(os.path.join(HERE, fn))))
    with open(os.path.join(OUT, 'APR_R10_FINAL.md'), 'w') as f:
        f.write('\n'.join(L) + '\n')
    print(json.dumps({'pooled_base': pooled_base, 'pooled_final': pooled_final,
                      'gains': gains, 'apr': apr,
                      'fielded': fielded_slots,
                      'reproduce': picks['reproduce_check'],
                      'refield': picks['refield_check'],
                      'triggers': len(triggers), 'dup3': dup3_total}, indent=1))

if __name__ == '__main__':
    main()
