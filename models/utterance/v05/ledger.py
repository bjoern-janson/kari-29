"""Audit an external MusicTax snapshot. Write aggregate statistics only."""
import hashlib
import json
import sys
from pathlib import Path

COMMIT='699bb43bb857e4395dd3cd7ba079b01c8955f407'
BLOB='00387985231c145e744f82823b290f88db415765'

def project(rows):
    return [(r['final']['rotation'],r['playlist_provenance'],r['initial']['playlist'],
             r['final']['playlist'],bool(r.get('listener_evidence')),
             bool(r['initial'].get('ranked_destinations'))) for r in rows]

def audit(rows):
    approved=[r for r in rows if r[0]=='approve']
    def group(group_rows):
        paired=[r for r in group_rows if r[2] and r[3]]
        changes=[r for r in paired if r[2]!=r[3]]
        return dict(n=len(group_rows),paired=len(paired),changed=len(changes),
                    changes_with_evidence=sum(r[4] for r in changes),
                    changes_with_ranking=sum(r[5] for r in changes))
    return dict(commit=COMMIT,blob=BLOB,records=len(rows),approved=group(approved),
                provenance={p:group([r for r in approved if r[1]==p])
                            for p in sorted(set(r[1] for r in approved))})

if __name__=='__main__':
    data=Path(sys.argv[1]).read_bytes()
    if hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=BLOB:
        raise ValueError('Expected examples/second_parse.json at '+COMMIT)
    print(json.dumps(audit(project(json.loads(data)['records'])),indent=2))
