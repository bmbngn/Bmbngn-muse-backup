# Model Validation Harness

## Run the purged walk-forward first

- Run the harness in `~/workspace/gate-scanner/research/validation-harness/harness.py` before you believe any new directional model.

- Use expanding chronological folds with the test set as the next 10 percent of rows and train only on rows before the test start.

- Purge train rows whose 24 hour label window overlaps the test label span and then apply a 24 hour embargo so train rows end at least 48 hours before the test start.

- Report purged AUC with a bootstrap confidence interval plus accuracy against the majority class baseline on the same test rows and count effective sample size in days not rows because rows share most of their label window.

- Treat a purged AUC at or below 0.53 as chance for 24 hour price direction on liquid majors because the scanner ensemble measured 0.524 to 0.529 purged and the paper ceiling is about 0.53.

- Never report shuffled cross validation as evidence because shuffled folds measured 0.609 AUC on the same ensemble against 0.524 to 0.529 purged and the gap is leakage from overlapping label windows.

## Check higher timeframe features for leakage

- Shift every higher timeframe feature so it uses only candles that closed before the prediction time and join by bar close time with a backward as of join.

- Run the same model with unshifted higher timeframe features as a leakage check only and treat a large jump as proof of leakage because unshifted candles inflated AUC by 0.13 for Random Forest and 0.24 for Logistic Regression in the MDPI replication.

- Verify feature code against the live scanner code before you run the harness because a small timestamp unit error once crashed the first harness run and a NaN target bug once fabricated label rows.

- Fix model seeds for reproducibility and record the seed because HistGradientBoosting varied by 0.02 to 0.03 AUC across seeds in the multi timeframe batch.

## Judge the strategy net of fees with Deflated Sharpe

- Build the daily strategy from purged out of sample predictions on a midnight UTC grid with plus one or minus one positions held 24 hours and equal weight across coins with a prediction that day.

- Subtract 0.15 percent per daily round trip from returns before you compute Sharpe because the ensemble gross Sharpe of plus 0.73 became minus 0.74 net and fees ate the whole gross edge.

- Compute Deflated Sharpe at trial counts 50 and 200 because the ensemble measured 0.001 at 50 trials and 0.000 at 200 trials net and a single trial count can hide how many models were tried.

- Use trial count 1 with a null Sharpe of zero because the standard max statistic formula gives a degenerate result at one trial and once reported a Deflated Sharpe of 1.0 for a negative Sharpe strategy.

- Require Deflated Sharpe above zero and purged AUC above 0.53 before you call a directional model believable and report both numbers together because either one alone can look acceptable while the other fails.

## Report only what passed

- Say plainly when a model fails the harness and keep the live scanner unchanged because the Flores, MDPI and HAR tests all failed in tradable terms and none changed scanner behaviour.

- For a magnitude model use root mean squared error against yesterday only and other simple baselines instead of AUC and Deflated Sharpe because the HAR model improved RMSE by about 11 percent yet its stop survived worse than the current vol scaled stop.

- Keep shuffled, in sample and unshifted numbers out of any claim about a live edge and label them as leakage demonstrations when you mention them at all.

- Record the harness result file, the protocol, the purge and embargo, the trial counts and the net fee assumption beside any model claim so a later session can rerun the same check.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Prefer a simpler baseline check first because a model that cannot beat the majority class on purged chronological folds does not need a larger feature set.

- Prefer testing a different target such as volatility magnitude or a different horizon when direction fails repeatedly because three direction methods failed in one day while volatility forecasting replicated.

- Prefer stopping the direction thread and reporting the null result when the harness keeps returning chance level numbers because repeated retraining on the same price only data is unlikely to find a new edge.
