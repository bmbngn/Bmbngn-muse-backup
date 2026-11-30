#!/usr/bin/env python3
"""Track F1 — build tweet feature arrays (Elon X + Trump Truth Social).

FIXED DEFINITIONS (written before running):
- Sources (raw, kept verbatim under tweets/raw/):
  * Elon Musk @elonmusk: cmj/elontweets elonmusk-all-tweets.csv (GitHub raw),
    111,222 rows 2010-06-04 -> 2026-11-27, UTC timestamps, full text.
    Dedup by tweet Id (116 dups dropped, first kept).
  * Trump @realDonaldTrump (Truth Social, NOT X): chrissoria/trump-truth-social
    train parquet (Hugging Face), 38,198 posts 2022-02-14 -> 2026-11-26,
    UTC datetimes, full text. No dups. His X account is NOT in this file;
    Truth Social is his primary posting venue in-window.
- Window: posts kept from 2024-08-25 (4 days of lookback before 2024-09-01).
- Sentiment: VADER (nltk SentimentIntensityAnalyzer, vader_lexicon from
  nltk_data gh-pages zip, fetched by curl — the nltk downloader is blocked
  in this sandbox). Compound score per post, computed once, stored.
- Crypto filter (fixed regex, case-insensitive, word-boundary):
  bitcoin|btc|dogecoin|doge|ethereum|eth|crypto|blockchain|binance|bnb|
  solana|sol|xrp|coinbase|defi|nft|memecoin|satoshi|hodl
- Per account, posts sorted by ts; arrays saved to features/tweet_arrays.npz:
  ts (int64 epoch s), compound (float32), is_crypto (bool).
  Window features at prediction time t are computed in the test script with
  searchsorted + prefix sums over (t-24h, t] and (t-1h, t] — strictly
  ts <= t, no lookahead. Sentiment means are 0.0 when the window is empty.
- No synthetic data, no invented tweets. Everything traceable to the two files.
"""
import os, re, json
import numpy as np
import pandas as pd

BASE = os.path.expanduser("~/workspace/gate-scanner/research/track-f")
RAW = os.path.join(BASE, "tweets", "raw")
FEAT = os.path.join(BASE, "tweets", "features")
os.makedirs(FEAT, exist_ok=True)

CRYPTO_RE = re.compile(
    r"\b(bitcoin|btc|dogecoin|doge|ethereum|eth|crypto|blockchain|binance|bnb|"
    r"solana|sol|xrp|coinbase|defi|nft|memecoin|satoshi|hodl)\b", re.I)

KEEP_FROM = pd.Timestamp("2024-08-25", tz="UTC")
KEEP_TO = pd.Timestamp("2026-11-27", tz="UTC")

def main():
    from nltk.sentiment import SentimentIntensityAnalyzer
    sia = SentimentIntensityAnalyzer()
    manifest = {"sources": {}, "crypto_regex": CRYPTO_RE.pattern,
                "window": ["2024-08-25", "2026-11-27"], "accounts": {}}
    out = {}
    # ---- Elon ----
    elon = pd.read_csv(os.path.join(RAW, "elon_all_tweets.csv"),
                       usecols=["Id", "Date", "Text"],
                       dtype={"Id": str, "Text": str})
    n_raw = len(elon)
    elon = elon.drop_duplicates("Id", keep="first")
    elon["dt"] = pd.to_datetime(elon["Date"], utc=True, errors="coerce",
                                format="%a %b %d %H:%M:%S UTC %Y")
    elon = elon.dropna(subset=["dt", "Text"])
    elon = elon[(elon["dt"] >= KEEP_FROM) & (elon["dt"] < KEEP_TO)].sort_values("dt")
    manifest["sources"]["elon"] = {
        "file": "elon_all_tweets.csv", "origin": "github.com/cmj/elontweets",
        "handle": "@elonmusk", "platform": "X",
        "rows_raw": int(n_raw), "rows_kept": int(len(elon)),
        "range": [str(elon["dt"].min()), str(elon["dt"].max())]}
    # ---- Trump ----
    trump = pd.read_parquet(os.path.join(RAW, "trump_truth_social.parquet"),
                            columns=["datetime", "text", "post_id"])
    n_raw_t = len(trump)
    trump["dt"] = pd.to_datetime(trump["datetime"], utc=True, errors="coerce")
    trump = trump.dropna(subset=["dt", "text"])
    trump = trump[(trump["dt"] >= KEEP_FROM) & (trump["dt"] < KEEP_TO)].sort_values("dt")
    manifest["sources"]["trump"] = {
        "file": "trump_truth_social.parquet",
        "origin": "huggingface.co/datasets/chrissoria/trump-truth-social",
        "handle": "@realDonaldTrump", "platform": "Truth Social (NOT X)",
        "rows_raw": int(n_raw_t), "rows_kept": int(len(trump)),
        "range": [str(trump["dt"].min()), str(trump["dt"].max())]}
    # ---- sentiment + crypto flag, per account ----
    for name, df, text_col in [("elon", elon, "Text"), ("trump", trump, "text")]:
        texts = df[text_col].astype(str).tolist()
        print(f"{name}: scoring {len(texts)} posts with VADER ...", flush=True)
        comp = np.array([sia.polarity_scores(t)["compound"] for t in texts],
                        dtype=np.float32)
        is_crypto = np.array([bool(CRYPTO_RE.search(t)) for t in texts], dtype=bool)
        # epoch seconds, resolution-independent (pandas 3 may store datetimes
        # at us resolution, so .astype('int64') // 1e9 is WRONG here)
        ts = (df["dt"] - pd.Timestamp("1970-01-01", tz="UTC")).dt.total_seconds().to_numpy(dtype=np.int64)
        order = np.argsort(ts, kind="stable")
        out[f"{name}_ts"] = ts[order]
        out[f"{name}_compound"] = comp[order]
        out[f"{name}_crypto"] = is_crypto[order]
        inwin = df[(df["dt"] >= pd.Timestamp("2024-09-01", tz="UTC"))]
        manifest["accounts"][name] = {
            "posts_in_test_window_2024-09-01_to_2026-11-27": int(
                ((df["dt"] >= pd.Timestamp("2024-09-01", tz="UTC")) &
                 (df["dt"] < pd.Timestamp("2026-11-27", tz="UTC"))).sum()),
            "crypto_posts_in_window": int(is_crypto[
                ((df["dt"] >= pd.Timestamp("2024-09-01", tz="UTC")) &
                 (df["dt"] < pd.Timestamp("2026-11-27", tz="UTC"))).to_numpy()].sum()),
            "mean_compound_in_window": float(comp[
                ((df["dt"] >= pd.Timestamp("2024-09-01", tz="UTC")) &
                 (df["dt"] < pd.Timestamp("2026-11-27", tz="UTC"))).to_numpy()].mean()),
            "posts_per_day_mean": float(len(inwin) / 817.0),
        }
        print(f"{name}: n={len(ts)} crypto={is_crypto.sum()} "
              f"mean_compound={comp.mean():+.3f}", flush=True)
    np.savez_compressed(os.path.join(FEAT, "tweet_arrays.npz"), **out)
    with open(os.path.join(FEAT, "manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=1, default=str)
    print("saved", os.path.join(FEAT, "tweet_arrays.npz"))
    print(json.dumps(manifest, indent=1, default=str))

if __name__ == "__main__":
    main()
