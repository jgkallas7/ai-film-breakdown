#!/usr/bin/env python3
"""Shell, coverage and pressure calls two blind readers agree on, as film-room suggestions for Coach to confirm.

Coach 11/09: pre-fill agreed coverage calls to confirm. Coach 12/21: add pressure, and do it from wide film.
Nothing here is a tag: the film room shows each one as a suggestion and saves it only on a tap. Nothing from this
file goes into the Hudl import or a report. The readers' instructions are in coverage_brief.md.

Per clip (only clips that exactly two readers read):
  rs   agreed pre-snap shell: '2' / '1' / '0'
  rc   one-tap coverage suggestion, ONLY the calls the readers have earned, each from the shell that goes with it:
         '4' from 2-high, '3' from 1-high, '0' with nobody deep
  rcq  any other coverage both wrote (e.g. 'Cover 6'): shown as a question with no button
  rr   one-tap rush suggestion: 'pressure' = both wrote blitz; '4' = both wrote none with 4 rushers
  rrq  only one reader saw a blitz or a sim, or either wrote a sim: a question with no button
  rn   2 = these calls come from two readers (the page then shows how often that has been right)
  rw   who came, in each reader's words (with rr = 'pressure' or rrq)

What earned them (Opus 5.6 readers, OPQ defense, wide-only film, Coach's own chart, 12/22):
                                            4         3        0       pressure one-tap   blitzes put in front of Coach
  first 40 snaps (used to pick the rule)   19 of 19  8 of 9   none    3 of 4             5 of 6 (2 as questions)
  next 40 snaps, not seen before           18 of 19  7 of 7   4 of 4  13 of 13           14 of 15 (1 as a question)
Any other agreed coverage was right 2 of 5. The second 40 held 15 blitzes on purpose, more than a normal game.
One opponent only: re-score against Coach's calls on each new one (eval/score_opa.py) before trusting it.

usage: python3 -I agreed_calls.py reads/x_a.jsonl reads/x_b.jsonl [more.jsonl ...] [--out agreed.json]
  One game at a time (clips are matched by number). The film-room builder merges the JSON into each snap:
  sn.update(agreed.get(str(clip), {}))
"""
import collections
import json
import re
import sys


def shell_of(d):
    v = d.get('shell_pre') or (d.get('def') or {}).get('shell') or d.get('shell')
    v = str(v or '').lower()
    m = re.match(r'\s*([0-3])\b', v)
    return m.group(1) if m else None


def cov_of(d):
    """A clear call only. 'other: 1-high (Cover 3 or Cover 1)' and 'unclear (possible Cover 4)' are not calls."""
    v = d.get('coverage') or (d.get('def') or {}).get('coverage')
    m = re.fullmatch(r'\s*cover\s*([0-9])\s*', str(v or '').lower())
    return m.group(1) if m else None


EARNED = {('4', '2'), ('3', '1'), ('0', '0')}      # (coverage, shell) pairs that get a button


def rush_of(d):
    """'pressure' / 'sim' / '4' / 'other' (stunt, 3-man rush, 5+ with no blitzer named) / None when he made no call."""
    v = str(d.get('pressure') or '').strip().lower()
    if v.startswith('blitz'):
        return 'pressure'
    if v.startswith('sim'):
        return 'sim'
    if v.startswith('none') and d.get('rushers') == 4:
        return '4'
    return 'other' if v.startswith(('none', 'stunt')) else None


def who(rd):
    """Both readers' rushers in their own words, so Coach knows who to watch."""
    out = []
    for i, d in enumerate(rd, 1):
        w = d.get('rush_who')
        w = [w] if isinstance(w, str) else (w or [])
        if w:
            out.append(f'Reader {i}: ' + '; '.join(str(x) for x in w))
    return ' | '.join(out)


def main(argv):
    out, paths = None, []
    it = iter(argv)
    for a in it:
        if a == '--out':
            out = next(it)
        else:
            paths.append(a)
    if len(paths) < 2:
        raise SystemExit(__doc__)
    by = collections.defaultdict(list)
    for p in paths:
        for ln in open(p, encoding='utf-8-sig'):
            ln = ln.strip()
            if not ln:
                continue
            d = json.loads(ln)
            if d.get('snap') is False or d.get('clip') is None:
                continue
            by[int(d['clip'])].append(d)
    res, n = {}, collections.Counter()
    for clip in sorted(by):
        rd = by[clip]
        if len(rd) != 2:
            n['not two readers'] += 1
            continue
        s1, s2 = shell_of(rd[0]), shell_of(rd[1])
        c1, c2 = cov_of(rd[0]), cov_of(rd[1])
        row = {}
        if s1 and s1 == s2:
            row['rs'] = s1
        if c1 and c1 == c2:
            if s1 == s2 and (c1, s1) in EARNED:
                row['rc'] = c1
            else:
                row['rcq'] = 'Cover ' + c1
        r1, r2 = rush_of(rd[0]), rush_of(rd[1])
        if r1 == r2 and r1 in ('pressure', '4'):
            row['rr'] = r1
        elif {'pressure', 'sim'} & {r1, r2}:
            row['rrq'] = 'pressure'
        if (row.get('rr') == 'pressure' or 'rrq' in row) and who(rd):
            row['rw'] = who(rd)
        if row:
            row['rn'] = 2
            res[str(clip)] = row
        n['shell agreed' if 'rs' in row else 'shell split / none'] += 1
        n['coverage one-tap (4 / 3 / 0)' if 'rc' in row else 'coverage question' if 'rcq' in row else 'coverage: no agreed call'] += 1
        n['pressure one-tap' if row.get('rr') == 'pressure' else 'pressure question' if 'rrq' in row else '4-man one-tap' if 'rr' in row else 'rush: no agreed call'] += 1
    for clip, row in res.items():
        print(f"{clip:>4}  shell {row.get('rs', '-'):>2}  one-tap {row.get('rc', '-'):>2}  question {row.get('rcq', '-'):>7}  rush {row.get('rr') or ('?' if 'rrq' in row else '-')}")
    print()
    for k, v in sorted(n.items()):
        print(f'{v:>4}  {k}')
    if out:
        with open(out, 'w', encoding='utf-8') as f:
            json.dump(res, f, indent=1)
        print('wrote', out)


if __name__ == '__main__':
    main(sys.argv[1:])
