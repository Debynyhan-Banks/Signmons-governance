"""Recheck the pinned, disabled source mirror at each synthetic dispatch."""
import hashlib
import json
import os
from pathlib import Path
import stat

COMMIT = '566de6765a5a1735cd2ada3293ab40e347a46863'
RECORD = 'ecac3fdc88dab19b08f09d118fefe9b944eeae3ba1b41c337f2ee195fffe60b8'
TREE = 'evidence/APP-013/p08-disabled-candidate-20261226/tree/'
RELEASE = 'evidence/APP-013/p08-sa1-release-local-20261129/release-binding.json'


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def _check(fd, tree):
    # The top level also holds disposable operation roots and the parser fixture.
    # Restrict exact directory inventories to the two pinned source subtrees.
    for name, expected in tree.items():
        directory = isinstance(expected, dict)
        before = os.stat(name, dir_fd=fd, follow_symlinks=False)
        need(before.st_uid == os.getuid() and
             (stat.S_ISDIR(before.st_mode) and stat.S_IMODE(before.st_mode) in (0o700, 0o755)
              if directory else stat.S_ISREG(before.st_mode) and before.st_nlink == 1
              and stat.S_IMODE(before.st_mode) in (0o600, 0o644) and before.st_size <= 1048576),
             'SOURCE_TYPE')
        flags = os.O_RDONLY | os.O_NOFOLLOW | (os.O_DIRECTORY if directory else os.O_NONBLOCK)
        child = os.open(name, flags, dir_fd=fd)
        try:
            need(os.path.samestat(before, os.fstat(child)), 'SOURCE_REPLACED')
            if directory:
                need(set(os.listdir(child)) == expected.keys(), 'SOURCE_INVENTORY')
                _check(child, expected)
            else:
                with open(child, 'rb', closefd=False) as stream:
                    raw = stream.read(before.st_size+1)
                need(len(raw) == before.st_size and digest(raw) == expected, 'SOURCE_PIN')
                if name == 'release-binding.json':
                    need(json.loads(raw) == {'status':'DISABLED', 'version':1}, 'RELEASE')
            after = os.stat(name, dir_fd=fd, follow_symlinks=False)
            need(os.path.samestat(before, after) and before.st_ctime_ns == after.st_ctime_ns, 'SOURCE_DRIFT')
        finally:
            os.close(child)


def verify(root, record, pins):
    """Return a deterministic proof identity. Never accept a path from unpinned input."""
    try:
        raw = (json.dumps(record, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
        need(type(record) is dict and digest(raw) == RECORD, 'CANDIDATE_RECORD')
        record = json.loads(raw)
        need(record['candidateCommit'] == COMMIT and record['release'] == 'DISABLED'
             and record['status'] == 'HOLD' and record['externalActionAuthorized'] is False
             and record['toolCommit'] is record['operationalSourceCommit'] is None, 'DISABLED')
        encoded = json.dumps(pins, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
        need(type(pins) is dict and digest(encoded) == record['mirrorSha256'], 'MIRROR')
        pins = json.loads(encoded)
        locations, files = record['sourceLocations'], record['candidateFiles']
        need(len(pins) == 146 and len(locations) == 33 and len(files) == 14
             and RELEASE in locations and locations.keys() <= pins.keys() and files.items() <= pins.items()
             and all(source == (TREE+key if key in files else key) for key,source in locations.items()),
             'LOCATIONS')
        need(isinstance(root, Path) and root.name == 'signmons-continuous-candidate'
             and root.parent.name.startswith('signmons-candidate-') and root.resolve(strict=True) == root
             and not any(os.path.lexists(p/'.git') for p in (root, *root.parents)), 'PRIVATE_ROOT')
        for path in (root.parent, root):
            info = path.lstat()
            need(stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid()
                 and stat.S_IMODE(info.st_mode) == 0o700, 'PRIVATE_MODE')
        tree = {}
        for name, pin in pins.items():
            *parts, leaf = name.split('/')
            branch = tree
            for part in parts:
                branch = branch.setdefault(part, {})
            branch[leaf] = pin
        fd = os.open(root, os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY)
        try:
            need(os.path.samestat(info, os.fstat(fd)), 'ROOT_CHANGED')
            _check(fd, tree)
            need(os.path.samestat(os.fstat(fd), root.lstat()), 'ROOT_DRIFT')
        finally:
            os.close(fd)
        return digest(('DISABLED:'+COMMIT+':'+RECORD+':'+record['mirrorSha256']).encode())
    except (OSError, TypeError) as exc:
        raise ValueError('SOURCE_INPUT') from exc
