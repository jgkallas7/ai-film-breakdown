#!/usr/bin/env python3
"""Shell, coverage and pressure calls two blind readers agree on, as film-room suggestions for Coach to confirm.

Coach 11/09: pre-fill agreed coverage calls to confirm. Coach 12/21: add pressure, and do it from wide film.
Nothing here is a tag: the film room shows each one as a suggestion and saves it only on a tap. Nothing from this
file goes into the Hudl import or a report. The readers' instructions are in coverage_brief.md.

Per clip (only clips that exactly two readers read):
  rs   agreed pre-snap shell: '2' / '1' / '0'
  rcq  a coverage both wrote (e.g. 'Cover 4'): shown as a question with no button
  rrq  'both' = both readers saw a blitz; 'one' = only one did, or either wrote a sim: a question with no button;
       'zero' = neither did, but both had nobody deep: ask Coach anyway, short-yardage run blitzes hide in the pile
       'fourth' = neither called a blitz, but a reader named a backer or DB as the fourth rusher (3-down front): Coach tags that man
  rw   who came, in each reader's words
  rn   2 = these calls come from two readers
  rc   one-tap coverage and
  rr   one-tap rush ('pressure', or '4' = both wrote none with 4 rushers): only for the calls named in --buttons

Buttons are OFF until the readers have been scored on THIS defense. On OPQ (80 wide-only snaps, 12/22) agreed Cover 4 / 3 / 0
was right 56 of 58 and agreed pressure 16 of 17. On the next defense, OPA vs OPC (47 wide-only snaps), the same readers wrote Cover 4 on
every pass: 13 of 20 on the first chart, 20 of 20 after Coach rewatched the misses; agreed pressure went from 2 of 4 to 4 of 4 the
same way. In that defense's next test (32 snaps) agreed pressure went from 6 of 10 to 10 of 10 the same way, and 11 of 16 blitzes were
shown. Asking on 'zero' snaps too makes that 14 of 16, with one more false question.

So on each new defense: Coach charts about 20 snaps without seeing the reads, --key scores the agreed calls against them, and
--buttons turns on only what passed.

usage: python3 -I agreed_calls.py reads/x_a.jsonl reads/x_b.jsonl [more.jsonl ...] [--out agreed.json]
                                  [--key coach_export.xlsx|.csv] [--buttons 4,3,0,pressure,4man]
  --key needs the columns PLAY # (= clip number), COVERAGE and BLITZ, as Hudl exports them.
  One game at a time (clips are matched by number). The film-room builder merges the JSON into each snap:
  sn.update(agreed.get(str(clip), {}))
"""
import collections
import csv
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


EARNED = {('4', '2'), ('3', '1'), ('0', '0')}      # (coverage, shell) pairs that can get a button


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


def load_key(path):
    """Coach's export -> {clip: (coverage digit or None, blitz True / False)}. Only rows where Coach wrote a coverage count."""
    if path.lower().endswith('.xlsx'):
        import openpyxl
        rows = list(openpyxl.load_workbook(path, read_only=True, data_only=True).worksheets[0].iter_rows(values_only=True))
    else:
        rows = list(csv.reader(open(path, encoding='utf-8-sig')))
    head = [str(x or '').strip().upper() for x in rows[0]]
    missing = [c for c in ('PLAY #', 'COVERAGE', 'BLITZ') if c not in head]
    if missing:
        raise SystemExit(f"{path}: no column {', '.join(missing)}")
    key = {}
    for r in rows[1:]:
        d = dict(zip(head, r))
        cov = str(d['COVERAGE'] or '').strip()
        if not cov or d['PLAY #'] in (None, ''):
            continue
        m = re.match(r'(?:cover\s*)?([0-9])(?!\s*-?high)', cov.lower())
        b = str(d['BLITZ'] or '').strip().upper()
        blitz = b not in ('', 'NONE', '?') and 'STUNT' not in b and 'BLUFF' not in b
        key[int(float(d['PLAY #']))] = (m.group(1) if m else None, blitz)
    return key


def print_score(calls, key):
    """Right / total for each kind of agreed call, against Coach's chart."""
    n = collections.Counter()
    for clip, (cov, rush) in calls.items():
        if clip not in key:
            continue
        kc, kb = key[clip]
        if cov and kc:
            n[f'Cover {cov}', cov == kc] += 1
        if rush in ('pressure', '4'):
            n['pressure' if rush == 'pressure' else '4man', kb == (rush == 'pressure')] += 1
        if kb:
            n['blitzes shown at all', rush in ('pressure', 'one', 'zero', 'fourth')] += 1
    print("\nAgainst Coach's chart (right / total):")
    for name in sorted({k for k, _ in n}):
        print(f"  {name:<22}{n[name, True]:>3} / {n[name, True] + n[name, False]}")


def main(argv):
    out, key, buttons, paths = None, None, set(), []
    it = iter(argv)
    for a in it:
        if a == '--out':
            out = next(it)
        elif a == '--key':
            key = load_key(next(it))
        elif a == '--buttons':
            buttons = {b.strip() for b in next(it).split(',') if b.strip()}
        else:
            paths.append(a)
    bad = buttons - {'4', '3', '0', 'pressure', '4man'}
    if bad:
        raise SystemExit(f"--buttons: unknown {', '.join(sorted(bad))}")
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
    res, calls, n = {}, {}, collections.Counter()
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
            if c1 in buttons and s1 == s2 and (c1, s1) in EARNED:
                row['rc'] = c1
            else:
                row['rcq'] = 'Cover ' + c1
        r1, r2 = rush_of(rd[0]), rush_of(rd[1])
        rush = r1 if r1 == r2 and r1 in ('pressure', '4') else 'one' if {'pressure', 'sim'} & {r1, r2} else None
        if s1 == s2 == '0' and rush not in ('pressure', 'one') and None not in (r1, r2):
            rush = 'zero'
        if rush in (None, '4', 'zero') and who(rd):
            rush = 'fourth'
        if rush == 'pressure' and 'pressure' in buttons:
            row['rr'] = 'pressure'
        elif rush == '4' and '4man' in buttons:
            row['rr'] = '4'
        elif rush in ('pressure', 'one'):
            row['rrq'] = 'both' if rush == 'pressure' else 'one'
        elif rush == 'zero':
            row['rrq'], row['rw'] = 'zero', 'Nobody deep. Neither reader saw a blitz; check for a run blitz.'
        elif rush == 'fourth':
            row['rrq'] = 'fourth'
        if rush in ('pressure', 'one', 'fourth') and who(rd):
            row['rw'] = who(rd)
        calls[clip] = (c1 if c1 == c2 and (c1, s1) in EARNED and s1 == s2 else None, rush)
        if row:
            row['rn'] = 2
            res[str(clip)] = row
        n['shell agreed' if 'rs' in row else 'shell split / none'] += 1
        n['coverage one-tap' if 'rc' in row else 'coverage question' if 'rcq' in row else 'coverage: no agreed call'] += 1
        n['pressure one-tap' if row.get('rr') == 'pressure' else 'pressure question' if 'rrq' in row else '4-man one-tap' if 'rr' in row else 'no pressure seen, or no call'] += 1
    for clip, row in res.items():
        print(f"{clip:>4}  shell {row.get('rs', '-'):>2}  one-tap {row.get('rc', '-'):>2}  question {row.get('rcq', '-'):>7}  rush {row.get('rr') or ('?' if 'rrq' in row else '-')}")
    print()
    for k, v in sorted(n.items()):
        print(f'{v:>4}  {k}')
    if key is not None:
        print_score(calls, key)
    if out:
        with open(out, 'w', encoding='utf-8') as f:
            json.dump(res, f, indent=1)
        print('wrote', out)


if __name__ == '__main__':
    main(sys.argv[1:])
