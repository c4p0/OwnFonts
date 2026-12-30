#!/bin/sh
# The server needs SESSION_SECRET to sign the session cookies. If it is not set,
# one is created in DATA_DIR on the first start, so it is never in the image.
set -eu

if [ "${1:-}" = node ] && [ -z "${SESSION_SECRET:-}" ]; then
  file="$DATA_DIR/session-secret"
  [ -s "$file" ] || (umask 077; od -An -N32 -tx1 /dev/urandom | tr -d ' \n' > "$file")
  SESSION_SECRET="$(cat "$file")"
  export SESSION_SECRET
fi

exec "$@"
