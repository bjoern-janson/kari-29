"""Interpret a phrase on the second agent's four-lamp display."""
from argparse import ArgumentParser
from run import train
from dialect import trial

parser=ArgumentParser(description=__doc__)
parser.add_argument('scene',nargs='?',default='0000')
parser.add_argument('phrase',nargs='*')
args=parser.parse_args()
if len(args.scene)!=4 or set(args.scene)-set('01'):
    parser.error('use four binary digits')
agents,_,log,_=train(0)
a,b=agents
entry=trial(0)['entry']
for e in log:
    if e['coined']:
        print('AB'[e['speaker']], 'coins',e['phrase'][0])
print(entry['word'],'=',*entry['definition'])
meaning,_=b.hear(entry['definition'])
b.learn(entry['word'],meaning)
phrases=[args.phrase] if args.phrase else [
    ['tesu','bone'],['bone','tesu'],['bone','tesu','bone'],['bona']]
for phrase in phrases:
    if set(phrase)-b.lexicon.keys():
        parser.error('known words are '+', '.join(b.lexicon))
    f,_=b.hear(phrase)
    print(args.scene, ' '.join(phrase), '→', format(f[int(args.scene,2)],'04b'))
