#!/usr/bin/env bash
# Tests for scripts/check-migrations.sh (SNOV-333). Builds a throwaway repo.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
GUARD="$HERE/check-migrations.sh"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

cd "$WORK"
git init -q -b main repo
cd repo
git config user.email "test@example.invalid"
git config user.name "guard-test"

mkdir -p backend/app/db/migrations/versions
echo "rev=1" > backend/app/db/migrations/versions/0001_a.py
git add -A
git commit -qm "base"
git update-ref refs/remotes/origin/main HEAD   # stand-in for origin/main

fail=0

# expect <exit-code> <name> <command...>
expect() {
  local want="$1" name="$2"
  shift 2
  set +e
  "$@" >/dev/null 2>&1
  local got=$?
  set -e
  if [ "$got" -eq "$want" ]; then
    echo "ok   $name"
  else
    echo "FAIL $name (exit $got, want $want)"
    fail=1
  fi
}

echo "rev=2" > backend/app/db/migrations/versions/0002_b.py
expect 0 "new revision is allowed" "$GUARD" backend/app/db/migrations/versions/0002_b.py

echo "rev=1 edited" > backend/app/db/migrations/versions/0001_a.py
expect 1 "edited applied revision is refused" "$GUARD" backend/app/db/migrations/versions/0001_a.py

expect 2 "missing base ref fails closed" env BASE_REF=origin/nope "$GUARD" backend/app/db/migrations/versions/0001_a.py

exit "$fail"



