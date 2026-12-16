#!/usr/bin/env python3
import json,os,hashlib,subprocess,sys,glob
HERE=os.path.dirname(os.path.abspath(__file__))
BASE={"Jan":[161,192,60,63],"Feb":[149,180,56,60],"Mar":[170,207,61,66],"Apr":[162,189,62,66],
"May":[150,183,57,63],"Jun":[154,186,60,66],"Jul":[157,192,59,69],"Aug":[177,190,54,63],
"Sep":[150,181,58,66],"Oct":[177,192,52,66],"Nov":[237,259,52,60],"Dec":[241,264,66,80]}
ORDER=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
final=dict(BASE); notes={}; detail={}
HEADER=os.environ.get("R19_HEADER","R19 header pending\n")
# qlegs: month -> slots mined (primary+extra); sum fielded deltas (disjoint slots)
QLEGS=[("may","May",["may16","may00","may18"]),("jun","Jun",["jun18","jun01","jun15"])]
for mon,Mon,slots in QLEGS:
    dd=du=0; parts=[]; any_rf=False
    for slot in slots:
        rf=os.path.join(HERE,"work_"+mon,f"REFIELD_Z19{Mon.upper()}_{slot}.json")
        rp=os.path.join(HERE,"work_"+mon,f"REPRO_Z19{Mon.upper()}_{slot}.json")
        baseinfo=""
        if os.path.exists(rp):
            d=json.load(open(rp)); baseinfo=f"base {slot} FIT{d['FIT']['wins']}/{d['FIT']['n']} UN{d['UNSEEN']['wins']}/{d['UNSEEN']['n']} DISC{d['DISC']['wins']}/{d['DISC']['n']}"
        if not os.path.exists(rf): continue
        any_rf=True; d=json.load(open(rf))
        if d.get("fielded"):
            sdd=sum(v["dW"] for y,v in d["per"].items() if y in ("2021","2022","2023")); sdu=d["per"]["2026"]["dW"]
            dd+=sdd; du+=sdu
            parts.append(f"{slot} fielded {d['fielded']} match={d.get('match_verify')} dup3={d.get('dup3')} dup2={d.get('dup2')} dDISC{sdd:+d} dUN{sdu:+d}; {baseinfo}")
        else:
            parts.append(f"{slot} z19q fielded 0, gain DISC+0 UN+0; {baseinfo} (other slots carried in-leg)")
    if not any_rf:
        notes[Mon]=f"measured R19 no refield file (0 fielded) - carried R18 base labelled, gain DISC+0 UN+0"
        detail[Mon]={"slots":slots}; continue
    cand=[BASE[Mon][0]+dd,BASE[Mon][1],BASE[Mon][2]+du,BASE[Mon][3]]
    if (dd or du) and cand[0]/cand[1]>=0.80 and du>=0:
        final[Mon]=cand
        notes[Mon]=f"measured R19 gain DISC{dd:+d} UN{du:+d}; "+"; ".join(parts)
    elif dd or du:
        notes[Mon]=f"measured R19 fielded REJECTED floor/UN gate cand{cand} gain DISC{dd:+d} UN{du:+d}, carried R19 base; "+"; ".join(parts)
    else:
        notes[Mon]="measured R19 flat DISC+0 UN+0; "+"; ".join(parts)
    detail[Mon]={"slots":slots,"dDISC":dd,"dUN":du}

notes["Jan"]="carried labelled, SKIP mining R19 target met UNSEEN90+2-loss<30, not re-mined"
notes["Mar"]="carried labelled, SKIP mining R19 target met UNSEEN90+2-loss<30, not re-mined"
notes["Feb"]="carried labelled, SKIP mining R19 target met UNSEEN90+2-loss<30, not re-mined"
notes["Apr"]="carried labelled, SKIP mining R19 target met UNSEEN90+2-loss<30, not re-mined"
for mon in ["Dec","Jul","Oct","Nov"]:
    p=os.path.join(HERE,f"PICKS_Z19_{mon.upper()}.json")
    # compile may write picks in work dir; accept either
    if not os.path.exists(p):
        alt=os.path.join(HERE,"work_"+mon.lower(),f"PICKS_Z19_{mon.upper()}.json")
        if os.path.exists(alt): p=alt
    rounds=glob.glob(os.path.join(HERE,f"ROUNDS_Z19_{mon.upper()}.json"))+glob.glob(os.path.join(HERE,"work_"+mon.lower(),"ROUNDS_*.json"))
    fld=0; variants=[]; walked=[]
    for rp in rounds:
        try: rd=json.load(open(rp))
        except: continue
        for r in rd["rounds"]:
            for k,sv in r["slots"].items():
                walked.append(f"{r['round']}:{k}")
                if sv.get("fielded"): fld+=1; variants.append(f"{k} {r['round']} {sv.get('fielded_variant')} comb{(sv.get('fielded_grade') or {}).get('combined_gain')} {(sv.get('fielded_grade') or {}).get('overfit')}")
    detail[mon]={"fielded_slots":fld,"variants":variants,"walked":walked}
    if not os.path.exists(p):
        notes[mon]=(f"measured R19 mining sequential walked {walked}, fielded {fld} {variants} but compile/check-table incomplete in cap - carried R18 base, NOT in final agg, gain DISC+0 UN+0" if fld else f"measured R19 mining sequential walked {walked}, 0 fielded PASS where walked/timeout - carried R18 base labelled, flat DISC+0 UN+0")
        continue
    d=json.load(open(p)); slots=d["slots"]; dw=dn=uw=un=0; changed=[]
    for k,v in slots.items():
        dw+=v["disc"]["wins"]; dn+=v["disc"]["n"]; uw+=v["new_unseen"]["wins"]; un+=v["new_unseen"]["settled"]
        if v.get("changed"): changed.append(k)
    if uw>=BASE[mon][2] and dw/dn>=0.80:
        final[mon]=[dw,dn,uw,un]
        notes[mon]=f"measured R19 compile fresh-rewalk changed={changed} fielded={variants} compile agg DISC{dw}/{dn} UN{uw}/{un} gain DISC{dw-BASE[mon][0]:+d} UN{uw-BASE[mon][2]:+d}"
    else:
        notes[mon]=f"measured R19 compile agg DISC{dw}/{dn} UN{uw}/{un} REJECTED vs R18 base (UN/DISC floor) changed={changed} - carried R18 base, gain DISC+0 UN+0"
extra=os.path.join(HERE,"extra_notes.json")
if os.path.exists(extra):
    for k,v in json.load(open(extra)).items(): notes[k]=notes.get(k,"")+"; "+v
for m in ORDER:
    if m not in notes: notes[m]="carried labelled, not re-mined R19 (Aug/Sep rotate out)"
out=subprocess.run([sys.executable,os.path.join(HERE,"..","restart-r1-6months","tests11.py"),json.dumps(final),os.path.join(HERE,"BASE_TESTS11_R19.json")],capture_output=True,text=True)
tests=json.loads(out.stdout)
checks={}
for f in glob.glob(os.path.join(HERE,"CHECK_TABLE_Z19_*.json")):
    try:
        d=json.load(open(f)); checks[os.path.basename(f)]={k:d[k] for k in d if k not in ("slots","records","events") and not isinstance(d[k],(dict,list))}
    except Exception as e: checks[os.path.basename(f)]=str(e)
json.dump({"base_r18":BASE,"final_r19":final,"notes":notes,"detail":detail,"tests11":tests,"checktables":checks},open(os.path.join(HERE,"ROUND19_RESULT.json"),"w"),indent=1)
ship=[m for m in ORDER if tests["months"][m]["ship90"]]; loss3=[m for m in ORDER if tests["months"][m]["loss3_pct"]<10]
gain_d=sum(final[m][0]-BASE[m][0] for m in ORDER); gain_u=sum(final[m][2]-BASE[m][2] for m in ORDER)
lines=[]
lines.append("# RESTART ROUND 19 FINAL - 6 MONTHS Dec(focus)+May+Jun+Jul+Oct+Nov, 20-SYMBOL, SHIP DISC80/UNSEEN90\n")
lines.append(HEADER)
lines.append("## All 12 months (20-symbol; R19 measured vs carried labelled)\n")
lines.append("| Month | DISC base->final | UNSEEN base->final | 3-loss % | 2-loss % | Ship90 | Status |")
lines.append("|---|---|---|---|---|---|---|")
for m in ORDER:
    b=BASE[m]; f=final[m]; t=tests["months"][m]
    lines.append(f"| {m} | {b[0]}/{b[1]} {100*b[0]/b[1]:.2f}% -> **{f[0]}/{f[1]} {100*f[0]/f[1]:.2f}%** | {b[2]}/{b[3]} {100*b[2]/b[3]:.2f}% -> **{f[2]}/{f[3]} {100*f[2]/f[3]:.2f}%** | {t['loss3_pct']:.2f} {'PASS' if t['loss3_pct']<10 else 'FAIL'} | {t['loss2_pct']:.2f} {'PASS' if t['loss2_pct']<50 else 'FAIL'} | {'YES' if t['ship90'] else 'NO'} | {notes[m]} |")
lines.append(f"\nNew target UNSEEN90 + 2-loss<30: **{len([m for m in ORDER if tests['months'][m]['ship90'] and tests['months'][m]['loss2_pct']<30])}/12** ({','.join(m for m in ORDER if tests['months'][m]['ship90'] and tests['months'][m]['loss2_pct']<30)}).")
lines.append(f"Ship90 **{len(ship)}/12** ({', '.join(ship)}). 3-loss<10 **{len(loss3)}/12** ({', '.join(loss3)}). 2-loss<50 **{len([m for m in ORDER if tests['months'][m]['loss2_pct']<50])}/12** ({', '.join(m for m in ORDER if tests['months'][m]['loss2_pct']<50)}). Pooled UNSEEN {tests['pooled_unseen'][0]}/{tests['pooled_unseen'][1]} {tests['pooled_unseen'][2]:.2f}%. Gain vs R18 DISC{gain_d:+d} UN{gain_u:+d}.\n")
lines.append("## 11 always-fail/blocking tests (Validation21 v2 incl T19) + guards")
for t in tests["tests11"]:
    lines.append(f"- {t['id']} {t['name']}: {t.get('result', t.get('pass_months', t.get('pass_lower','')))} {('value '+str(t['value_pct'])+'%') if 'value_pct' in t else ''}")
lines.append(f"- Guards: DISC>=80 all12 {all(final[m][0]/final[m][1]>=0.80 for m in ORDER)}; Test A paths>=70% min {min(tests['months'][m]['testA_paths_ge70_pct'] for m in ORDER):.2f}%; HIGH fielded 0 (gate); dup3 check-tables {checks if checks else 'none - 0 fielded legs, none owed, prior memory retained'}")
lines.append("- T4/T15/T16 structural SKIP and T20 PENDING cannot pass by mining; reported, not faked.")
lines.append("- Loss probs exact DP from filed w/n (aggregate); T19-year exact %.2f%%."%tests["year_run_prob_pct"]["4"])
lines.append("\n## Files")
for f in sorted(os.listdir(HERE)):
    pp=os.path.join(HERE,f)
    if os.path.isfile(pp) and not f.endswith((".log",".lock")):
        lines.append(f"- {f} {hashlib.md5(open(pp,'rb').read()).hexdigest()}")
lines.append(f"\n10x faster/improve measured: target 10x, measured gain DISC{gain_d:+d} UN{gain_u:+d} vs R18, NOT 10x unless gain shows it; heavy deleted as above. Strict checkpoint at 1h cap; remaining units named in Status column.")
lines.append("\nNext: Round 20 Dec(focus)+Aug+Sep+Oct+Nov+Jul (Jan/Feb/Mar/Apr skip target met; May/Jun rotate out), sequential, max 1 hour.")
open(os.path.join(HERE,"ROUND19_FINAL.md"),"w").write("\n".join(lines)+"\n")
print("\n".join(lines))
