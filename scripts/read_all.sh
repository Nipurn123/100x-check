#!/bin/bash
# Reads every set with a running Patram server. Practice pages first, so the limits can be learned and locked before any exam is scored.
cd "$(dirname "$0")/.."; P="${PYTHON:-python}"; export OMP_NUM_THREADS=1
LEARN="learn/receipts learn/bills learn/indian learn/mixed learn/photos"
EXAM="exam/life exam/receipts exam/bills exam/indian exam/gst exam/regional exam/trick exam/mixed exam/photos"
STRESS="stress/trick stress/cut stress/blur stress/small stress/tilt stress/faded stress/photocopy"
$P eval/sets.py build $LEARN; [ -f migrate.py ] && $P migrate.py $LEARN
$P eval/sets.py build $EXAM $STRESS > build_exam.log 2>&1 &
$P eval/read.py $LEARN && echo LEARNDONE
wait; cat build_exam.log; [ -f migrate.py ] && $P migrate.py $EXAM $STRESS
for s in $EXAM; do $P eval/read.py $s; done; echo EXAMDONE
$P eval/read.py $STRESS; echo ALLREAD
