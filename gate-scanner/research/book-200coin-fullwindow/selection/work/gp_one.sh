#!/bin/bash
# args: SYM CHAIN ADDR
out=$(curl -s --max-time 40 "https://api.gopluslabs.io/api/v1/token_security/$2?contract_addresses=$3")
n=$(echo "$out" | python3 -c "import json,sys; d=json.load(sys.stdin); r=d.get('result') or {}; v=list(r.values()); print(v[0].get('holder_count') if v and v[0].get('holder_count') is not None else 'ERR:'+str(d.get('code')))" 2>/dev/null || echo PARSE_ERR)
echo "$1 $2 $n"
