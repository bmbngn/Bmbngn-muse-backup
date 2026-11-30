# Verified findings - 2026-11-21, Asia/Jakarta

All numbers below were measured live, not estimated.

- Gate.io contracts endpoint returned 200 with 1,037 contracts, 1.3 MB.
- Tickers endpoint returned 1,037 tickers in one call.
- BTC on 2026-11-21 about 05:14 UTC: price about $56,300, funding -0.0058 percent, 24h OI change -14.46 percent, 7d volume $38.78B, 24h volume $9.38B.
- ETH 7d volume $31.71B, 24h $7.36B. SOXL 7d $3.26B, 24h $0.86B.
- Top 3 scan with venv Python took 77 seconds. Top 3 with system Python took 75 seconds.
- 20 contracts x 7 daily candles took 25.3 seconds, so a full 1,037-contract 7d scan would take about 22 minutes. That is why the scanner ranks by 24h volume first and computes true 7d volume for the top 50 only.
- Monthly candles: interval 1M returned INVALID_PARAM_VALUE. Interval 30d returned flat candles at $83,578.70 with volume 0. Monthly levels are resampled from 1,000 daily candles in pure Python.
- BTC monthly support $56,531.90 touched N=3h ago (clamped minimum, actual touch 0h ago). ETH monthly support $1,740 touched N=14h ago. SOXL monthly support $86.01 touched N=524h ago.
- BTC ATR(14) 1h was $859.76, 1.53 percent of price, in the first prototype run.
- OI 24h change via contract_stats limit 288 spans 23.9 hours. BTC OI fell 14.54 percent in the first check.
- Python: system has pandas 2.1.4, numpy 1.26.4, scipy. It has no ccxt, sklearn, xgboost or torch.
- XGBoost 3.4.1 pulls nvidia-nccl-cu13 206.6 MB and failed with No space left on device on the 512 MB /tmp mount.
- Fix that worked: TMPDIR=$HOME/tmp-pip, pip install "xgboost==2.1.3" scikit-learn ccxt in a venv. Installed XGBoost 2.1.3, sklearn 1.9.1, ccxt 4.5.93 in 2m40s. Venv is 1.1 GB, including nvidia-nccl-cu12 336.5 MB pulled even by 2.1.3.
- ML walk-forward accuracy on 2026-11-21: BTC 49.5 percent, ETH 65.8 percent, SOXL 55.3 percent. Confidence in the same run: BTC SHORT 62.7 percent, ETH SHORT 67.5 percent, SOXL SHORT 51.0 percent. Expected 24h move: BTC 1.04 percent, ETH 1.40 percent, SOXL 5.98 percent.
- Result of that Top 3 run: 0 actionable setups, because none passed both 68 percent confidence and 2.0 percent expected move. That is the correct honest output.
- GRU was not implemented: torch is not installed, RAM free was about 660 MB, no pretrained weights exist, and gate_hybrid_forecast.py does not exist.
