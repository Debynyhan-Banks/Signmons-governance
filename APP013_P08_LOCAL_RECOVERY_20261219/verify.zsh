#!/bin/zsh
set -euo pipefail
cd "${0:A:h}"
suite=$PWD
backend=${suite:h:h}/signmons-backend-r08-recovery
[[ $(git -C "$backend" rev-parse HEAD) == f4df7fcf5d1e05561931c2fe270cdcfdc6a84aed ]]
native=evidence/APP-013/p08-native-entry-local-20261101/source
git -C "$backend" diff --quiet HEAD -- src prisma "$native" evidence/APP-013/p08-sa1-release-local-20261129
out=$(mktemp -d /private/tmp/signmons-local.XXXXXXXX)
trap 'python3 -I -B -c "import shutil,sys;shutil.rmtree(sys.argv[1])" "$out"' EXIT
export npm_config_update_notifier=false npm_config_offline=true CHECKPOINT_DISABLE=1 PRISMA_HIDE_UPDATE_MESSAGE=1
unset DATABASE_URL DIRECT_URL GOOGLE_APPLICATION_CREDENTIALS
cd "$out"
git -C "$backend" archive HEAD Dockerfile src prisma scripts package.json package-lock.json prisma.config.ts nest-cli.json tsconfig.json tsconfig.build.json eslint.config.mjs | tar -xf -
cp -cR "$backend/node_modules" .
npm run build
npm run lint
cd "$backend"
npm test -- --runInBand --silent 2>"$out/jest.log" || { grep -E "^FAIL |^  ● |Expected:|Received:|Error:|Could not" "$out/jest.log" | head -42; exit 1; }
tail -5 "$out/jest.log"
cd "$suite"
node auth.mjs "$out"
node cleanup.mjs
python3 -I -B build.py.txt
python3 -I -B payment.py "$out"
