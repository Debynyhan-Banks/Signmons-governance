"""Exercise the entire SA1 proof with isolated clocks, ports and one-use journals."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import qualification_session as session
import qualification_integration as flow
from qualification_integration import T, Q, BUILD, PROOF, c, d, second

checks = []


def refuse(label, code, fn, *args):
    try:
        fn(*args)
    except c.Stop as exc:
        assert str(exc) == code, (label,exc)
        checks.append(label)
    else:
        raise AssertionError(label)


def race(fn, args, refusal):
    def attempt(_):
        try:
            return 'accepted', fn(*args)
        except c.Stop as exc:
            return str(exc), None
    with ThreadPoolExecutor(2) as pool:
        rows = list(pool.map(attempt, range(2)))
    assert sorted(x for x,_ in rows) == sorted(['accepted',refusal]),rows
    return next(v for k,v in rows if k=='accepted')


def branch(parent, name, rows):
    # Independent counterfactuals start from the same verified, non-secret
    # proof checkpoint. No branch may re-enter a stage in its own root.
    folder = parent/name
    folder.mkdir(mode=0o700)
    for key,value in rows.items():
        flow.record(folder/key,value)
    return folder


def prerequisite(parent, proposal):
    folder = branch(parent,'credential',{})
    args = folder,proposal,T-135,T-120,T+7200,False
    refuse('prior approval','ATTENDANCE',flow.bind,folder,proposal,T-601,T-120,T+7200,False)
    refuse('overlap','ATTENDANCE',flow.bind,*args[:-1],True)
    refuse('short attendance','ATTENDANCE',flow.bind,*args[:-2],T+7199,False)
    refuse('scope drift','REVIEW',flow.bind,folder,dict(proposal,approvedSpendUsd=1),*args[2:])
    seal = race(flow.bind,args,'CONSUMED')
    failed = branch(parent,'short',{'session':seal})
    refuse('short credential','CREDENTIAL',flow.run_credential,failed,proposal,seal,'short')
    assert not (failed/'credential.closed').exists()
    cred = flow.run_credential(folder,proposal,seal)
    refuse('credential replay','CONSUMED',flow.run_credential,folder,proposal,seal)
    assert cred['purged']==T+61
    return seal,cred


def renew(parent, proposal, seal, cred):
    choice = flow.renewal_choice(proposal,cred,T+175,T+195)
    refuse('before credential purge','IAM_ORDER',flow.renewal_choice,proposal,cred,T+61,T+180)
    refuse('IAM recording too late','IAM_LATE',flow.renewal_choice,proposal,cred,T+520,T+540)
    rows = {'session':seal,'credential.closed':cred}
    folder = branch(parent,'renewal',rows)
    refuse('missing proof','RECEIPT',flow.run_renewal,folder,proposal,seal,dict(cred,rootAbsent=False),choice)
    refuse('decision substitution','IAM_INPUT',flow.run_renewal,folder,proposal,seal,cred,
           dict(choice,operationId=cred['operationId']))
    modes = ('old','missing','changed','role','drift','lost_ack','readback','interrupt')
    for mode in modes:
        trial = branch(parent, mode, rows)
        refuse('renewal '+mode,'IAM_UNVERIFIED',flow.run_renewal,trial,proposal,seal,cred,choice,mode)
        assert not (trial/'iam-proof').exists() and not (trial/'iam.closed').exists()
    iam = flow.run_renewal(folder,proposal,seal,cred,choice)
    refuse('renewal replay','CONSUMED',flow.run_renewal,folder,proposal,seal,cred,choice)
    assert iam['purged']==T+909 and iam['verified']-iam['written']>=420
    return dict(rows, **{'iam.used':choice,'iam.closed':iam})


def paths(parent, proposal, rows):
    import qualification_timing as gate
    seal,cred,iam = (rows[k] for k in ('session','credential.closed','iam.closed'))
    root = branch(parent,'early',rows)
    refuse('IAM cleanup tamper','RECEIPT',flow.handoff,root,proposal,seal,cred,dict(iam,rootAbsent=False))
    terms,facts,scope = flow.handoff(root,proposal,seal,cred,iam)
    assert scope == gate.review(terms,facts)
    def args(folder, approved, recorded):
        choice = gate.Decision(scope,d.OWNER,'SIMULATE_ONE_QUALIFICATION',approved,recorded,T+7200,True)
        return folder,terms,facts,choice
    refuse('approval at purge','ORDER',flow.qualify,args(root,iam['purged'],T+1000))
    refuse('missed recording','COVERAGE',flow.qualify,args(root,T+1859,T+1861))
    failed = branch(parent,'cache',rows)
    bad = args(failed,T+950,T+1000)
    refuse('qualification coverage','QUALIFICATION_UNKNOWN',flow.qualify,bad,True)
    refuse('failed qualification replay','ALREADY_RESERVED',flow.qualify,bad)
    assert not (failed/'policy.review').exists() and not (failed/'qualification').exists()
    timing = c.strict_json(flow.local('qualification_timing_results.json'))
    observed = timing['previousCommitToObservationSeconds']
    assert observed==863
    later = iam['purged']+observed
    result = {}
    for name,folder,a,r,offset in [
        ('early',root,T+950,T+1000,1269),
        ('delayed',branch(parent,'delayed',rows),later,later+60,1952),
        ('last',branch(parent,'last',rows),T+1859,T+1860,1980)]:
        inputs = args(folder,a,r)
        qualified = flow.qualify(inputs)
        start = second(qualified[0]['window']['start'])
        assert start==T+offset
        refuse(name+' replay','ALREADY_RESERVED',flow.qualify,inputs)
        result[name] = inputs,qualified
    return result


def downstream(parent, paths):
    import qualification_timing as gate
    import test_build_package as test
    timing = test.timing
    start = T+3420
    archive = test.artifact.reconstruct()
    report = {}
    with (patch.object(test,'S',start),patch.object(test.boundaries,'S',start),
          patch.object(test.fixture,'NOW',start),
          patch.object(d.t.NativeTransport,'__init__',side_effect=AssertionError('No transport')),
          patch.object(d.t,'bounded_http',side_effect=AssertionError('No HTTP')),
          patch.object(d.t,'owned_process',side_effect=AssertionError('No SDK'))):
        for name,(args,qualified) in paths.items():
            authorization = dict(action='SIMULATE_POLICY_REVIEW_ONCE',target=args[2].operations[BUILD],
                                 qualificationSha256=qualified[2]['resultSha256'],approvedAt=T+2700,
                                 owner=d.OWNER,noOverlap=True,execution=PROOF)
            if name=='early':
                refuse('policy authority missing','POLICY_AUTHORITY',flow.downstream,args,qualified,archive,None)
                refuse('policy approval mismatch','POLICY_AUTHORITY',flow.downstream,args,qualified,archive,
                       dict(authorization,target=args[2].operations[Q]))
            adapter, inputs = flow.downstream(args,qualified,archive,authorization)
            if name=='early':
                refuse('policy approval replay','CONSUMED',flow.downstream,args,qualified,archive,authorization)
            p,q,receipt,facts = inputs
            assert p['operationId']==args[2].operations[BUILD] and p['decision'] is None
            if name=='last':
                timing.review(*inputs)
            else:
                refuse(name+' archived gap','STAGE',timing.review,*inputs)
            if name=='delayed':
                test.native_schema(adapter.spec,inputs)
            # Only substitute the proof review. Use unchanged decision, age,
            # clock, reservation and admission code and the pinned Build runner.
            with patch.object(timing,'review',side_effect=adapter.review):
                if name=='early':
                    for k in ('clear_policy','no_overlap','cleanup_verified','cost_reviewed'):
                        refuse(k,'REVIEW',timing.review,p,q,receipt,replace(facts,**{k:False}))
                    refuse('changed receipt','RECEIPT',timing.review,p,q,dict(receipt,operationId=p['operationId']),facts)
                    refuse('changed cleanup','RECEIPT',timing.review,p,q,receipt,replace(facts,cleanup_at=facts.cleanup_at+1))
                    refuse('changed grant','COVERAGE',timing.review,p,q,receipt,replace(facts,grant_until=T+6961))
                    refuse('moved policy','REVIEW',timing.review,p,q,receipt,replace(facts,policy_at=facts.cleanup_at-1))
                    refuse('external input','RECEIPT',timing.review,p,dict(q,execution='EXTERNAL'),receipt,facts)
                    refuse('changed allowance','BUILD_SCOPE',timing.review,dict(p,allowanceUsd=0),q,receipt,facts)
                    wrong = dict(p,operationId=q['operationId'])
                    refuse('different target','HANDOFF',timing.review,wrong,q,receipt,facts)
                    last = test.boundaries.simulate(inputs,-61,-61)
                    assert test.pkg.admission(inputs,last,adapter.spec)==(start+59,start+60)
                    late = test.boundaries.simulate(inputs,-60,-60)
                    refuse('Build minute closed','NO_ENTRY_TIME',test.pkg.admission,inputs,late,adapter.spec)
                    independent = branch(parent,'race',{})
                    race(timing.reserve,(independent,inputs,last,start-61),'ALREADY_RESERVED')
                    race(timing.admit,(independent,inputs,last,start+59,120),'ENTRY_CONSUMED')
                    refuse('consumed decision','ENTRY_CONSUMED',timing.admit,independent,inputs,last,start+59,120)
                    refuse('elapsed rollback','CLOCK',timing.admit,independent,inputs,last,start+59,123)
                cases = ('success','coverage','policy','owner','quota','interrupted') if name=='delayed' else ('success',)
                with patch.object(d.t,'PROJECT_PIN',c.digest('123456789012')), patch.object(d.t,'ACCOUNT_PIN',c.digest('123456789123')):
                    runs = {case:test.rehearse(adapter.spec,inputs,adapter.upload,case) for case in cases}
            w = q['window']
            report[name] = dict(qualificationStart=second(w['start'])-T, purgeDeadline=second(w['purgeEnd'])-T,
                                qualificationPurged=qualified[2]['rootAbsent'],recordingOffset=args[3].recorded_at-T,
                                margin=1860-(args[3].recorded_at-T),buildAnchor=start-T,
                                gap=start-second(w['purgeEnd']),scenarios=runs)
    return report


def main():
    proposal = session.review()
    assert c.canonical(c.strict_json(c.local_bytes(HERE/'qualification_session.json')))==c.canonical(proposal)
    with TemporaryDirectory() as tmp:
        parent = Path(tmp).resolve()
        seal,cred = prerequisite(parent,proposal)
        rows = renew(parent,proposal,seal,cred)
        selected = paths(parent,proposal,rows)
        report = downstream(parent,selected)
    assert not parent.exists()
    print(json.dumps(dict(status='INTEGRATED_OFFLINE_ONLY',sessionSha256=c.digest(proposal),
                          testSha256=c.digest(c.local_bytes(__file__)),backend=d.SOURCE,
                          credentialPurge=cred['purged']-T, renewalPurge=rows['iam.closed']['purged']-T,
                          paths=report,refusals=checks,refusalCount=len(checks),credentialChecks=len(flow.credential.cases),
                          singleSessionWinner=True,singleBuildEntryWinner=True,proofRootPurged=True,
                          approvedSpendUsd=0,realCredentialReads=0,externalActionAuthorized=False,
                          liveBuildCalls=0,providerCalls=0,liveQualification='UNKNOWN',release='DISABLED'),
                     sort_keys=True,indent=2))


if __name__ == '__main__':
    main()
