#!/bin/bash
# Confidence sweep driver: batches 0..5, 25 points each.
# Before each batch, wait out any live cron scan (a gate_scan.py or
# binance_scan.py process in the process list). Results append
# incrementally to sweep_results.jsonl, so an interruption loses at
# most the point in flight. Log: sweep_run.log.
set -u
cd /home/hatch/workspace/gate-scanner/research/replay
LOG=sweep_run.log
PY=/home/hatch/workspace/gate-scanner/venv/bin/python
for b in 0 1 2 3 4 5; do
  while ps aux | grep -E "gate_scan\.py|binance_scan\.py" | grep -v grep >/dev/null 2>&1; do
    echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) batch $b: live scan running, waiting 60s" >> "$LOG"
    sleep 60
  done
  echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) batch $b starting" >> "$LOG"
  "$PY" sweep.py --batch "$b" >> "$LOG" 2>&1
  echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) batch $b finished rc=$?" >> "$LOG"
done
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) ALL BATCHES DONE" >> "$LOG"
