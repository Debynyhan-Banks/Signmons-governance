"""Interruption review only. No clocks, private state, decisions, keys or dispatch."""

# Prefixes from attended_recovery._step and integrated_dispatch._sealed.
ACCESS = ('credential','renewal')
LOCAL = ('FORWARD','PURGE.ready','PURGE')
PHASES = {'credential':LOCAL,'renewal':LOCAL,'BUILD_QUALIFY':LOCAL,'policy':('FORWARD',),
          'BUILD':('FORWARD','BUILD_CLOSEOUT.ready','BUILD_CLOSEOUT','PURGE.ready','PURGE')}
FLAGS = ('noOverlap','withinWindow','sameBinding','authenticated','exclusiveOwner',
         'exitVerified','ledgerComplete','purgeVerified','writeUncertain')


def disposition(stage,markers,facts):
    """Classify a synthetic interrupted prefix. Even a matching handoff grants no authority."""
    if (type(stage) is not str or stage not in PHASES or type(markers) is not list
            or any(type(k) is not str for k in markers) or type(facts) is not dict
            or set(facts)!=set(FLAGS) or any(type(v) is not bool for v in facts.values())):
        raise ValueError('RECOVERY_INPUT')
    chain = PHASES[stage]
    phase = markers[-1] if markers else None
    if tuple(markers)!=chain[:len(markers)]:
        return 'PARTIAL_OR_FOREIGN_CLAIM'
    if facts['writeUncertain'] and stage not in ('renewal','BUILD'):
        raise ValueError('WRITE_SCOPE')
    if facts['purgeVerified'] and phase!='PURGE':
        return 'INCONSISTENT_PURGE_EVIDENCE'
    if not facts['noOverlap']:
        return 'OVERLAP_STOP'
    if not markers:
        return 'NO_RECOVERY_CLAIM'
    if not facts['sameBinding'] or not facts['authenticated']:
        return 'RECONCILE_BINDING_OR_AUTHENTICATION'
    if not facts['exclusiveOwner']:
        return 'OWNERSHIP_STOP'
    if stage=='policy':
        return 'REVIEW_EXISTING_OBSERVATION_ONLY'
    # A consumed marker precedes the actual closeout or removal. It never
    # establishes completion and must survive partial deletion or a crash.
    if phase=='PURGE':
        if not all(facts[k] for k in ('exitVerified','ledgerComplete','purgeVerified')):
            return 'PURGE_CONSUMED_RECONCILE'
        if facts['writeUncertain']:
            return 'LOCAL_PURGE_CONFIRMED_PROVIDER_UNKNOWN'
        return 'LOCAL_PURGE_CONFIRMED_CHECK_COMPLETION'
    if phase=='BUILD_CLOSEOUT':
        return 'CLOSEOUT_CONSUMED_NO_PURGE_HANDOFF'
    if not facts['withinWindow']:
        return 'EXPIRED_OR_CLOCK_UNCERTAIN'
    if not facts['exitVerified']:
        return 'WORKER_EXIT_UNKNOWN'
    if not facts['ledgerComplete']:
        return 'PARTIAL_OR_CHANGED_LEDGER'
    if phase=='FORWARD':
        return 'UNSEALED_NO_RESTART'
    if stage in ACCESS:
        return 'LOCAL_PURGE_ONLY'
    # Native contracts describe a claim and an inspection target. There is
    # no supervised native recovery path in operational_access.recover.
    return 'NATIVE_CLOSEOUT_UNWIRED' if phase=='BUILD_CLOSEOUT.ready' else 'NATIVE_PURGE_UNWIRED'


def review():
    """Static table for a replacement coordinator, never a command or fresh session."""
    complete = dict.fromkeys(FLAGS,True)
    complete.update(writeUncertain=False,purgeVerified=False)
    stages = {}
    for name,chain in PHASES.items():
        phases = {phase:disposition(name,list(chain[:i]),complete)
                  for i,phase in enumerate(chain,1)}
        stages[name] = dict(markers=list(chain),interruptedAfter=phases,
                            supervisedRecoverySource='operational_access.recover' if name in ACCESS else None)
    cases = {}
    def case(label,name,prefix,**changes):
        markers = list(PHASES[name][:prefix])
        cases[label] = dict(stage=name,markers=markers,changes=changes,
                            disposition=disposition(name,markers,dict(complete,**changes)))

    case('noClaim','credential',0)
    case('exitUnknown','credential',1,exitVerified=False)
    case('missingResult','renewal',1,ledgerComplete=False)
    case('sealedWrongKey','credential',2,authenticated=False)
    case('changedSourceOrDecision','renewal',2,sameBinding=False)
    case('tailDeletion','renewal',2,ledgerComplete=False)
    case('otherOperator','renewal',2,noOverlap=False)
    case('concurrentClaim','credential',2,exclusiveOwner=False)
    case('expired','credential',2,withinWindow=False)
    case('writeUnknownBeforeSeal','renewal',1,writeUncertain=True)
    case('writeUnknownSealed','renewal',2,writeUncertain=True)
    case('writeUnknownAfterRemoval','renewal',3,writeUncertain=True,purgeVerified=True)
    case('removalInterrupted','credential',3)
    case('removalVerified','credential',3,purgeVerified=True)
    case('missingCloseoutSuffix','BUILD',4,ledgerComplete=False)
    case('buildWriteUnknown','BUILD',2,writeUncertain=True)
    return dict(status='HOLD',externalActionAuthorized=False,automaticRetry=False,forwardReplay=False,
                cleanupReplay=False,automaticRollback=False,automaticProgression=False,
                stageOrder=list(PHASES),stages=stages,caseDefaults=complete,cases=cases,
                limits=dict(
                    source='operational_access.execute/recover, attended_recovery._step, integrated_dispatch._sealed',
                    handoff='Same reviewed binding, key, clock continuity, parent markers, owner and complete sealed ledger.',
                    exit='Supervisor must verify return, process group absence and matching output before sealing.',
                    credential='Require leader reaped and group absent. Preserve the SDK cache and authenticated completion marker.',
                    renewal='Independent group absence is NOT_MEASURED. An uncertain write may have taken effect.',
                    window='Both clocks must fit the cleanup phase. Late removal cannot establish timely completion.',
                    policy='One forward claim and fresh reviewed observation. No purge or repeat observation.',
                    native='Qualification and Build lack supervised dispatch. Claim consumption alone performs no action.',
                    build='Independent closeout precedes purge. Require identical prefix, independent result and cleanup-only suffix.',
                    purge='Verified removal requires the sealed claim, matching inventory, worker exit and absent root.',
                    reconciliation='Preserve incomplete evidence for separate review. Local removal never proves provider success.'))
