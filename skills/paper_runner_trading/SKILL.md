# Paper Runner Trading

## Scan for a catch with the cheap feed first

- Poll GeckoTerminal new pools for BSC and Robinhood only, one page per chain per minute, and treat anything older than 30 minutes as too late to chase.

- Treat a pool as a catch only when its age is 5 to 30 minutes, its market cap is 20,000 to 500,000 dollars, its liquidity is 10,000 to 300,000 dollars, its one hour volume is above 500 dollars and rising, its buys are at least 10 and more than 1.3 times its sells, and its one hour price change is plus 20 percent to plus 300 percent.

- Never enter on a GeckoTerminal catch alone, because that feed carries no holders, no LP lock, no tax and no honeypot data.

## Run the tiered rug check before any entry

- Run the checks cheapest first and stop at the first block, so a token that already fails never costs a later call.

- Check the permanent blocked dev list before the other stage 2 tiers, and block at once when the GoPlus creator is on that list.

- Record a creator on that list only for a hard rug reason, such as a honeypot, a blacklist, tax above 3 percent, a top holder above 15 percent, a holder count below 3, unlocked LP above 90 percent, a creator holding above 5 percent, or a creator nonce at or above 5000.

- Pardon a listed creator for one token only when its structure is strong, with locked LP or top LP below 50 percent, a top holder below 10 percent, a holder count at or above 50, no honeypot or blacklist, tax at or below 3 percent, and a BSC creator below 5 percent, and never pardon on price action alone.

- Log a pardon as a warning and still run the full stage 2 check and the 10 minute recheck for that token.

- Check honeypot, blacklist and tax above 3 percent from one GoPlus call first.

- Check holders and LP from the same GoPlus payload next, and block when the top holder is above 15 percent, when the holder count is below 3, or when the top LP holder is above 90 percent and unlocked.

- Treat a missing holders or LP payload as a block on BSC and as a warning only on Robinhood, because Robinhood GoPlus data is often incomplete at 5 minutes old.

- Apply the Robinhood holder and LP blocks only when the data is present, and refine them so a contract holder that is not the creator does not block, while a creator or an externally owned account holding the LP does block.

- On Robinhood, check holders through Blockscout before trusting the GoPlus holder view, and block when the largest holder is above 50 percent regardless of whether that holder is a contract or an externally owned account.

- Compute the Blockscout largest holder after excluding the burn and dead addresses, the Uniswap V4 PoolManager at 0x8366a39cc670b4001a1121b8f6a443a643e40951 and the token's own pool contract, and keep the 50 percent line unchanged. BANDAR fell from 89.6 percent to 5.2 percent after the exclusions and now passes, while CUMROCKET still blocks at 59.6 percent.

- Treat a Blockscout holders result with no holders yet as missing data, not as proof the supply is safe, because a token can still be unindexed at its first pass even though Blockscout indexing of a 10 minute old token is proven.

- Keep the 15 percent top holder block for BSC and for a Robinhood holder that is the creator or an externally owned account, because a locker contract can hold a large share without being a rug, as ATLAS showed with a 20.2 percent contract holder.

- Check the creator next from the same payload, and block when the creator still holds above 5 percent on BSC or made a honeypot before.

- Use the creator nonce from the free public BSC RPC as a middle ground dev check, and block at a nonce of 5,000 or above, warn at 500 or above, and never block on an RPC failure.

- Run the heavy checks only for survivors, and require a Dexscreener pair to exist with maximum liquidity of at least 5,000 dollars.

- Block a duplicate ticker copycat when Dexscreener search finds an older pair with the same symbol on the same chain and bigger liquidity or fully diluted value.

- Treat Etherscan V2 dev history as skipped with a warning when no key is set or when the free tier answers that BSC, Base or Robinhood needs a paid plan, and never block on that answer.

- Treat Blockscout dev history as Robinhood only and warning only, because Blockscout does not serve BSC and needs a paid plan for Base and Polygon.

- Fail closed on BSC when stage 2 cannot fetch data, and keep a blocked pool on a 30 minute cooldown so one verdict is not rechecked every minute.

## Wait ten minutes and recheck on fresh data

- Put a catch that passes the first stage 2 check into pending for 10 minutes instead of buying at once, because GoPlus data fills in over time and exits cannot save a rug that collapses between polls.

- Re-fetch the pool directly at recheck time and run stage 2 again on the fresh GoPlus data.

- Enter only when the fresh check still passes and the fresh market cap is 0.6 to 2.5 times the catch market cap and the reserve is at least 5,000 dollars.

- Drop the pending entry when it dumped below 0.6 times, ran away above 2.5 times, lost its liquidity, or is older than 30 minutes.

## Size the stake and respect the brakes

- Keep the work paper only, mirror the real scratch bankroll in the paper state, subtract the stake from cash on entry and add realised proceeds on every sell. Deduct gas on every buy and sell at that minute's live gas price (eth_gasPrice plus the CoinGecko native price, with measured fallbacks that never block a trade): one swap per leg, plus one token approval on the first sell of a position, so paper P&L is closer to real trading. Swap gas is 120,000 on BSC and 150,000 on Robinhood, approval gas 50,000 on BSC and 100,000 on Robinhood, from the 2026-11-24 real swap test receipts.

- Size the stake as a falling share of equity, with 40 percent below 1 dollar, 25 percent from 1 to 5 dollars, 15 percent from 5 to 20 dollars and 10 percent at 20 dollars or above, with a 0.05 dollar floor, a 0.05 dollar gas spare, and total deployed at or below 80 percent of equity.

- Pause entries after 2 consecutive losses or 3 losses in one WIB day, and pause entries again when equity falls below 0.10 dollars, while open positions keep tracking under either pause.

- Clear the consecutive loss count at the start of a new WIB day, because a brake that only clears on a winning close can never clear when no position is open.

- Never use a daily trade cap, because a closed slot should reopen as soon as capital recycles.

## Exit in adaptive tiers from the entry pump

- Set the exit tiers at open from the entry one hour pump, because an entry already up 20 to 300 percent in the last hour sits much closer to the typical 3 to 5 times top than a fresh launch.

- Use 2.0 times for 50 percent and 3.5 times for 25 percent when the entry pump is below 75 percent.

- Use 1.5 times for 25 percent, 2.0 times for 25 percent and 2.5 times for 25 percent when the entry pump is 75 to 150 percent.

- Use 1.3 times for 35 percent, 1.6 times for 30 percent and 2.0 times for 15 percent when the entry pump is 150 percent or above.

- Treat a confirmed top as a fall of 40 percent from the peak with sells above buys, or a fall of 50 percent from the peak, and sell 100 percent of what remains for an average coin at that point.

- Keep a 10 percent moonbag for a big meme DNA coin at the confirmed top by selling only the remainder above 10 percent, and score DNA from peak market cap at or above 1,000,000 dollars, liquidity at or above 200,000 dollars, one hour volume at or above 500,000 dollars, age at or above 120 minutes at peak, buys still above 1.5 times sells after the peak, and peak at or above 5 times, with 3 or more signals counting as DNA.

- Exit the moonbag only on a fall of 70 percent from the peak, on the stop, or on a liquidity collapse below 5,000 dollars or a lost pair.

- Sell all of a non moonbag position on a stop of 40 percent below entry, and sell all on a stall with no new high for 30 minutes while the price is below 1.2 times entry.

## Track open positions by direct pool fetch

- Fetch each open position by its pool address every poll, because a position drops off the newest 20 pools page after about 20 new launches and its exits would then never fire.

- Store positions keyed by pool so several positions can run on one chain, and log every entry, sell, block, pending decision and close to the paper log with its reason.

- Run the paper test command after any change to the exit or brake logic and require its simulated average path, adaptive mid band path, DNA moonbag path and stop path to pass before the next poll.

- Never enable a real trade by editing the paper engine alone, and never import the scratch wallet anywhere to trade from this skill.

## Available connectors

- Etherscan for Etherscan V2 token transfer history where the free tier covers the chain.

- Blockscout for Blockscout token holder lists and token transfer history on Robinhood.

- Use muse.connector_search to find other connectors and muse.skill_search to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with Custom Connectors and MCPs, or build a custom connector.

## Websites

- GeckoTerminal for new pools, pool prices, liquidity, volume and buy sell counts. Carry the network slug, the pool address and the catch time into the check and verify the pool still exists there.

- Dexscreener for pair existence, liquidity and duplicate ticker copies. Carry the token address and the symbol into the search and verify the older pair is on the same chain.

## Alternatives for better results

- Prefer doing nothing when no pool passes the catch and stage 2 gates, because holding the tiny bankroll beats forcing a trade that looks busy.

- Prefer a fresh manual Dexscreener check of holders, top holders and tax when GoPlus data is incomplete, and let that check override the code DNA score.

- Prefer waiting for the next catch after a rug block, because the same creator pattern usually repeats within minutes and the cooldown keeps the same pool from costing more calls.