"""Look up a single cell from a certified machine."""
import argparse
import json
from pathlib import Path
from synth import query

def cell(machine,t,x):
    if t<0:
        raise ValueError('time must be nonnegative')
    return (query(machine,t,abs(x)) >> int(x<0)) & 1

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('rule','time','position'):
        parser.add_argument(name,type=int)
    args=parser.parse_args()
    m=json.loads(Path(__file__).with_name('machines.json').read_text()).get(str(args.rule))
    if m is None: parser.error('no certificate for that rule')
    if args.time<0: parser.error('time must be nonnegative')
    print(cell(m,args.time,args.position))
