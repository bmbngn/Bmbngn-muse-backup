#!/bin/bash
# $1=url $2=symbol $3=host ; prints symbol host holders-or-ERR
url="$1"; sym="$2"; host="$3"
html=$(curl -s -m 45 -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36" "$url")
n=$(echo "$html" | grep -o -m 1 "Holders: [0-9,]*" | grep -o "[0-9,]*")
if [ -z "$n" ]; then echo "$sym $host ERR"; else echo "$sym $host $n"; fi
