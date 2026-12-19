// Run in a separate process with the temporary Nest build. No Firebase client.
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import {createRequire} from 'node:module';
import {setTimeout as delay} from 'node:timers/promises';
import {responseDeadline} from '../../signmons-backend-r08-recovery/evidence/APP-013/p08-native-entry-local-20261101/source/transports.mjs';

const require = createRequire(process.argv[2] + '/package.json');
const {Logger} = require('@nestjs/common');
const {RequestAuthGuard} = require('./dist/auth/request-auth.guard.js');
const {parseAuthDiagnosticScope} = require('./dist/auth/auth-diagnostic.js');
const {requestContextMiddleware, getRequestContext} = require('./dist/common/context/request-context.js');
const records = [];
process.env.K_SERVICE = 'signmons-calldesk-staging';
process.env.K_REVISION = 'signmons-calldesk-staging-local';
const original = Logger.prototype.log;
Logger.prototype.log = function (line) {
  assert.equal(this.context, 'P08AuthDiagnostic');
  records.push(JSON.parse(line.replace(/^P08_AUTH_DIAGNOSTIC /, '')));
};
const stamp = offset => new Date(Date.now()+offset).toISOString().replace(/\.\d{3}Z$/, 'Z');

async function exercise(name, latency, beforeVerification, expected, status) {
  const operationId = randomUUID(), jobId = randomUUID(), tenantId = randomUUID();
  const scope = parseAuthDiagnosticScope(JSON.stringify({
    version:1, operationId, jobId, revision:process.env.K_REVISION,
    notBefore:stamp(-5000), expiresAt:stamp(60000)
  }));
  const request = {method:'GET', url:'/jobs/dispatch-board/'+jobId,
    headers:{'x-request-id':operationId}, rawHeaders:['X-Request-Id',operationId],
    header:key=>key==='authorization'?'Bearer local-only':undefined};
  let disabled=false, calls=0, checkRevoked, disabledAtCheck;
  const guard = new RequestAuthGuard({devAuthEnabled:false, authDiagnosticScope:scope,
    identityIssuer:'local',identityAudience:'local'}, {getAuth:()=>({
    async verifyIdToken(token, revoked) {
      calls++;
      checkRevoked=revoked && token==='local-only';
      await delay(latency);
      disabledAtCheck=disabled;
      if (disabled) throw {errorInfo:{code:'auth/user-disabled'}};
      return {tenantId:name==='missing'?undefined:tenantId, sub:'local-only',
        iss:name==='issuer'?'foreign':'local', aud:'local', role:'admin'};
    }
  })});
  const start=performance.now();
  const deadline=responseDeadline(Date.now()+8000,()=>{},'NATIVE_IO_TIMEOUT');
  const server = new Promise((resolve,reject)=>requestContextMiddleware(request,{},()=>{
    guard.canActivate({switchToHttp:()=>({getRequest:()=>request})})
      .then(ok=>ok?'ACCEPTED':'DENIED', error=>error.getStatus())
      .then(result=>resolve({result,context:getRequestContext()}),reject);
  }));
  let caller;
  try { caller=(await deadline.wait(()=>server)).result; }
  catch (error) { assert.ok(deadline.isTimeout(error)); caller='TIMEOUT'; }
  const elapsed=performance.now()-start;
  if (beforeVerification) disabled=true;
  const observed=await server;
  disabled=true;
  assert.equal(disabledAtCheck,beforeVerification);
  assert.equal(calls,1);
  assert.equal(checkRevoked,true);
  assert.equal(observed.result,status);
  assert.equal(observed.context.tenantId,status==='ACCEPTED'?tenantId:undefined);
  assert.equal(caller,latency>5000?'TIMEOUT':status);
  if (caller==='TIMEOUT') assert.ok(elapsed>=4990 && elapsed<latency);
  const pair=records.filter(r=>r.operationId===operationId);
  assert.deepEqual(pair.map(r=>r.event),['BEGIN','END']);
  assert.equal(pair[0].attemptId,pair[1].attemptId);
  assert.equal(pair[1].category,expected);
  assert.ok(!JSON.stringify(pair).includes('local-only'));
  return {name,latency,caller,guard:status,stage:pair[1].stage,category:expected,disabledAtCheck};
}
try {
  const outcomes=await Promise.all([
    exercise('fast',10,false,'ACCEPTED','ACCEPTED'),
    exercise('missing',10,false,'MISSING_TENANT_IDENTITY',401),
    exercise('issuer',10,false,'ISSUER_MISMATCH',401),
    exercise('cleanup-after-verification',6740,false,'ACCEPTED','ACCEPTED'),
    exercise('cleanup-after-timeout',6740,true,'USER_DISABLED',401)
  ]);
  assert.equal(new Set(records.map(r=>r.attemptId)).size,5);
  console.log(JSON.stringify({auth:outcomes}));
} finally { Logger.prototype.log=original; }
