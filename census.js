'use strict';
const {model, laws} = require('./engine');

// A simultaneous permutation acts on both frames. Return the earliest time
// the orbit meets any relabelling of its own initial pair.
function shapePeriod(m,start,limit) {
  const targets = new Set();
  function visit(p) {
    if (p.length < m.n) {
      for (let i=0;i<m.n;i++) if (!p.includes(i)) visit([...p,i]);
      return;
    }
    const mask = x => m.edges.reduce((v,[i,j],k) =>
      x & (1<<k) ? v | m.bit(p[i],p[j]) : v,0);
    targets.add(mask(start[0])*m.size+mask(start[1]));
  }
  visit([]);
  let s=start;
  for(let t=1;t<=limit;t++) {
    s=m.step(s);
    if(targets.has(s[0]*m.size+s[1])) return t;
  }
  throw Error('Witness did not return.');
}

// Pack both frames only in the small-system census (20 bits at n=5).
function census(n, law) {
  if (n > 5) throw Error('Exhaustive enumeration is limited to 2–5 sites.');
  const m = model(n,law);
  const F = Array.from({length:m.size}, (_,x) => m.force(x));
  const seen = new Uint8Array(m.size ** 2);
  const cycles = {};
  let longest = 0, witness, total = 0;
  for (let id=0; id<seen.length; id++) {
    if (seen[id]) continue;
    const start = [Math.floor(id / m.size), id % m.size];
    let [a,b] = start, k = id, period = 0;
    do {
      if (seen[k]) throw Error('Transient or merged orbits detected.');
      seen[k] = 1;
      total++;
      const next = a ^ F[b];
      a = b; b = next; k = a*m.size+b;
      period++;
    } while (k !== id);
    cycles[period] = (cycles[period] || 0) + 1;
    if (period > longest) { longest = period; witness = start; }
  }
  if (total !== seen.length) throw Error('Incomplete census.');
  return {n, law, states:total, longest, witness, witnessShapePeriod:shapePeriod(m,witness,longest), cycles};
}

// Uniform over all labelled states and all one-link flips in the current frame.
// Follow the two histories for eight transitions. Report unnormalized totals.
function response(law) {
  const m = model(4,law);
  const sums = Array(9).fill(0);
  let trials = 0;
  for (let a=0; a<m.size; a++) for (let b=0; b<m.size; b++) {
    for (const [i,j] of m.edges) {
      let x = [a,b], y = m.flip(x,i,j);
      trials++;
      for (let t=0; t<sums.length; t++) {
        const d = m.distance(x,y);
        if (!d) throw Error('Distinct states merged.');
        sums[t] += d;
        x = m.step(x); y = m.step(y);
      }
    }
  }
  return {law, trials, totalDifferentBits:sums};
}
function survey() {
  const rows = [];
  for (let n=2; n<=5; n++)
    for (const law of Object.keys(laws)) rows.push(census(n,law));
  return {census:rows, response4:Object.keys(laws).map(response)};
}
module.exports = {census, response, survey};
if (require.main === module) console.log(JSON.stringify(survey(),null,2));
