"""Accept a private synthetic handoff or consume one, never resume forward work."""
import io
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent


def main(argv):
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode and
            len(argv)==2 and argv[0] in ('save','recover') and Path.cwd()==Path.home()):
        raise ValueError('OFFLINE_ONLY')
    sys.path.insert(0,str(HERE))
    import package_handoff as envelope
    from poll_worker import deny
    sys.addaudithook(deny)
    root = Path.cwd()
    mode,identity = argv
    key = sys.stdin.buffer.read(32)
    if mode=='save':
        envelope.save(root,identity,sys.stdin.buffer.read(envelope.LIMIT+1),key,
                      time.monotonic_ns()+120_000_000_000)
        print(json.dumps({'saved':True}))
        return
    if sys.stdin.buffer.read(1):
        raise ValueError('EXTRA_INPUT')
    try:
        payload = envelope.load(root,identity,key)
    except ValueError as error:
        if str(error)!='HANDOFF_CONSUMED':
            raise
        print(json.dumps({'refused':'HANDOFF_CONSUMED'}))
        return
    # The existing recovery entry reads a single binary JSON record from stdin.
    with io.TextIOWrapper(io.BytesIO(payload)) as stream:
        sys.stdin = stream
        envelope.recovery_worker.recover()


if __name__=='__main__':
    main(sys.argv[1:])
