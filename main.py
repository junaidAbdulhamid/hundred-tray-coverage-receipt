"""Synthetic tray evidence reconciliation; never an actual inspection or release."""
import json
import sys
from pathlib import Path
from collections import defaultdict

def check(ok, msg):
    if not ok: raise ValueError(msg)

def text(x):
    return isinstance(x,str) and bool(x) and x.strip()==x

def fields(x, names):
    return isinstance(x,dict) and set(x)==set(names.split())

def evaluate(d):
    check(fields(d,"tray_id scan_id spec_revision expected observations"),"bad root fields")
    check(all(text(d[k]) for k in ("tray_id","scan_id","spec_revision")),"invalid manifest identifiers")
    expected=d["expected"]
    check(isinstance(expected,list) and expected,"empty manifest")
    slots={}
    parts=set()
    for x in expected:
        check(fields(x,"slot part_id") and all(text(x[k]) for k in ("slot","part_id")),"invalid expected part")
        check(x["slot"] not in slots and x["part_id"] not in parts,"duplicate expected slot or part")
        slots[x["slot"]]=x["part_id"]
        parts.add(x["part_id"])
    check(isinstance(d["observations"],list),"invalid observations")
    byslot=defaultdict(list); unexpected=[]; seen=set(); photo_slots=defaultdict(set); duplicates=0
    keys="tray_id scan_id spec_revision slot part_id photo_ref verdict".split()
    for x in d["observations"]:
        check(fields(x," ".join(keys)) and all(text(x[k]) for k in keys),"bad observation")
        check(x["verdict"] in ("PASS","FAIL"),"invalid verdict")
        ident=tuple(x[k] for k in keys)
        if ident in seen:
            duplicates+=1;continue
        seen.add(ident)
        # Only current scan and tray photos participate in evidence uniqueness.
        if x["tray_id"]==d["tray_id"] and x["scan_id"]==d["scan_id"] and x["spec_revision"]==d["spec_revision"]:
            photo_slots[x["photo_ref"]].add(x["slot"])
        if x["slot"] not in slots:
            unexpected.append(x["slot"])
        else:
            byslot[x["slot"]].append(x)
    rows=[]
    for slot,part in sorted(slots.items()):
        observations=byslot[slot]
        current=[x for x in observations if all(x[k]==d[k] for k in ("tray_id","scan_id","spec_revision")) and x["part_id"]==part]
        reasons=[]
        if not observations: reasons.append("MISSING_SLOT")
        elif not current: reasons.append("NO_MATCHING_EVIDENCE")
        if len(current)!=len(observations): reasons.append("STALE_OR_WRONG_IDENTITY")
        if any(len(photo_slots[x["photo_ref"]])>1 for x in current): reasons.append("PHOTO_REUSED_ACROSS_SLOTS")
        verdicts={x["verdict"] for x in current}
        if len(verdicts)>1: reasons.append("CONFLICTING_VERDICTS")
        if "FAIL" in verdicts: reasons.append("OBSERVED_FAIL")
        rows.append({"slot":slot,"part_id":part,"status":"HOLD" if reasons else "VERIFIED_PASS","reasons":reasons,
                     "matched_evidence":len(current)})
    count=sum(x["status"]=="VERIFIED_PASS" for x in rows)
    return {"status":"READY" if count==len(rows) and not unexpected else "HOLD","rows":rows,
            "verified_pass":count,"expected_slots":len(rows),"unexpected_slots":sorted(set(unexpected)),
            "duplicates_ignored":duplicates,"notice":"Synthetic evidence metadata only; not physical inspection or release."}

def no_duplicates(pairs):
    out={}
    for k,v in pairs:
        check(k not in out,"duplicate JSON key")
        out[k]=v
    return out

def main(args=None):
    args=sys.argv[1:] if args is None else args
    try:
        check(len(args)==1,"usage: python main.py demo.json")
        o=evaluate(json.loads(Path(args[0]).read_text(encoding="utf8"),object_pairs_hook=no_duplicates))
    except (OSError,ValueError,UnicodeError,RecursionError) as e:
        print(json.dumps({"status":"INVALID","error":str(e)}));return 2
    print(json.dumps(o,indent=2,sort_keys=True))
    return 0 if o["status"]=="READY" else 1

if __name__=="__main__": sys.exit(main())
