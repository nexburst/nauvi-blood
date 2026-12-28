#!/bin/sh
# Runs the Rust nauvi and ours with the same arguments on the kind cluster and compares stdout,
# stderr and exit code. scripts/parity.cases lists the cases and says how to write one.
#
#   scripts/parity.sh [REGEX]            all cases, or those whose line matches; exits 1 on a difference
#   scripts/parity.sh --plant [REGEX]    changes one byte of our output for one case: must exit 1
#   OURS=target/rust/nauvi scripts/parity.sh    the original against itself: must show no difference
#   JOBS=16, KEEP=1 (keep the namespaces), TIMES=1 (the slowest cases, and why any was run again),
#   SHOW=1 (what ours printed)
exec python3 -I "$(dirname "$0")/parity.py" "$@"
