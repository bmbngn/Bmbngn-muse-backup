#!/bin/bash
# $1 = SYM
code=$(curl -s -o /dev/null -w "%{http_code}" --max-time 30 -I "https://data.binance.vision/data/spot/daily/klines/$1USDT/15m/$1USDT-15m-2024-03-03.zip")
echo "$1 $code"
