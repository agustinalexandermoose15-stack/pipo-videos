"""Visual satisfactorio: bolitas que se ordenan por color en tubos. 21 s.
Uso: python3 tubos.py preview t... | events ev.json | full salida.mp4 audio.wav"""
import sys, math, os, json, subprocess, random, heapq, itertools, colorsys
sys.path.insert(0, '/home/claude/work')
from PIL import Image, ImageDraw
from quiz import W, H, S, FPS, E, R, L, T, star, pop, ease, clamp, WH
from nuevos import grad, dark, lerp

DUR = 21.0
COL = [(255, 60, 95), (255, 195, 20), (40, 200, 110), (35, 150, 255), (170, 80, 240), (255, 125, 20)]
CAP = 4

def solve(start):
    """best-first con reglas reales (bola de arriba a tubo vacío o del mismo color)"""
    def score(s):  # cuantas bolas quedan mal apiladas
        return sum(len(t) - next((i for i in range(1, len(t)) if t[i] != t[0]), len(t)) for t in s) + sum(1 for t in s if t)
    cnt = itertools.count(); q = [(score(start), next(cnt), start, [])]; seen = set()
    while q:
        _, _, s, path = heapq.heappop(q)
        if all(not t or (len(t) == CAP and len(set(t)) == 1) for t in s): return path
        key = tuple(sorted(s))
        if key in seen: continue
        seen.add(key)
        for a, ta in enumerate(s):
            if not ta or (len(ta) == CAP and len(set(ta)) == 1): continue
            for b, tb in enumerate(s):
                if a == b or len(tb) >= CAP or (tb and tb[-1] != ta[-1]): continue
                if not tb and len(set(ta)) == 1: continue
                n = list(s); n[a] = ta[:-1]; n[b] = tb + (ta[-1],)
                heapq.heappush(q, (score(n) * 2 + len(path), next(cnt), tuple(n), path + [(a, b)]))
    return None

def make(ncol, seed):
    rnd = random.Random(seed)
    while True:
        balls = [c for c in range(ncol) for _ in range(CAP)]; rnd.shuffle(balls)
        st = tuple(tuple(balls[i * CAP:(i + 1) * CAP]) for i in range(ncol)) + ((), ())
        sol = solve(st)
        if sol: return st, sol

ROUNDS = []
for (t0, t1, ncol, seed, bg) in [(0.0, 5.6, 3, 5, ((60, 30, 130), (20, 150, 220))),
                                  (5.6, 11.8, 4, 11, ((255, 90, 150), (255, 190, 90))),
                                  (11.8, 18.6, 5, 4, ((0, 150, 150), (60, 40, 140)))]:
    st, sol = make(ncol, seed)
    first = t0 + (0.15 if t0 == 0 else 0.55)
    step = (t1 - 1.15 - first) / len(sol)
    states = [st]; moves = []
    for k, (a, b) in enumerate(sol):
        s = list(states[-1]); c = s[a][-1]; s[a] = s[a][:-1]
        moves.append((first + k * step, step, a, b, c, len(s[a]), len(s[b])))
        s[b] = s[b] + (c,); states.append(tuple(s))
    done = first + len(sol) * step
    ROUNDS.append(dict(t0=t0, t1=t1, n=ncol + 2, bg=bg, states=states, moves=moves, done=done))

def layout(n):
    if n <= 5: rows = [n]
    else: rows = [4, n - 4]
    r = 72 if n <= 5 else 70
    pos = []
    ys = [1360] if len(rows) == 1 else [1000, 1640]
    for row, cnt in enumerate(rows):
        gap = 1000 / max(cnt, 4 if len(rows) > 1 else cnt)
        for i in range(cnt):
            pos.append((540 + (i - (cnt - 1) / 2) * gap, ys[row]))
    return pos, r

def ball(d, x, y, r, c, face=False, sq=0.0):
    col = COL[c]; rx, ry = r * (1 + sq), r * (1 - sq)
    E(d, x, y, rx, ry, dark(col, 0.72)); E(d, x, y - r * 0.07, rx * 0.93, ry * 0.9, col)
    E(d, x - r * 0.34, y - r * 0.38, r * 0.24, r * 0.17, (255, 255, 255))
    if face:
        for sx in (-1, 1): E(d, x + sx * r * 0.3, y - r * 0.02, r * 0.1, r * 0.13, (50, 35, 50))
        d.arc([(x - r * 0.28) * S, (y + r * 0.02) * S, (x + r * 0.28) * S, (y + r * 0.44) * S], 20, 160, fill=(50, 35, 50), width=int(r * 0.09 * S))

def slot(p, r, i): return p[0], p[1] - i * r * 1.9

def background(d, t, hue_shift=0.0):
    for i in range(34):
        x = (i * 311 + t * (30 + i % 5 * 18)) % 1240 - 80
        y = (i * 497 - t * (90 + i % 7 * 30)) % 2080 - 80
        c = COL[i % 6]; rr = 10 + i % 4 * 7
        if i % 3 == 0: star(d, x, y, rr * 1.6, c)
        else: E(d, x, y, rr, rr, c)

def draw_round(t, R_):
    img = grad(*R_['bg']); d = ImageDraw.Draw(img)
    background(d, t)
    pos, r = layout(R_['n'])
    lt = t - R_['t0']
    k = 0
    while k < len(R_['moves']) and t >= R_['moves'][k][0] + R_['moves'][k][1]: k += 1
    st = R_['states'][k]
    mv = R_['moves'][k] if k < len(R_['moves']) and t >= R_['moves'][k][0] else None
    fin = t >= R_['done']
    offs = []
    for i, p in enumerate(pos):
        full = len(st[i]) == CAP and len(set(st[i])) == 1
        enter = 1.0 if R_['t0'] == 0 else pop(t, R_['t0'] + i * 0.05, 0.35)
        oy = (1 - enter) * 900
        if fin: oy -= abs(math.sin((t - R_['done']) * 9 - i * 0.7)) * 55 * (1 - clamp((t - R_['done'] - 0.7) / 0.5))
        offs.append(oy)
        x, y = p[0], p[1] + oy
        top = y - (CAP - 1) * r * 1.9 - r * 1.25
        rim = COL[st[i][0]] if full else (255, 255, 255)
        R(d, x - r * 1.22, top - 8, x + r * 1.22, y + r * 1.28, r * 1.2, rim)
        R(d, x - r * 1.08, top + 4, x + r * 1.08, y + r * 1.15, r * 1.07, (35, 28, 80))
        R(d, x - r * 1.32, top - 26, x + r * 1.32, top + 12, 18, rim)
    for i, p in enumerate(pos):
        for j, c in enumerate(st[i]):
            if mv and i == mv[2] and j == len(st[i]) - 1: continue
            x, y = slot(p, r, j); y += offs[i]
            full = len(st[i]) == CAP and len(set(st[i])) == 1
            if full: y -= abs(math.sin(t * 10 - j * 0.6)) * 8
            ball(d, x, y, r, c, face=full)
    for i, p in enumerate(pos):   # destello al completar un tubo
        for m in R_['moves'][:k]:
            if m[3] == i and m[6] == CAP - 1:
                s = R_['states'][R_['moves'].index(m) + 1][i]
                q = (t - m[0] - m[1]) / 0.7
                if len(set(s)) == 1 and 0 <= q < 1:
                    for n_ in range(12):
                        a = n_ * math.pi / 6
                        star(d, p[0] + math.cos(a) * (80 + 220 * ease(q)), p[1] - 270 + math.sin(a) * (180 + 260 * ease(q)), 34 * (1 - q), (255, 245, 140))
    if mv:
        t0, du, a, b, c, ja, jb = mv
        u = clamp((t - t0) / du)
        x0, y0 = slot(pos[a], r, ja); x1, y1 = slot(pos[b], r, jb)
        lift_a = pos[a][1] - CAP * r * 1.9 - r * 0.9; lift_b = pos[b][1] - CAP * r * 1.9 - r * 0.9
        if u < 0.28: x, y = x0, lerp(y0, lift_a, ease(u / 0.28))
        elif u < 0.7:
            v = (u - 0.28) / 0.42
            x = lerp(x0, x1, ease(v)); y = lerp(lift_a, lift_b, v) - math.sin(math.pi * v) * 130
        else: x, y = x1, lerp(lift_b, y1, ((u - 0.7) / 0.3) ** 2)
        for g in (2, 1):
            if 0.28 < u < 0.7:
                v = clamp((u - 0.28) / 0.42 - g * 0.1)
                E(d, lerp(x0, x1, ease(v)), lerp(lift_a, lift_b, v) - math.sin(math.pi * v) * 130, r * (0.6 - g * 0.15), r * (0.6 - g * 0.15), COL[c])
        ball(d, x, y, r, c, sq=-0.12 if u < 0.28 or u > 0.7 else 0.08)
    if fin:
        q = t - R_['done']
        for n_ in range(60):
            a = n_ * 2.399; v = 380 + (n_ * 97) % 600
            x = 540 + math.cos(a) * v * q; y = 960 + math.sin(a) * v * q + 500 * q * q
            star(d, x, y, 24, COL[n_ % 6])
    return img

# ---- final: todas las bolitas en espiral y vuelven al primer tablero (loop)
def draw_final(t):
    R3, R1 = ROUNDS[2], ROUNDS[0]
    img = grad((40, 20, 90), (150, 40, 150)); d = ImageDraw.Draw(img)
    background(d, t * 2)
    u = (t - 18.6) / (DUR - 18.6)
    for ring in range(6):
        pass
    N = 90
    for i in range(N - 1, -1, -1):
        rad = (60 + i * 7.6) * (1 + 0.12 * math.sin(t * 9 + i * 0.2))
        a = i * 0.42 + t * 4.5
        grow = pop(t, 18.6 + i * 0.004, 0.3) * (1 - ease((u - 0.72) / 0.28))
        x = 540 + math.cos(a) * rad; y = 960 + math.sin(a) * rad * 1.25
        if grow > 0.03: ball(d, x, y, (24 + i * 0.5) * grow, i % 6)
    face = pop(t, 19.1, 0.4) * (1 - ease((u - 0.72) / 0.2))
    if face > 0.03: ball(d, 540, 960, 170 * face, int(t * 5) % 6, face=True)
    if u > 0.72:
        first = draw_round(0.0, R1)
        k = ease((u - 0.72) / 0.28)
        img = Image.blend(img, first, k)
    return img

def frame(t):
    if t >= 18.6: img = draw_final(t)
    else:
        R_ = [r for r in ROUNDS if r['t0'] <= t][-1]
        img = draw_round(t, R_)
        d = ImageDraw.Draw(img)
        lt = t - R_['t0']
        if R_['t0'] > 0 and lt < 0.4:   # barrido de color al cambiar de tablero
            q = lt / 0.4
            for j, c in enumerate(COL):
                y = -330 + j * 330
                R(d, -50 + W * 1.15 * ease(q) + j * 30, y, W * 2.4, y + 340, 40, c) if q < 1 else None
        if R_['t0'] == 0:
            s = 1 - ease((t - 2.2) / 0.3)
            if s > 0.02:
                T(d, 540, 300, "¡A ORDENAR!", 125 * s * (1 + 0.05 * math.sin(t * 10)), WH, stroke=12 * s, sfill=(90, 40, 170))
    z = 1.0
    for R_ in ROUNDS:
        q = t - R_['done']
        if 0 <= q < 0.5: z = 1 + 0.07 * math.sin(math.pi * q / 0.5)
    img = img.reduce(S)
    if z > 1.001:
        w, h = int(W / z), int(H / z)
        img = img.crop(((W - w) // 2, (H - h) // 2, (W + w) // 2, (H + h) // 2)).resize((W, H), Image.BILINEAR)
    return img

def events():
    ev = []
    for R_ in ROUNDS:
        if R_['t0'] > 0: ev.append(["whoosh", R_['t0'], R_['t0'] + 0.4, 0.25])
        for m in R_['moves']:
            ev.append(["bubble" if m[6] < CAP - 1 else "pop", round(m[0] + m[1], 3), 0.14 if m[6] < CAP - 1 else 0.3])
        ev += [["ding", round(R_['done'], 3), 0.22], ["sparkle", round(R_['done'] + 0.15, 3), 0.2]]
    ev += [["whoosh", 18.6, 19.4, 0.3], ["sparkle", 19.1, 0.2], ["whoosh", 20.3, 21.0, 0.25]]
    return ev

def f(i): return frame(i / FPS).tobytes()

if __name__ == '__main__':
    from multiprocessing import Pool
    if sys.argv[1] == 'preview':
        ims = [frame(float(x)).resize((360, 640)) for x in sys.argv[2:]]
        sheet = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im, (i * 360, 0))
        sheet.save('/home/claude/work/pv_tubos.jpg', quality=88)
    elif sys.argv[1] == 'events':
        json.dump(events(), open(sys.argv[2], 'w'))
    else:
        out, wav = sys.argv[2], sys.argv[3]; tmp = out + '.tmp.mp4'
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', wav, '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as p:
            for b in p.imap(f, range(int(DUR * FPS)), chunksize=4): ffm.stdin.write(b)
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
