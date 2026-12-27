"""Read-only binding for the reviewed detached source. Never load a historical planner."""
import json
import os
import subprocess

from review_controls import APP, HERE, PRIOR, R11, SA1, _reader, digest, need

GOV = '96bdf79a13b5144bd1907e3d5ab9b7bd4b52348b'
BASE = '566de6765a5a1735cd2ada3293ab40e347a46863'
REVISION = '0a1e6261b257cd28288d006642678f87eb693a1f'
TREE = '5d1b04d950771a3c78ced98f30dd4de8d0fd5d54'
STAGE = HERE.parent.parent/'signmons-backend-sa1-stage-20261227'
OLD = 'signmons-backend-r08-recovery'
PACKAGE = '969b51456a7468c58cae489f5fbf74cc41710d91468bdc4ff04fc3ab3cfc175c'


def _revision(root,commit):
    need(root==STAGE and root.resolve(strict=True)==root and type(commit) is str
         and commit==REVISION,'STAGE_PATH')
    env = dict(PATH='/usr/bin:/bin',GIT_CONFIG_GLOBAL=os.devnull,GIT_CONFIG_NOSYSTEM='1',
               GIT_ALLOW_PROTOCOL='',GIT_NO_LAZY_FETCH='1',GIT_TERMINAL_PROMPT='0',GIT_OPTIONAL_LOCKS='0')
    row = subprocess.run(['/usr/bin/git','--no-replace-objects','log','-1','--format=%H %T %P','HEAD'],
                         cwd=root,env=env,capture_output=True,check=True,timeout=30).stdout
    need(row==f'{commit} {TREE} {BASE}\n'.encode(),'STAGE_REVISION')


def _historical(gov,get,renewal,build):
    # Read pinned templates as inert bytes, never import them or follow SDK paths.
    package = json.loads(gov(R11+'EXECUTION_PACKAGE_20261221.json'))
    template = gov(R11+'OPERATOR_TEMPLATE_20261221.py.txt')
    old = json.loads(get('build_package.json'))
    terms = json.loads(get('qualification_terms.json'))
    session = json.loads(get('TR78_REVIEW.json'))
    need(package['sourceCommit']==session['sourceCommit']==terms['backend']==old['backend']==PRIOR
         and digest(package)==renewal['priorPackageSha256'] and digest(template)==package['operatorTemplateSha256']
         and digest(old)==terms['buildPackageSha256']==session['buildPackageSha256']
         and digest(terms)==session['qualificationTermsSha256']
         and digest(get('build_package.py'))==old['plannerSha256']
         and digest(get('qualification_24.py'))==session['qualificationPackageSha256']
         and digest(get('on_demand_78.py'))==session['plannerSha256'],'HISTORY')
    need(f"B=pathlib.Path('{HERE.parent.parent/OLD}')".encode() in template
         and f"SOURCE = '{PRIOR}'".encode() in template
         and b"p['toolCommit']==session.SOURCE" in get('qualification_24.py')
         and f"SOURCE = '{PRIOR}'".encode() in get('preflight_review.py'),'OPERATOR_PINS')
    source = package['sourceFiles']
    deps = old['dependencies']
    changed = sorted(k for k,v in source.items() if renewal['sourceFiles'][k]!=v)
    need(source.keys()==renewal['sourceFiles'].keys() and len(changed)==5
         and old['sourceManifest']==terms['sourceManifest']==source[SA1+'source-manifest.json']
         and old['sourceManifest']!=build['sourceManifest'] and deps.keys()==build['dependencies'].keys()
         and all(v!=build['dependencies'][k] for k,v in deps.items())
         and old['application']!=build['application'] and old['archiveSha256']!=build['archiveSha256'],
         'HISTORICAL_DELTA')
    return dict(checkout=OLD,toolCommit=PRIOR,renewalSourceCommit=PRIOR,renewalDifferences=changed,
                sourceManifestSha256=old['sourceManifest'],dependencyManifests=deps,
                applicationSource=old['application'],archiveSha256=old['archiveSha256'],
                renewalTemplateSha256=digest(template),qualificationPlannerSha256=session['qualificationPackageSha256'],
                buildPlannerSha256=old['plannerSha256'],reusable=False)


def verify(root,commit):
    _revision(root,commit)
    gov = _reader(HERE.parent,GOV)
    def get(name):
        return gov(HERE.name+'/'+name)
    raw = get('local_package_results.json')
    package = json.loads(raw)
    d = json.loads(get('integrated_review.json'))['review']['descriptors']
    need(digest(raw)==PACKAGE and package['backendBase']==BASE and package['projectedGitTree']==TREE
         and {k:digest(v) for k,v in d.items()}==package['descriptors'],'REVIEW')
    iam,q,b = d['renewal'],d['qualification'],d['build']
    need(iam['sourceCommit'] is iam['operatorSha256'] is iam['closeoutSha256']
         is q['toolCommit'] is b['toolCommit'] is None and q['stage']=='BUILD_QUALIFY'
         and q['inventorySha256']==b['stages'][q['stage']]['inventorySha256']
         and q['buildPackageSha256']==digest(b) and iam['qualificationTermsSha256']==digest(q)
         and all(x['externalActionAuthorized'] is False for x in (iam,q,b)),'UNBOUND')
    read = _reader(root,commit)
    source,deps = iam['sourceFiles'],b['dependencies']
    need(len(source)==31 and all(digest(read(k))==v for k,v in source.items()),'RENEWAL')
    need(len(deps)==2 and all(digest(read(APP+k))==v for k,v in deps.items()),'DEPENDENCIES')
    need(q['sourceManifest']==b['sourceManifest']==source[SA1+'source-manifest.json']
         and digest(json.loads(read(SA1+'release-binding.json')))==digest(dict(version=1,status='DISABLED')),
         'RELEASE')
    archive = json.loads(read(SA1+'build-inputs.json'))
    need(archive['sourceCommit']==b['application'] and archive['archiveSha256']==b['archiveSha256']
         and all(archive[k]==v for k,v in package['archive'].items()) and len(archive['files'])==417,
         'APPLICATION')
    # Keep the original application source distinct from the revision of the stage tools.
    inputs = dict(renewal=dict(sourceCommit=commit,sourceFiles=source))
    for name in ('BUILD_QUALIFY','BUILD'):
        inputs[name] = dict(sourceCommit=b['application'],toolCommit=commit,sourceManifestSha256=b['sourceManifest'],
                            dependencyManifests=deps,inventorySha256=b['stages'][name]['inventorySha256'])
    history = _historical(gov,get,iam,b)
    return dict(status='HOLD',release='DISABLED',externalActionAuthorized=False,approvedSpendUsd=0,
                scope='LOCAL_SOURCE_ONLY',liveOperatorInstalled=False,decision=None,session=None,
                renewalMatches=len(source),buildDependencyMatches=len(deps),sourceInputs=inputs,
                sourceInputsSha256=digest(inputs),archive=package['archive'],historical=history,
                blocker='HISTORICAL_OPERATOR_BINDINGS')
