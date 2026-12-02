# Backup Manifest — ML Results, 2026-11-30

Snapshot of the bundle pushed to `bmbngn/Bmbngn-muse-backup` (branch `main`).
Assembled from `~/workspace/` on 2026-11-30. Text only, no secrets.

## Contents (1,134 files, 15.08 MiB)

- `README.md` (1 file) — what each folder is and the headline verdict.
- `thahawiyah/` (5 files, 0.85 MiB) — added 2026-12-02: Book 2 manuscript on Murjiah/Khawarij/Iman (`buku-murjiah-khawarij-iman.md`, 217 pp, 105,385 words), the Fauzan–Albani video-verification correction log, the expansion-revision log, the verification report, and a folder README. The rendered PDF (4.2 MB, binary) is excluded by the text-only rule; the manuscript carries the full text.
- `skills/` (14 files, 0.09 MiB) — `trading-research-brain` (new, authored for this backup), `model_validation_harness`, `gate-futures-scanner`, `binance-futures-scanner`, `paper_runner_trading`, `procedural-motion` (added 2026-12-02: animate stills with PIL + numpy + ffmpeg, no cloud — built for cooking videos after video generation was blocked). Install by copying each folder into the new agent's custom skills directory and reading its `SKILL.md`.
- `gate-scanner/` (875 files, 8.73 MiB) — scanner code, tests, and the `research/` archive (final report, Flores harness, held-out tests, bake-offs, pattern census, literature thread). Venvs excluded.
- `binance-scanner/` (4 files, 0.05 MiB) — scanner code and tests. Venv excluded.
- `paper-scanner/` (27 files, 0.30 MiB) — paper trading engine, trade logs, Robinhood detective notes.
- `trend-radar/` (3 files, 0.02 MiB) — radar script, state, trade logs.
- `book/` (204 files, 5.02 MiB) — v2 manuscript (`book-manuscript-v2.md`), v1 manuscript, full v1 book HTML, v2 conditions, results summaries, feature notes.

## Inclusion rules

- Code and notes (`.py`, `.md`, `.yaml`, `.yml`, `.toml`, `.sh`, `.txt`) each up to 1 MiB.
- Small structured files: `.json` up to 10 KiB, `.jsonl` up to 100 KiB.
- The v1 book HTML (1.86 MiB) as the full v1 book text.
- Every file was checked for valid UTF-8.

## Secret scan

- All included files were grepped for private-key headers, mnemonics, API-key assignments, `sk-`/`ghp_`/`AKIA` tokens, and 64-hex strings.
- 11 files tripped the 64-hex pattern. All 11 were inspected individually and re-included: every match is a public identifier, namely Uniswap V4 pool IDs (`robinhood_0x...`), an IBC denomination hash, or a CoinStats article URL slug. No private key, mnemonic, API key, wallet file, keypair, `.env`, or credential is in this backup.

## Excluded (by rule, with counts)

- `binary-extension` (92,256 files) — venv libraries (`.so`, `.pyc`), `.npz` feature files (~1.7 GB), `.gz`, `.pdf`, `.png`, `.csv`, binaries. Rebuild the venv from the README instructions; re-fetch data from the code.
- `extension-not-included` (1,779 files) — other extensions (logs, locks, `.html` except the v1 book, etc.).
- `json-too-big` (1,056 files) — research worker JSON outputs over 10 KiB. The reports interpreting them are included.
- `jsonl-too-big` (31 files) — large diagnostic logs, including `radar-snapshots.jsonl` (15 MB).
- `bad-name` (19 files) — files whose names contain `wallet`, `keypair`, `credential`, `secret`, or `.env`. These were public on-chain wallet analysis JSONs, excluded by the name rule anyway.
- `too-big` (1 file) — `FinFutYY_2026.txt` (3.1 MB COT data).
- `empty` (20 files) — zero-byte files.
- `not-utf8` — files that failed UTF-8 decoding (counted in the assembly log).

## Notable files left out (too large for this push route)

- `paper-state.json` (2.4 MB) — live paper-trading state snapshot. Left out to stay under the 16 MiB push cap. The trade logs (`paper-trades.jsonl`, `radar-trades.jsonl`) are included and the state rebuilds from them.
- v2 book PDF (34 MB, binary) and v2 book HTML source (38 MB) — too large and binary. The v2 words are backed up as `book-manuscript-v2.md`.
- Book 2 (Thahawiyah) PDF (4.2 MB, binary) — same rule. The words are backed up as `thahawiyah/buku-murjiah-khawarij-iman.md`.
- Raw candle/feature data (gigabytes) — re-fetchable from the code and method notes.
- All `venv/` directories (multiple GB) — rebuild per README.

## Verify after restore

- `skills/trading-research-brain/SKILL.md` reads as the entry point.
- `gate-scanner/research/final-report-2026-11-28.md` is the verdict source.
- `gate-scanner/research/flores-harness-2026-11-27.md` is the validation bar.
- `gate-scanner/research/held-out-tests-2026-11-28.md` is the closed-doors evidence.
