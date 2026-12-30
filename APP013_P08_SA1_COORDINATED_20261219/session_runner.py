"""One conditional decision, five evidence gates. Offline only.

The only CLI operation displays the proposed contract. The engine consumes
simulated clock samples and evidence in memory. It cannot dispatch a worker,
publish a decision, capture an owner response or reserve provider resources.
"""
from copy import deepcopy
from pathlib import Path
import secrets
import sys

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_reserve
import connected_operator as operator
import session_contract as contract
from connected_operator import a, decision, digest, need, NS
from integrated_records import FINAL, _build


def _clock(sample, previous=None, anchor=None):
    need(type(sample) is tuple and len(sample)==2
         and all(type(n) is int and n>0 for n in sample), 'CLOCK')
    wall, mono = sample
    if previous is not None:
        need(wall>=previous[0] and mono>=previous[1], 'CLOCK_REVERSED')
    projected = wall if anchor is None else anchor[0]+mono-anchor[1]
    need(abs(wall-projected)<=2*NS, 'CLOCK_DRIFT')
    return min(wall,projected)//NS, max(wall,projected)//NS


def _check_result(stage, rows, inputs, qualification):
    """Reuse the pinned evidence readers. All row data stays in the fixture."""
    name, w, binding = stage['name'], stage['window'], stage['binding']
    plan, c = stage['plan'], inputs[3].c
    need(type(rows) is dict and set(rows)==set(FINAL[name]), 'INCOMPLETE')
    if name=='BUILD':
        done = _build(plan,binding,w,rows,c)
        first = int(c.timestamp(rows['RESULT']['completedAt']))
        build_reserve.primary_exit(w,first)
        return done
    ref = dict(commit=binding['decisionCommit'],sha256=binding['decisionSha256'])
    done = a.completion(name,plan,ref,stage['evaluation'],w,rows['RESULT'],rows.get('PURGE'),inputs[0],c)
    if name=='BUILD_QUALIFY':
        a.exact(rows['RECEIPT'],rows['RESULT']['receipt'],'QUALIFICATION_RECEIPT')
    if name=='policy':
        need(rows['RESULT']['qualificationSha256']==digest(qualification[1]), 'POLICY_TARGET')
        need(done<w['start']+60-decision.RESERVE, 'OBSERVATION_LATE')
    return done


class Session:
    """A single-use proof. No method produces an attended approval or response."""
    def __init__(self, session, inputs, clock):
        self.session, self.inputs, self.clock = deepcopy(session), inputs, clock
        self.contract = contract.review(self.session, inputs)
        self.issued = clock.sample()
        _clock(self.issued)
        self.nonce = secrets.token_hex(16)
        self.pin = digest(self.preview())
        self.used = False
        self.log = []
        self.initial = self.tip = None
        self.count = 0
        self.phase = 'REVIEW'
        self.stopped_at = None

    def preview(self):
        return dict(mode='PROOF_ONLY', terms=deepcopy(self.contract), issued=list(self.issued),
                    challenge=self.nonce, validSeconds=600, exclusiveSeconds=7320,
                    retry=False, externalActionAuthorized=False)

    def _integrity(self):
        need(digest(self.preview())==self.pin, 'REVIEW_CHANGED')
        a.exact(contract.review(self.session,self.inputs),self.contract,'CONTRACT')
        self._prefix()

    def _prefix(self):
        need(len(self.log)==self.count<=len(a.ORDER), 'HISTORY_DRIFT')
        link = self.initial
        for name,record in zip(a.ORDER,self.log):
            need(type(record) is dict and record.get('stage')==name
                 and record.get('previous')==link, 'HISTORY_DRIFT')
            link = digest(record)
        need(link==self.tip, 'HISTORY_DRIFT')

    def _time(self):
        sample = self.clock.sample()
        low,high = _clock(sample,self.last,self.anchor)
        self.last = sample
        need(self.clock.exclusive() is True, 'OVERLAP')
        need(high<self.origin+7200, 'LEASE_ENDED')
        return low,high

    def _enter(self, first, last):
        low,high = self._time()
        if low<first:
            self.clock.advance_to(first)
            low,high = self._time()
        need(first<=low<=high<=last, 'WINDOW_CLOSED')
        # Store UTC timestamps in the report, after checking both clock bounds.
        return self.last[0]//NS

    def _inspect(self, name, prior, previous, qualification):
        # Use the historical interval calculator only for its numerical limits.
        # Its "approved" slot is an eligibility timestamp here. Never serialize
        # this window as a human decision. The one choice stays at self.anchor.
        if name=='credential':
            recorded = self.origin-120
        else:
            first,last = decision.bounds(name,self.origin,prior)
            recorded = self._enter(first,last)
        w = a.clock.window(name,self.origin,recorded,recorded,prior)
        if name in ('credential','renewal'):
            row = decision.predecessor(self.inputs[0],self.origin-120,
                        (self.session['session'],*self.session['operations'].values()))
            need(digest(row)==self.contract['predecessorSha256'], 'PREDECESSOR')
        plan = a.scope(self.inputs,self.session,name,w,qualification if name=='BUILD' else None)
        scope = digest({k:v for k,v in plan.items() if k!='decision'})
        identity = dict(proof=self.pin, stage=name, scopeSha256=scope, previous=previous,
                        confirmationNs=self.anchor[0], evaluation=recorded)
        # Synthetic identifiers satisfy the result readers' foreign-key checks.
        # They do not identify Git commits or authorize any stage.
        binding = dict(name=name, session=self.session['session'],operationId=plan['operationId'],
                       decisionCommit='0'*40, decisionSha256=digest(identity),scopeSha256=scope)
        return dict(name=name,window=w,binding=binding,plan=plan,evaluation=identity)

    def run(self, answer, fixture):
        need(not self.used, 'CONSUMED')
        self.used = True
        try:
            self._integrity()
            self.anchor = self.last = self.clock.sample()
            _clock(self.anchor,self.issued,self.issued)
            need(max(n-i for n,i in zip(self.anchor,self.issued))<600*NS, 'EXPIRED')
            self.origin = self.anchor[0]//NS+120
            a.exact(answer,dict(choice='SIMULATE_ONCE',previewSha256=self.pin,
                     exclusiveSeconds=7320,mode='PROOF_ONLY'),'SESSION_CHOICE')
            self.initial = self.tip = digest([self.pin,self.anchor])
            self._time()
            self._sequence(fixture)
            self._integrity()
            need(self.count==len(a.ORDER), 'INCOMPLETE')
            self.phase = 'PROOF_COMPLETE'
        finally:
            if self.phase!='PROOF_COMPLETE':
                self.stopped_at = self.phase
                self.phase = 'STOPPED'
        return self.report()

    def _sequence(self, fixture):
        qualification = prior = None
        for name in a.ORDER:
            self.phase = name
            self._integrity()
            stage = self._inspect(name,prior,self.tip,qualification)
            w = stage['window']
            self._integrity()
            entered = self._enter(w['start'],w['stop']-1)
            self._prefix()
            # The proof port returns observations only, never a worker handle.
            evidence = fixture.observe(deepcopy(stage))
            self._prefix()
            a.require_fields(evidence,'mode rows closeoutStart')
            need(evidence['mode']=='PROOF_ONLY', 'PROOF_ONLY')
            rows = evidence['rows']
            done = _check_result(stage,rows,self.inputs,qualification)
            closed = evidence['closeoutStart']
            stamp = self.inputs[3].c.timestamp
            first = stamp(rows['RESULT']['completedAt'])
            need(first>=entered, 'RESULT_BEFORE_ENTRY')
            if name=='BUILD':
                need(type(closed) is int and max(first,w['stop'])<=closed<w['cleanupEnd']-360
                     and closed<=stamp(rows['INDEPENDENT']['completedAt']), 'CLOSEOUT_RESERVE')
            else:
                need(closed is None,'UNEXPECTED_CLOSEOUT')
            self._integrity()
            low,high = self._time()
            end = w['cleanupEnd'] if name in ('credential','renewal') else w['purgeEnd']
            need(done<=low and high<end, 'READBACK_TIME')
            if name=='BUILD_QUALIFY':
                q = deepcopy(rows['RECEIPT'])
                ref = dict(path=a.filename(self.session['session'],name,'RECEIPT'),
                           commit='0'*40,sha256=digest(q))
                qualification = (ref,q)
            record = dict(stage=name, evaluated=w['recorded'], entered=entered, completed=done,
                          readBack=self.last[0]//NS, evidenceSha256=digest(evidence), previous=self.tip,
                          scopeSha256=stage['binding']['scopeSha256'])
            self.log.append(record)
            self.count += 1
            prior,self.tip = done,digest(record)

    def report(self):
        need(self.phase in ('STOPPED','PROOF_COMPLETE'), 'NOT_FINISHED')
        try:
            self._prefix()
        except ValueError:
            self.stopped_at = self.stopped_at or 'READBACK'
            self.phase = 'STOPPED'
            raise
        return dict(status=self.phase,stoppedAt=self.stopped_at,
                    verified=deepcopy(self.log),externalActionAuthorized=False,
                    release='DISABLED',approvedSpendUsd=0,providerCalls=0,retry=False)


def main(args):
    need(args==['--review'] and sys.flags.isolated and sys.dont_write_bytecode
         and __debug__, 'REVIEW_ONLY')
    head = a.git('rev-parse','HEAD').decode().strip()
    inputs = operator.check_sources(head)
    proposed = operator.session_record(head,inputs[1])
    print(contract.describe(contract.review(proposed,inputs)))
    print('Preview only. No session reserved, no live decision or execution. HOLD.')


if __name__=='__main__':
    main(sys.argv[1:])
