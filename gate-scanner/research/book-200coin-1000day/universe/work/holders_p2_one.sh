#!/bin/bash
# $1=url $2=symbol $3=chain $4=addr ; prints "SYM chain N" or "SYM chain ERR"
url="$1"; sym="$2"; ch="$3"; addr="$4"
for i in 1 2 3; do
  out=$(curl -s -m 30 "$url")
  n=$(echo "$out" | python3 -c "
import json,sys
try:
    d = json.load(sys.stdin)
    res = (d.get('result') or {})
    info = res.get('$addr'.lower()) or res.get('$addr') or {}
    hc = info.get('holder_count')
    print(hc if hc is not None else '')
except Exception:
    print('')
" 2>/dev/null)
  if [ -n "$n" ]; then echo "$sym $ch $n"; exit 0; fi
  sleep 2
done
echo "$sym $ch ERR"
