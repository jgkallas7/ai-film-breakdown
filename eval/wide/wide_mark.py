"""Marking tool for the wide-angle line read: ruled zoom crops, and a check picture of your own marks.

    python3 -P wide_mark.py crop  <clip.mp4> <t> <x0,y0,x1,y1> <out.jpg> [--zoom 4]
    python3 -P wide_mark.py check <clip.mp4> <marks.json> <out.jpg> [--zoom 4]

crop: one frame, zoomed, with a ruler in SOURCE pixels (1920x1080) on all four sides and a faint grid, so a point can be
read off the picture directly. check: draws the marks from marks.json back on the frame. marks.json:
  {"t": 9.5, "dl": [[x, y], ...], "ol": [[x, y], ...], "ball": [x, y] or null, "paint": [[x, y, yard, u], ...]}
"""
import argparse, json, subprocess
import numpy as np
import cv2


def frame(mp4, t):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', mp4, '-frames:v', '1', '-f', 'image2pipe',
                        '-vcodec', 'bmp', '-'], capture_output=True, check=True)
    return cv2.imdecode(np.frombuffer(p.stdout, np.uint8), cv2.IMREAD_COLOR)


def ruled(img, box, zoom, marks=None):
    H, W = img.shape[:2]
    x0, y0, x1, y1 = max(0, box[0]), max(0, box[1]), min(W, box[2]), min(H, box[3])
    o = cv2.resize(img[y0:y1, x0:x1], None, fx=zoom, fy=zoom, interpolation=cv2.INTER_CUBIC)
    lab = cv2.cvtColor(o, cv2.COLOR_BGR2LAB)                      # night film: lift local contrast, keep the colours
    lab[..., 0] = cv2.createCLAHE(2.0, (8, 8)).apply(lab[..., 0])
    o = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    step = 10 if (x1 - x0) <= 260 else 20 if (x1 - x0) <= 600 else 50
    g = o.copy()
    for x in range(-(-x0 // step) * step, x1, step):
        cv2.line(g, (int((x - x0) * zoom), 0), (int((x - x0) * zoom), o.shape[0]), (255, 255, 0), 1)
    for y in range(-(-y0 // step) * step, y1, step):
        cv2.line(g, (0, int((y - y0) * zoom)), (o.shape[1], int((y - y0) * zoom)), (255, 255, 0), 1)
    o = cv2.addWeighted(g, .25, o, .75, 0)
    for kind, pts, col in marks or []:
        for i, p in enumerate(pts, 1):
            c = (int((p[0] - x0) * zoom), int((p[1] - y0) * zoom))
            cv2.circle(o, c, 7, col, 2)
            cv2.putText(o, f'{kind}{i}', (c[0] + 9, c[1] - 7), 0, .6, (0, 0, 0), 4)
            cv2.putText(o, f'{kind}{i}', (c[0] + 9, c[1] - 7), 0, .6, col, 2)
    m = 44
    c = np.zeros((o.shape[0] + 2 * m, o.shape[1] + 2 * m, 3), np.uint8)
    c[m:-m, m:-m] = o
    every = step if step * zoom >= 44 else 2 * step
    for x in range(-(-x0 // every) * every, x1, every):
        X = m + int((x - x0) * zoom)
        for Y in (28, c.shape[0] - 14):
            cv2.putText(c, str(x), (X - 18, Y), 0, .48, (0, 255, 255), 1, cv2.LINE_AA)
    for y in range(-(-y0 // every) * every, y1, every):
        Y = m + int((y - y0) * zoom) + 5
        for X in (3, c.shape[1] - m + 3):
            cv2.putText(c, str(y), (X, Y), 0, .48, (0, 255, 255), 1, cv2.LINE_AA)
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['crop', 'check']); ap.add_argument('mp4'); ap.add_argument('arg'); ap.add_argument('rest', nargs='+')
    ap.add_argument('--zoom', type=float, default=4)
    a = ap.parse_args()
    if a.mode == 'crop':
        box, out = [int(float(v)) for v in a.rest[0].split(',')], a.rest[1]
        cv2.imwrite(out, ruled(frame(a.mp4, float(a.arg)), box, a.zoom))
    else:
        M, out = json.load(open(a.arg)), a.rest[0]
        P = np.array([p[:2] for p in M['dl'] + M.get('ol', [])], float)
        box = [int(P[:, 0].min() - 40), int(P[:, 1].min() - 40), int(P[:, 0].max() + 40), int(P[:, 1].max() + 50)]
        img = frame(a.mp4, float(M['t']))
        marks = [('D', M['dl'], (0, 0, 255)), ('O', M.get('ol', []), (0, 255, 0))]
        if M.get('ball'):
            marks.append(('ball', [M['ball']], (0, 200, 255)))
        cv2.imwrite(out, ruled(img, box, a.zoom, marks))
        if M.get('paint'):
            for x, y, yd, u in M['paint']:
                cv2.circle(img, (int(x), int(y)), 6, (255, 0, 255), 2)
                cv2.putText(img, f'{yd:g},{u:g}', (int(x) + 8, int(y) - 8), 0, .6, (255, 0, 255), 2)
            cv2.imwrite(out.rsplit('.', 1)[0] + '_paint.jpg', img)
            print(out.rsplit('.', 1)[0] + '_paint.jpg')
    print(out)


main()
