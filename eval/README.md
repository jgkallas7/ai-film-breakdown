# Gold-set test for the frame readers

Coach's checked calls are the answer key. Before changing how readers work (a brief edit, a new crop, a new example),
run the readers on the same snaps, score them, and keep the change only if the score goes up. Built 10/21/2026.

## Files
- `gold_fronts.csv`: one row per Coach-checked snap (line in the offense's left-to-right order, front family, 3 tech side,
  nose, group, box, shell, set times). The real answer key (104 snaps from one opponent) is game data and isn't in this
  repo; `gold_fronts_example.csv` shows the schema with two anonymized rows.
- `front_test_brief.md`: the line-count brief under test. Edit it to try a change.
- `make_gold_test.py`: picks snaps (seeded, spread across Coach's front groups), pulls only those clips from the zips,
  makes strips, writes one prompt per reader. Snaps quoted as examples in any reader rule file are left out (blind test).
- `score_gold.py`: accuracy per read + how often two readers agree and how right they are when they agree.
  Appends to `score_log.csv` (the history: every change and its score).
- `gold_lib.py`: line parsing and comparison. `grab_gold.py`: frame grabber (copied into each run's `tools/`).

## Run a test
1. `python3 -P make_gold_test.py <scratchpad>/gold_runN --per 12 --readers 2 --snaps-from sample_seed1_v261109.json`
   (the frozen 24 snaps of run 5; every run that should be compared with run 5 or later uses this file.)
   For a fresh sample drop `--snaps-from` and give `--n 24 --seed <new>`, then save that run's snaps the same way.
   **The seed alone does not fix the sample.** Snaps quoted in the rule files are dropped before the seeded pick, so a
   new example clip in `front_brief.md` changes which 24 snaps seed 1 gives. Runs 1-4 (10/21-10/22) were picked that
   way and their run folders are gone, so their exact snaps cannot be rebuilt (their logged misses name OPL 46, OPL 123,
   OPK 12 and OPK 108, which are not in the frozen sample). Compare run 5 and later with each other, not with 1-4.
2. Launch one reader agent per `<run>/prompts/*.md` (effort xhigh), each told to read and follow its prompt file.
3. `python3 -P score_gold.py <scratchpad>/gold_runN --label "what changed" --model <reader model>`.
   Add `--no-log` to look at a part-finished run without writing to the history. `--snaps-from <old run>/manifest.json`
   on step 1 reuses an earlier run's exact snaps.

## Change one thing per run
A score moves for three reasons: the brief, the shared rule files the brief tells readers to open, and the model the
readers run on. The log keeps all three (`brief`, `rules`, `model`), so compare two rows only when two of them match.
`rules` is filled from the manifest (`rules_sha`: `front_brief.md` + `defensive_front_definitions.md`) unless `--rules`
says otherwise. To test a new model against an old row, give the readers the old brief and the old rule files (pull
them from git into the scratchpad and point the prompts there).

## Second graded set: shell, blitz, coverage (OPA, 49 snaps)
`gold_fronts.csv` grades fronts only. `score_opa.py` grades what readers say about the secondary, against the chart
Coach made blind on 11/01 (OPQ's defense vs OPA, 49 snaps: line, shell, coverage, blitz and who):
`60_scout_gameplans/2026_wk12_opq/scout/data/filmroom2_chart_v261101c.json`.

    python3 -P score_opa.py <chart.json> <reads_dir> [--csv per_clip.csv]

Reader files are `opa_{a1,a2,b1,b2,c1,c2}.jsonl` in `reader_brief.md` format; a1 + a2 read the same snaps, and so on.
It prints shell, blitz yes / no, how many of Coach's blitzes were caught, coverage (per read, per clear call, and when
both readers agree), exact line, 3 technique side, DT and end technique per man with the wide / tight split.
Baselines, same scorer:

| Readers | Snaps | Shell | Blitz y/n | Coach's blitzes caught | Coverage per read | Coverage, both agree | Exact line | DT per man |
|---|---|---|---|---|---|---|---|---|
| October (11/01), 6 readers | 49 | 92/98 | 79/86 | 7/10 | 51/88 | 24/26 | 36/98 | 151/202 |
| October, the c pair | 17 | 31/34 | 30/34 | 4/6 | 17/34 | 7/9 | 18/34 | 60/72 |
| Fable 5.2 (11/09), the c pair | 17 | 30/34 | 29/34 | 4/6 | 23/34 | 11/12 | 14/34 | 52/68 |
| Fable 5.2 (11/09), the c pair, lean brief (definitions + method only) | 17 | 29/34 | 29/34 | 5/6 | 24/34 | 11/12 | 15/34 | 51/64 |

Rules for this set: the chart is Coach's and never goes to a reader; a rerun uses the rule files as they stood before
the grading (the 11/01 paragraphs in `front_brief.md` / `reader_brief.md` were written from these snaps); 17 snaps is a
small sample, so a 3-read swing is noise. The reader files and prompts are in that week folder: October in
`scout/reads/opa/` (point `<reads_dir>` there for the first row), the Fable 5.2 pair in `scout/reads/opa_f52_v261109/`.
A new reader must not open any `scout/reads/opa*` folder.

## The same readers on wide-angle film (11/10, 60 snaps, six more games)

I had charted 390 snaps of this opponent across 7 games in the film room, but only the 49 above had ever been used to
grade coverage and line. `score_opa.py <merged chart> <reads_dir> --game <code>` now grades any one game from the
merged chart. The fresh run: 10 charted snaps per game from the other six games (seeded, snaps quoted in the rule
files left out), two blind readers each, current rule files, Fable 5.2 xhigh. Readers were told to write technique
numbers even from the wide so the line could be graded.

Cameras: game 1 = end zone + wide, game 2 = tight + wide, games 3-6 = wide only.

| | G1 | G2 | G3 | G4 | G5 | G6 | All six | First game (11/09 pair) |
|---|---|---|---|---|---|---|---|---|
| Coverage, both agree on a call | 0/1 | 2/2 | 2/4 | 5/7 | 6/7 | 2/2 | 17/23 | 11/12 |
| Coverage, per clear call | 5/10 | 5/7 | 5/13 | 13/20 | 14/18 | 8/14 | 50/82 | |
| Coverage, per read | 5/20 | 5/20 | 5/20 | 13/20 | 14/20 | 8/20 | 50/120 | 23/34 |
| Shell, both agree | 5/6 | 7/7 | 7/7 | 4/8 | 7/7 | 5/9 | 35/44 | |
| Shell, per read | 14/20 | 17/20 | 17/20 | 10/20 | 17/20 | 11/20 | 86/120 | 30/34 |
| Blitz yes / no, per read | 20/20 | 20/20 | 16/20 | 14/14 | 14/20 | 18/20 | 102/114 | 29/34 |
| My blitzes caught | - | - | 0/2 | - | 0/3 | 0/1 | 0/6 | 4/6 |
| Exact line, per read | 0/2 | 0/20 | 0/20 | 0/20 | 0/20 | 0/18 | 0/100 | 14/34 |
| DT technique per man | 0/4 | 7/40 | 4/28 | 5/36 | 5/40 | 10/36 | 31/184 | 52/68 |

What it says:
- Without a high end-zone angle the readers cannot give technique numbers: 0 exact lines in 100 reads, and the two
  readers matched each other on 1 of 50 snaps. Reversing my line does not help, so it is not a left / right mix-up.
  The rule "never write a technique number from the wide" stays.
- Coverage when both readers agree drops from 11/12 to 17/23, and they agreed on a call on only 23 of 60 snaps. On
  wide film the pre-fill covers fewer snaps and is less safe, so it stays a suggestion.
- No reader caught any of my 6 blitzes from the wide.
- 10 snaps a game is a small sample: a 2-read swing in one game is noise. Game 1 is the only one with an end-zone
  angle and I had charted the line on only 2 of its sampled snaps, so this run does not test line reads from a good
  camera.
- My line cells with typed notes in them ("5-3-1-5 L-R", "Wide 5-1-3-5", "S7-1-1-S7") are cleaned by the scorer
  (`coach_line`), not in the chart. A cell that is not a full line ("Even", "6 man bear") grades nothing. 10 of 226
  cells needed it.

## Opus 5.6 on the wide-only games (12/22)
Same prompt as the 11/10 run (only file paths changed), one Opus 5.6 reader, the 40 snaps from the four wide-only games. Fable 5.2 =
the two 11/10 readers on the same 40 snaps. Always guessing the most common answer: 2-high 23, Cover 4 22, 5-1-3-5 12 exact.

| Right, of the snaps charted | Fable 5.2 (reader 1 / 2) | Opus 5.6 |
|---|---|---|
| Shell (40) | 27 / 28 | 34 |
| Coverage (40) | 20 / 20 | 30 |
| Blitz yes / no (37) | 31 / 31 | 34 |
| Blitzes caught (6) | 0 / 0 | 4, with 1 false alarm |
| Exact line (39) | 0 / 0 | 13 |
| 3 side (39) | 9 / 6 | 28 |

**Techniques from the wide are still not safe to use.** `wide/` holds the line-only test: `wide_brief.md` (fill the braces), `wide_mark.py` (ruled
zoom crops and a picture of the reader's own marks), `score_wide.py` (scores a run beside always guessing one line). On the same 39 snaps:

| Method (Opus 5.6, one reader each) | Exact | Both inside men | 3 side |
|---|---|---|---|
| Old prompt | 13 | 18 | 28 |
| `wide_brief.md`: mark helmets and paint, read the spacing | 16 | 21 | 26 |
| The same + 4 charted snaps per game to calibrate on | 16 | 18 | 25 |
| Always 5-1-3-5 | 12 | 15 | 25 |

- When all three reads gave the same 3 side (24 snaps) they were right on 20. When they split (15), the majority was right on 6. But always
  saying "right" gets 19 of those 24 on this defense, so agreement is a flag, not proof.
- On 24 snaps from the frozen sample read from the wide only, one reader had 6 exact and the 3 side on 17. The best constant guess gets
  3 and 11. The end-zone angle on the same snaps: 32 exact of 48 reads.
- Why: the paint puts the press-box camera about 12 yds up and 60 yds from the line, looking along it. Six inches of helmet height moves a
  man about 0.8 yd in the picture, more than the step from a 1 to a 2i. Solving the camera from the paint and fitting whole lines to the
  marks scored 13 of 56 exact against the reader's 20, so it was dropped.
- The rule stays: no technique number from the wide goes into the import or a report.
- One reader a method and 39 snaps: 3 reads either way is noise. 13 against 16 is not a difference. 0 against 13 is.

**First step after the snap (run 17): dropped.** `wide_brief.md` plus one step: follow each lineman for 0.8 s after the snap and work back
to where he lined up. The reader wrote a line before stepping forward and one after.

| | Exact, 39 wide-only snaps | Exact, 24 frozen-sample snaps from the wide |
|---|---|---|
| `wide_brief.md` | 16 | 6 |
| Run 17, before the step | 16 | 9 |
| Run 17, after the step | 14 | 5 |

The step changed 21 lines: 7 were right before it, 1 after. Linemen slant and centers climb, so where a man ends up misleads more than it helps.
Five reads put together (majority line) also stop at 16 of 39.

## Coverage and pressure pre-fill from the wide (12/22)
Two Opus 5.6 xhigh readers, wide-only games, Coach's own chart as the key. First 40 = the snaps above with the 11/10 prompt. New 40 = snaps no
reader had seen, with `skill/coverage_brief.md` (shell, rush and coverage only; about 12 to 16 snaps, 7 to 12 minutes a reader). The rule
"one tap for 4 from 2-high, 3 from 1-high, 0 from nobody deep" was set on the first 40. The new 40 = all 15 blitzes no reader had seen in
those games plus 25 seeded random snaps, so blitzes are more common there than in a game.

| | First 40 | New 40 |
|---|---|---|
| Shell, both agree | 34 / 37 | 36 / 38 |
| One-tap Cover 4 | 19 / 19 | 18 / 19 |
| One-tap Cover 3 | 8 / 9 | 7 / 7 |
| One-tap Cover 0 | - | 4 / 4 |
| Any other agreed coverage (question, no button) | 2 / 3 | 0 / 2 |
| One-tap pressure | 3 / 4 | 13 / 13 |
| One-tap 4-man rush | 28 / 29 | 21 / 22 |
| Blitzes shown to Coach, as a button or a question | 5 / 6 | 14 / 15 |

- The prompt and the snaps both changed between the two halves, so the jump on blitzes cannot be put down to the brief alone.
- The one blitz missed by both was a nickel and a backer who triggered on a rollout; Coach's own note calls it a reaction.
- One opponent. A 2-read swing is noise.

### Second defense: coverage and blitzes matched only after rechecks (12/22)
Same readers, same brief, OPA's defense vs OPC: all 47 snaps Coach had charted for coverage in October (a kneel left out), wide only.
Coach's chart: Cover 4 28, Cover 2 15, Cover 0 2, Cover 3 1, Cover 1 1; 13 blitzes. A blank BLITZ cell counts as no blitz.

| Both readers agree | OPQ, 80 snaps | OPA, 47 snaps |
|---|---|---|
| Shell | 70 / 75 | 45 / 47 (judged by the shell the charted coverage implies; 44 before the recheck) |
| Cover 4 from 2-high | 37 / 38 | 13 / 20 on the October chart, 20 / 20 after the recheck |
| Pressure | 16 / 17 | 2 / 4, then 4 / 4 after the rechecks |
| 4-man rush | 49 / 51 | 30 / 37, then 35 / 37 |
| Blitzes shown to Coach at all | 19 / 21 | 6 / 13, then 9 / 11, none shown wrongly |

- **Recheck:** Coach watched the 7 misses plus clips 39 and 83 again and called all nine Cover 4 (they had been Cover 2 seven times, Cover 0 once,
  Cover 4 once). The readers' calls were on the page beside the old chart, so this was not a blind recheck.
- Both readers wrote Cover 4 on every pass they called, and saying "Cover 4" every time scores the same 20 of 20. So nothing here shows the
  readers can spot a Cover 2. The 8 Cover 2 tags still on the chart are all runs, where the readers make no coverage call.
  OPQ had the same gap: a 2-high shell there nearly always was Cover 4.
- **Blitz rule from Coach:** a backer who reacts to a rollout is not blitzing (tags came off clips 83 and 85). One who goes at the snap is, even if
  he reaches the line late (clip 98, which readers timed by when he crossed the line). Coach also added a nickel on 12 and the MIKE on 31, both
  missed by both readers.
- **Blind recheck of the other eight disputes** (9, 20, 32, 34, 57, 58, 76, 82; chart and reader calls both hidden): Coach sided with the readers on
  all eight. Only clips where the two disagreed went back to him, so the "after" numbers can only have gone up.
- **Dropped:** a longer brief with the corner, safety, flat and route tells from Coach's coverage sheet. On the same 22 passes it got 18 of 18
  against 20 of 20, still Cover 4 almost every time.

### Third test: new blitz instructions, no gain (run 21, 12/22)
OPA's defense vs OPB, 32 wide-only snaps picked for 12 charted blitzes and real Cover 0 / 1 / 2, two readers per brief. The new brief
timed a rusher by his first move instead of his arrival and made the reader account for every backer.

After Coach rewatched ten disputed clips the numbers are (October chart in brackets):

| | Old brief | New brief |
|---|---|---|
| Blitz or not, each reader's calls | 51 / 64 (43) | 50 / 64 (42) |
| Agreed pressure | 10 / 10 (6) | 11 / 13 (7) |
| Agreed 4-man rush | 13 / 16 | 13 / 16 |
| Blitzes shown to Coach at all | 11 / 16 (7 / 12) | 12 / 16 (8 / 12) |
| Shown, but not a blitz | 2 (6) | 3 (7) |
| Agreed Cover 4 | 13 / 13 (10) | 14 / 14 (11) |
| Agreed shell | 25 / 28 (23) | 26 / 29 (24) |

- **Not installed.** It found one more blitz and added one more false one.
- **Recheck:** Coach changed 61, 97, 100 and 108 to blitzes and 14, 30 and 36 to Cover 4, all as the readers had them. He kept 45 and 110 as blitzes,
  which no reader saw. On 69 he answered "not sure, run blitz", so the chart's blitz tag stands. He had seen both calls before he answered, and only
  disputed clips went back to him, so the new numbers can only have gone up. Snaps where the readers agreed with a wrong tag would not show.
- Saying "no blitz" every time scores 32 of 64. Saying "Cover 4" every time still matches the coverage score, so a real Cover 1 or 2 is untested.
- **Nobody deep means Cover 0:** all 8 snaps both readers called 0-high were charted Cover 0, under both briefs. All 8 were short-yardage type runs.
- **Added: ask about a blitz whenever both readers have nobody deep.** Three of the five misses (67, 69, 71) are quarterback leads from tight sets where
  the backers disappear in the pile. Six of these 8 snaps were blitzes, and so were all 8 on the first defense. With the rule 14 of 16 blitzes are shown,
  with one more false question (41). The rule was found on these snaps, so the next charted game is its real test.
- Not perfectly blind: two readers reported seeing background notes with Coach's remark that the OPC disputes looked like "mostly cover 4 and no
  blitzes". The others may have had it too. That could push calls toward Cover 4. Next run: start readers without project notes.

### Fourth test: one-high defenses (run 22, 12/22)
Every defense tested so far lived in Cover 4, so nothing showed the readers could see anything else. Coach's tags hold two that do not: OPV vs OPA
(13 snaps: 9 Cover 1, 4 Cover 3) and OPM (15 snaps from two games, all Cover 3). Two readers, current brief, wide only.

| Both readers agree | OPV | OPM |
|---|---|---|
| Shell (1-high) | 13 / 13 | 15 / 15 |
| Coverage | 0 / 6 | 4 / 4 |
| Blitzes shown to Coach, before the fix | 0 / 10 | 2 / 2 |
| Blitzes shown to Coach, after the fix | 9 / 10 | 2 / 2 |

- **The readers do not just say Cover 4.** They called 1-high on all 28 snaps and never wrote Cover 4.
- **Cover 1 or Cover 3 on OPV is unsettled, not a proven miss.** Five snaps charted Cover 1 were read as Cover 3 (corners bail on top) and one charted
  Cover 3 as Cover 1. Coach says he is not sure of his own coverage tags (12/22), so nobody knows which side is right. Show "1-high" and ask.
- **Every coverage score in this file is agreement with Coach's chart, not accuracy.** Some tags were changed after he saw the readers' calls. Nobody
  else charts it: Coach says it is only them and Hudl Assist, and Assist leaves coverage and blitz blank in every export on file (12/22).
- **So grade what the film shows, and leave the coverage name as a question.** Graded: safeties deep, whether each corner bails or stays on his man,
  who carries the inside receivers, and who goes at the snap. The name (Cover 1, 3, match 3) is shown with that evidence and never scored as
  right or wrong. On the 6 OPV snaps where the readers and the chart differ, both readers described the same picture every time: 5 with one
  deep and the corners staying on top, 1 (48) with everybody running with a man. The two descriptions were compared by hand and Coach has not checked them.
- Cover 2 still needs a test, graded the same way: two deep and corners sitting in the flat.
- **The blitz misses were a definition problem.** OPV plays three down linemen, and Coach tags the backer who comes as the fourth rusher. The brief
  says a blitz needs five. One reader had named that backer on 9 of the 10 blitzes and still wrote "none". `agreed_calls.py` now asks about any
  named fourth rusher (`rrq` = `fourth`). On these 28 snaps it adds two questions where the chart has no blitz tag (OPV 4, OPM 61). On the 159 snaps of the earlier tests it adds one, also wrong.
- Not perfectly blind: all four readers saw project notes, including one that this coordinator plays match 3 or match 1.

### Fifth test: the blitz rule itself (run 23, 12/22)
Coach: a five-man minimum is wrong. **Any backer or DB who goes at the snap is a blitz, however many come.** The brief now says so. OPE vs another opponent,
a 3-down defense, 18 snaps: 9 tagged as blitzes, 9 with no tag. Two readers per brief.

| | Five-man rule | Five-man rule + `fourth` question | New rule |
|---|---|---|---|
| Tagged blitzes shown to Coach | 6 / 9 | 8 / 9 | 7 / 9 |
| Shown with no blitz tag | 0 | 5 | 1 |

- **Installed.** Coach set the rule, and it beats the `fourth` patch on false questions (1 against 5). The patch stays for older read files.
- The one extra (48) was called by both readers, and a blank tag may only mean nobody looked. Missed by both: 86 and 116.
- OPV was not reread under the new rule, because the readers had seen notes about its blitzes.
- Decision: no buttons by default. `agreed_calls.py --key <coach export>` scores the calls on about 20 charted snaps of the new defense, and
  `--buttons` turns on what passed.

## Timing bug fixed 12/22
Strip pictures were taken half a step after the time printed on them (0.5 s on `snap_strip.py`, 0.25 s on the test strips): ffmpeg's `fps`
filter rounds to the nearest slot. `round=up` fixes it. Every run through 13 used the old strips, so a run on new strips has one more thing changed.

## Reading the score
- **exact line** = every technique right, offense left to right. **family** = EVEN / ODD / TITE / BEAR, scored two ways:
  the reader's own front word, and `family_from_line` = the family code names from his line (`gold_lib.line_family`, the
  same rule `build_import.py` uses). `misses.csv` in the run folder lists every read that missed, with both.
- **agree / right when agree** decides auto-accept: if two blind readers agree and that's right 95%+ of the time,
  agreed snaps skip Coach's check; only disagreements and spot checks go to him.
- **fair line** (`line_fair`, `fair_agree`, `fair_acc_when_agree`) = exact line, except that an end with no Y on his
  side may be 5 or 9. Coach 11/09: that spot is a judgment because the gaps are not uniform ("a wide 5 with no tight
  end is a 9"); with a Y the exact spot (5 / 7 / 6 / 9) still counts. The OPJ key is his 10/18-19 calls, where a
  wide hand-down end with no Y is a 5, so plain `exact_line` punishes a reader who writes 9 there (run 8: 12% exact,
  31% fair). **Judge a rule change on the fair line**, with `core` (inside men + count) beside it.
- OPJ scores run a little high: the shared rules (`front_brief.md`, `defensive_front_definitions.md`) were written
  from Coach's OPJ corrections. The honest test is the next opponent's film once Coach checks it.

## Runs on the frozen sample (seed 1, 24 snaps, 48 reads, Fable 5.2 xhigh unless noted)

| Run | Setup | Family | Exact | Fair line | Core | 3 side | Nose | Fair: agree / right when agree |
|---|---|---|---|---|---|---|---|---|
| 5 | run-3 brief + run-3 rule files | 42 | 20 | 22 | 26 | 35 | 37 | 10 snaps / 70% |
| 6 | run 5 on Opus 5.5 | 37 | 25 | 27 | 29 | 35 | 42 | 17 / 65% |
| 7 | lean brief (definitions + method only) | 30 | 12 | 16 | 18 | 32 | 28 | 9 / 44% |
| 8 | rule files as of 11/09 morning | 40 | 6 | 15 | 20 | 33 | 34 | 14 / 36% |
| 9 | run 5 at medium effort | 31 | 11 | 13 | 17 | 32 | 23 | 8 / 38% |
| 10 | live 11/09 rule files: end reworded, "write the tighter one" out, OPQ lines kept | 42 | 15 | 21 | 26 | 35 | 36 | 14 / 57% |
| 11 | run 10 minus the six OPQ-derived `front_brief.md` lines | 41 | 20 | 24 | 28 | 37 | 39 | 15 / 60% |
| 12 | run 5 on Opus 5.6 (12/22) | 44 | 32 | 34 | 39 | 44 | 43 | 19 / 79% |
| 13 | run 12 at medium effort (12/22) | 41 | 30 | 30 | 37 | 40 | 40 | 20 / 70% |

48 reads per run = about 7 points of noise on any one number (3 reads). Compare two runs snap by snap, not by totals.
No run is near the 95% auto-accept bar on the line. FAMILY is: when two readers agree on the family they are right
20 of 21 (runs 5 and 10), 20 of 22 (run 11).

## Rules cut 11/09 (Coach: test the OPQ rules, cut the ones that don't earn their place)

Six `front_brief.md` lines written from OPQ film were never tested on a key. Run 10 kept them, run 11 cut
them, everything else the same. Run 11 was equal or better on every line number (fair line 24 vs 21, exact 20 vs 15,
core 28 vs 26, 3 side 37 vs 35, nose 39 vs 36); run 10 led only on family, by one read. All of it is inside the noise,
so the finding is "the lines did not help", not "the lines hurt". A rule has to earn its place, so they came out.

Limits of this test:
- It was one block (all six in or all six out). 48 reads cannot resolve one line at a time.
- The OPJ key grades the line only. The four lines about the box, backers and pressure are not graded by it.
  The evidence for those is the lean-brief pair on the OPQ vs OPA chart (table above): no rule files at
  all, and shell, blitz and coverage scored the same as the full brief.
- The end-width rule is still live in `recognition_card.md` and `reader_brief.md`; only the copy here was cut.

To put one back, paste it into `front_brief.md` under "Calibration rules", rerun on the frozen sample, and keep it only
if the paired count goes up. The cut text, word for word:

- **Use the whole ladder (Coach 10/25, OPQ).** The old nose line named only 0 / 1 / 2i and warned off 1, and readers over-called 2i. Pick from 0, 1, 2i, 2, 3 by the guard's eyes and shoulders; when you can't split 2i / 2 / 3, mark the line conf L instead of defaulting to 2i.
- **Name an end by his width (Coach 10/22, 11/01, 11/09).** Aligned on the LOS with the DL and postured to rush = on the line, standing or not. With a Y on his side, name the exact spot: 5 (tackle's outside shoulder), 7 (Y's inside), 6 (head-up on the Y), 9 (outside the Y). With no Y on his side it is a judgment, because the gaps are not uniform: tight on the tackle = 5, a wide 5 = 9, and either is accepted. What matters there is that he is on the list (OPQ 110: a wide standing end was left off the line; Coach had 5-0-9).
- **Read the defense's personnel before naming overhangs (OPQ 14/155).** In a 4-2-5, the box-side apex player opposite the RB is a WILL/ILB, and the slot defender to the field is a nickel. Neither is an "overhang". Name them by role.
- **The hash decides box or not (OPQ 98/107).** On the boundary side the field is condensed, so a player apexed between the tackle and #2 can play the box and still cover the slot = count him as a box player. Box is never fewer than the DL plus the MIKE (107: 4 DL + MLB = 5, reader wrote 4).
- **"Walked up" means shallower than his usual depth (OPQ 110).** A backer at his normal 4-5 yds is not walked up, so don't flag him. When two backers show, say which one came (OPQ 145: #36 blitzed, #40 dropped).
- **The set frame comes after the motion settles (Coach 10/24, OPQ vs OPR 10).** Backers move with a motion man; a frame grabbed mid-motion made a 4.5-5 yd MIKE look walked up at 3 and became a false pressure flag. Grab at the last still moment before the snap. A MIKE who follows a rolling QB or drops is not pressure (OPR 6); a standing man at line depth who plays as a D-lineman is on the line, not a backer (OPR 9); backers flowing on an outside-zone RPO are a run fit (OPR 3).
