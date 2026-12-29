"""Read only the current operator history. The caller owns the claim and live clocks."""
import attended_operator as a
import integrated_access as access
from review_controls import digest, need

QUAL = 'BUILD_QUALIFY'
COUNTS = dict(project=7, bucket=5, repository=6, identity=3)


def summary(history, inputs):
    """Describe checks recorded at qualification, never a new policy or Build decision."""
    try:
        packet = history.packet('policy')
        sid = packet['session']
        head = packet['stages'][-1]['decision']['commit']
        need(history.sid==sid and history.head==head, 'POLICY_DECISION')
        result = _verified(history, packet, inputs)
        history.current(sid, 'policy')
        need(history.head==head, 'HEAD_DRIFT')
        return result
    except (KeyError, IndexError, TypeError, AttributeError, OSError):
        raise ValueError('POLICY_DECISION') from None


def _verified(records, packet, inputs):
    """Replay one committed prefix. Historical evidence conveys no live authority."""
    try:
        binding, window, _, plan = a.resolve(records, packet, inputs)
        need(binding['name']=='policy', 'POLICY_DECISION')
        # Construct the pinned question only. Never invoke the action.
        route = access.route(binding, window, plan, 'forward', None, packet=packet)
        request = route.args[0]['request']
        groups = request['ownerPermissions']
        counts = {name:len(values) for name,values in groups.items()}
        need(counts==COUNTS and sum(counts.values())==21, 'PERMISSION_GROUPS')
        plans, review = inputs[:2]
        need(digest(review['reviews'])==review['reviewSha256']
             and digest(plans[QUAL])==plans['BUILD']['forward']['qualificationPlanSha256'],
             'QUALIFICATION_PLAN')
        for name in (QUAL, 'BUILD'):
            a.exact(plans[name]['forward']['ownerPermissions'], groups, 'OWNER_PERMISSIONS')
            need(digest(plans[name])==review['reviews'][name]['requestSha256'], 'REVIEW_PIN')

        refs = packet['stages'][-2]
        def read(kind):
            ref = refs[kind.lower()]
            path = a.filename(binding['session'], QUAL, kind)
            raw = records.read(ref, path, refs['decision']['commit'])
            need(digest(raw)==ref['sha256'], 'QUALIFICATION_HASH')
            return a.recovery._object(raw)

        result, receipt, purge = read('RESULT'), read('RECEIPT'), read('PURGE')
        a.exact(result['receipt'], receipt, 'QUALIFICATION_RECEIPT')
        need(receipt['checks']['ownerEffectiveAccess'] is True
             and receipt['targetOperationId']==binding['targetOperationId']
             and digest(receipt)==request['qualificationSha256']
             and purge['resultSha256']==digest(result)
             and purge['completedAt']==a.stamp(window['prior']), 'CLEANUP_EVIDENCE')
        return dict(qualificationSha256=digest(receipt), operationId=receipt['operationId'],
                    completedAt=result['completedAt'], cleanupAt=purge['completedAt'],
                    counts=counts, total=sum(counts.values()))
    except (KeyError, IndexError, TypeError, AttributeError, OverflowError, OSError, RecursionError):
        raise ValueError('QUALIFICATION_EVIDENCE') from None
