#!/bin/bash
url="$1"; sym="$2"
code=$(curl -s -m 90 -o "cat2_raw/$sym.json" -w "%{http_code}" "$url")
echo "$sym $code"
