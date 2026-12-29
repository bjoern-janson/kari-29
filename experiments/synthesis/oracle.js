const m = require('../../engine').model(5, 'one');
console.log(JSON.stringify(Array.from({length:m.size}, (_,i)=>m.force(i))));
