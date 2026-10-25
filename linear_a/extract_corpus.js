// Convert a pinned source snapshot; no translatedWords enters output.
const fs = require('fs'), vm = require('vm'), crypto = require('crypto'), path=require('path');
const src=process.argv[2] || path.join(__dirname,'../sources/lineara/LinearAInscriptions.js');
const s=fs.readFileSync(src,'utf8'), ctx={};vm.createContext(ctx); vm.runInContext(s,ctx,{timeout:10000});
const fields=['name','names','site','support','context','scribe','findspot','words','transliteratedWords','transcription','parsedInscription','imageRights','imageRightsURL','images','facsimileImages','tracingImage'];
const data=[...ctx.inscriptions.values()].map(x=>Object.fromEntries(fields.filter(k=>k in x).map(k=>[k,x[k]])));
fs.writeFileSync(path.join(__dirname,'corpus_snapshot.json'),JSON.stringify(data,null,2));
fs.writeFileSync(path.join(__dirname,'source_manifest.json'),JSON.stringify({url:'https://github.com/mwenge/lineara.xyz',commit:'9c81beba669a4ffec3f5b29d4e7748d02c060eff',file:'LinearAInscriptions.js',sourceSha256:crypto.createHash('sha256').update(s).digest('hex'),recordRepresentations:data.length,excludedFields:['translatedWords'],licenseCaution:'Source-code disclaimer is not proof that underlying editions, photographs or transcriptions carry a blanket open license. Images carry explicit EFA rights; do not relicense source material.'},null,2));
