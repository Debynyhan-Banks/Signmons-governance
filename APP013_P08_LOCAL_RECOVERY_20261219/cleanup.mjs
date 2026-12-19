// Same transport, journal and coordinator as the attended path. Every external
// port is replaced by the backend's synthetic in-process implementation.
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {readFileSync, rmSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {setTimeout as delay} from 'node:timers/promises';
import {runChild} from '../../signmons-backend-r08-recovery/evidence/APP-013/p08-native-entry-local-20261101/source/native_child.mjs';
import {fixturePorts} from '../../signmons-backend-r08-recovery/evidence/APP-013/p08-native-entry-local-20261101/source/fixture_ports.mjs';

const fixture = fileURLToPath(new URL('../../signmons-backend-r08-recovery/evidence/APP-013/p08-native-entry-local-20261101/source/fixture_envelope.py',import.meta.url));
const {request,cleanup} = JSON.parse(execFileSync('/opt/homebrew/bin/python3',['-B',fixture]));
try {
  const base=fixturePorts(request);
  const steps=[];
  let late;
  const fetcher=async(url,opts)=>{
    if (url.includes('/jobs/dispatch-board/')) {
      steps.push('read');
      late=delay(6740).then(()=>{
        steps.push('late-response');
        return base.fetcher(url,opts);
      });
      return late;
    }
    const response=await base.fetcher(url,opts);
    if (url.endsWith('/accounts:update')) {
      const body=JSON.parse(opts.body);
      if (body.disableUser===true) steps.push('disabled');
      if ('validSince' in body) steps.push('revoked');
    }
    return response;
  };
  const result=await runChild('--run',structuredClone(request),{...base,fetcher});
  const journal=request.envelopePath.replace(/envelope\.json$/,'journal.json');
  const before=readFileSync(journal,'utf8');
  const {authClient:auth}=JSON.parse(before);
  assert.equal(auth.authStage,'AUTH_RUNTIME_READ');
  assert.equal(auth.transportPhase,'REQUEST');
  assert.equal(auth.failureCategory,'TIMEOUT');
  assert.equal(auth.httpStatus,null);
  assert.equal(auth.phase,'CLOSEOUT_FINISHED');
  assert.ok(auth.disabledVersion);
  assert.equal(result.authenticated,false);
  assert.equal(result.sessionClosed,true);
  assert.deepEqual(result.residuals,[]);
  steps.push('closed');
  await late;
  assert.deepEqual(steps,['read','disabled','revoked','closed','late-response']);
  assert.equal(readFileSync(journal,'utf8'),before);
  console.log(JSON.stringify({cleanup:steps,authenticated:result.authenticated,residuals:result.residuals}));
} finally {
  for(const dir of cleanup){
    assert.match(dir,/^\/private\/tmp\/p08-coordinator-(?:private-)?[0-9a-f-]{36}$/);
    rmSync(dir,{recursive:true});
  }
}
