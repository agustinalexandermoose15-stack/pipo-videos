import sys, math, os, subprocess, random, json
sys.path.insert(0, '/home/claude/work')
import scenes2 as S2
import scenes as SC
from scenes2 import *
from scenes import *
from PIL import Image, ImageDraw

BPM4 = 126
DUR4 = 21.0
GRN_ = (105, 200, 85); GRD_ = (55, 150, 60); GRB_ = (218, 246, 192)
PALS = [((120, 200, 255), (255, 230, 150)), ((255, 160, 200), (255, 215, 140)), ((140, 230, 190), (120, 190, 255)),
        ((190, 150, 255), (255, 170, 190)), ((255, 205, 100), (255, 140, 120))]
KINDS = ['apple', 'orange', 'banana', 'strawberry', 'grapes']
HOME = {'P': 300, 'G': 790}
RC = 112
CY = 1490
YT = int(CY - RC * 2.15 - 40)   # altura donde se atrapa

# ---------- calendario de frutas ----------
rng = random.Random(11)
EV = []
t_ = 2.3; last = {'P': 300, 'G': 790}
while t_ < 15.0:
    frac = (t_ - 2.3) / 12.7
    gap = 0.62 - 0.30 * frac; fall = 1.25 - 0.40 * frac
    pair = ['P', 'G']
    if rng.random() < 0.5: pair.reverse()
    for who in pair:
        lo, hi = (180, 430) if who == 'P' else (650, 900)
        x = rng.uniform(lo, hi)
        if rng.random() < 0.7:
            for _ in range(8):
                if abs(x - last[who]) >= 120: break
                x = rng.uniform(lo, hi)
        last[who] = x
        EV.append(dict(ts=t_, tc=t_ + fall, who=who, kind=rng.choice(KINDS), x=x))
        t_ += gap
TF = max(e['tc'] for e in EV) + 0.3
NP = sum(1 for e in EV if e['who'] == 'P')
KEYS = {}
for w in 'PG':
    k = [(0.0, HOME[w])]
    for e in sorted([e for e in EV if e['who'] == w], key=lambda e: e['tc']):
        k.append((e['tc'] - 0.2, e['x'])); k.append((e['tc'] + 0.05, e['x']))
    k.append((TF + 0.1, 360 if w == 'P' else 720)); k.append((DUR4, 360 if w == 'P' else 720))
    KEYS[w] = k

def pos(w, t):
    k = KEYS[w]
    if t <= k[0][0]: return k[0][1]
    for (t0, x0), (t1, x1) in zip(k, k[1:]):
        if t0 <= t <= t1: return x0 + (x1 - x0) * ease((t - t0) / max(1e-6, t1 - t0))
    return k[-1][1]

def score(w, t): return sum(1 for e in EV if e['who'] == w and e['tc'] <= t)

# ---------- dibujos ----------
def fruit(d, kind, cx, cy, r, ang):
    if kind == 'apple':
        E(d, cx, cy, r, r * 0.95, (235, 60, 70)); E(d, cx - r * 0.38, cy - r * 0.3, r * 0.24, r * 0.17, (255, 160, 160))
        L(d, [(cx, cy - r * 0.85), (cx + r * 0.1, cy - r * 1.3)], (110, 70, 40), r * 0.15)
        E(d, cx + r * 0.38, cy - r * 1.12, r * 0.32, r * 0.17, (80, 190, 90))
    elif kind == 'orange':
        E(d, cx, cy, r, r, (255, 150, 30)); E(d, cx - r * 0.35, cy - r * 0.35, r * 0.22, r * 0.15, (255, 205, 130))
        E(d, cx, cy - r * 0.95, r * 0.28, r * 0.16, (80, 190, 90))
    elif kind == 'banana':
        R_ = r * 1.25; pts = []
        for a in range(200, 341, 10): pts.append((cx + R_ * math.cos(math.radians(a)), cy - r * 0.5 + R_ * math.sin(math.radians(a)) * 0.9 + R_ * 0.9))
        for a in range(340, 199, -10): pts.append((cx + R_ * 0.72 * math.cos(math.radians(a)), cy - r * 0.5 + R_ * 0.72 * math.sin(math.radians(a)) * 0.9 + R_ * 0.9))
        c, s = math.cos(ang), math.sin(ang)
        pts = [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]
        P(d, pts, (255, 215, 45))
        L(d, [pts[0], pts[1]], (120, 85, 40), r * 0.16)
    elif kind == 'strawberry':
        P(d, [(cx - r * 0.95, cy - r * 0.5), (cx + r * 0.95, cy - r * 0.5), (cx, cy + r * 1.05)], (235, 55, 85))
        E(d, cx - r * 0.5, cy - r * 0.45, r * 0.5, r * 0.5, (235, 55, 85)); E(d, cx + r * 0.5, cy - r * 0.45, r * 0.5, r * 0.5, (235, 55, 85))
        for dx, dy in [(-0.4, -0.2), (0.35, -0.25), (0, 0.15), (-0.15, 0.5), (0.3, 0.2)]: E(d, cx + r * dx, cy + r * dy, r * 0.07, r * 0.1, (255, 225, 140))
        P(d, [(cx - r * 0.6, cy - r * 0.85), (cx, cy - r * 0.55), (cx + r * 0.6, cy - r * 0.85), (cx, cy - r * 1.25)], (70, 185, 90))
    else:
        for dx, dy in [(-0.5, -0.3), (0.5, -0.3), (0, -0.3), (-0.25, 0.25), (0.25, 0.25), (0, 0.75)]:
            E(d, cx + r * dx, cy + r * dy, r * 0.42, r * 0.42, (150, 80, 215)); E(d, cx + r * dx - r * 0.12, cy + r * dy - r * 0.12, r * 0.1, r * 0.08, (210, 170, 250))
        L(d, [(cx, cy - r * 0.6), (cx + r * 0.1, cy - r * 1.1)], (110, 70, 40), r * 0.14)
        E(d, cx + r * 0.35, cy - r * 0.95, r * 0.3, r * 0.15, (80, 190, 90))

def gomi(d, cx, cy, r, t, bpm):
    beat = t * bpm / 60.0; s = math.sin(beat * math.pi + 1.2); ab = abs(s)
    cy = cy - ab * r * 0.28
    lf = max(0, s) * r * 0.22; rf = max(0, -s) * r * 0.22
    E(d, cx - r * 0.55, cy + r * 1.85 - lf, r * 0.42, r * 0.16, GRN_); E(d, cx + r * 0.55, cy + r * 1.85 - rf, r * 0.42, r * 0.16, GRN_)
    E(d, cx, cy + r * 1.2, r * 0.8, r * 0.7, GRN_); E(d, cx, cy + r * 1.3, r * 0.5, r * 0.5, GRB_)
    ul = max(0, s); ur = max(0, -s)
    L(d, [(cx - r * 0.7, cy + r * 0.95), (cx - r * (1.05 + 0.25 * ul), cy + r * (1.4 - 2.2 * ul))], GRN_, r * 0.26)
    L(d, [(cx + r * 0.7, cy + r * 0.95), (cx + r * (1.05 + 0.25 * ur), cy + r * (1.4 - 2.2 * ur))], GRN_, r * 0.26)
    E(d, cx, cy, r * 1.08, r * 0.8, GRN_)
    for dx, dy in [(-0.6, 0.25), (0.65, 0.3), (0.15, -0.45)]: E(d, cx + r * dx, cy + r * dy, r * 0.1, r * 0.08, GRD_)
    for sx in (-1, 1):
        E(d, cx + sx * r * 0.52, cy - r * 0.62, r * 0.4, r * 0.4, GRN_)
        E(d, cx + sx * r * 0.52, cy - r * 0.62, r * 0.3, r * 0.3, WH); E(d, cx + sx * r * 0.52 + r * 0.04 * s, cy - r * 0.6, r * 0.14, r * 0.14, DK)
        E(d, cx + sx * r * 0.74, cy + r * 0.22, r * 0.16, r * 0.1, PK)
    d.arc([(cx - r * 0.5) * S, (cy - r * 0.12) * S, (cx + r * 0.5) * S, (cy + r * 0.52) * S], 15, 165, fill=DK, width=max(2, int(r * 0.07 * S)))
    E(d, cx, cy + r * 0.38, r * 0.2, r * 0.12, (210, 70, 80))

def basket(d, cx, cy, w, bounce, col=(200, 130, 60)):
    h = 84; cy = cy + bounce
    R(d, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 22, col)
    for k in range(-2, 3): R(d, cx + k * w * 0.19 - 6, cy - h / 2 + 14, cx + k * w * 0.19 + 6, cy + h / 2 - 12, 5, tuple(min(255, c + 35) for c in col))
    R(d, cx - w / 2 - 10, cy - h / 2 - 16, cx + w / 2 + 10, cy - h / 2 + 10, 12, dark(col))

def catcher(d, w, t, cx):
    if w == 'P': dpipo(d, cx, CY, RC, t, BPM4)
    else: gomi(d, cx, CY, RC, t, BPM4)
    bounce = 0
    for e in EV:
        if e['who'] == w and 0 <= t - e['tc'] < 0.3: bounce = max(bounce, 16 * math.sin(math.pi * (t - e['tc']) / 0.3))
    basket(d, cx, CY - RC * 2.15, 200, bounce, (205, 130, 60) if w == 'P' else (60, 150, 190))

def post(im, t):
    z = 1 + 0.02 * pulse(t, BPM4)
    ox = oy = 0
    for e in EV:
        dt = t - e['tc']
        if 0 <= dt < 0.2: ox += 5 * math.sin(dt * 90) * (1 - dt / 0.2); oy += 4 * math.cos(dt * 80) * (1 - dt / 0.2)
    w = int(W / z); h = int(H / z); x0 = (W - w) // 2 + int(ox); y0 = (H - h) // 2 + int(oy)
    x0 = max(0, min(W - w, x0)); y0 = max(0, min(H - h, y0))
    return im.crop((x0, y0, x0 + w, y0 + h)).resize((W, H), Image.BILINEAR)

def frame_fruit(t):
    pl = pulse(t, BPM4)
    pal = PALS[int(t / 1.9) % len(PALS)]
    img = grad(*pal); SC.CUR[0] = img; S2.CUR[0] = img; d = ImageDraw.Draw(img)
    rays(d, t, 540, 900, tuple(min(255, c + 22) for c in pal[0]))
    notes(d, t, 5)
    E(d, 200, 1790, 650, 190, (110, 195, 100)); E(d, 900, 1810, 650, 210, (92, 188, 102))
    # frutas cayendo
    for e in EV:
        if e['ts'] <= t < e['tc']:
            u = (t - e['ts']) / (e['tc'] - e['ts'])
            y = -90 + (YT + 90) * u ** 1.4
            fruit(d, e['kind'], e['x'] + 10 * math.sin(t * 8 + e['ts']), y, 62, t * 4 + e['ts'])
    for w in 'PG': catcher(d, w, t, pos(w, t))
    # chispas y +1
    for e in EV:
        dt = t - e['tc']
        if 0 <= dt < 0.5:
            u = dt / 0.5; cx = pos(e['who'], e['tc'])
            for k in range(7):
                a = k * 2 * math.pi / 7 + e['ts']; dist = 190 * u
                star(d, cx + dist * math.cos(a), YT + 20 + dist * math.sin(a) * 0.8, 26 * (1 - u) + 5, RAINBOW[k % 6])
            T(d, cx, YT - 130 - 80 * u, "+1", 80 * (1 - u * 0.4), WH, stroke=7, sfill=(60, 80, 150))
    # gancho
    if t < 2.0:
        f = 1 - ease((t - 1.7) / 0.3)
        T(d, 540, 520, "¡PIPO\nY GOMI!", 170 * pop(t, 0.1) * f, WH, stroke=14, sfill=(60, 80, 150), step=1.05)
        chip(d, 540, 900, 760, 110, pop(t, 0.5) * f, (255, 120, 60), "¡Atrapemos frutas!", 56)
    elif t < TF:
        chip(d, 540, 170, 840, 100, pop(t, 2.0) * (1 + 0.04 * pl), (255, 120, 60), "¡ATRAPA LAS FRUTAS!", 52)
        sp = score('P', t); sg = score('G', t)
        lastp = max([e['tc'] for e in EV if e['who'] == 'P' and e['tc'] <= t] + [-9]); lastg = max([e['tc'] for e in EV if e['who'] == 'G' and e['tc'] <= t] + [-9])
        chip(d, 290, 320, 400, 110, 1 + 0.25 * math.exp(-(t - lastp) * 9), OR, f"PIPO  {sp}", 62)
        chip(d, 790, 320, 400, 110, 1 + 0.25 * math.exp(-(t - lastg) * 9), (70, 175, 90), f"GOMI  {sg}", 62)
    else:
        u = t - TF
        confetti(d, t, TF)
        T(d, 540, 560, "¡EMPATE!", 170 * pop(t, TF), WH, stroke=14, sfill=(60, 80, 150))
        T(d, 540, 760, f"{NP} - {NP}", 150 * pop(t, TF + 0.25), (255, 230, 90), stroke=12, sfill=(60, 80, 150))
        T(d, 540, 960, "¡Somos amigos!", 76 * pop(t, TF + 0.6), WH, stroke=9, sfill=(60, 80, 150))
        if t > DUR4 - 1.6:
            T(d, 540, 1070, "¡OTRA VEZ!", 100 * pop(t, DUR4 - 1.6) * (1 + 0.06 * pl), (255, 120, 60), stroke=11, sfill=WH)
    bars(d, t, BPM4)
    return post(img.reduce(S), t)

SC.FR.update({'fruit': frame_fruit})
NAME = 'fruit'
def f4(i): return frame_fruit(i / FPS).tobytes()

def events():
    ev = [["whoosh", 0.05, 0.9, 0.25], ["pop", 0.1, 0.4], ["pop", 0.5, 0.3]]
    for k, e in enumerate(sorted(EV, key=lambda e: e['tc'])):
        ev.append(["pop", round(e['tc'], 3), 0.24])
        if (k + 1) % 6 == 0: ev.append(["ding", round(e['tc'], 3), 0.18])
    ev += [["ding", round(TF, 2), 0.25], ["sparkle", round(TF + 0.3, 2), 0.2], ["pop", round(TF + 0.25, 2), 0.35], ["pop", round(DUR4 - 1.6, 2), 0.35]]
    return ev

if __name__ == '__main__':
    from multiprocessing import Pool
    cmd = sys.argv[1]
    if cmd == 'preview':
        ts = [float(x) for x in sys.argv[2:]]
        ims = [frame_fruit(t).resize((360, 640)) for t in ts]
        sheet = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im, (i * 360, 0))
        sheet.save('/home/claude/work/pv4_fruit.jpg', quality=88)
    elif cmd == 'events':
        json.dump(events(), open(sys.argv[2], 'w')); print('eventos', len(events()), 'TF', round(TF, 2), 'NP', NP)
    else:
        out = sys.argv[2]; wav = sys.argv[3]; tmp = out + '.tmp.mp4'; n = int(DUR4 * FPS)
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', wav, '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as p:
            for b in p.imap(f4, range(n), chunksize=4): ffm.stdin.write(b)
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
