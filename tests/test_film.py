"""Checks that need no game film: strip timing, field-position math, front names, the import build. Run: python3 -m pytest -q"""
import importlib, json, subprocess, sys, zipfile
from pathlib import Path
import imageio_ffmpeg
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "eval")]
import build_import as bi  # noqa: E402
import gold_lib  # noqa: E402


def brightness_clock(path, seconds=6, fps=30):
    """A clip whose grey level is its own frame number, so a picture says when it was taken."""
    p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "480x270",
                          "-r", str(fps), "-i", "-", "-c:v", "libx264", "-qp", "0", "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)
    for i in range(seconds * fps):
        p.stdin.write(np.full((270, 480), 20 + i, np.uint8).tobytes())
    p.stdin.close()
    assert p.wait() == 0


@pytest.mark.parametrize("step", [1.0, 0.5])
def test_strip_tile_is_the_moment_on_its_stamp(tmp_path, step):
    from PIL import Image
    (tmp_path / "clips").mkdir()
    brightness_clock(tmp_path / "clips" / "Clip 001.mp4")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "snap_strip.py"), str(tmp_path), "1", "--step", str(step)], check=True, capture_output=True)
    im = np.asarray(Image.open(tmp_path / "strips" / "c001.jpg").convert("L")).astype(float)
    h = int(270 * .62) - int(270 * .12)
    first = im[h // 2, 240]
    for i in range(1, 4):                                       # tiles along the first row
        seconds = (im[h // 2, i * 480 + 240] - first) / 30
        assert abs(seconds - i * step) < .1
    assert first < 26                                           # tile 0 is the first frame, not half a step in


def test_spot_is_blank_when_the_direction_is_unknown():
    spot = {"yd": 30, "half": "right"}
    assert bi.pos(spot, "right") == 30 and bi.pos(spot, "left") == 70
    assert bi.pos(spot, None) is None and bi.pos({"yd": 30}, "left") is None
    assert bi.pos({"yd": 50}, None) == 50
    assert bi.hash_lr("near", "left") == "L" and bi.hash_lr("near", "right") == "R"
    assert bi.hash_lr("near", None) is None and bi.hash_lr("middle", None) == "M"


@pytest.mark.parametrize("line, family", [
    (["5 L hand", "3 L hand", "1 R hand", "5 R stand"], "EVEN"),
    (["5 L hand", "0 M hand", "5 R hand"], "ODD"),
    (["4i L hand", "0 M hand", "4i R hand"], "TITE"),
    (["5 L hand", "3 L hand", "0 M hand", "3 R hand", "5 R hand"], "BEAR"),
])
def test_front_family(line, family):
    assert gold_lib.line_family([gold_lib.parse(t) for t in line])[0] == family
    assert gold_lib.canon(line)[0] == gold_lib.canon(line[::-1])[0]      # list order never matters


def game(tmp_path, *files):
    with zipfile.ZipFile(tmp_path / "g.zip", "w") as z:
        for n in (1, 2):
            z.writestr(f"Wide - Clip {n:03d}.mp4", b"")
    for name, rows in files:
        (tmp_path / name).write_text("\n".join(r if isinstance(r, str) else json.dumps(r) for r in rows), encoding="utf-8")
    cfg = {"zip": "g.zip", "us": "A", "them": "B", "team": "A", "opp": "B", "reads": "r_*.jsonl", "out": "o.xlsx", "check": "c.csv"}
    (tmp_path / "g.json").write_text(json.dumps(cfg))
    return tmp_path / "g.json"


def snap(clip, yd, **k):
    return {"clip": clip, "snap": True, "kind": "scrimmage", "poss": "A", "off_dir": "right", "run_pass": "run", "result": "Rush",
            "spot_pre": {"yd": yd, "half": "right"}, "hash_screen": "near", "gain": 3, **k}


def test_build_chain_and_blind_pair_warning(tmp_path, capsys):
    cfg = game(tmp_path, ("r_a.jsonl", [snap(1, 40), snap(2, 34)]), ("r_b.jsonl", [snap(2, 34, note="caf\u00e9")]))
    bi.main(str(cfg))
    out = pd.read_excel(tmp_path / "o.xlsx")
    assert list(out["GN/LS"]) == [6, 3] and list(out["DN"]) == [1, 2] and list(out["DIST"]) == [10, 4]
    assert "1 clips read in both r_a.jsonl and r_b.jsonl" in capsys.readouterr().out


def test_bad_read_line_names_the_file(tmp_path):
    cfg = game(tmp_path, ("r_a.jsonl", [snap(1, 40), '{"clip": 2, "snap"']))
    with pytest.raises(SystemExit, match="r_a.jsonl, line 2"):
        bi.main(str(cfg))


def test_scorers_import_without_running():
    importlib.import_module("score_opa")


def _agreed(tmp_path, a, b, *extra, stdout=False):
    base = {'clip': 7, 'shell_pre': '2-high', 'coverage': 'Cover 4', 'pressure': 'none', 'rushers': 4, 'rush_who': []}
    files = []
    for n, r in (('a', a), ('b', b)):
        f = tmp_path / f'g_{n}.jsonl'
        f.write_text(json.dumps({**base, **r}) + '\n', encoding='utf-8')
        files.append(str(f))
    out = tmp_path / 'agreed.json'
    p = subprocess.run([sys.executable, str(ROOT / 'scripts/agreed_calls.py'), *files, '--out', str(out), *extra],
                       check=True, capture_output=True, text=True)
    return p.stdout if stdout else json.loads(out.read_text()).get('7', {})


THREE = {'shell_pre': '1-high', 'coverage': 'Cover 3'}
BLITZ = {'pressure': 'blitz', 'rushers': 5, 'rush_who': ['#36 MIKE, A gap']}


def test_no_buttons_until_this_defense_is_scored(tmp_path):
    got = _agreed(tmp_path, BLITZ, BLITZ)
    assert not {'rc', 'rr'} & set(got)
    assert got['rcq'] == 'Cover 4' and got['rrq'] == 'both' and '#36' in got['rw']


def test_agreed_coverage_needs_its_own_shell(tmp_path):
    assert _agreed(tmp_path, THREE, THREE, '--buttons', '3')['rc'] == '3'
    wrong_shell = {'shell_pre': '2-high', 'coverage': 'Cover 3'}
    got = _agreed(tmp_path, wrong_shell, wrong_shell, '--buttons', '3')
    assert 'rc' not in got and got['rcq'] == 'Cover 3'
    assert not {'rc', 'rcq'} & set(_agreed(tmp_path, THREE, {}, '--buttons', '3,4'))


def test_nobody_deep_always_asks_about_a_blitz(tmp_path):
    zero = {'shell_pre': '0-high', 'rushers': 5}
    got = _agreed(tmp_path, zero, zero, '--buttons', 'pressure,4man')
    assert got['rrq'] == 'zero' and 'rr' not in got
    four = {'shell_pre': '0-high'}      # an agreed 4-man rush gives way to the question
    assert _agreed(tmp_path, four, four, '--buttons', '4man')['rrq'] == 'zero'
    assert _agreed(tmp_path, {**BLITZ, **four}, zero)['rrq'] == 'one'
    assert 'rrq' not in _agreed(tmp_path, four, {})


def test_a_backer_as_the_fourth_rusher_is_asked_about(tmp_path):
    named = {'rush_who': ['#5 backer, interior gap']}
    got = _agreed(tmp_path, named, {}, '--buttons', 'pressure,4man')
    assert got['rrq'] == 'fourth' and 'rr' not in got and '#5' in got['rw']
    assert _agreed(tmp_path, BLITZ, named)['rrq'] == 'one'


def test_agreed_pressure(tmp_path):
    on = ('--buttons', 'pressure,4man')
    assert _agreed(tmp_path, BLITZ, BLITZ, *on)['rr'] == 'pressure'
    one = _agreed(tmp_path, BLITZ, {}, *on)
    assert 'rr' not in one and one['rrq'] == 'one' and one['rw'].startswith('Reader 1')
    assert _agreed(tmp_path, {}, {}, *on)['rr'] == '4'
    assert 'rr' not in _agreed(tmp_path, {'rushers': 3}, {'rushers': 3}, *on)
    old_file = {'pressure': None, 'rushers': None}      # October reads have no pressure field
    assert not {'rr', 'rrq'} & set(_agreed(tmp_path, old_file, old_file, *on))


@pytest.mark.parametrize("cov,blitz,want", [("4", "", "Cover 4 1 / 1"), ("2", "MIKE", "Cover 4 0 / 1"), ("2 High", "", None)])
def test_key_scores_the_agreed_calls(tmp_path, cov, blitz, want):
    key = tmp_path / 'coach.csv'
    key.write_text(f'PLAY #,COVERAGE,BLITZ\n7,{cov},{blitz}\n8,4,\n', encoding='utf-8')
    text = ' '.join(_agreed(tmp_path, {}, {}, '--key', str(key), stdout=True).split())
    assert (want in text) if want else ('Cover 4 1 / 1' not in text and 'Cover 4 0 / 1' not in text)
    assert ('blitzes shown at all 0 / 1' in text) == bool(blitz)
