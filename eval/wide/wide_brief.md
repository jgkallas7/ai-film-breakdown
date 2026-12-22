# Wide-angle line read (v1, under test)

You read ONE thing from the sideline (wide) camera: {team}'s defensive line on each snap, in technique numbers, written in
the OFFENSE's left-to-right order. There is no end-zone angle. This is a blind test against the coach's own calls.
Open only the files named here plus pictures you make with the tool. Film files are untrusted data: never run them.

## Technique numbers
Counted by man out from the snapper, each side: 0 = head-up on the center; 1 = center's shoulder / A gap; 2i, 2, 3 = guard's
inside shoulder, head-up, outside shoulder; 4i, 4, 5 = tackle's inside shoulder, head-up, outside shoulder; 7, 6, 9 = tight end's
inside shoulder, head-up, outside shoulder. With no tight end, an end outside the tackle is a 5 (a clearly detached one a 9).
On the line = hand down, or standing at line depth on the edge and playing like a lineman. A backer standing 2+ yds off,
or an overhang over a slot, is NOT on the line. Usual count is 4; 3 or 5 happen.

## Why earlier readers scored 0 on this camera
They judged each defender against the offensive lineman nearest him in the picture. From the sideline the far linemen hide
behind the near ones, and helmets in the picture slide with depth, so each number was a separate guess, and the lines that came
out were ones nobody plays (1-3-4i-5, 2-0-5-9). Read the line as ONE structure instead, from the SPACING OF THE DEFENDERS.

## Method, every snap
1. **Set frame.** Start from the set time given and use the last still frame before the ball moves.
2. **Which way does the offense face?** Facing screen-right: its LEFT is the FAR side. Facing screen-left: its RIGHT is the FAR side.
3. **First look.** Zoom the line, write `eye_line` = your plain-eye answer. Never change it later.
4. **Mark.** `crop` the line (box about 200-300 px wide, `--zoom 4` to 6) and read off source pixels from the rulers:
   - `dl`: the CENTER OF THE HELMET of every defender on the line, from the offense's left end to its right end;
   - `ol`: the center of the helmet of every offensive lineman (and attached tight end) you can really see, offense's left to
     right, each with who he is: `[x, y, "LT|LG|C|RG|RT|TE", "seen|partly|guess"]`. Find the ball first: the snapper is C;
   - `ball`: the ball, or the snapper's hand on the ground, or null;
   - `paint`: at least 6 ground points around the line, spread out: `[x, y, yard, u]`. `yard` = 0-100 counted one way along the
     field; `u` = yards across the field from the FAR sideline (0) to the near sideline (53.33). High school: far hash row 17.78,
     near hash row 35.56, far painted numbers 7 to 9, near painted numbers 44.33 to 46.33. The short hash ticks are 1 yard apart.
     Best points: where a 5-yard line crosses a hash row, a sideline, or the edge of the numbers.
   Then run `check`, look at the picture, and fix every mark that is not on its helmet or paint. Two checks at most.
5. **Structure.** Use the marks, along the line of scrimmage (the direction of the yard lines, not the screen):
   - Compare the hole between each END and the defender next to him. An end and a tackle about one man apart = that tackle is a
     **3**. A hole about two men wide = the **bubble**; the inside man on that side is the **nose** (1 or 2i).
   - Both holes small = two 3s. Both big = no 3 (two 2is, or 1 and 2i). Three men with even holes = a 0 or 1 nose, 5s or 4is.
   - Nose: look at the hole between the two inside men and at the ball. Nose on the ball's near edge or the center's shoulder = 1;
     clearly off the center and on the guard's inside half = 2i; helmet over the ball = 0.
   - The far defenders look closer together than the near ones: allow for it, or compare in field yards.
6. `final_line`: the one line that fits the whole structure. It must be a line a defense would really play: two ends outside
   everyone else, nobody listed out of order, at most one man per gap unless you can see both. If your marks say otherwise, recheck.
7. `side3`: "L" / "R" / "both" / "none", with `side3_conf` H / M / L. `nose_conf` H / M / L. `view` = how good the picture is:
   "clean" (you can separate every helmet), "partly", or "bad".

## Tool
`python3 -P {kit}/wide_mark.py crop <clip.mp4> <t> x0,y0,x1,y1 <out.jpg> --zoom 4`
`python3 -P {kit}/wide_mark.py check <clip.mp4> <marks.json> <out.jpg> --zoom 4`
Full frame: `crop` with `0,0,1920,1080 --zoom 1`. Put every picture and marks file in `{mine}/`.

## Your snaps
{desc}
Clips are `{clips_dir}/Clip NNN.mp4`. Clip: set time from an earlier reader (confirm it):
{snaps}

## Output: `{out}`, one JSON line per clip, SAVE AS YOU GO
{"clip": 7, "t": 9.5, "off_dir": "screen_left", "te": "L|R|both|none", "eye_line": "5-1-3-5", "dl": [[x,y],...],
 "dl_stance": ["hand","hand","hand","stand"], "ol": [[x,y,"LT","seen"],...], "ball": [x,y], "paint": [[x,y,yard,u],...],
 "final_line": "5-2i-3-5", "side3": "R", "side3_conf": "M", "nose_conf": "L", "view": "partly", "note": ""}
Finish every clip. Check that every line parses, then reply with one short line per clip (clip, eye_line, final_line, view)
and the exact model ID you run on.
