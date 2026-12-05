#!/bin/sh
# usage: sh run_all.sh [weekly]  ; DATA_DIR defaults to data/raw
set -u
for s in pix fednow bot_promptpay; do python3 $s.py || echo "FAILED $s"; done
if [ "${1:-}" = "weekly" ]; then for s in bis findex; do python3 $s.py || echo "FAILED $s"; done; fi
