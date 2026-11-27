#!/bin/sh
# run all test suites in parallel; prints one summary line per suite
cd "$(dirname "$0")"
for t in test_flow test_enemies test_mounts test_boss test_beetle_edges test_golem test_world3 test_worm test_treasure test_shmup test_world4 test_world4_enemies test_dragon; do
  ( r=$(../.venv/Scripts/python $t.py 2>&1 | grep -E "^FAIL|ALL OK|ALL PASS|FAILURES|SOME FAILED" | tr '\n' ' '); echo "$t: $r" ) &
done
wait
