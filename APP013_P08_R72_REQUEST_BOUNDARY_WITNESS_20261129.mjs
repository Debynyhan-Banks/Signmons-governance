import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {readFileSync,writeFileSync,rmSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
const B='/Users/debynyhanbanks/Web Projects/signmons-backend-r08-recovery';
const D=B+'/evidence/APP-013/p08-native-entry-local-20261101/source/';
const {authorizeChild}=await import(pathToFileURL(D+'authority_bridge.mjs'));
const {createPorts}=await import(pathToFileURL(D+'transports.mjs'));
const {fixturePorts}=await import(pathToFileURL(D+'fixture_ports.mjs'));
globalThis.fetch=()=>{throw Error('REAL_NETWORK_FORBIDDEN');};
const results=[];
for(const kind of ['immediate_response','fetch_pending','response_returned_after_bound','body_pending']) {
 const f=JSON.parse(execFileSync('/opt/homebrew/bin/python3',['-B',D+'fixture_envelope.py'],{encoding:'utf8'}));
 try {
  const r=f.request,cap=authorizeChild(r.envelopePath,'--run'),base=fixturePorts(r);
  let calls=0,fetchReturned=false,bodyCalls=0;
  const ports=createPorts(cap,r.credentials,{...base,fetcher:async()=>{
   calls++;
   if(kind==='fetch_pending')return new Promise(()=>{});
   if(kind==='response_returned_after_bound')Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,5100);
   fetchReturned=true;
   return {ok:true,status:200,text:async()=>{bodyCalls++;return kind==='body_pending'?new Promise(()=>{}):'{"ok":true}';}};
  }});
  const started=performance.now();let detail=null,success=false;
  try {const response=await ports.fetcher('https://identitytoolkit.googleapis.com/v1/projects/signmons/accounts:lookup',{});assert.equal(await response.text(),'{"ok":true}');success=true;}
  catch(error){detail=ports.fetcher.failureDiagnostic(error);assert.equal(detail.category,'TIMEOUT');assert.equal(detail.phase,kind==='body_pending'?'RESPONSE_READ':'REQUEST');}
  assert.equal(calls,1);assert.equal(success,kind==='immediate_response');
  if(kind==='response_returned_after_bound'){assert.equal(fetchReturned,true);assert.equal(bodyCalls,0);}
  results.push({kind,success,calls,fetchReturned,bodyCalls,diagnostic:detail,elapsedMs:Math.round(performance.now()-started)});
 } finally {for(const root of f.cleanup){assert.match(root,/^\/private\/tmp\/p08-coordinator-(?:private-)?[0-9a-f-]{36}$/);rmSync(root,{recursive:true,force:true});}}
}
const result={status:'PASS_FOUR_INERT_BOUNDARY_CASES',sourceCommit:'371fa859cd0d022732e6aa491b6810e66b74ddc0',cases:results,providerCalls:0,realSqlQueries:0,credentialReads:0,interpretation:'REQUEST can be retained even when the injected fetch returned a response, because the response-bound post-check precedes phase advancement. This does not identify the historical R72 cause.'};
writeFileSync('/private/tmp/r72-request-boundary-witness.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));
