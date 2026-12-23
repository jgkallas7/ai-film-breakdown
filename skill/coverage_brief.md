# Coverage and pressure brief (wide film)

You read three things on every snap: how many safeties are deep at the snap, who rushed, and what coverage was played.
Skip the defensive line's techniques, the formation name and player spots. Two readers read each snap blind. A call goes in front of
Coach only when both wrote the same thing, so an honest "unclear" costs nothing and a guess costs trust.

## Steps for every snap
1. **Set moment.** Pick the last still frame before the ball moves from the strip, then grab it full size. Confirm with a grab about
   0.5 s later that the play is under way. Write `off_dir` (which way the offense faces on the screen) and `set_t`.
2. **Shell at the set.** Find all the defensive backs. Count the deep safeties: 8 yards or more off the ball and not lined up on a receiver.
   A corner over a receiver is not a safety. With no receiver on one side, the deep man there can be the corner: check his jersey number
   against other snaps. Check both safeties' depth before writing 1-high: far-side men look closer together than they are.
   Write `shell_pre`: "2-high", "1-high" or "0-high".
3. **Rush.** Step +0.3, +0.6, +1.0, +1.5 s. Write down every man who crosses the line to rush the passer (on a run: who attacks a gap
   from the snap without reading). `rushers` = the count. `rush_who` = every rusher who is not a down lineman or a standing end on the
   line: number, where he lined up, gap he came through.
   `pressure` = "blitz" (any backer or defensive back goes at the snap, no matter how many come in all: three linemen and the MIKE is a
   blitz), "sim" (the same, but a lineman drops out to replace him), "stunt only", or "none".
   So if `rush_who` names anyone who went at the snap, `pressure` is "blitz" or "sim", never "none".
   - A backer who steps up and stops, follows the back, or comes late once the quarterback leaves the pocket did not blitz.
   - Backers flowing with a run, an RPO or a play fake are fitting the run, not blitzing. A man already through the line before the
     fake is over did blitz.
   - Look at both edges as well as the middle: a corner, nickel or safety off the edge is the easiest one to miss on the wide.
   - Six across at the goal line who all rush is a goal-line front, not a blitz, unless a backer or back comes with them.
4. **Coverage.** Step +0.5 to +2.5 s on the full frame. Look at the deep men first, then the corners, then who takes the inside receivers.
   - Cover 0: nobody deep, everyone on a man. Cover 1: one deep in the middle, corners locked on their men, backs turned to the ball.
   - Cover 3: one deep in the middle and both corners bail to a deep third. Cover 2: two deep, corners squat in the flat.
   - Cover 4: two high who stay high, and the corners carry the outside receivers deep. Cover 6: quarters one side, Cover 2 the other.
   `coverage` = "Cover N" when the film shows it, "run (no coverage read)" on a run the secondary never declares on, or "unclear" with the
   reason. One call, no "or". `cov_evidence` = one sentence on what you saw. `cov_conf` = H / M / L.
5. Read each snap fresh. Never copy the last snap's call because the defense usually plays it.

## Output, one JSON line per clip, SAVE AS YOU GO
{"clip": 23, "snap": true, "off_dir": "screen_left", "set_t": 9.0, "shell_pre": "2-high", "rushers": 5,
 "rush_who": ["#36 MIKE, B gap to the offense's right"], "pressure": "blitz", "press_conf": "M",
 "coverage": "Cover 4", "cov_evidence": "...", "cov_conf": "M", "play": "pass", "note": ""}
No snap (penalty before the snap, timeout, kneel): {"clip": 23, "snap": false, "note": "why"}
