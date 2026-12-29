"""Alternate the saved direct and selected binaries. Run after a fresh one build."""
from build import OUT, ROOT, json, statistics, invoke
cold=json.loads((ROOT/'cold.json').read_text())
winner=cold['selected']
ref=next(r['cycles'] for r in json.loads((ROOT/'../../results.json').read_text())['census']
         if r['law']=='one' and r['n']==5)
rows=[]
for i in range(10):
    row={}
    for mask in ([0,winner] if i%2==0 else [winner,0]):
        result=invoke([OUT/str(mask)/'census','bench'],capture_output=True)
        assert dict((k,int(v)) for k,v in (l.split() for l in result.stdout.splitlines()))==ref
        row[str(mask)]=statistics.median(map(int,result.stderr.splitlines()))
    rows.append(row)
direct,selected=[statistics.median(r[str(k)] for r in rows) for k in (0,winner)]
print(json.dumps(dict(plan=winner,medians_ns=rows,direct_ns=direct,selected_ns=selected,
                      speedup=direct/selected),indent=2))
