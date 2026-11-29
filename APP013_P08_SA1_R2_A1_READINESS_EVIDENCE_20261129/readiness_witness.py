"""Current source only; inert CLI/cache replacements, no native authority or I/O."""
import contextlib,copy,json,sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,'/Users/debynyhanbanks/Web Projects/signmons-backend-r08-recovery/evidence/APP-013/p08-sa1-release-local-20261129')
import contract as c
import transport as t
import test_qualification as tests
from test_release import plan,NOW,iso

def native(p):
    n=t.NativeTransport.__new__(t.NativeTransport)
    n.p=p;n.mode='run';n.times=c.validate_stage(p);n.owner_token='';n.build_token='';n.password=''
    n.context={};n.closed=False;n.counts=dict.fromkeys(p['limits'],0)
    n.clock_gate=lambda end:NOW
    return n

synthetic='billingAccounts/ABC-DEF-GHI'
p=plan('BUILD_QUALIFY')
p['resources']['billingAccountSha256']=c.digest(synthetic.encode())
n=native(p);n.active=('billing',{})
with patch.object(t,'owned_process',return_value=c.canonical({'projectId':'signmons','billingEnabled':True,'billingAccountName':synthetic}).encode()):
    try:n._dispatch('billing',{},NOW+900)
    except c.Stop as e:billing_native=str(e)
    else:raise AssertionError('Expected current native pin rejection')
assert billing_native=='BILLING_ACCOUNT'
case=tests.CollectorTests()
with patch.object(tests,'plan',return_value=p):
    result,_=case.run_case()
assert result['status']=='QUALIFICATION_UNKNOWN'

p=plan('BUILD_QUALIFY');n=native(p);n.active=('cache',{})
observed=[]
def cache(root,horizon):
    observed.append(horizon)
    if not NOW+3600>horizon:raise c.Stop('SYNTHETIC_CACHED_TOKEN_EXPIRED')
    return 'SYNTHETIC_ONLY_NEVER_A_REAL_TOKEN'
acl=SimpleNamespace(CONFIG_ROOT=Path('/nonexistent/synthetic'),http_deadline=lambda _:contextlib.nullcontext(),read_cached_token=cache)
def load(path,name):
    if path.endswith('/restore.py'):return SimpleNamespace(local_environment_gate=lambda:True)
    if path.endswith('/access_check.py'):return acl
    raise AssertionError('Unexpected dependency')
with patch.object(t,'load',side_effect=load):
    try:n._dispatch('cache',{},NOW+900)
    except c.Stop as e:cache_status=str(e)
    else:raise AssertionError('Expected current horizon rejection')
assert observed==[NOW+7200] and cache_status=='SYNTHETIC_CACHED_TOKEN_EXPIRED'
assert NOW+3600>c.timestamp(p['window']['purgeEnd'])
q_read=c.OFFSETS['BUILD_QUALIFY'][2];q_purge=c.OFFSETS['BUILD_QUALIFY'][-1]
build_cleanup=c.OFFSETS['BUILD'][4]
print(json.dumps({'status':'CURRENT_BOUNDARY_CONFLICTS_REPRODUCED',
 'billing':{'savedConvention':'SHA256_UTF8_TEXT','currentConvention':'SHA256_CANONICAL_JSON_STRING','nativeFailure':billing_native,'collectorStatus':result['status'],'syntheticOnly':True},
 'credential':{'syntheticExpiryOffset':3600,'cacheRequiredOffset':observed[0]-NOW,'qualificationPurgeOffset':q_purge,'status':cache_status,'credentialValidThroughoutQualification':True},
 'timing':{'readEnd':q_read,'purgeEnd':q_purge,'laterBuildCleanupSpan':build_cleanup,'earliestGuaranteedBuildCleanupAfterReadEnd':q_read+build_cleanup,'afterPurge':q_purge+build_cleanup,'maximumHandoffWithFreshOneHourToken':3600-build_cleanup},
 'externalCalls':0,'credentialStoreReads':0,'sourceChanges':0},indent=2))
