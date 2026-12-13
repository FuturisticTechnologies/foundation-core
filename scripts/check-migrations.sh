#!/usr/bin/env bash
#
# Refuse a commit or pull request that modifies an Alembic revision which is
# already part of the applied history on the base branch (SNOV-333).
#
# Why: revisions are applied to dev, staging and production in order. Editing
# one that has already run leaves environments silently divergent. New behaviour
# goes in a new revision. Adding a brand-new revision file is always allowed.
#
# BASE_REF defaults to origin/main. If it does not exist, the guard fails
# (exit 2) rather than passing silently.
set -euo pipefail

BASE_REF="${BASE_REF:-origin/main}"

if ! git rev-parse --verify --quiet "${BASE_REF}^{commit}" >/dev/null; then
  echo "error: base ref ${BASE_REF} not found. Run: git fetch origin main" >&2
  exit 2
fi

status=0

for path in "$@"; do
  case "$path" in
    */versions/*.py) ;;
    *) continue ;;
  esac

  # Not on the base branch yet => a new revision => fine.
  if ! git cat-file -e "${BASE_REF}:${path}" 2>/dev/null; then
    continue
  fi

  if ! git diff --quiet "${BASE_REF}" -- "$path"; then
    echo "error: ${path} is already applied on ${BASE_REF} and must not be edited." >&2
    echo "       Create a new revision instead: alembic revision -m '...'" >&2
    status=1
  fi
done

exit "$status"