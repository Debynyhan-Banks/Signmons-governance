import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {readFileSync,rmSync,writeFileSync} from 'node:fs';
import {runChild} from '/Users/debynyhanbanks/Web Projects/signmons-backend-r08-recovery/evidence/APP-013/p08-native-entry-local-20261101/source/native_child.mjs';
import {fixturePorts} from '/Users/debynyhanbanks/Web Projects/signmons-backend-r08-recovery/evidence/APP-013/p08-native-entry-local-20261101/source/fixture_ports.mjs';
const source='/Users/debynyhanbanks/Web Projects/signmons-backend-r08-recovery/evidence/APP-013/p08-native-entry-local-20261101/source/';
const python='/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14';
globalThis.fetch=()=>{throw Error('UNINJECTED_NETWORK_FORBIDDEN');};
const observations=[];
for(const scenario of ['normal','headers-never-return','body-never-finishes','cancel-never-finishes']){
 const fixture=JSON.parse(execFileSync(python,['-B',source+'fixture_envelope.py'],{encoding:'utf8'}));
 const r=fixture.request,base=fixturePorts(r);let runtimeCalls=0,headersDelivered=false,bodyFinished=false,cancelCalls=0;
 const started=performance.now();
 try{
  const result=await runChild('--run',structuredClone(r),{...base,fetcher:async(url,options)=>{
   if(!url.includes('/jobs/dispatch-board/'))return base.fetcher(url,options);
   runtimeCalls++;
   if(scenario==='normal'){
    const response=await base.fetcher(url,options);headersDelivered=true;
    return {...response,text:async()=>{const text=await response.text();bodyFinished=true;return text;}};
   }
   if(scenario==='headers-never-return')return new Promise(()=>{});
   headersDelivered=true;
   return {ok:true,status:200,body:{getReader:()=>({read:async()=>{
    if(scenario==='body-never-finishes')return new Promise(()=>{});
    bodyFinished=true;return {done:true};
   },cancel:()=>{cancelCalls++;return scenario==='cancel-never-finishes'?new Promise(()=>{}):Promise.resolve();}})}};
  }});
  const journal=JSON.parse(readFileSync(r.envelopePath.replace(/envelope\.json$/,'journal.json'),'utf8'));
  const auth=journal.authClient;
  assert.equal(runtimeCalls,1);assert.equal(result.sessionClosed,true);assert.deepEqual(result.residuals,[]);
  assert.equal(result.liveAuthorization,false);assert.equal(result.authProofReady,false);
  if(scenario==='normal')assert.equal(result.authenticated,true);
  else{
   assert.equal(result.authenticated,false);assert.equal(auth.authStage,'AUTH_RUNTIME_READ');
   assert.equal(auth.failureCategory,'TIMEOUT');assert.equal(auth.failureCode,'AUTHENTICATION_REFUSED');
   assert.equal(auth.httpStatus,null);assert.equal(auth.failureStage,'RUNTIME_AUTH_INTENT');
  }
  observations.push({scenario,runtimeCalls,headersDelivered,bodyFinished,cancelCalls,elapsedMs:Math.round(performance.now()-started),
   resultAuthenticated:result.authenticated,sessionClosed:result.sessionClosed,residuals:result.residuals,
   retained:Object.fromEntries(['authStage','failureCategory','failureCode','failureStage','httpStatus'].map(k=>[k,auth[k]??null]))});
 }finally{
  for(const root of fixture.cleanup){assert.match(root,/^\/private\/tmp\/p08-coordinator-(?:private-)?[0-9a-f-]{36}$/);rmSync(root,{recursive:true,force:true});}
 }
}
const result={status:'LOCAL_ACTUAL_CHILD_TIMEOUT_AMBIGUITY_REPRODUCED',sourceCommit:'331df03632caf45178260ce29fb6955609ca7a3d',providerCalls:0,realCredentialsRead:false,realDatabaseConnections:0,allFixtureRootsRemoved:true,observations};
writeFileSync('/private/tmp/r70-timeout-witness-result.json',JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify(result));
