#!/usr/bin/env python3
"""Validate GFF3 feature rows and ID/Parent relationships."""
import argparse, json, sys
from collections import Counter
from pathlib import Path
def inspect(path):
    features=[]; issues=[]; seqids=set(); ids=Counter(); parents=[]; directives=0
    for n,line in enumerate(Path(path).read_text(encoding="utf-8-sig").splitlines(),1):
        if not line or line.startswith("#"):
            if line.startswith("##"): directives+=1
            continue
        cols=line.split("\t")
        if len(cols)!=9: issues.append(f"line {n}: expected 9 tab-separated columns, found {len(cols)}"); continue
        seq,source,kind,start,end,score,strand,phase,attrs=cols
        try: a,b=int(start),int(end)
        except ValueError: issues.append(f"line {n}: start/end must be integers"); continue
        if a<1 or b<a: issues.append(f"line {n}: invalid coordinate range {start}-{end}")
        if strand not in ("+","-",".","?"): issues.append(f"line {n}: invalid strand {strand}")
        if phase not in (".","0","1","2"): issues.append(f"line {n}: invalid phase {phase}")
        if kind=="CDS" and phase==".": issues.append(f"line {n}: CDS feature has no phase")
        parsed={}
        for item in attrs.split(";"):
            if not item: continue
            if "=" not in item: issues.append(f"line {n}: malformed attribute {item}"); continue
            k,v=item.split("=",1); parsed[k]=v
        ident=parsed.get("ID")
        if ident: ids[ident]+=1
        if parsed.get("Parent"): parents.extend((p,n) for p in parsed["Parent"].split(","))
        seqids.add(seq)
        features.append({"line":n,"seqid":seq,"type":kind,"start":a,"end":b,"id":ident,"parent":parsed.get("Parent")})
    for ident,count in ids.items():
        if count>1: issues.append(f"duplicate feature ID: {ident} ({count} occurrences)")
    for parent,line in parents:
        if parent not in ids: issues.append(f"line {line}: unresolved Parent ID {parent}")
    return {"feature_count":len(features),"seqids":sorted(seqids),"type_counts":dict(Counter(f["type"] for f in features)),
            "features":features,"directive_lines":directives,"issues":issues,"ok":not issues}
def self_test():
    sample="##gff-version 3\nchr1\\tsrc\\tgene\\t1\\t20\\t.\\t+\\t.\\tID=g1\nchr1\\tsrc\\tCDS\\t2\\t18\\t.\\t+\\t0\\tID=c1;Parent=g1\n"
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w") as f:
        f.write(sample); f.flush(); r=inspect(f.name)
    assert r["feature_count"]==2 and r["ok"] and r["type_counts"]["CDS"]==1
    print("self-test: PASS")
def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("file",nargs="?"); ap.add_argument("--json",action="store_true"); ap.add_argument("--self-test",action="store_true"); a=ap.parse_args()
    if a.self_test: self_test(); return
    if not a.file: ap.error("provide a GFF3 file or use --self-test")
    try: r=inspect(a.file)
    except OSError as e: print(f"gff3-audit: error: {e}",file=sys.stderr); raise SystemExit(2)
    if a.json: print(json.dumps(r,indent=2))
    else:
        print(f"{r['feature_count']} features · {len(r['seqids'])} sequence IDs")
        for k,v in sorted(r["type_counts"].items()): print(f"  {k:20} {v}")
        for issue in r["issues"]: print("WARN:",issue)
if __name__=="__main__": main()
