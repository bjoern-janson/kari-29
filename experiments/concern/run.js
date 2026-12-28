'use strict';
const fs=require('node:fs');
const {gzipSync,gunzipSync}=require('node:zlib');
const {laws,arms,cases,stream,run}=require('./model');
function* rows() {
  for(const law of laws) for(let id=0;id<64;id++) {
    const data=stream(law,id);
    for(const arm of arms) for(const mode of cases)
      yield [law,id,arm,mode,...run(data,arm,mode)];
  }
}
function* saved() {
  const text=gunzipSync(fs.readFileSync(__dirname+'/trials.jsonl.gz')).toString();
  for(const line of text.trim().split('\n')) yield JSON.parse(line);
}
module.exports={rows,saved};
if(require.main===module) {
  const lines=Array.from(rows(),v=>JSON.stringify(v)+'\n');
  fs.writeFileSync('trials.jsonl.gz',gzipSync(lines.join(''),{level:9}));
}
