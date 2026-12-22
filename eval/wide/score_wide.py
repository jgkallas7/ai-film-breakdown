"""Score wide-angle line reads against a film-room chart, next to what always guessing one line would score.

    python3 -P score_wide.py <chart.json> <reads.jsonl> [more.jsonl ...] [--field final_line]

A read file is named <game>_<anything>.jsonl, one JSON object per clip: {"clip": 7, "final_line": "5-2i-3-5", ...}, or
reader_brief.md rows with a `line` list. Lines run from the offense's left to its right. The key is the `line` cell of the chart.
Two or more files on the same snaps are also scored by agreement on the 3 side.
Always read the score beside the "always" row: one common line can score as well as a reader who sees nothing.
"""
import argparse, collections, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from score_opa import coach_line, reader_line, three_side  # noqa: E402


def nose(line):
    return next((t for t in line[1:-1] if t in ("0", "1", "2i")), None)


def row(name, pred, key):
    c = collections.Counter()
    for k, p in pred.items():
        t = key[k]
        c["exact"] += p == t
        c["inside"] += p[1:-1] == t[1:-1]
        c["side"] += three_side(p) == three_side(t)
        c["nose"] += nose(p) == nose(t)
    print(f"{name:<34}{len(pred):>6}{c['exact']:>7}{c['inside']:>8}{c['side']:>8}{c['nose']:>6}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("chart"); ap.add_argument("reads", nargs="+"); ap.add_argument("--field", default="final_line")
    a = ap.parse_args()
    docs = json.load(open(a.chart, encoding="utf-8"))["docs"].values()
    key = {(d["g"], d["c"]): coach_line(d.get("line")) for d in docs}
    key = {k: v for k, v in key.items() if v}
    by_reader = collections.defaultdict(dict)
    for f in a.reads:
        game, _, reader = Path(f).stem.partition("_")
        for ln in open(f, encoding="utf-8-sig"):
            if ln.strip():
                r = json.loads(ln)
                line = str(r[a.field]).split("-") if r.get(a.field) else reader_line(r)
                if (game, int(r["clip"])) in key and line:
                    by_reader[reader][(game, int(r["clip"]))] = line
    snaps = {k for p in by_reader.values() for k in p}
    if not snaps:
        raise SystemExit("no read matches a charted line: check the game codes in the file names")
    print(f"{'':<34}{'snaps':>6}{'exact':>7}{'inside':>8}{'3 side':>8}{'nose':>6}")
    for n, p in sorted(by_reader.items()):
        row("reader " + n, p, key)
    for line, _ in collections.Counter("-".join(key[k]) for k in snaps).most_common(2):
        row("always " + line, {k: line.split("-") for k in snaps}, key)
    if len(by_reader) > 1:
        both = [k for k in snaps if all(k in p for p in by_reader.values())]
        same = [k for k in both if len({three_side(p[k]) for p in by_reader.values()}) == 1]
        first = next(iter(by_reader.values()))
        print(f"\n3 side: all readers agree on {len(same)} of {len(both)}, right on {sum(three_side(first[k]) == three_side(key[k]) for k in same)}")


if __name__ == "__main__":
    main()
