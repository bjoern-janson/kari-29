'use strict';
// Each frame is the upper triangle of a simple graph in lexicographic order.
// With at most eight sites, all 28 bits fit in a positive JS bitwise integer.
const Universe = (() => {
  const laws = Object.freeze({
    odd: k => k % 2 === 1,
    one: k => k === 1,
    any: k => k > 0,
    even: k => k % 2 === 0,
    idle: () => false
  });

  function count(x) {
    let c = 0;
    for (; x; x &= x - 1) c++;
    return c;
  }

  function model(n, law) {
    if (!Number.isInteger(n) || n < 2 || n > 8) throw Error('Use 2 to 8 sites.');
    if (typeof law !== 'string' || !Object.hasOwn(laws, law)) throw Error('Unknown law.');
    const edges = [];
    for (let i = 0; i < n; i++)
      for (let j = i + 1; j < n; j++) edges.push(Object.freeze([i, j]));
    Object.freeze(edges);
    const size = 2 ** edges.length;
    const valid = x => Number.isInteger(x) && x >= 0 && x < size;
    function frame(x) {
      if (!valid(x)) throw Error('Invalid edge mask for this site count.');
      return x;
    }
    function pair(s) {
      if (!Array.isArray(s) || s.length !== 2) throw Error('Expected two frames.');
      frame(s[0]); frame(s[1]);
      return s;
    }
    function bit(i, j) {
      const k = edges.findIndex(([a,b]) => (a === i && b === j) || (a === j && b === i));
      if (k < 0) throw Error('Choose two distinct sites in this universe.');
      return 1 << k;
    }
    function force(x) {
      frame(x);
      const rows = new Uint8Array(n);
      edges.forEach(([i,j], k) => {
        if (x & (1 << k)) {
          rows[i] |= 1 << j;
          rows[j] |= 1 << i;
        }
      });
      let out = 0;
      edges.forEach(([i,j], k) => {
        if (laws[law](count(rows[i] & rows[j]))) out |= 1 << k;
      });
      return out;
    }
    function step(s, direction = 1) {
      const [a,b] = pair(s);
      if (direction === 1) return [b, a ^ force(b)];
      if (direction === -1) return [b ^ force(a), a];
      throw Error('Direction must be 1 or -1.');
    }
    function flip(s, i, j) {
      const [a,b] = pair(s);
      return [a, b ^ bit(i,j)];
    }
    function distance(s, t) {
      pair(s); pair(t);
      return count(s[0] ^ t[0]) + count(s[1] ^ t[1]);
    }
    return Object.freeze({n, law, edges, size, bit, force, step, flip, pair, distance});
  }

  // A branch is a second initial condition. Reverse steps give its own past.
  function snapshot(m, state, branch = null, tick = 0) {
    if (!Number.isSafeInteger(tick)) throw Error('Invalid tick.');
    return {format:'ug/1', n:m.n, law:m.law, tick, state:[...m.pair(state)],
      branch:branch === null ? null : [...m.pair(branch)]};
  }
  function parse(raw) {
    const obj = JSON.parse(raw);
    if (obj?.format !== 'ug/1' || !Number.isSafeInteger(obj.tick) ||
        !Object.hasOwn(obj,'branch')) throw Error('Expected a ug/1 snapshot.');
    return snapshot(model(obj.n, obj.law), obj.state, obj.branch, obj.tick);
  }
  function advance(s, direction) {
    const m = model(s.n,s.law);
    return snapshot(m,m.step(s.state,direction),
      s.branch === null ? null : m.step(s.branch,direction),s.tick+direction);
  }
  return Object.freeze({laws, count, model, snapshot, parse, advance});
})();
if (typeof module !== 'undefined') module.exports = Universe;
