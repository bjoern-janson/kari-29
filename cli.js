'use strict';
const fs = require('node:fs');
const {snapshot, parse, model} = require('./engine');
const {census} = require('./census');
const help = `node cli.js new SITES LAW PREVIOUS CURRENT
node cli.js step SIGNED_STEPS [FILE]
node cli.js flip I J [FILE]
node cli.js trace STEPS [FILE]
node cli.js census SITES LAW
File defaults to stdin. Sites are numbered from 0. Flip creates or edits the
branch at this tick. Trace outputs one JSON object per tick including the start.
Laws: odd, one, any, even, idle. Masks are unsigned decimal integers.`;
function integer(x) {
  if (!/^-?\d+$/.test(x) || !Number.isSafeInteger(Number(x))) throw Error('Expected a safe integer.');
  return Number(x);
}
function main([cmd,...args]) {
  const emit = obj => console.log(JSON.stringify(obj));
  if (!cmd || cmd==='--help') return console.log(help);
  if (cmd==='new' && args.length===4) {
    return emit(snapshot(model(integer(args[0]),args[1]),args.slice(2).map(integer)));
  }
  if (cmd==='census' && args.length===2) return emit(integer(args[0])===6 ? require('./experiments/leverage/census').run(6,args[1]).result : census(integer(args[0]),args[1]));
  const required = cmd==='flip' ? 2 : 1;
  if (!['step','trace','flip'].includes(cmd) || ![required,required+1].includes(args.length))
    throw Error(help);
  const s = parse(fs.readFileSync(args[required] ?? 0,'utf8'));
  const m = model(s.n,s.law);
  if (cmd==='flip') {
    s.branch = m.flip(s.branch ?? s.state,integer(args[0]),integer(args[1]));
    return emit(s);
  }
  const steps = integer(args[0]), dir = Math.sign(steps);
  if (!Number.isSafeInteger(s.tick+steps)) throw Error('Tick out of range.');
  for (let k=0; k<=Math.abs(steps); k++) {
    if (cmd==='trace') emit({...s,difference:s.branch ? m.distance(s.state,s.branch) : null});
    if (k===Math.abs(steps)) break;
    s.state = m.step(s.state,dir);
    if (s.branch) s.branch = m.step(s.branch,dir);
    s.tick+=dir;
  }
  if (cmd==='step') emit(s);
}
try {main(process.argv.slice(2));}
catch(e) {console.error(e.message); process.exitCode=1;}
