import json, pathlib

L1_DOWN = "Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe."
L1_UP = "Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe."
L1_PROXY_DOWN = "C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|"
L1_PROXY_UP = "C[i-1]>C[i-6] AND C[i-1]>C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|"
L2 = "Volume of the completion candle exceeds the median volume of the prior 20 bars."
L3 = "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
L4 = "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i]."

def L1(down=True, applies=True, set_by="Nison", notes="", already=False):
    return {"layer":"L1","condition": L1_DOWN if down else L1_UP,"set_by": set_by,"applies": applies,"testable":"in_main" if applies else "untestable","proxy": (L1_PROXY_DOWN if down else L1_PROXY_UP) if applies else None,"already_in_old_test": already,"notes": notes}
def L2c(applies=True, set_by="Nison", notes=""):
    return {"layer":"L2","condition": L2,"set_by": set_by,"applies": applies,"testable":"in_main" if applies else "untestable","proxy":"V[i] > median(V[i-20..i-1])" if applies else None,"already_in_old_test": False,"notes": notes}
def L3c(applies=True, set_by="Nison", notes=""):
    return {"layer":"L3","condition": L3,"set_by": set_by,"applies": applies,"testable":"in_main" if applies else "untestable","proxy":"L[i] <= min(L[i-20..i-1]) * 1.02" if applies else None,"already_in_old_test": False,"notes": notes}
def L4c(applies=True, set_by="Nison", notes=""):
    return {"layer":"L4","condition": L4,"set_by": set_by,"applies": applies,"testable":"separate" if applies else "untestable","proxy":"C[i+1] > C[i] (bullish patterns)" if applies else None,"already_in_old_test": False,"notes": notes}
def SP(cond, set_by, applies=True, testable="in_main", proxy=None, already=False, notes=""):
    return {"layer":"SPECIFIC","condition": cond,"set_by": set_by,"applies": applies,"testable": testable,"proxy": proxy,"already_in_old_test": already,"notes": notes}

P=[]
def pat(id_, name, cls, desc, dsrc, conds, untest, old, has, summ):
    P.append({"id":id_,"name":name,"class":cls,"direction":"up","description":desc,"description_source":dsrc,"conditions":conds,"untestable_conditions":untest,"old_test_met":old,"has_textbook_checklist":has,"checklist_summary":summ})

pat("B01","Bullish Engulfing","BULL",
 "Two candles after a decline: a small bearish candle followed by a larger bullish candle whose real body completely engulfs the prior bearish body.",
 "Nison, Japanese Candlestick Charting Techniques (1991); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com; Groww candlestick-patterns list (small bearish candle followed by a larger bullish candle that engulfs it).",
 [L1(True,True,"Nison","Textbook requires a prior decline to reverse; old test had NO trend filter for B01, so the 5-bar part is also new here."),
  L2c(True,"Nison","Nison lists heavy volume on the second real body as a factor increasing effectiveness; Bulkowski: above-average volume near support, bullish continuation above 63% in his sample. No exact volume multiple is stated in the sources checked — coordinator L2 proxy used."),
  L3c(True,"Bulkowski","Sources checked state the pattern carries more weight at a known support level / low price area; no exact distance is stated — coordinator L3 proxy used."),
  L4c(True,"Nison","Nison/Bulkowski summaries: wait for follow-through — a close above the second candle's high, or a third up close (which is Three Outside Up, B11). Exact threshold beyond 'close above the pair high' not stated beyond that."),
  SP("First real body small and second real body large; the larger the second body relative to the first, the stronger the signal.","Nison",True,"in_main",None,False,"Already partly in the old shape (engulfing), but the small-first / large-second size contrast was not a separate old-test rule; graded strength, no binary threshold stated."),
  SP("Engulfing more than one prior real body is stronger.","Nison",True,"in_main",None,False,"Graded strength, no binary threshold stated in sources checked.")],
 ["'At a known support level' beyond the L3 proxy (which named support level, trendline or prior low is not specified in the sources checked)."],
 "Old test met: shape only (engulfing, loose <= form). No trend filter, no volume, no location, no 10-bar/magnitude, no confirmation.",
 True,
 "Checklist: prior decline + small first body / large second body + heavy volume on second candle + at support; confirm with a close above the pair high.")

pat("B02","Hammer","BULL",
 "One candle after a decline: a small real body at the top of its range, a lower shadow at least twice the body, and little or no upper shadow.",
 "Nison, Japanese Candlestick Charting Techniques (1991), p.29 as cited in secondary sources; Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com; Groww (small body, long lower shadow, at the bottom of a downtrend; green body stronger than red).",
 [L1(True,True,"Nison","Nison's three shape criteria plus a prior decline; Bulkowski requires a downward price trend. Old test had the 5-bar DOWN part only."),
  L2c(False,"Nison","No textbook condition found in sources checked stating a volume requirement for the hammer specifically."),
  L3c(True,"Nison","Textbook reading is a hammer at a swing low / support zone; sources checked state a hammer at a known floor carries more weight than one in empty space. No exact distance stated — coordinator L3 proxy used."),
  L4c(True,"Nison","Nison/Bulkowski summaries: pattern is confirmed when the next candle closes above the hammer's high."),
  SP("White (bullish) body is more bullish than a black body; the longer the lower shadow, the smaller the upper shadow and the smaller the real body, the more significant.","Nison",True,"in_main",None,False,"Colour grading was not in the old test (B02 is colour-blind); the long-shadow / small-body grading is already in the old shape thresholds.")],
 ["'At a support level / swing low' beyond the L3 proxy (which level counts as support is not specified)."],
 "Old test met: shape (SMALL, lower shadow >=2x body, upper shadow <= body) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no confirmation.",
 True,
 "Checklist: prior decline + small body at top + lower shadow >=2x body + little/no upper shadow + at a swing low/support (white body stronger); confirm with a close above the hammer high.")

pat("B03","Morning Star","BULL",
 "Three candles after a decline: a long bearish candle, a small-bodied star candle, then a long bullish candle that closes well into (at least halfway into) the first candle's body.",
 "Nison, Japanese Candlestick Charting Techniques (1991); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com (bullish reversal 78% of the time, overall performance rank 12/103); Groww (long red, small-bodied middle candle, long green).",
 [L1(True,True,"Nison","Textbook requires a prior decline. Old test had the 5-bar DOWN part only."),
  L2c(False,"Nison","No textbook condition found in sources checked stating a volume requirement for the morning star specifically."),
  L3c(True,"Nison","Textbook places the pattern at the bottom / end of a decline (the low point is the second candle); sources checked add 'at a level'. No named support level or exact distance stated — coordinator L3 proxy (pattern low near the 20-bar low) used."),
  L4c(False,"Nison","No textbook condition found in sources checked for a further confirmation candle after completion: the third candle itself is the confirmation. L4 does not apply."),
  SP("Star body gaps below the first body, and the third body gaps above the star body (Nison/Bulkowski).","Nison",True,"untestable",None,False,"Gap legs are structurally impossible in crypto (open == prior close); the old test dropped them. Recorded as untestable, not as a proxy."),
  SP("Third candle must close at least halfway (above the midpoint) into the first candle's body.","Nison",True,"in_main",None,True,"Already in the old test (C[i] > midpoint of first body).")],
 ["Gap legs (star gaps below first body; third body gaps above star) — structurally impossible in crypto, no proxy invented.","'At a level' beyond the L3 proxy (which level is not specified)."],
 "Old test met: shape (long bearish, SMALL middle, bullish close above first-body midpoint) + 5-bar DOWN trend. Gap legs dropped (adapted). No volume, no location, no 10-bar/magnitude, no further confirmation.",
 True,
 "Checklist: prior decline + long black first candle + small star (gapped below the first body in stocks) + long white third candle closing past the first body's midpoint.")

pat("B04","Piercing Line","BULL",
 "Two candles after a decline: a long bearish candle, then a bullish candle that opens lower and closes above the midpoint (more than 50%) of the first candle's body.",
 "Nison, Japanese Candlestick Charting Techniques (1991); Bulkowski, Encyclopedia of Candlestick Charts (2008); Groww (long red candle followed by a long green candle).",
 [L1(True,True,"Nison","Textbook requires a downtrend / market bottom. Old test had the 5-bar DOWN part only."),
  L2c(True,"Nison","Nison summaries list high volume on the second candle as validating the reversal. No exact volume multiple stated — coordinator L2 proxy used."),
  L3c(True,"Nison","Textbook places the pattern at a market bottom / near key (support) levels; sources checked state it carries more weight near key levels. No exact distance stated — coordinator L3 proxy used."),
  L4c(True,"Nison","Nison: a third candle closing above the second candle's close confirms; without it the signal is weaker. Exact form is a close above C[i], i.e. the coordinator L4 proxy."),
  SP("Second candle opens below the first candle's low (gap down in stocks).","Nison",True,"untestable",None,False,"Strict gap-down open is structurally impossible in crypto; the old test dropped it. The 24-hour-market substitute in sources checked (second candle trades below the first low during the session) was NOT in the old test — recorded here, not silently adopted."),
  SP("The deeper the second candle closes into the first body, the stronger the signal; 50% is only the minimum.","Nison",True,"in_main",None,True,"Midpoint leg already in the old test; deeper penetration is graded strength with no binary threshold stated in sources checked.")],
 ["Gap-down open (strict) — structurally impossible in crypto.","'Near key support levels' beyond the L3 proxy (which level is not specified)."],
 "Old test met: shape (LONG bearish, bullish close above first-body midpoint) + 5-bar DOWN trend; gap-down open dropped (adapted). No volume, no location, no 10-bar/magnitude, no confirmation.",
 True,
 "Checklist: prior downtrend + long black first candle + gap-down open (stocks) + close above the first body's midpoint (deeper is stronger) + high volume on the second candle + near support; confirm with a third candle closing above the second close.")

pat("B05","Bullish Harami","BULL",
 "Two candles after a decline: a long bearish candle followed by a smaller candle whose real body sits entirely inside the first candle's body — selling stalls but buyers have not yet taken over.",
 "Nison, Japanese Candlestick Charting Techniques (1991); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com; Groww (large red candle followed by a small candle inside it).",
 [L1(True,True,"Nison","Textbook requires a preceding decline. Old test had the 5-bar DOWN part only."),
  L2c(False,"Nison","No textbook condition found in sources checked stating a volume requirement for the bullish harami specifically."),
  L3c(True,"Nison","Nison summaries: a harami at a tested level after an extended leg is a candidate turn, while the same shape mid-range is routine noise. No exact distance stated — coordinator L3 proxy used."),
  L4c(True,"Nison","Nison: the harami is a warning, not a reversal by itself; confirmation is a following candle closing beyond the pattern's range in the reversal direction (above the pattern high)."),
  SP("Second candle colour is not decisive (either colour counts); a white second candle is the classic form.","Nison",True,"in_main",None,True,"Old test already required a bullish second candle (C[i]>O[i]), which is stricter than Nison on colour — recorded, not changed."),
  SP("If the second candle is a doji it is a harami cross, which Nison rates as more significant than the standard harami.","Nison",True,"in_main",None,False,"Doji-second-candle distinction was not in the old test (that is pattern C09); recorded as a textbook grading, not a gate.")],
 ["'At a tested level' beyond the L3 proxy (which level is not specified)."],
 "Old test met: shape (LONG bearish, smaller bullish body inside first body) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no confirmation.",
 True,
 "Checklist: prior decline + long black mother candle + small body entirely inside the mother body + at a tested level; confirm with a close above the pattern high (a third candle closing above the first open is Three Inside Up, B10).")

pat("B06","Three White Soldiers","BULL",
 "Three consecutive long bullish candles after a decline, each opening inside the prior body and closing higher, near its own high, with short upper shadows.",
 "Nison, Japanese Candlestick Charting Techniques (1991) ('three advancing white soldiers'); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com (reversal upward about 82% of the time in Bulkowski's tests as cited in secondary sources); Groww (three long green candles).",
 [L1(True,True,"Nison","Nison places the pattern after a decline or a quiet base. Old test had the 5-bar DOWN part only."),
  L2c(False,"Nison","No textbook condition found in sources checked stating a volume requirement for three white soldiers specifically."),
  L3c(True,"Nison","Textbook places the pattern at the end of a decline / off a low. No named support level stated — coordinator L3 proxy (pattern low near the 20-bar low) used for the 'off a low' location."),
  L4c(True,"Nison","Secondary summaries of the textbook trade: the pattern is a candidate until the next candle closes above the pattern high. No exact Nison threshold beyond that close is stated in sources checked."),
  SP("Each body should be long with short upper shadows; bodies similar in size or growing — a shrinking third body is Nison's warning sign (advance block / stalled pattern).","Nison",True,"in_main",None,False,"Old test required LONG bodies and U<=B per candle but did not check body-size progression; shrinking-third-body warning was not in the old test."),
  SP("A gap-up open breaks the steady rhythm and is not part of the pattern.","Nison",True,"untestable",None,False,"Gap legs are structurally impossible in crypto (open == prior close); the old test's open-inside-prior-body legs already enforce the no-gap content. Recorded, not re-proxied.")],
 ["Gap-up-open exclusion — structurally vacuous in crypto (opens equal prior closes by construction)."],
 "Old test met: shape (three LONG bullish, opens inside prior bodies, rising closes, U<=B) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no confirmation; body-size progression not checked.",
 True,
 "Checklist: prior decline/base + three long white candles opening inside the prior body + each closing higher near its high + short upper shadows + bodies not shrinking; confirm with a close above the pattern high.")

pat("B07","Inverted Hammer","BULL",
 "One candle after a decline: a small real body near the low of its range, a long upper shadow at least twice the body, and little or no lower shadow — buyers tested higher but could not hold it.",
 "Nison, Japanese Candlestick Charting Techniques (1991); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com; Groww (small body, long upper wick, after a bearish trend).",
 [L1(True,True,"Nison","Textbook requires a prior decline. Old test had the 5-bar DOWN part only."),
  L2c(False,"Nison","No textbook condition found in sources checked stating a volume requirement for the inverted hammer specifically."),
  L3c(True,"Nison","Textbook reading is after a decline at a low; sources checked state the pattern needs a low / support context. No exact distance stated — coordinator L3 proxy used."),
  L4c(True,"Nison","Nison/Bulkowski summaries: requires strong confirmation — the next candle must close decisively bullish, above the inverted hammer's high/body. Bulkowski's tests treat it as a continuation more often than a reversal without confirmation."),
  SP("Bulkowski's version is stricter than the one-candle shape: it needs a preceding tall black candle.","Bulkowski",True,"in_main",None,False,"Preceding tall black candle was NOT in the old test (old test only required the 5-bar DOWN trend).")],
 ["'At a low / support' beyond the L3 proxy (which level is not specified)."],
 "Old test met: shape (SMALL, upper shadow >=2x body, lower shadow <= body) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no confirmation; preceding tall black candle not required.",
 True,
 "Checklist: prior decline + (Bulkowski: preceding tall black candle) + small body near the low + upper shadow >=2x body + little/no lower shadow; needs strong confirmation — next candle closes decisively bullish above its high.")

pat("B08","Dragonfly Doji","BULL",
 "One doji candle: open, close and high at or near the same price at the top of the range, with a long lower shadow and little or no upper shadow — sellers pushed price down and buyers brought it all back.",
 "Nison, Japanese Candlestick Charting Techniques (1991); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com (reverses the prior trend only about 50% of the time; post-breakout performance rank 98/103); Groww list includes Dragonfly Doji among bullish patterns.",
 [L1(True,False,"Bulkowski","Bulkowski requires NO trend for the dragonfly doji (his identification guidelines state no required trend; the bullish reading after a decline is a common reading, not a tested requirement). The old test IMPOSED a 5-bar DOWN trend that the textbook does not require — recorded as a discrepancy, and L1 is NOT applied."),
  L2c(True,"Bulkowski","Secondary summaries of Bulkowski's data: volume on the dragonfly or the confirmation candle above the recent average is one of the checks before acting. No exact volume multiple stated — coordinator L2 proxy (completion-candle volume vs 20-bar median) used."),
  L3c(True,"Bulkowski","Bulkowski's data as cited in sources checked: the pattern performs best when it forms near the yearly low / at a support level (previous swing low or round number); a dragonfly in the middle of a downtrend away from support is unreliable. No exact distance stated — coordinator L3 proxy used."),
  L4c(True,"Nison","Textbook summaries: a dragonfly needs a confirmation candle — the candle after it closes above the dragonfly's high — before it becomes a trade signal; Nison considers the candle less meaningful at a bottom without it.")],
 ["'Near the yearly low / at a support level' beyond the L3 proxy (which level is not specified)."],
 "Old test met: shape (DOJI, lower shadow >=0.5x range, upper shadow <=0.1x range) + 5-bar DOWN trend — but the DOWN trend was IMPOSED by the old test and is NOT a textbook requirement (Bulkowski: no trend required). No volume, no location, no 10-bar/magnitude, no confirmation.",
 True,
 "Checklist: doji at the top of its range + long lower shadow + little/no upper shadow + at/near a support level (best near the yearly low) + above-average volume; confirm with a close above the doji high. (No prior trend is required by Bulkowski.)")

pat("B09","Bullish Abandoned Baby","BULL",
 "Three candles after a decline: a long bearish candle, a doji that gaps completely below it (no range overlap), then a long bullish candle that gaps completely above the doji — the doji is stranded at the low.",
 "Nison, Japanese Candlestick Charting Techniques (1991) (a morning doji star with gaps on both sides); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com.",
 [L1(True,True,"Nison","Textbook requires a falling market into the pattern. Old test had the 5-bar DOWN part only."),
  L2c(False,"Nison","No textbook condition found in sources checked stating a volume requirement for the abandoned baby specifically."),
  L3c(True,"Nison","Textbook places the pattern at the bottom of a decline (the doji stranded at the low). No named support level stated — coordinator L3 proxy (pattern low near the 20-bar low) used for the 'at the low' location."),
  L4c(False,"Nison","No textbook condition found in sources checked for a further confirmation candle after completion: the third (gapping-up) candle is itself the resolution/confirmation. L4 does not apply."),
  SP("Doji's entire range sits below the first candle and the third candle's entire range sits above the doji — clean gaps on both sides, no overlap.","Nison",True,"untestable",None,False,"Strict gaps are structurally impossible in crypto; the old test used the ADAPTED form (doji low near first range, third candle low >= doji high, close above first open). Recorded as untestable, not re-proxied."),
  SP("Third candle must be long and bullish and close above the first candle's open (recovery leg).","Nison",True,"in_main",None,True,"Already in the old test (LONG(i) bullish, C[i] > O[i-2]).")],
 ["Gap legs on both sides of the doji — structurally impossible in crypto (adapted form already used in the old test)."],
 "Old test met: shape in ADAPTED form (LONG bearish, DOJI near/below first range, LONG bullish closing above first open) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no further confirmation.",
 True,
 "Checklist: falling market + long black first candle + doji gapped completely below it + long white third candle gapped completely above the doji.")

pat("B10","Three Inside Up","BULL",
 "Three candles after a decline: a bullish harami (long bearish candle, small bullish body inside it) followed by a third bullish candle that closes above the first candle's open — the harami plus its confirmation, built in.",
 "Nison, Japanese Candlestick Charting Techniques (1991); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com (bullish reversal about 65% of the time, vs 53% for the harami alone; overall performance rank 20/103); Morris (pattern creator, as credited by Bulkowski).",
 [L1(True,True,"Nison","Textbook requires a downward price trend before it. Old test had the 5-bar DOWN part only."),
  L2c(False,"Nison","No textbook condition found in sources checked stating a volume requirement for three inside up specifically."),
  L3c(True,"Nison","Textbook/harami reading: the harami leg is a candidate turn at a tested level after an extended leg. No exact distance stated — coordinator L3 proxy used."),
  L4c(False,"Nison","No textbook condition found in sources checked for a further confirmation candle after completion: the third candle IS the confirmation built into the pattern. L4 does not apply."),
  SP("Third candle must close above the first candle's open (in the old test: C[i] > O[i-2]); some summaries state closing above the second candle's close — sources disagree on the exact third-candle bar.","Bulkowski",True,"in_main",None,True,"Old test used C[i] > O[i-2]. Bulkowski's identification as cited in secondary sources states the third candle closes above the second candle's close; other summaries state above the first candle's open. Both recorded; the old test follows the stricter (first-open) form.")],
 ["'At a tested level' (harami leg) beyond the L3 proxy (which level is not specified)."],
 "Old test met: shape (LONG bearish + harami second candle closing above first-body midpoint + third bullish close above first open) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no further confirmation (third candle is the built-in confirmation).",
 True,
 "Checklist: prior downtrend + bullish harami + third bullish candle closing above the first candle's open (the built-in confirmation).")

pat("B11","Three Outside Up","BULL",
 "Three candles after a decline: a bullish engulfing (bearish candle engulfed by a bullish candle) followed by a third bullish candle that closes higher still — the engulfing plus its confirmation, built in.",
 "Nison, Japanese Candlestick Charting Techniques (1991); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com (bullish reversal about 75% of the time, vs 63% for the engulfing alone); Morris (as credited by Bulkowski).",
 [L1(True,True,"Nison","Textbook requires a downward price trend before it. Old test had the 5-bar DOWN part only."),
  L2c(True,"Nison","Volume factor inherited from the engulfing leg: Nison lists heavy volume on the engulfing (second) candle as increasing effectiveness. No exact volume multiple stated — coordinator L2 proxy applied to the completion candle as defined by the coordinator."),
  L3c(True,"Nison","Textbook places the pattern at the bottom of the price chart / after a decline; summaries add 'look for it at support'. No exact distance stated — coordinator L3 proxy used."),
  L4c(False,"Nison","No textbook condition found in sources checked for a further confirmation candle after completion: the third candle IS the confirmation built into the pattern. L4 does not apply."),
  SP("Third candle closes higher than the engulfing candle's close.","Bulkowski",True,"in_main",None,True,"Already in the old test (C[i] > C[i-1]).")],
 ["'At support' beyond the L3 proxy (which level is not specified)."],
 "Old test met: shape (bearish + bullish engulfing + third bullish close above engulfing close) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no further confirmation (third candle is the built-in confirmation).",
 True,
 "Checklist: prior downtrend + bullish engulfing + heavy volume on the engulfing candle + third bullish candle closing higher still (built-in confirmation).")

pat("B12","Bullish Kicker","BULL",
 "Two candles: a long bearish (ideally marubozu) candle followed by a long bullish (ideally marubozu) candle that gaps up so the second candle opens above the first candle's open, with no overlap between the bodies — a sudden, violent sentiment flip.",
 "Nison, Japanese Candlestick Charting Techniques (1991) (two opposite-colour marubozu separated by a gap); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com (bullish reversal 53% in a bull market, 50% in a bear market, as cited in secondary sources).",
 [L1(True,True,"Nison","Textbook requires a downtrend / sharp selloff first. Old test had the 5-bar DOWN part only."),
  L2c(True,"Nison","Nison summaries: look for a gap plus high volume; Bulkowski-based summaries list a significant volume increase in the gapped-up candle. No exact volume multiple stated — coordinator L2 proxy used."),
  L3c(False,"Nison","No textbook condition found in sources checked stating an 'at support' location for the kicker; relevance is said to be magnified in the overbought/oversold area, which is not a price level and has no L3 proxy. L3 is NOT applied."),
  L4c(True,"Bulkowski","Bulkowski: confirmation is needed and should be sought on the third day — a white candlestick, a large gap up, or a higher close. The coordinator L4 proxy (i+1 closes above C[i]) is the operational form of 'a higher close on the third day'."),
  SP("Both candles are marubozu or near-marubozu (very small or no shadows); the gap between the bodies must not be filled during the second candle.","Nison",True,"in_main",None,False,"Old test required LONG bodies and C[i] > O[i-1] with B(i) >= B(i-1), but did NOT require marubozu / near-zero shadows and did NOT require the second candle never to trade into the first range."),
  SP("Strict gap: second candle opens above the first candle's open (in the strict form, the entire second candle sits above the first).","Nison",True,"untestable",None,False,"Strict gap is structurally impossible in crypto; the old test used the ADAPTED form (C[i] > O[i-1] only). Recorded as untestable, not re-proxied.")],
 ["Strict gap between the bodies — structurally impossible in crypto (adapted form already used in the old test).","'Magnified in the overbought/oversold area' — no price-level proxy exists; not tested."],
 "Old test met: shape in ADAPTED form (LONG bearish + LONG bullish, C[i] > O[i-1], B(i) >= B(i-1)) + 5-bar DOWN trend; gap leg dropped. No volume, no location, no 10-bar/magnitude, no confirmation; marubozu / unfilled-gap legs not required.",
 True,
 "Checklist: prior downtrend/selloff + long black marubozu + gap up to a long white marubozu with no body overlap and the gap unfilled + high volume; confirm on the third day (white candle / gap up / higher close).")

pat("B13","Tweezer Bottom","BULL",
 "Two adjacent candles after a decline that print the same (or nearly the same) low — sellers test one price twice and cannot push through it.",
 "Nison, Japanese Candlestick Charting Techniques (1991) (two or more sessions sharing a high or low, more meaningful after a sustained move); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com (tweezer bottoms acted as bearish continuations 52% of the time in his tests — i.e. close to random on their own).",
 [L1(True,True,"Nison","Textbook requires a downtrend / sharp decline into the two bars. Old test had the 5-bar DOWN part only."),
  L2c(False,"Nison","No textbook condition found in sources checked stating a volume requirement for the tweezer bottom specifically."),
  L3c(True,"Nison","Nison treats tweezers as a minor signal that gains weight with other evidence; Bulkowski summaries: a tweezer is a statement about a level, so it only carries weight where a level already exists. No exact distance stated — coordinator L3 proxy (shared low near the 20-bar low) used."),
  L4c(True,"Bulkowski","Bulkowski: confirmation is a close above the highest high of the pair (above the pattern high)."),
  SP("Colour and body size are NOT part of the definition; the matching extreme is the definition. More than two candles may share the low (Nison).","Nison",True,"in_main",None,False,"Old test required a specific colour sequence (bearish then bullish) and a 0.1x-range low match; Nison allows any colours and more than two candles sharing the low — the old test is narrower than the textbook on colour, wider in that it allows a 10% mismatch.")],
 ["'Where a level already exists' beyond the L3 proxy (which level counts is not specified)."],
 "Old test met: shape (bearish then bullish, |L[i]-L[i-1]| <= 0.1x R(i-1)) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no confirmation.",
 True,
 "Checklist: prior downtrend + two adjacent candles with matching/nearly matching lows (colour and size free) + at an existing level; confirm with a close above the pair's highest high.")

pat("B14","Rising Three Methods","CONT-BULL",
 "Five candles in an uptrend: a long bullish candle, three small candles drifting lower but staying inside the first candle's range, then a long bullish candle closing above the first candle's close — a pause, then the uptrend resumes.",
 "Nison, Japanese Candlestick Charting Techniques (1991); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com (bullish continuation 74% of the time, but only 102 examples in 4.7m candle lines).",
 [L1(False,True,"Nison","Textbook requires a clear uptrend before the pattern. Old test had the 5-bar UP part only. (L1 direction is UP for continuations.)"),
  L2c(False,"Nison","No textbook condition found in sources checked stating a completion-candle volume requirement; the textbook volume note runs the other way — volume during the three middle candles is typically lower than the first candle. L2 as defined (completion volume above the 20-bar median) is NOT applied."),
  L3c(False,"Nison","Location does NOT apply (continuation pattern) per the coordinator brief."),
  L4c(False,"Nison","No textbook condition found in sources checked for a further confirmation candle after completion: the fifth candle closing above the first candle's close/high IS the confirmation that the uptrend resumed. L4 does not apply."),
  SP("Middle candles must stay wholly inside the first candle's high-to-low range; any close outside it invalidates the pattern.","Bulkowski",True,"in_main",None,True,"Already in the old test (middle H < H(i-4) and L > L(i-4))."),
  SP("Final candle must close above the first candle's close (Nison) — some summaries state above the first candle's high; sources disagree on close-vs-high.","Nison",True,"in_main",None,True,"Old test used C[i] > H(i-4), the stricter (above-high) form. Both readings recorded."),
  SP("Middle candles are usually bearish and their closes drift lower; the textbook standard is three middle candles, though two or four are accepted by some summaries as long as they stay inside the first range.","Nison",True,"in_main",None,False,"Old test fixed exactly three middle candles and required them bearish; the two-or-four acceptance was not in the old test.")],
 [],
 "Old test met: shape (LONG bullish + three bearish inside first range + LONG bullish close above first high) + 5-bar UP trend, with middle closes NOT strictly descending (partition vs B16). No volume, no location, no 10-bar/magnitude, no further confirmation (fifth candle is the confirmation).",
 True,
 "Checklist: clear uptrend + long white first candle + three small candles drifting lower wholly inside the first range + final long white candle closing above the first close/high.")

pat("B15","Concealing Baby Swallow","BULL",
 "Four black candles in a downtrend: two black marubozu, a third black candle that gaps down but trades back up into the prior body (long upper shadow), and a fourth black candle that completely engulfs the third, shadows included — read traditionally as a bullish reversal despite four black candles.",
 "Nison, Japanese Candlestick Charting Techniques (1991); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com (rarest of all 103 patterns; in bull markets it continued downward 75% of the time; overall performance rank 101/103).",
 [L1(True,True,"Nison","Textbook requires a downtrend / steep decline into the pattern. Old test had the 5-bar DOWN part only."),
  L2c(False,"Nison","No textbook condition found in sources checked stating a volume requirement for the concealing baby swallow specifically."),
  L3c(False,"Nison","No textbook condition found in sources checked stating an 'at support' location for this pattern. L3 is NOT applied."),
  L4c(True,"Nison","Secondary summaries of the textbook reading: the pattern stays a hypothesis until a later up close. No exact threshold beyond a later bullish close is stated — coordinator L4 proxy used."),
  SP("First two candles must be black marubozu (long bodies with tiny or no shadows).","Nison",True,"in_main",None,False,"Old test required LONG bearish only — the shadowless (marubozu) requirement was NOT in the old test."),
  SP("Third candle gaps down at the open, then trades up into the second candle's body, leaving a long upper shadow; it still closes black.","Nison",True,"untestable",None,False,"Gap-down open is structurally impossible in crypto; the old test used the ADAPTED form (L(i-1) < L(i-2), i.e. a new low, with no gap leg). Recorded as untestable."),
  SP("Fourth candle must engulf the third candle INCLUDING its shadows (open at/above the third high, close at/below the third low).","Nison",True,"in_main",None,False,"Old test required only body engulfing (O[i] > max(O[i-1],C[i-1]) and C[i] < min(O[i-1],C[i-1])); the shadows-included engulf was NOT in the old test.")],
 ["Gap-down open of the third candle — structurally impossible in crypto (adapted form already used in the old test)."],
 "Old test met: shape in ADAPTED form (LONG bearish x2, SMALL black with new low, LONG black body-engulfing third) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no confirmation; marubozu and shadows-included engulf not required. NOTE: Bulkowski's tests contradict the bullish label (continued down 75% in bull markets) — recorded as a source disagreement, not resolved.",
 True,
 "Checklist: downtrend + two black marubozu + third black candle gapping down then trading back into the prior body (long upper shadow) + fourth black candle engulfing the third including its shadows. (Bulkowski's data contradict the bullish reading — see notes.)")

pat("B16","Mat Hold (bullish)","CONT-BULL",
 "Five candles in an uptrend: a long white candle, a small black candle that gaps up above the first body, two more small candles drifting lower but holding above the middle of the first body, then a long white candle closing above the highs of the reaction candles — a pause on a raised platform, then resumption.",
 "Nison, Japanese Candlestick Charting Techniques (1991) and Beyond Candlesticks (1994); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com.",
 [L1(False,True,"Nison","Textbook requires an uptrend before the pattern. Old test had the 5-bar UP part only. (L1 direction is UP for continuations.)"),
  L2c(False,"Nison","No textbook condition found in sources checked stating a volume requirement for the mat hold specifically."),
  L3c(False,"Nison","Location does NOT apply (continuation pattern) per the coordinator brief."),
  L4c(False,"Nison","No textbook condition found in sources checked for a further confirmation candle after completion: the fifth candle closing at a new high IS the resumption/confirmation. L4 does not apply."),
  SP("Second candle's small black body gaps up above the first body (the upside gap / rising window is the defining difference from Rising Three Methods).","Nison",True,"untestable",None,False,"Gap leg is structurally impossible in crypto; the old test did NOT include any gap leg at all — it partitioned B14/B16 only on whether middle closes were strictly descending. Recorded as untestable, not re-proxied."),
  SP("Middle (reaction) candles drift lower but their bodies hold above the middle of the first body (some summaries: above the first candle's low).","Nison",True,"in_main",None,False,"Old test required middle candles inside the first range (H<H(i-4), L>L(i-4)) and strictly descending closes, but did NOT require bodies to hold above the first body's midpoint."),
  SP("Fifth candle opens above the prior close and closes above the highs of the three reaction candles.","Nison",True,"in_main",None,False,"Old test required LONG(i) bullish with C[i] > H(i-4) (above the first high), which is stricter than 'above the reaction highs' — recorded; the open-above-prior-close leg was not in the old test.")],
 ["Gap-up of the second body — structurally impossible in crypto.","Exact floor of the pullback is stated two ways in sources checked (above the middle of the first body vs above the first candle's low) — disagreement recorded, no threshold invented."],
 "Old test met: shape (LONG bullish + three bearish inside first range + LONG bullish close above first high) + 5-bar UP trend, with middle closes STRICTLY descending (partition vs B14). No gap leg, no above-midpoint floor, no volume, no location, no 10-bar/magnitude, no further confirmation.",
 True,
 "Checklist: uptrend + long white first candle + small black second candle gapping above the first body + two more small candles drifting lower but holding above the first body's middle + final white candle closing above the reaction highs.")

pat("B17","Bullish Separating Lines","CONT-BULL",
 "Two candles in an uptrend: a black candle against the rise, then a white candle that opens at the same price as the black candle's open and closes higher — from one shared open the two bodies separate in opposite directions, and the bulls regain control.",
 "Nison, Japanese Candlestick Charting Techniques (1991), ch. 7 (separating lines have the same open as the previous opposite-colour candle; the white line should also be a bullish belt hold); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com; TA-Lib CDLSEPARATINGLINES.",
 [L1(False,True,"Nison","Textbook requires a market rise / uptrend before the pattern. Old test had the 5-bar UP part only. (L1 direction is UP for continuations.)"),
  L2c(False,"Nison","No textbook condition found in sources checked stating a volume requirement for separating lines specifically."),
  L3c(False,"Nison","Location does NOT apply (continuation pattern) per the coordinator brief."),
  L4c(False,"Nison","No textbook condition found in sources checked for a further confirmation candle after completion: the second candle closing higher is itself the resumption. L4 does not apply."),
  SP("Second candle must be a bullish belt hold — it opens on the low of the session (very small lower shadow) — and a long body.","Nison",True,"in_main",None,False,"Old test required only C[i]>O[i] and C[i]>O[i-1]; the belt-hold (open-at-low) and long-body requirements were NOT in the old test."),
  SP("Same open: the second candle opens at (gaps up to) the first candle's open.","Nison",True,"untestable",None,False,"Same-open leg is vacuous in crypto (O[i] == C[i-1] by construction); the old test's strict version (i-1 DOJI) was a substitute, not the textbook leg. Recorded as untestable, not re-proxied.")],
 ["Same-open leg — vacuous in crypto (open equals prior close by construction)."],
 "Old test met: shape in ADAPTED form (bearish then bullish, C[i] > O[i-1]) + 5-bar UP trend; same-open leg dropped (strict version = i-1 DOJI, reported separately). No volume, no location, no 10-bar/magnitude, no confirmation; belt-hold / long-body second candle not required.",
 True,
 "Checklist: uptrend + black candle against the rise + white candle opening at the black candle's open + second candle a long bullish belt hold (opens on its low) closing higher.")

pat("B18","Bullish Belt Hold","BULL",
 "One long white candle after a decline that opens at (or within a few ticks of) its low and runs higher for the rest of the session, with almost no lower shadow — one side grabs the market from the first trade and pushes it the whole session.",
 "Nison, Japanese Candlestick Charting Techniques (1991) (belt hold / white opening shaven bottom; 'the longer the height of the belt-hold line, the more significant it becomes'); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com; Groww list includes Belt Hold among bullish patterns.",
 [L1(True,True,"Nison","Textbook requires a decline / low price area before the candle. Old test had the 5-bar DOWN part only."),
  L2c(False,"Nison","No textbook condition found in sources checked stating a volume requirement for the belt hold specifically."),
  L3c(True,"Nison","Nison: if the market is at a low price area and a long bullish belt hold appears, it forecasts a rally. No exact distance stated — coordinator L3 proxy used."),
  L4c(False,"Nison","No textbook condition found in sources checked stating a specific next-candle confirmation rule for the belt hold. L4 does not apply."),
  SP("The longer the belt-hold candle, the more significant it becomes; belt holds are also more important if they have not appeared for a while.","Nison",True,"in_main",None,False,"Old test required LONG(i) but did not grade length or recency; graded strength, no binary threshold stated in sources checked.")],
 ["'At a low price area' beyond the L3 proxy (which area counts is not specified).","'Has not appeared for a while' (recency) — no threshold stated in sources checked; not tested."],
 "Old test met: shape (LONG bullish, open within 0.1x range of low, close within 0.1x range of high) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no confirmation; length/recency grading not applied.",
 True,
 "Checklist: prior decline + long white candle opening at its low (white opening shaven bottom) + at a low price area; longer candle = more significant.")

pat("B19","Three-Line Strike (bullish)","CONT-BULL",
 "Four candles in an uptrend: three long white candles closing higher, then a fourth long black candle that opens above the third close and closes below the first candle's open, wiping out all three white bodies in one session — read by Nison as a bullish continuation (a shakeout), not a reversal.",
 "Nison, Japanese Candlestick Charting Techniques (1991) and Beyond Candlesticks (1994); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com (only about 69 examples in millions of candle lines; Bulkowski's data found it more often behaves as a reversal).",
 [L1(False,True,"Nison","Textbook requires an advance / uptrend before (or formed by) the three white candles. Old test had the 5-bar UP part only. (L1 direction is UP for continuations.)"),
  L2c(False,"Nison","No textbook condition found in sources checked stating a volume requirement for the three-line strike specifically."),
  L3c(False,"Nison","Location does NOT apply (continuation pattern) per the coordinator brief."),
  L4c(True,"Nison","Textbook reading is contested, so sources checked state the pattern demands heavy confirmation rather than being traded standalone; no exact i+1 threshold is stated beyond a confirming close in the trend direction — coordinator L4 proxy used."),
  SP("Fourth (strike) candle opens at or above the third candle's close and closes below the first candle's open, covering all three white bodies.","Nison",True,"in_main",None,True,"Already in the old test (LONG bearish, C[i] < O[i-3]); the open-at/above-third-close leg was not in the old test."),
  SP("First three candles each open inside the prior real body (or at least not far below it) and close higher.","Nison",True,"in_main",None,False,"Old test required the three LONG bullish candles but did NOT require opens inside prior bodies.")],
 ["Whether the strike is a continuation (Nison) or a reversal (Bulkowski's data) — a source disagreement on the pattern's direction, not a testable condition; the chapter must report both."],
 "Old test met: shape (three LONG bullish + LONG bearish close below first open) + 5-bar UP trend; gap leg dropped (adapted). No volume, no location, no 10-bar/magnitude, no confirmation; open-inside-prior-body and strike-open legs not required.",
 True,
 "Checklist: uptrend + three long white candles each opening inside the prior body and closing higher + fourth long black strike opening above the third close and closing below the first open; demands heavy confirmation (Nison continuation vs Bulkowski reversal — contested).")

pat("B20","Ladder Bottom","BULL",
 "Five candles after a decline: three long black candles stepping lower, a fourth black candle with a long upper shadow (sellers push down, buyers probe up, then fail to hold it), then a white candle that opens above the fourth body and closes higher — the turn after the last push down.",
 "Nison, Japanese Candlestick Charting Techniques (1991) and Beyond Candlesticks (1994); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com; Morris (multi-candle bottoms).",
 [L1(True,True,"Nison","Textbook requires a decline underway before (or formed by) the first three candles. Old test had the 5-bar DOWN part only."),
  L2c(False,"Nison","No textbook condition found in sources checked stating a volume requirement for the ladder bottom specifically."),
  L3c(True,"Nison","Textbook places the pattern as a bottom after a decline; the pattern low (usually the fourth or third candle's low) is the invalidation level. No named support level stated — coordinator L3 proxy (pattern low near the 20-bar low) used."),
  L4c(False,"Nison","No textbook condition found in sources checked for a further confirmation candle after completion: the fifth (white) candle is itself the turn/confirmation. L4 does not apply."),
  SP("Fourth candle must carry a long upper shadow: the session trades well above the open, then fails to hold the bounce, and still finishes black.","Nison",True,"in_main",None,False,"Old test required only SMALL(i-1) of either colour — the long-upper-shadow requirement was NOT in the old test."),
  SP("Fifth candle opens above the fourth candle's real body (a rising window versus that fourth body is the clean version) and closes higher, recovering a large part of the recent fall.","Nison",True,"in_main",None,False,"Old test required only LONG(i) bullish — the open-above-fourth-body leg was NOT in the old test."),
  SP("First three candles open inside (or near) the prior real body, so the fall is a staircase, with modest shadows — bodies, not spinning tops.","Nison",True,"in_main",None,False,"Old test required LONG bearish x3 but did NOT require opens inside prior bodies or modest shadows.")],
 [],
 "Old test met: shape (LONG bearish x3, SMALL fourth candle either colour, LONG bullish fifth) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no further confirmation (fifth candle is the turn); fourth-candle long upper shadow, fifth-candle open-above-fourth-body, and staircase opens not required.",
 True,
 "Checklist: decline + three long black candles stepping down (opens inside prior bodies) + fourth black candle with a long upper shadow + fifth white candle opening above the fourth body and closing higher.")

pat("B21","Meeting Lines","BULL",
 "Two long opposite-colour candles after a decline: a long black candle, then a long white candle that gaps down at the open and rallies all the way back to close at (or very near) the first candle's close — the gap is erased in one session, but no ground inside the first body is taken.",
 "Nison, Japanese Candlestick Charting Techniques (1991) (counterattack lines / meeting lines; 'less forceful than the piercing line or the dark cloud cover, since the second candle only gets back to the prior close'); Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com (bullish version reversed about 56% of the time — close to a coin flip).",
 [L1(True,True,"Nison","Textbook requires a prior decline. Old test had the 5-bar DOWN part only."),
  L2c(False,"Nison","No textbook condition found in sources checked stating a volume requirement for meeting lines specifically."),
  L3c(True,"Nison","Textbook places the pattern after a long move into a level (best market state: reversal after an extended move). No exact distance stated — coordinator L3 proxy used."),
  L4c(True,"Nison","Nison: the pattern is only a reversal warning until the next bar — confirmation is the next close leaving the meeting price in the new direction (above the meeting close)."),
  SP("Second candle gaps down at the open (in the same direction as the trend) before rallying back to the first close.","Nison",True,"untestable",None,False,"Gap-down open is structurally impossible in crypto (open == prior close); the old test did not include any gap leg. Recorded as untestable."),
  SP("Second candle must NOT drive through the midpoint of the first candle's body — if it closes deep inside the first body it is a piercing line, not meeting lines.","Nison",True,"in_main",None,False,"Old test required only equal closes within 0.1x body; the no-midpoint-penetration ceiling was not an explicit old-test rule (it follows from the equal-close rule only approximately).")],
 ["Gap-down open of the second candle — structurally impossible in crypto.","'After a long move into a level' beyond the L3 proxy (which level is not specified)."],
 "Old test met: shape (LONG bearish + LONG bullish, closes within 0.1x first body) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no confirmation; gap leg and no-midpoint-penetration ceiling not required.",
 True,
 "Checklist: prior decline + long black candle + long white candle gapping down then closing at the first candle's close (without penetrating its midpoint) — a weak warning that needs confirmation: next close above the meeting price.")

out={"group":"B","patterns":P}
path=pathlib.Path.home()/"workspace/goals/sellable-crypto-trading-book/hidden_files/v2-conditions/b-patterns.json"
path.write_text(json.dumps(out,indent=2,ensure_ascii=False))
print("patterns:",len(P))
for p in P:
    print(p["id"], p["has_textbook_checklist"], len(p["conditions"]), [c["layer"]+":"+str(c["applies"]) for c in p["conditions"]])
