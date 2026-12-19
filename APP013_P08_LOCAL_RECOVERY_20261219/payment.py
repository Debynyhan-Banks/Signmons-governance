"""Extend only a private copy of the connected synthetic browser fixture."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

suite = Path(__file__).resolve().parent
backend = suite.parents[1] / 'signmons-backend-r08-recovery'
native = Path('evidence/APP-013/p08-native-entry-local-20261101/source')
src = backend / native
out = Path(sys.argv[1]).resolve()
if not __debug__ or not sys.flags.isolated or out.parent != Path('/private/tmp') or not out.name.startswith('signmons-local.'):
    raise RuntimeError('Use isolated verify.zsh')
sys.path.insert(0, str(src))
from test_native_postgres import prior

target = out / native
target.mkdir(parents=True, mode=0o700)
for file in src.glob('*.mjs'):
    shutil.copyfile(file, target / file.name)
for name in ('entry.py', 'fixture_envelope.py'):
    (target / name).symlink_to(src / name)
for name in ('p08-coordinator-auth-local-20261031', 'p08-real-client-binding-local-20261031',
             'p08-authentication-local-20261026'):
    (target.parents[1] / name).symlink_to(src.parents[1] / name)
plan = Path('p08-local-preparation-20261022/plan.json')
settings = json.loads((src.parents[1] / plan).read_bytes())
assert Path(settings['backend']) == backend
settings['backend'] = str(out)
(target.parents[1] / plan.parent).mkdir()
(target.parents[1] / plan).write_text(json.dumps(settings))

driver = target / 'connected_payment_browser.mjs'
source = driver.read_text()
assert sha256(source.encode()).hexdigest() == 'dc00cf2e740335e86c702d8e5bf09318d21293ecd1ea5175a768edbd08ce387a'
source = source.replace('const page=await browser.newPage', 'const session=await browser.newContext')
source = source.replace('}),errors=[];', '});let page=await session.newPage();const errors=[];')
source = source.replace("   await click('create');assert.match(await page.locator('#state').innerText(),/request created/i);",
                        (suite / 'interrupt.mjs.txt').read_text())
source = source.replace('   await hooks.receive(signed.body,signed.signature);await hooks.receive(signed.body,signed.signature);',
                        (suite / 'settle.mjs.txt').read_text())
source = source.replace("   await page.screenshot({path:input.screenshot});", '')
source = source.replace("journal.payment.outcome,'APPLICATION_SETTLED'", "journal.payment.outcome,input.crash?'NOT_OBSERVED':'APPLICATION_SETTLED'")
source = source.replace("status:'CONNECTED_TLS_BROWSER_PASS'", "status:'CONNECTED_TLS_BROWSER_PASS',crash:input.crash")
source = source.replace(' process.stdout.write', (suite / 'close.mjs.txt').read_text() + '\n process.stdout.write')
assert 'await simulateLoss' in source and 'settledAudit' in source and 'closedState' in source
driver.write_text("import {PAYMENT_SQL,recoveryPaymentBinding} from './connected_payment.mjs';\n" + source)


# Run the original transport and connected regression suites against the same temporary build.
checks = subprocess.run([prior.historical.fixture.c.NODE, '--test', '--test-reporter=tap',
                         'test_transports.mjs', 'test_connected_payment.mjs'],
                        cwd=target, text=True, capture_output=True, timeout=180)
if checks.returncode:
    raise AssertionError([line for line in checks.stdout.splitlines()
                          if 'not ok' in line or 'error:' in line][:12] or checks.stderr[-300:])
print('\n'.join(line for line in checks.stdout.splitlines() if line.startswith(('# tests ', '# pass ', '# fail ', '# skipped '))))


class Recovery(prior.BoundPostgreSQL):
    def runTest(self):
        for width, crash in ((1440, False), (390, False), (390, True)):
            with self.subTest(width=width,crash=crash):
                self.setUp()
                payload = dict(host='127.0.0.1', port=int(self.port), cert=str(self.cert), width=width, crash=crash)
                child = subprocess.run([prior.historical.fixture.c.NODE, str(driver)], input=json.dumps(payload),
                                       text=True, capture_output=True, timeout=90, cwd=target, env=self.env)
                self.assertEqual(child.returncode, 0, child.stderr[-1800:])
                if crash:
                    self.assertIn('LOCAL_PRESENT_FAILURE SYNTHETIC_BROWSER_EXIT', child.stderr)
                else:
                    self.assertNotIn('LOCAL_PRESENT_FAILURE', child.stderr)
                self.assertEqual(json.loads(child.stdout), dict(status='CONNECTED_TLS_BROWSER_PASS',
                                 width=width, crash=crash, providerCalls=0, paymentCount=1, sessionClosed=True))
                self.assertEqual(self.command("SELECT count(*) FROM pg_stat_activity WHERE application_name LIKE 'p08-%'"), '0')
                print(child.stdout.strip())


result = unittest.TextTestRunner().run(unittest.TestSuite([Recovery()]))
assert result.wasSuccessful() and result.testsRun == 1
assert not Recovery.data.parent.exists()
