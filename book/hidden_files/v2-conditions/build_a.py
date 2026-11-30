import json, pathlib

L1_DOWN = "Prior downtrend sustained over both the 5-bar window (C[i-1] < C[i-6]) AND the 10-bar window (C[i-1] < C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe."
L1_UP = "Prior uptrend sustained over both the 5-bar window (C[i-1] > C[i-6]) AND the 10-bar window (C[i-1] > C[i-11]), with 10-bar move magnitude |C[i-1]-C[i-11]|/C[i-11] at least 0.5x the median 10-bar |move| for that coin/timeframe."
L1_PROXY_DOWN = "C[i-1]<C[i-6] AND C[i-1]<C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|"
L1_PROXY_UP = "C[i-1]>C[i-6] AND C[i-1]>C[i-11]; |C[i-1]-C[i-11]|/C[i-11] >= 0.5x median 10-bar |move|"
L2 = "Volume of the completion candle exceeds the median volume of the prior 20 bars."
L3_LOW = "Pattern low sits within 2% of the lowest low of the prior 20 bars: L[i] <= min(L[i-20..i-1]) * 1.02."
L3_HIGH = "Pattern high sits within 2% of the highest high of the prior 20 bars: H[i] >= max(H[i-20..i-1]) * 0.98."
L4_UP = "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (up)."
L4_DOWN = "Next candle after completion (i+1) closes in the pattern direction beyond the completion close C[i] (down)."

def L1(down=True, applies=True, set_by="Nison", notes="", already=False):
    return {"layer":"L1","condition": L1_DOWN if down else L1_UP,"set_by": set_by,"applies": applies,"testable":"in_main" if applies else "untestable","proxy": (L1_PROXY_DOWN if down else L1_PROXY_UP) if applies else None,"already_in_old_test": already,"notes": notes}
def L2c(applies=True, set_by="Nison", notes=""):
    return {"layer":"L2","condition": L2,"set_by": set_by,"applies": applies,"testable":"in_main" if applies else "untestable","proxy":"V[i] > median(V[i-20..i-1])" if applies else None,"already_in_old_test": False,"notes": notes}
def L3c(low=True, applies=True, set_by="Nison", notes=""):
    return {"layer":"L3","condition": L3_LOW if low else L3_HIGH,"set_by": set_by,"applies": applies,"testable":"in_main" if applies else "untestable","proxy":("L[i] <= min(L[i-20..i-1]) * 1.02" if low else "H[i] >= max(H[i-20..i-1]) * 0.98") if applies else None,"already_in_old_test": False,"notes": notes}
def L4c(up=True, applies=True, set_by="Nison", notes=""):
    return {"layer":"L4","condition": L4_UP if up else L4_DOWN,"set_by": set_by,"applies": applies,"testable":"separate" if applies else "untestable","proxy":("C[i+1] > C[i]" if up else "C[i+1] < C[i]") if applies else None,"already_in_old_test": False,"notes": notes}
def SP(cond, set_by, applies=True, testable="in_main", proxy=None, already=False, notes=""):
    return {"layer":"SPECIFIC","condition": cond,"set_by": set_by,"applies": applies,"testable": testable,"proxy": proxy,"already_in_old_test": already,"notes": notes}

P=[]
def pat(id_, name, cls, direction, desc, dsrc, conds, untest, old, has, summ):
    P.append({"id":id_,"name":name,"class":cls,"direction":direction,"description":desc,"description_source":dsrc,"conditions":conds,"untestable_conditions":untest,"old_test_met":old,"has_textbook_checklist":has,"checklist_summary":summ})

NIS = "Nison, Japanese Candlestick Charting Techniques (1991)"
BULK = "Bulkowski, Encyclopedia of Candlestick Charts (2008) / thepatternsite.com"

# ---------------- A01 Doji (standard), NEUT ----------------
pat("A01","Doji (standard)","NEUT","none",
 "A single candle whose open and close are at or nearly at the same price, leaving almost no real body; buyers and sellers ended the session in a draw — indecision, not a direction.",
 NIS + "; " + BULK + " (northern/southern doji pages; open and close 'within pennies of each other').",
 [L1(True,False,"Nison","NEUT pattern per the coordinator brief: no trend condition. Textbook context is recorded as a SPECIFIC entry instead: a doji only carries meaning after an extended move."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for the standard doji specifically."),
  L3c(True,True,"Bulkowski","Sources checked state a doji is only worth acting on at a level (support, resistance, VWAP, or the low of a pullback); a doji in open space or in the middle of a flat range fails the check. No exact distance is stated — coordinator L3 proxy used (pattern low near the 20-bar low for a bottom doji; the proxy is one-sided and does not cover a top doji, see notes)."),
  L4c(True,False,"Nison","NEUT pattern per the coordinator brief: no directional confirmation applies. Resolution of the indecision is recorded as a SPECIFIC entry instead (next candle closes beyond the doji's high or low)."),
  SP("A doji only carries meaning after an extended move; in a range it is just indecision. Bulkowski splits the same shape by trend into the northern doji (uptrend) and southern doji (downtrend).","Nison",True,"in_main","No numeric threshold for 'extended' is stated in sources checked; move size proxied by the coordinator's 0.5x median 10-bar |move| magnitude, direction ignored.",False,"'Extended move' is a textbook context condition, not a directional trend gate for this NEUT pattern."),
  SP("The next candle decides what the doji meant: a close beyond the doji's high or low resolves the indecision (Bulkowski's breakout definition: a close above the top or below the bottom of the pattern).","Bulkowski",True,"separate",None,False,"Recorded as the resolution rule for a NEUT pattern, not as a directional L4 confirmation.")],
 [],
 "Old test met: shape only (DOJI: body <= 0.10x range). No trend, no volume, no location, no confirmation.",
 True,
 "Checklist: after an extended move + at a level (support/resistance/pullback low) + resolved by the next candle closing beyond the doji's high/low — Nison/Bulkowski.")

# ---------------- A02 Gravestone Doji, BEAR ----------------
pat("A02","Gravestone Doji","BEAR","down",
 "A doji with open, low and close at or near the same price and a long upper shadow (an inverted T): buyers pushed price up, sellers drove it all the way back by the close.",
 BULK + " (Gravestone page: tall upper shadow, little or no lower one, open and close within pennies; tested bearish reversal only 51% of the time — 'I call that random'); " + NIS + " (bearish signal at market tops).",
 [L1(False,False,"Bulkowski","Bulkowski's identification guidelines state NO trend required for the gravestone doji. Nison reads it as a bearish signal at market tops (i.e. after a rise) — disagreement recorded. The old test IMPOSED a 5-bar UP trend that the Bulkowski guidelines do not require, so L1 is NOT applied."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for the gravestone doji specifically."),
  L3c(False,True,"Nison","Sources checked state the gravestone matters after a rise / at resistance, where the upper wick shows the level absorbing the buying; a gravestone away from a top is just indecision. No exact distance stated — coordinator L3 proxy used (pattern high near the 20-bar high)."),
  L4c(False,True,"Bulkowski","Confirmation is a later close below the gravestone's low (Bulkowski's breakout definition: a close below the bottom of the pattern; Nison summaries: the next candle closing below the pattern confirms)."),
  SP("Gravestone doji candles that appear within a third of the yearly low perform best; candles taller than the median move about 50% farther after the breakout than shorter ones (Bulkowski trading tidbits).","Bulkowski",False,"in_main",None,False,"Performance tidbits, not gating conditions — recorded, not applied as a checklist item.")],
 [],
 "Old test met: shape (DOJI, upper shadow >= 0.5x range, lower shadow <= 0.1x range) + 5-bar UP trend — but the UP trend was IMPOSED by the old test and is NOT a textbook requirement (Bulkowski: no trend required). No volume, no location, no confirmation.",
 True,
 "Checklist: after a rise / at a top or resistance (Nison; Bulkowski says no trend required — disagreement) + tall upper shadow with open/low/close together; confirm with a close below the doji's low.")

# ---------------- A03 Spinning Top, NEUT ----------------
pat("A03","Spinning Top","NEUT","none",
 "A single candle with a small real body in the middle of its range and upper and lower shadows longer than the body; price moved both ways during the session and finished near where it began — indecision.",
 NIS + "; " + BULK + " (White Spinning Top page: small white body with tall shadows; theoretical performance indecision, tested reversal 50% of the time — 'acts randomly').",
 [L1(True,False,"Nison","NEUT pattern per the coordinator brief: no trend condition. Textbook context is recorded as a SPECIFIC entry instead: a spinning top after a strong move is a warning that the move is slowing."),
  L2c(False,"Bulkowski","No textbook volume gate found in sources checked. Bulkowski's tidbit for the white spinning top is only that 'volume gives performance clues' (p.706) — a clue, not a requirement, with no threshold stated."),
  L3c(True,True,"Bulkowski","Sources checked state the spinning top must touch or pierce an established support/resistance level (or dynamic average) to matter, and Bulkowski's tidbit is that spinning tops within a third of the yearly low perform best. No exact distance stated — coordinator L3 proxy used (one-sided; covers a bottom spinning top, not a top one, see notes)."),
  L4c(True,False,"Nison","NEUT pattern per the coordinator brief: no directional confirmation applies. Resolution is recorded as a SPECIFIC entry instead (next candle closes beyond the top's high or low)."),
  SP("After a strong move (several large candles in one direction) a spinning top warns the move is slowing; in a range it is more of the same indecision. Nison treats it as a pause, not a stand-alone reversal.","Nison",True,"in_main","No numeric threshold for 'strong move' is stated in sources checked; move size proxied by the coordinator's 0.5x median 10-bar |move| magnitude, direction ignored.",False,"Context condition for a NEUT pattern, not a directional trend gate."),
  SP("The next candle resolves the stalemate: a close above the spinning top's high (bullish) or below its low (bearish) shows the direction (Bulkowski's breakout definition).","Bulkowski",True,"separate",None,False,"Recorded as the resolution rule for a NEUT pattern, not as a directional L4 confirmation."),
  SP("White spinning tops with shadows taller than the median outperform shorter ones; spinning tops within a third of the yearly low perform best (Bulkowski trading tidbits).","Bulkowski",False,"in_main",None,False,"Performance tidbits, not gating conditions — recorded, not applied as checklist items.")],
 [],
 "Old test met: shape only (SMALL body, upper and lower shadows >= body). No trend, no volume, no location, no confirmation.",
 True,
 "Checklist: after a run + at a level (support/resistance) + resolved by the next candle closing beyond the spinning top's high/low — Nison/Bulkowski.")

# ---------------- A04 White Marubozu, BULL ----------------
pat("A04","White Marubozu","BULL","up",
 "A single tall white candle with no (or almost no) upper or lower shadow: it opens at or near its low and closes at or near its high — buyers controlled the whole session.",
 BULK + " (White Marubozu page: tall white candle with no shadows; theoretical continuation, tested continuation only 56% of the time — 'near random'); " + NIS + " (marubozu among the basic candle lines).",
 [L1(False,False,"Bulkowski","Bulkowski's identification guidelines state NO trend required ('None required'). Nison likewise lists the marubozu as a basic candle line with no trend requirement stated in sources checked. L1 is NOT applied."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for the white marubozu specifically. Secondary summaries mention higher volume as broad participation, but that is not a Nison/Bulkowski gate."),
  L3c(True,False,"Bulkowski","No textbook location gate found in sources checked. Bulkowski's tidbits are performance clues only (within a third of the yearly low perform best; within a third of the yearly high act as continuations most often) — recorded as SPECIFIC, not applied as L3."),
  L4c(True,True,"Bulkowski","Bulkowski's general breakout definition: a close above the top of the pattern confirms the continuation. No pattern-specific confirmation rule is stated on the White Marubozu page in sources checked."),
  SP("White marubozu candles within a third of the yearly low perform best; patterns within a third of the yearly high act as continuations most often; breakouts below the 50-trading-day moving average tend to work best (Bulkowski trading tidbits, pp.547-549).","Bulkowski",False,"in_main",None,False,"Performance tidbits, not gating conditions — recorded, not applied as checklist items. Note the 50-day moving-average item needs a ~50-bar window.")],
 [],
 "Old test met: shape only (bullish, body >= 0.95x range). No trend (none required by the textbook either), no volume, no location, no confirmation.",
 False,
 "No textbook checklist found in sources checked — pattern is presented as shape-only")

# ---------------- A05 Black Marubozu, BEAR ----------------
pat("A05","Black Marubozu","BEAR","down",
 "A single tall black candle with no (or almost no) upper or lower shadow: it opens at or near its high and closes at or near its low — sellers controlled the whole session.",
 BULK + " (Black Marubozu page: tall black candle with no shadows; theoretical continuation, tested continuation only 53% of the time — 'near random'); " + NIS + " (marubozu among the basic candle lines).",
 [L1(False,False,"Bulkowski","Bulkowski's identification guidelines state NO trend required ('None required'). Nison likewise lists the marubozu as a basic candle line with no trend requirement stated in sources checked. L1 is NOT applied."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for the black marubozu specifically."),
  L3c(False,False,"Bulkowski","No textbook location gate found in sources checked. Bulkowski's tidbit is a performance clue only (within a third of the yearly low perform best) — recorded as SPECIFIC, not applied as L3."),
  L4c(False,True,"Bulkowski","Bulkowski's general breakout definition: a close below the bottom of the pattern confirms the continuation. No pattern-specific confirmation rule is stated on the Black Marubozu page in sources checked."),
  SP("Black marubozu candles within a third of the yearly low perform best (Bulkowski trading tidbit, pp.506-507).","Bulkowski",False,"in_main",None,False,"Performance tidbit, not a gating condition — recorded, not applied as a checklist item.")],
 [],
 "Old test met: shape only (bearish, body >= 0.95x range). No trend (none required by the textbook either), no volume, no location, no confirmation.",
 False,
 "No textbook checklist found in sources checked — pattern is presented as shape-only")

# ---------------- A06 Falling Three Methods, CONT-BEAR ----------------
pat("A06","Falling Three Methods","CONT-BEAR","down",
 "Five candles in a downtrend: a tall black candle, three small rising candles that stay inside the first candle's high-low range, then a tall black candle closing below the first candle's close — a pause inside a decline, then resumption.",
 BULK + " (Falling Three Methods page: bearish continuation 71% of the time); " + NIS + ".",
 [L1(True,True,"Bulkowski","Bulkowski's identification guidelines require a downward price trend. Old test had the 5-bar DOWN part only; the 10-bar window and magnitude legs are new."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for falling three methods specifically."),
  L3c(True,False,"Bulkowski","Location does NOT apply (continuation pattern) per the coordinator brief."),
  L4c(True,False,"Bulkowski","No textbook condition found in sources checked for a further confirmation candle after completion: the fifth candle closing below the first candle's close IS the resumption/confirmation. L4 does not apply."),
  SP("The three middle candles must remain within the high-low range of the first candle; the final candle closes below the first day's close (Bulkowski). The old test used the stricter close below the first candle's LOW.","Bulkowski",True,"in_main",None,True,"Containment already in the old test; the old test's final-close rule (C[i] < L(i-4)) is stricter than Bulkowski's close-below-first-close — recorded, not changed."),
  SP("The three middle candles trend upward as a group; the middle one of the three may be either black or white (Bulkowski).","Bulkowski",True,"in_main",None,False,"Old test required the middle candles to be bullish and NOT strictly ascending (partition vs S16 Bearish Mat Hold); the 'middle one may be either colour' allowance was not in the old test.")],
 [],
 "Old test met: shape (LONG bearish + three bullish inside first range + LONG bearish close below first low) + 5-bar DOWN trend, middle closes NOT strictly ascending (partition vs S16). No volume, no location, no 10-bar/magnitude, no further confirmation (fifth candle is the confirmation).",
 True,
 "Checklist: downtrend + tall black first candle + three small rising candles contained in the first candle's range + final tall black candle closing below the first candle's close — Bulkowski/Nison.")

# ---------------- A07 Morning Doji Star, BULL ----------------
pat("A07","Morning Doji Star","BULL","up",
 "Three candles after a decline: a tall black candle, a doji gapping below it, then a tall white candle gapping above the doji and closing well into the first body — selling stalls completely, buyers take over.",
 BULK + " (Morning Doji Star page: bullish reversal 76% of the time, 932 examples tested); " + NIS + " (morning doji star is the morning star with a doji as the middle candle, considered more bullish than the regular morning star).",
 [L1(True,True,"Bulkowski","Bulkowski's identification guidelines require a downward price trend. Old test had the 5-bar DOWN part only; the 10-bar window and magnitude legs are new."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for the morning doji star specifically. Secondary summaries mention strong volume on the third candle, but that is not a Nison/Bulkowski gate."),
  L3c(True,False,"Bulkowski","No textbook location condition found in sources checked stating an 'at support' gate for the morning doji star specifically (Bulkowski's trading tidbits for this pattern were truncated in the sources checked and are not quoted). L3 is NOT applied."),
  L4c(True,False,"Bulkowski","No textbook condition found in sources checked for a further confirmation candle after completion: the third candle closing well into the first body IS the confirmation built into the pattern. L4 does not apply. (Nison's 'confirmation during the next session' statement in sources checked belongs to the two-candle doji star, not to the three-candle morning doji star — recorded here, not applied.)"),
  SP("The middle doji's body gaps below the prior candle's body, and the final white candle's body gaps above the doji's body (Bulkowski).","Bulkowski",True,"untestable",None,False,"Gap legs are structurally impossible in crypto (open == prior close); the old test dropped them. Recorded as untestable, not as a proxy."),
  SP("The final white candle must close well into the first candle's body (above its midpoint, as in the morning star).","Bulkowski",True,"in_main",None,True,"Already in the old test (C[i] > midpoint of the first body).")],
 ["Gap legs (doji gaps below the first body; third body gaps above the doji) — structurally impossible in crypto, no proxy invented."],
 "Old test met: shape (LONG bearish + DOJI middle + bullish close above first-body midpoint) + 5-bar DOWN trend. Gap legs dropped (adapted). No volume, no location, no 10-bar/magnitude, no further confirmation (third candle is the built-in confirmation).",
 True,
 "Checklist: downtrend + tall black first candle + doji gapped below the first body (stocks) + tall white third candle gapped above the doji closing past the first body's midpoint — Bulkowski/Nison (gap legs untestable in crypto).")

# ---------------- A08 Evening Doji Star, BEAR ----------------
pat("A08","Evening Doji Star","BEAR","down",
 "Three candles after an advance: a tall white candle, a doji gapping above it, then a tall black candle gapping below the doji and closing well into the first body — buying stalls completely, sellers take over.",
 BULK + " (Evening Doji Star page: bearish reversal 71% of the time, reversal rank 12th of 103); " + NIS + " (evening doji star is the evening star with a doji as the middle candle).",
 [L1(False,True,"Bulkowski","Bulkowski's identification guidelines require an upward price trend (mirror of the morning doji star). Old test had the 5-bar UP part only; the 10-bar window and magnitude legs are new."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for the evening doji star specifically. Secondary summaries mention volume rising on the third candle, but that is not a Nison/Bulkowski gate."),
  L3c(False,False,"Bulkowski","No textbook location condition found in sources checked stating an 'at resistance' gate for the evening doji star specifically. L3 is NOT applied."),
  L4c(False,False,"Bulkowski","No textbook condition found in sources checked for a further confirmation candle after completion: the third candle closing well into the first body IS the confirmation built into the pattern. L4 does not apply."),
  SP("The middle doji's body gaps above the prior candle's body, and the final black candle's body gaps below the doji's body (Bulkowski, mirror of the morning doji star).","Bulkowski",True,"untestable",None,False,"Gap legs are structurally impossible in crypto (open == prior close); the old test dropped them. Recorded as untestable, not as a proxy."),
  SP("The final black candle must close well into the first candle's body (below its midpoint, as in the evening star).","Bulkowski",True,"in_main",None,True,"Already in the old test (C[i] < midpoint of the first body).")],
 ["Gap legs (doji gaps above the first body; third body gaps below the doji) — structurally impossible in crypto, no proxy invented."],
 "Old test met: shape (LONG bullish + DOJI middle + bearish close below first-body midpoint) + 5-bar UP trend. Gap legs dropped (adapted). No volume, no location, no 10-bar/magnitude, no further confirmation (third candle is the built-in confirmation).",
 True,
 "Checklist: uptrend + tall white first candle + doji gapped above the first body (stocks) + tall black third candle gapped below the doji closing past the first body's midpoint — Bulkowski/Nison (gap legs untestable in crypto).")

# ---------------- A09 Upside Tasuki Gap, CONT-BULL ----------------
pat("A09","Upside Tasuki Gap","CONT-BULL","up",
 "Three candles in an uptrend: a white candle, a second white candle gapping above it (a gap between the shadows of the two candles), then a black candle opening inside the second body and closing inside the gap without closing it — a pause that fails to fill the gap, so the uptrend resumes.",
 BULK + " (Upside Tasuki Gap page: bullish continuation 57% of the time, 704 examples found in 4.7m candle lines; overall performance rank 5).",
 [L1(False,True,"Bulkowski","Bulkowski's identification guidelines require an upward price trend. Old test had the 5-bar UP part only; the 10-bar window and magnitude legs are new."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for the upside Tasuki gap specifically."),
  L3c(True,False,"Bulkowski","Location does NOT apply (continuation pattern) per the coordinator brief."),
  L4c(True,False,"Bulkowski","No textbook condition found in sources checked for a further confirmation candle after completion: the third candle closing inside the gap without closing it IS the pattern's resolution. L4 does not apply."),
  SP("The second white candle gaps higher, including a gap between the shadows of the first two candles (Bulkowski).","Bulkowski",True,"untestable",None,False,"Gap leg is structurally impossible in crypto (open == prior close); the old test dropped it. Recorded as untestable, not as a proxy."),
  SP("The third (black) candle opens in the body of the second candle and closes within the gap created between the first two candles, without closing the gap (Bulkowski).","Bulkowski",True,"in_main",None,True,"Already in the old test in body terms (O[i-2] < C[i] < C[i-1]); the textbook version is stated in shadow/gap terms, which the old test approximates with body levels — recorded, not changed.")],
 ["Gap between the shadows of the first two candles (Bulkowski) — structurally impossible in crypto, no proxy invented."],
 "Old test met: shape in ADAPTED form (LONG bullish + LONG bullish + bearish close between first open and second close) + 5-bar UP trend; gap leg dropped. No volume, no location, no 10-bar/magnitude, no further confirmation (third candle is the resolution).",
 True,
 "Checklist: uptrend + white candle + second white candle gapped above it, gap between the shadows (stocks) + black third candle opening in the second body and closing inside the gap without closing it — Bulkowski (gap leg untestable in crypto).")

# ---------------- A10 Downside Tasuki Gap, CONT-BEAR ----------------
pat("A10","Downside Tasuki Gap","CONT-BEAR","down",
 "Three candles in a downtrend: a black candle, a second black candle gapping below it (a gap between the shadows of the two candles), then a white candle opening inside the second body and closing inside the gap without closing it — a bounce that fails to fill the gap, so the downtrend resumes.",
 BULK + " (Downside Tasuki Gap page: supposed bearish continuation, but tested as a bullish reversal 54% of the time — a source-vs-test disagreement recorded, not resolved).",
 [L1(True,True,"Bulkowski","Bulkowski's identification guidelines require a downward price trend. Old test had the 5-bar DOWN part only; the 10-bar window and magnitude legs are new."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for the downside Tasuki gap specifically."),
  L3c(True,False,"Bulkowski","Location does NOT apply (continuation pattern) per the coordinator brief."),
  L4c(False,False,"Bulkowski","No textbook condition found in sources checked for a further confirmation candle after completion: the third candle closing inside the gap without closing it IS the pattern's resolution. L4 does not apply."),
  SP("The second black candle gaps lower, with no shadow overlap between the first two candles (Bulkowski).","Bulkowski",True,"untestable",None,False,"Gap leg is structurally impossible in crypto (open == prior close); the old test dropped it. Recorded as untestable, not as a proxy."),
  SP("The final white candle opens in the body of the second candle and closes within the gap, without closing the gap (Bulkowski, mirror of the upside Tasuki gap).","Bulkowski",True,"in_main",None,True,"Already in the old test in body terms (C[i-1] < C[i] < O[i-2]); the textbook version is stated in shadow/gap terms, which the old test approximates with body levels — recorded, not changed.")],
 ["Gap between the shadows of the first two candles (Bulkowski) — structurally impossible in crypto, no proxy invented."],
 "Old test met: shape in ADAPTED form (LONG bearish + LONG bearish + bullish close between second close and first open) + 5-bar DOWN trend; gap leg dropped. No volume, no location, no 10-bar/magnitude, no further confirmation (third candle is the resolution). NOTE: Bulkowski's tests contradict the bearish-continuation label (bullish reversal 54%) — recorded as a disagreement, not resolved.",
 True,
 "Checklist: downtrend + black candle + second black candle gapped below it, no shadow overlap (stocks) + white third candle opening in the second body and closing inside the gap without closing it — Bulkowski (gap leg untestable in crypto).")

# ---------------- A11 Homing Pigeon, BULL ----------------
pat("A11","Homing Pigeon","BULL","up",
 "Two candles in a downtrend: a tall black candle followed by a smaller black candle whose body fits entirely inside the first body — sellers still win the day, but with much less force.",
 BULK + " (Homing Pigeon page: supposed bullish reversal, tested as a bearish continuation 56% of the time); " + NIS + ".",
 [L1(True,True,"Bulkowski","Bulkowski's identification guidelines require a downward price trend. Old test had the 5-bar DOWN part only; the 10-bar window and magnitude legs are new."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for the homing pigeon specifically."),
  L3c(True,False,"Bulkowski","No textbook location gate found in sources checked. Bulkowski's tidbit is a performance clue only (homing pigeons within a third of the yearly low perform best) — recorded as SPECIFIC, not applied as L3."),
  L4c(True,True,"Bulkowski","Bulkowski's general breakout definition: confirmation is a close above the top of the two-candle pattern (above the pattern high). No pattern-specific confirmation rule is stated on the Homing Pigeon page in sources checked."),
  SP("The first day is a tall black body; the second day is a small black body that fits inside the body of the prior day (Bulkowski). Shadows are not mentioned in the rules, so some homing pigeons are not inside days at all.","Bulkowski",True,"in_main",None,True,"Already in the old test (LONG bearish, small bearish inside the first body, B(i) <= 0.5x B(i-1))."),
  SP("Homing pigeon candles that appear within a third of the yearly low perform best; select tall candles (Bulkowski trading tidbits, pp.421-422).","Bulkowski",False,"in_main",None,False,"Performance tidbits, not gating conditions — recorded, not applied as checklist items."),
  SP("Reversals from homing pigeons occur on the right of an inverted and ascending scallop (Bulkowski trading tidbit, pp.422-423).","Bulkowski",False,"untestable",None,False,"A chart-pattern context, not definable from OHLCV alone — recorded, not applied.")],
 ["'Reversals occur on the right of an inverted and ascending scallop' (Bulkowski tidbit) — a chart-pattern context, not definable from OHLCV alone."],
 "Old test met: shape (LONG bearish + small bearish body inside first body, second body <= 0.5x first) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no confirmation.",
 True,
 "Checklist: downtrend + tall black first candle + small black second candle whose body fits inside the first body; confirm with a close above the pattern high — Bulkowski/Nison.")

# ---------------- A12 Two Crows, BEAR ----------------
pat("A12","Two Crows","BEAR","down",
 "Three candles in an uptrend: a tall white candle, a small black candle gapping above it, then a larger black candle opening inside the second body and closing inside the first white body.",
 BULK + " (Two Crows page: bearish reversal 54% of the time — 'only about randomly'; overall performance rank 61).",
 [L1(False,True,"Bulkowski","Bulkowski's identification guidelines require an upward price trend. Old test had the 5-bar UP part only; the 10-bar window and magnitude legs are new."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for two crows specifically."),
  L3c(False,False,"Bulkowski","No textbook location condition found in sources checked stating an 'at resistance' gate for two crows specifically. L3 is NOT applied."),
  L4c(False,True,"Bulkowski","Bulkowski's general breakout definition: confirmation is a close below the bottom of the pattern. No pattern-specific confirmation rule is stated on the Two Crows page in sources checked; secondary summaries add breaking a trendline or the next support, which is not a Nison/Bulkowski rule."),
  SP("The second (black) candle has a body that gaps above the prior candle's body (Bulkowski).","Bulkowski",True,"untestable",None,False,"Gap leg is structurally impossible in crypto (open == prior close); the old test used the ADAPTED form (second candle's high above the first high, H(i-1) > H(i-2)). Recorded as untestable, not as a proxy."),
  SP("The last day is another black candle that opens inside the second body and closes inside the first white body (Bulkowski).","Bulkowski",True,"in_main",None,True,"Already in the old test (C[i] < C[i-1] and C[i] > O[i-2]); the open-inside-second-body leg was not separately required by the old test — recorded, not changed.")],
 ["Gap of the second black body above the prior body (Bulkowski) — structurally impossible in crypto; the old test used the adapted high-above-high leg."],
 "Old test met: shape in ADAPTED form (LONG bullish + small bearish with high above first high + bearish close inside first body) + 5-bar UP trend; gap leg adapted. No volume, no location, no 10-bar/magnitude, no confirmation.",
 True,
 "Checklist: uptrend + tall white candle + small black candle gapped above the first body (stocks) + larger black candle opening inside the second body and closing inside the first body — Bulkowski (gap leg untestable in crypto).")

# ---------------- A13 Tower Bottom, BULL ----------------
pat("A13","Tower Bottom","BULL","up",
 "A multi-candle bottom after a decline: a tall black candle, a cluster of small bodies stalling near the low, then a tall white candle that rebuilds most of the first candle's drop.",
 NIS + " (Japanese Candlestick Charting Techniques (1991); also Beyond Candlesticks (1994)); Morris, Candlestick Charting Explained (1992) ('Tower Tops and Tower Bottoms are made of many long days which slowly change color and indicate a possible reversal'). No Bulkowski pattern page for towers was found in sources checked.",
 [L1(True,True,"Nison","Nison/Morris place the tower bottom after a decline. Old test had the 5-bar DOWN part only; the 10-bar window and magnitude legs are new."),
  L2c(False,"Nison","No textbook condition found in sources checked stating a volume requirement for the tower bottom specifically."),
  L3c(True,False,"Nison","No textbook location condition found in sources checked stating an 'at support' gate for the tower bottom specifically (secondary summaries say it is strongest at the end of a clear trend into a level, but that is not a Nison/Morris rule). L3 is NOT applied."),
  L4c(True,False,"Nison","No textbook condition found in sources checked for a further confirmation candle after completion: the final tall white candle IS the reversal leg. L4 does not apply."),
  SP("The middle small bodies cluster near the low (old test: their closes lie within 0.3x the first candle's range of each other); the final candle is LONG and bullish.","Nison",True,"in_main",None,True,"Clustering already in the old test; the number of middle candles is not fixed by the textbook (often three, but 'several' / 'a cluster' — no exact count stated)."),
  SP("The final white candle rebuilds a large part of the drop — it closes back near the first black candle's open (Nison/Morris summaries).","Nison",True,"untestable",None,False,"No numeric threshold for 'near the first open' / 'a large part' is stated in sources checked; the old test required only LONG(i) bullish, with no retracement test. Recorded as untestable as stated, not proxied.")],
 ["How far the final white candle must retrace the first black candle ('closes near the first open' / 'rebuilds a large part') — no numeric threshold stated in sources checked.","The exact number of middle (stall) candles — textbook says 'several' / 'a cluster', no exact count stated."],
 "Old test met: shape (LONG bearish + three SMALL bodies with closes within 0.3x first range + LONG bullish) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no further confirmation (final candle is the reversal leg); retracement of the first candle not tested.",
 True,
 "Checklist: decline + tall black candle + small bodies stalled near the low + tall white candle closing near the first candle's open — Nison/Morris (no Bulkowski page found; retracement threshold unstated).")

# ---------------- A14 Tower Top, BEAR ----------------
pat("A14","Tower Top","BEAR","down",
 "A multi-candle top after an advance: a tall white candle, a cluster of small bodies stalling near the high, then a tall black candle that erases most of the first candle's rise.",
 NIS + " (Japanese Candlestick Charting Techniques (1991); also Beyond Candlesticks (1994)); Morris, Candlestick Charting Explained (1992). No Bulkowski pattern page for towers was found in sources checked.",
 [L1(False,True,"Nison","Nison/Morris place the tower top after an advance. Old test had the 5-bar UP part only; the 10-bar window and magnitude legs are new."),
  L2c(False,"Nison","No textbook condition found in sources checked stating a volume requirement for the tower top specifically."),
  L3c(False,False,"Nison","No textbook location condition found in sources checked stating an 'at resistance' gate for the tower top specifically. L3 is NOT applied."),
  L4c(False,False,"Nison","No textbook condition found in sources checked for a further confirmation candle after completion: the final tall black candle IS the reversal leg. L4 does not apply."),
  SP("The middle small bodies cluster near the high (old test: their closes lie within 0.3x the first candle's range of each other); the final candle is LONG and bearish.","Nison",True,"in_main",None,True,"Clustering already in the old test; the number of middle candles is not fixed by the textbook (often three, but 'several' / 'a cluster' — no exact count stated)."),
  SP("The final black candle erases most of the first candle's rise — it closes back near the first white candle's open (Nison/Morris summaries).","Nison",True,"untestable",None,False,"No numeric threshold for 'near the first open' / 'most of the rise' is stated in sources checked; the old test required only LONG(i) bearish, with no retracement test. Recorded as untestable as stated, not proxied.")],
 ["How far the final black candle must retrace the first white candle ('closes near the first open' / 'erases most of the rise') — no numeric threshold stated in sources checked.","The exact number of middle (stall) candles — textbook says 'several' / 'a cluster', no exact count stated."],
 "Old test met: shape (LONG bullish + three SMALL bodies with closes within 0.3x first range + LONG bearish) + 5-bar UP trend. No volume, no location, no 10-bar/magnitude, no further confirmation (final candle is the reversal leg); retracement of the first candle not tested.",
 True,
 "Checklist: advance + tall white candle + small bodies stalled near the high + tall black candle closing near the first candle's open — Nison/Morris (no Bulkowski page found; retracement threshold unstated).")

# ---------------- A15 Advance Block, BEAR ----------------
pat("A15","Advance Block","BEAR","down",
 "Three rising white candles in an uptrend whose advance weakens: each opens inside the previous body, bodies shrink and/or upper shadows lengthen on the last two — buyers still push higher but keep less of each push.",
 BULK + " (Advance Block page: supposed bearish reversal, tested as a bullish continuation 64% of the time); " + NIS + " (variation of three white soldiers; Nison (1991, p.144) suggests it as a signal to close long positions).",
 [L1(False,True,"Bulkowski","Bulkowski's identification guidelines require an upward price trend. Old test had the 5-bar UP part only; the 10-bar window and magnitude legs are new."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for the advance block specifically."),
  L3c(False,False,"Bulkowski","No textbook location condition found in sources checked stating an 'at resistance' gate for the advance block specifically. L3 is NOT applied."),
  L4c(False,False,"Bulkowski","No textbook condition found in sources checked for a further confirmation candle after completion: Nison's stated use is as a signal to close long positions, not as an entry awaiting a next-candle confirmation. L4 does not apply."),
  SP("Each candle opens within the body of the previous candle; the height of the shadows grows taller on the last two candles (Bulkowski).","Bulkowski",True,"in_main",None,False,"The open-inside-prior-body leg was NOT in the old test. Note: in crypto this leg is vacuous (open == prior close, which always lies inside the prior body)."),
  SP("Bodies shrink and/or upper shadows lengthen (TA-Lib: 'progressively smaller bodies and/or lengthening upper shadows'; Bulkowski's configuration stresses the growing shadows). The old test required BOTH: strictly decreasing bodies AND each upper shadow >= 0.5x body.","Bulkowski",True,"in_main",None,True,"Old test is stricter than the textbook 'and/or' — recorded as a disagreement, not changed. The shrinking-bodies leg was already in the old test; the shadow leg was already in the old test in the form U >= 0.5x B."),
  SP("For advance blocks that signal a reversal, look for them in an upward retracement of a downward price trend; select tall candles (Bulkowski trading tidbits, pp.101-103).","Bulkowski",False,"in_main",None,False,"Trading tidbits, not gating conditions — recorded, not applied as checklist items. Note the retracement-in-downtrend tidbit sits uneasily with the uptrend identification rule; recorded as stated.")],
 [],
 "Old test met: shape (three bullish, each body >= 0.5x range, strictly decreasing bodies, each upper shadow >= 0.5x body) + 5-bar UP trend. Open-inside-prior-body leg NOT in the old test. No volume, no location, no 10-bar/magnitude, no confirmation.",
 True,
 "Checklist: uptrend + three white candles each opening inside the previous body + bodies shrinking and/or upper shadows lengthening on the last two — Bulkowski/Nison.")

# ---------------- A16 Deliberation (Stalled), BEAR ----------------
pat("A16","Deliberation (Stalled)","BEAR","down",
 "Three white candles in an uptrend: the first two tall-bodied, the third a small body opening near the second day's close, each opening and closing higher than the last — the rally continues but the third candle barely advances.",
 BULK + " (Deliberation page: supposed bearish reversal, tested as a bullish continuation 77% of the time; 'requirements on body height, but none on the upper shadow like the advance block'); " + NIS + " (stalled pattern).",
 [L1(False,True,"Bulkowski","Bulkowski's identification guidelines require an upward price trend. Old test had the 5-bar UP part only; the 10-bar window and magnitude legs are new."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for the deliberation specifically."),
  L3c(False,False,"Bulkowski","No textbook location gate found in sources checked. Bulkowski's tidbits are performance clues only (within a third of the yearly low perform best; within a third of the yearly high act as continuations most often) — recorded as SPECIFIC, not applied as L3."),
  L4c(False,False,"Bulkowski","No textbook condition found in sources checked for a further confirmation candle after completion: the small third candle IS the stall signal. L4 does not apply."),
  SP("The first two candles are tall-bodied; the third has a small body that opens near the second day's close; each candle opens and closes higher than the previous one (Bulkowski).","Bulkowski",True,"in_main",None,False,"The 'each opens and closes higher' leg was NOT in the old test (old test required LONG, LONG, SMALL bullish with a long upper shadow, but not the staircase of opens/closes). The 'opens near the second close' leg was also NOT in the old test — in crypto it is vacuous (open == prior close exactly)."),
  SP("Deliberation candles within a third of the yearly low perform best; select tall candles; deliberations within a third of the yearly high act as continuations most often (Bulkowski trading tidbits, pp.195-198).","Bulkowski",False,"in_main",None,False,"Performance tidbits, not gating conditions — recorded, not applied as checklist items.")],
 [],
 "Old test met: shape (two LONG bullish + SMALL bullish third with upper shadow >= body) + 5-bar UP trend. The 'each opens and closes higher' staircase and the 'third opens near second close' legs were NOT in the old test. No volume, no location, no 10-bar/magnitude, no confirmation.",
 True,
 "Checklist: uptrend + two tall white candles + third small-bodied white candle opening near the second day's close, each opening and closing higher — Bulkowski/Nison.")

# ---------------- A17 Bearish Separating Lines, CONT-BEAR ----------------
pat("A17","Bearish Separating Lines","CONT-BEAR","down",
 "Two candles in a downtrend: a tall white candle followed by a tall black candle sharing the same opening price — a counter-trend bounce immediately rejected, and the downtrend resumes.",
 BULK + " (Bearish Separating Lines page: bearish continuation 63% of the time; frequency rank 82 — rare).",
 [L1(True,True,"Bulkowski","Bulkowski's identification guidelines require a downward price trend. Old test had the 5-bar DOWN part only; the 10-bar window and magnitude legs are new."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for bearish separating lines specifically."),
  L3c(True,False,"Bulkowski","Location does NOT apply (continuation pattern) per the coordinator brief."),
  L4c(False,False,"Bulkowski","No textbook condition found in sources checked for a further confirmation candle after completion: the second candle closing lower is itself the resumption. L4 does not apply."),
  SP("The two candles share a common opening price (Bulkowski; the bullish version's guidelines state the same leg explicitly).","Bulkowski",True,"untestable",None,False,"Same-open leg is vacuous in crypto (open == prior close by construction); the old test dropped it entirely, and its strict version (first candle a DOJI) was reported separately in the definitions. Recorded as untestable, not re-proxied."),
  SP("The first candle is a tall white candle in the downtrend; the second is a tall black candle (Bulkowski).","Bulkowski",True,"in_main",None,False,"The old test required only the colours and C[i] < O[i-1]; the 'tall' (LONG) requirement for both candles was NOT in the old test.")],
 ["Common opening price of the two candles (Bulkowski) — vacuous in crypto (open equals prior close by construction); the only testable form is the strict version (first candle a doji)."],
 "Old test met: shape in ADAPTED form (bullish then bearish, second close below first open) + 5-bar DOWN trend; same-open leg dropped (strict version = first candle DOJI, reported separately). No volume, no location, no 10-bar/magnitude, no confirmation; 'tall' requirement for both candles not applied.",
 True,
 "Checklist: downtrend + tall white candle + tall black candle sharing the same opening price — Bulkowski (same-open leg vacuous in crypto).")

# ---------------- A18 Stick Sandwich, BULL ----------------
pat("A18","Stick Sandwich","BULL","up",
 "Three candles after a decline: a black candle, a white candle, then a second black candle closing at or near the first black candle's close — sellers push twice to the same floor and fail to break it.",
 BULK + " (Stick Sandwich page: supposed bullish reversal, tested as a bearish continuation 62% of the time); " + NIS + ".",
 [L1(True,True,"Bulkowski","Bulkowski's identification guidelines require a downward price trend. Old test had the 5-bar DOWN part only; the 10-bar window and magnitude legs are new."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for the stick sandwich specifically."),
  L3c(True,False,"Bulkowski","No textbook location gate found in sources checked stating an 'at support' condition for the stick sandwich specifically; the matching closes ARE the level (see SPECIFIC). L3 as a separate 20-bar-low proxy is NOT applied."),
  L4c(True,True,"Bulkowski","Bulkowski's general breakout definition: confirmation is a close above the top of the pattern. No pattern-specific confirmation rule is stated on the Stick Sandwich page in sources checked; secondary summaries put the confirmation as the next bar closing above the middle bar's high, which is not a Nison/Bulkowski rule."),
  SP("The first candle is black in a falling trend; the second is white and trades above the close of the prior day; the last candle is black and closes at or near the close of the first day (Bulkowski).","Bulkowski",True,"in_main",None,True,"Already in the old test (bearish, bullish, bearish with |C[i]-C[i-2]| <= 0.1x B(i-2))."),
  SP("Buy the stick sandwich as part of a downward retrace in an upward price trend (Bulkowski trading tidbit, p.716).","Bulkowski",False,"in_main",None,False,"Trading tidbit, not a gating condition — and it sits uneasily with the downward-trend identification rule; recorded as stated, not applied.")],
 [],
 "Old test met: shape (black, white, black with matching first/third closes) + 5-bar DOWN trend. No volume, no location, no 10-bar/magnitude, no confirmation.",
 True,
 "Checklist: downtrend + black candle + white candle trading above the first close + second black candle closing at/near the first candle's close — Bulkowski/Nison.")

# ---------------- A19 Rising Window, CONT-BULL ----------------
pat("A19","Rising Window","CONT-BULL","up",
 "A price gap in an uptrend: yesterday's high sits below today's low, leaving an empty window on the chart; candle colour does not matter. The window is read as a bullish continuation and as support.",
 BULK + " (Rising Window page: bullish continuation 75% of the time; 'a fancy name for a price gap in an upward price trend... yesterday's high is below today's low'); " + NIS + " (the Japanese called the gap a window).",
 [L1(False,True,"Bulkowski","Bulkowski's identification guidelines require an upward price trend. Old test had the 5-bar UP part only; the 10-bar window and magnitude legs are new."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for the rising window specifically."),
  L3c(True,False,"Bulkowski","Location does NOT apply (continuation pattern) per the coordinator brief. The window-as-support idea is recorded as a SPECIFIC entry instead (a later retest condition, not a pattern-location gate)."),
  L4c(True,False,"Bulkowski","No textbook condition found in sources checked for a next-candle confirmation of a window: the textbook condition is that the window REMAINS OPEN (not closed by a later close through it), which is a later-retest test, not an i+1 close. L4 does not apply."),
  SP("Strict gap: yesterday's high is below today's low, leaving a hole on the chart (Bulkowski). Candle colour is not important.","Bulkowski",True,"untestable","Adapted proxy already in the old test: C[i-1] > O[i-1] and LONG(i) bullish with C[i] > H[i-1] (close extends beyond the prior high). The proxy keeps the 'strong move in the trend direction' content but is NOT a gap.",False,"The pattern as tested is an ADAPTED PROXY, not the textbook pattern — recorded in the definitions and here."),
  SP("The gap type must be determined (breakaway / continuation / exhaustion / common-area gap) — Bulkowski's Rising Window example distinguishes them.","Bulkowski",True,"untestable",None,False,"Gap-type classification needs congestion context and has no OHLCV-only rule stated in sources checked. Recorded as untestable, not proxied."),
  SP("The window acts as support: as long as it stays open the side that created it controls the market; price returning to the window should stop there. Bulkowski found support inside the gap only 20% of the time in a bull market and 16% in a bear market.","Bulkowski",True,"separate",None,False,"A post-pattern retest condition, not a gate at completion; tested in the closing chapter, not in the main with/without test.")],
 ["Strict gap: yesterday's high below today's low (Bulkowski) — structurally impossible in 24/7 crypto; the pattern as tested is an adapted proxy.","Gap type (breakaway / continuation / exhaustion / common) — needs congestion context, no OHLCV-only rule stated in sources checked."],
 "Old test met: ADAPTED PROXY shape only (bullish candle + LONG bullish close above prior high) + 5-bar UP trend. The strict gap was never tested (structural zero). No volume, no location, no 10-bar/magnitude, no confirmation; gap type and window-as-support retest not tested.",
 True,
 "Checklist: uptrend + true gap — yesterday's high below today's low, colour irrelevant — Bulkowski (strict gap impossible in 24/7 crypto; tested form is an adapted proxy).")

# ---------------- A20 Falling Window, CONT-BEAR ----------------
pat("A20","Falling Window","CONT-BEAR","down",
 "A price gap in a downtrend: yesterday's low sits above today's high, leaving an empty window on the chart; candle colour does not matter. The window is read as a bearish continuation and as resistance.",
 BULK + " (Falling Window: bearish continuation 67% of the time, as reported in Bulkowski's Investment Candles study; the low of the first candle remains above the high of the next bar); " + NIS + " (the Japanese called the gap a window).",
 [L1(True,True,"Bulkowski","Bulkowski's identification guidelines require a downward price trend. Old test had the 5-bar DOWN part only; the 10-bar window and magnitude legs are new."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for the falling window specifically."),
  L3c(True,False,"Bulkowski","Location does NOT apply (continuation pattern) per the coordinator brief. The window-as-resistance idea is recorded as a SPECIFIC entry instead (a later retest condition, not a pattern-location gate)."),
  L4c(False,False,"Bulkowski","No textbook condition found in sources checked for a next-candle confirmation of a window: the textbook condition is that the window REMAINS OPEN (not closed by a later close through it), which is a later-retest test, not an i+1 close. L4 does not apply."),
  SP("Strict gap: the low of the first candle remains above the high of the next bar, leaving a hole on the chart (Bulkowski). Candle colour is not important.","Bulkowski",True,"untestable","Adapted proxy already in the old test: C[i-1] < O[i-1] and LONG(i) bearish with C[i] < L[i-1] (close extends below the prior low). The proxy keeps the 'strong move in the trend direction' content but is NOT a gap.",False,"The pattern as tested is an ADAPTED PROXY, not the textbook pattern — recorded in the definitions and here."),
  SP("The gap type must be determined (breakaway / continuation / exhaustion / common-area gap) — Bulkowski's window discussion distinguishes them.","Bulkowski",True,"untestable",None,False,"Gap-type classification needs congestion context and has no OHLCV-only rule stated in sources checked. Recorded as untestable, not proxied."),
  SP("The window acts as resistance: as long as it stays open the side that created it controls the market; price returning to the window should stop there. Bulkowski found resistance inside the gap only 25% of the time in a bull market and 33% in a bear market.","Bulkowski",True,"separate",None,False,"A post-pattern retest condition, not a gate at completion; tested in the closing chapter, not in the main with/without test.")],
 ["Strict gap: first candle's low above the next bar's high (Bulkowski) — structurally impossible in 24/7 crypto; the pattern as tested is an adapted proxy.","Gap type (breakaway / continuation / exhaustion / common) — needs congestion context, no OHLCV-only rule stated in sources checked."],
 "Old test met: ADAPTED PROXY shape only (bearish candle + LONG bearish close below prior low) + 5-bar DOWN trend. The strict gap was never tested (structural zero). No volume, no location, no 10-bar/magnitude, no confirmation; gap type and window-as-resistance retest not tested.",
 True,
 "Checklist: downtrend + true gap — first candle's low above the next bar's high, colour irrelevant — Bulkowski (strict gap impossible in 24/7 crypto; tested form is an adapted proxy).")

# ---------------- A21 Bullish Doji Star, BULL ----------------
pat("A21","Bullish Doji Star","BULL","up",
 "Two candles after a decline: a long black candle followed by a doji whose body gaps below the first body — the selloff stalls at the low.",
 BULK + " (Bullish Doji Star page: supposed bullish reversal, tested as a bearish continuation 64% of the time — a source-vs-test disagreement recorded, not resolved); " + NIS + " (doji star: a doji which gaps from a long candle; 'an important reversal pattern with confirmation during the next session').",
 [L1(True,True,"Bulkowski","Bulkowski's identification guidelines require a downward price trend (the pattern sits near the bottom of the pattern, so a small downward move signals continuation). Old test had the 5-bar DOWN part only; the 10-bar window and magnitude legs are new."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for the bullish doji star specifically."),
  L3c(True,False,"Bulkowski","No textbook location condition found in sources checked stating an 'at support' gate for the bullish doji star specifically. L3 is NOT applied."),
  L4c(True,True,"Nison","Nison (as summarised in the INO/Nison candlestick-formations sheet): the doji star is 'an important reversal pattern with confirmation during the next session'. The coordinator L4 proxy (i+1 closes above C[i]) is the operational form of that confirmation."),
  SP("The doji's real body gaps below the first (long black) candle's real body; shadows may overlap — the gap is between bodies, not wicks (Bulkowski/Nison).","Bulkowski",True,"untestable",None,False,"Gap leg is structurally impossible in crypto (open == prior close); the old test used the ADAPTED form (doji extends below the prior low, L(i) < L(i-1)). Recorded as untestable, not as a proxy."),
  SP("The doji extends below the prior low (old test adapted leg: L(i) < L(i-1)).","Bulkowski",True,"in_main",None,True,"Already in the old test — this is the adapted replacement for the gap leg, not the textbook leg itself.")],
 ["Doji body gaps below the prior body (Bulkowski/Nison) — structurally impossible in crypto; the old test used the adapted below-prior-low leg."],
 "Old test met: shape in ADAPTED form (LONG bearish + DOJI extending below prior low) + 5-bar DOWN trend; gap leg adapted. No volume, no location, no 10-bar/magnitude, no confirmation.",
 True,
 "Checklist: downtrend + long black candle + doji gapped below its body (stocks) + confirmation in the next session — Bulkowski/Nison (gap leg untestable in crypto).")

# ---------------- A22 Thrusting Pattern, CONT-BEAR ----------------
pat("A22","Thrusting Pattern","CONT-BEAR","down",
 "Two candles in a downtrend: a long black candle, then a white candle opening below the prior low and closing inside the black body but below its midpoint — a bounce that dies in the lower half of the prior body.",
 BULK + " (Thrusting page: supposed bearish continuation, tested as a bullish reversal 57% of the time — a source-vs-test disagreement recorded, not resolved); " + NIS + " (thrusting is the strongest of the on-neck / in-neck / thrusting family, but still does not close above the middle of the prior black body).",
 [L1(True,True,"Bulkowski","Bulkowski's identification guidelines require a downward price trend. Old test had the 5-bar DOWN part only; the 10-bar window and magnitude legs are new."),
  L2c(False,"Bulkowski","No textbook condition found in sources checked stating a volume requirement for the thrusting pattern specifically."),
  L3c(True,False,"Bulkowski","Location does NOT apply (continuation pattern) per the coordinator brief."),
  L4c(False,True,"Bulkowski","Bulkowski's general breakout definition: confirmation is a close below the bottom of the pattern. No pattern-specific confirmation rule is stated on the Thrusting page in sources checked; secondary summaries put the entry on a later close below the second candle's low, which is not a Nison/Bulkowski rule."),
  SP("The white candle opens below the prior low (gap-open leg) and closes near but below the midpoint of the black candle's body (Bulkowski).","Bulkowski",True,"untestable",None,False,"Gap-open leg is structurally impossible in crypto (open == prior close, which sits above the prior low); the old test dropped it entirely. Recorded as untestable, not as a proxy."),
  SP("The white candle closes inside the black body but below its midpoint (old test: C[i-1] < C[i] < midpoint of the first body). If it closed above the midpoint it would be a piercing pattern, not thrusting.","Nison",True,"in_main",None,True,"Already in the old test."),
  SP("Nison qualifier: the thrusting pattern is bullish if it occurs in a rising market, or if it occurs twice within several days of each other (reported in TrendSpider/Chartegy summaries of Nison).","Nison",False,"in_main",None,False,"A context qualifier that contradicts the CONT-BEAR classification as tested; recorded as a disagreement, not applied as a gate and not part of the tested definition.")],
 ["White candle opens below the prior low (Bulkowski/Nison gap-open leg) — structurally impossible in crypto; the old test dropped it."],
 "Old test met: shape (LONG bearish + bullish close inside first body below its midpoint) + 5-bar DOWN trend; gap-open leg dropped. No volume, no location, no 10-bar/magnitude, no confirmation.",
 True,
 "Checklist: downtrend + long black candle + white candle opening below the prior low and closing inside the body below its midpoint — Bulkowski/Nison (gap-open leg untestable in crypto).")

out = {"group": "A", "patterns": P}
dest = pathlib.Path.home() / "workspace/goals/sellable-crypto-trading-book/hidden_files/v2-conditions/a-patterns.json"
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_text(json.dumps(out, indent=2, ensure_ascii=False))
print("wrote", dest, "patterns:", len(P))
# validation: ids, fields, condition counts
import collections
for p in P:
    assert set(p) == {"id","name","class","direction","description","description_source","conditions","untestable_conditions","old_test_met","has_textbook_checklist","checklist_summary"}, p["id"]
    for c in p["conditions"]:
        assert set(c) == {"layer","condition","set_by","applies","testable","proxy","already_in_old_test","notes"}, (p["id"], c)
print("ids:", [p["id"] for p in P])
print("checklist true:", sum(1 for p in P if p["has_textbook_checklist"]), "false:", sum(1 for p in P if not p["has_textbook_checklist"]))
print("L2 applies anywhere:", any(c["layer"]=="L2" and c["applies"] for p in P for c in p["conditions"]))
print("L3 applies:", [p["id"] for p in P if any(c["layer"]=="L3" and c["applies"] for c in p["conditions"])])
print("L1 applies:", [p["id"] for p in P if any(c["layer"]=="L1" and c["applies"] for c in p["conditions"])])
print("SPECIFIC applies & not in old test:", [(p["id"], c["condition"][:60]) for p in P for c in p["conditions"] if c["layer"]=="SPECIFIC" and c["applies"] and not c["already_in_old_test"]])
print("untestable patterns:", [(p["id"], len(p["untestable_conditions"])) for p in P if p["untestable_conditions"]])
