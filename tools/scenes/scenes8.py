"""Video para adultos/todo publico: 'Battle royale de pelotas' - 10 pelotas de colores en una zona que se achica, chocan, pierden vida y queda una sola. Elegi tu color."""
import sys, math, os, subprocess, json, random, wave
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
DUR = 20.0
NF = int(DUR * FPS)
CX, CY = 540, 1010
Z0, Z1, ZT = 490, 255, 14.5
BR = 38
SUB = 10
BPM = 145
FONT = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
NAMES = ["ROJO", "NARANJA", "AMARILLO", "LIMA", "VERDE", "CELESTE", "AZUL", "VIOLETA", "ROSA", "BLANCO"]
COLS = [(50, 50, 255), (0, 140, 255), (0, 225, 255), (0, 255, 170), (60, 190, 40), (255, 220, 60), (255, 70, 30), (230, 60, 170), (190, 110, 255), (245, 245, 245)]
N = 10


def zone(t): return Z0 - (Z0 - Z1) * min(1.0, t / ZT)


def run(seed, k):
    rng = random.Random(seed)
    P = []
    while len(P) < N:
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(0, 330); p = (CX + r * math.cos(a), CY + r * math.sin(a))
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 2 * BR + 6 for q in P): P.append(p)
    pos = [list(p) for p in P]
    vel = []
    for _ in range(N):
        a = rng.uniform(0, 2 * math.pi); s = rng.uniform(480, 640); vel.append([s * math.cos(a), s * math.sin(a)])
    hp = [100.0] * N; alive = [True] * N
    cool = {}; hits = []; elims = []; last = [None] * N
    dt = 1.0 / (FPS * SUB); frames = []
    for f in range(NF):
        for s in range(SUB):
            t = f / FPS + s * dt; Z = zone(t)
            ids = [i for i in range(N) if alive[i]]
            for i in ids:
                pos[i][0] += vel[i][0] * dt; pos[i][1] += vel[i][1] * dt
                dx, dy = pos[i][0] - CX, pos[i][1] - CY; d = math.hypot(dx, dy)
                if d > Z - BR:
                    nx, ny = dx / d, dy / d
                    pos[i][0] = CX + nx * (Z - BR); pos[i][1] = CY + ny * (Z - BR)
                    vn = vel[i][0] * nx + vel[i][1] * ny
                    if vn > 0: vel[i][0] -= 2 * vn * nx; vel[i][1] -= 2 * vn * ny
            for a_ in range(len(ids)):
                for b_ in range(a_ + 1, len(ids)):
                    i, j = ids[a_], ids[b_]
                    dx, dy = pos[j][0] - pos[i][0], pos[j][1] - pos[i][1]; d = math.hypot(dx, dy)
                    if d < 2 * BR and d > 1e-6:
                        nx, ny = dx / d, dy / d
                        ov = 2 * BR - d
                        pos[i][0] -= nx * ov / 2; pos[i][1] -= ny * ov / 2; pos[j][0] += nx * ov / 2; pos[j][1] += ny * ov / 2
                        rv = (vel[i][0] - vel[j][0]) * nx + (vel[i][1] - vel[j][1]) * ny
                        if rv > 0:
                            vel[i][0] -= rv * nx; vel[i][1] -= rv * ny; vel[j][0] += rv * nx; vel[j][1] += rv * ny
                            if cool.get((i, j), 0) <= t:
                                cool[(i, j)] = t + 0.18
                                dmg = (4.0 + 0.012 * rv) * k
                                hits.append((t, (pos[i][0] + pos[j][0]) / 2, (pos[i][1] + pos[j][1]) / 2, dmg))
                                last[i] = j; last[j] = i
                                for q in (i, j):
                                    hp[q] -= dmg
                                    if hp[q] <= 0 and alive[q]:
                                        alive[q] = False; elims.append((t, q, last[q], pos[q][0], pos[q][1]))
            for i in ids:
                if alive[i]:
                    sp = math.hypot(vel[i][0], vel[i][1])
                    if sp < 520: vel[i][0] *= 520 / sp; vel[i][1] *= 520 / sp
                    elif sp > 880: vel[i][0] *= 880 / sp; vel[i][1] *= 880 / sp
        frames.append(([tuple(p) for p in pos], list(hp), list(alive)))
    return frames, hits, elims


def choose():
    best = None
    for seed in range(1, 400):
        for k in (0.35, 0.45, 0.55, 0.7, 0.85, 1.0, 1.25):
            frames, hits, elims = run(seed, k)
            if len(elims) != N - 1: continue
            first = elims[0][0]; tw = elims[N - 2][0]
            ok = 2.0 <= first <= 4.5 and 15.0 <= tw <= 17.0
            if ok: return seed, k, frames, hits, elims
            sc = abs(tw - 16) + abs(first - 3)
            if best is None or sc < best[0]: best = (sc, seed, k, frames, hits, elims)
    return best[1:]


CACHE = '/tmp/battle_sim.json'
if os.path.exists(CACHE):
    d_ = json.load(open(CACHE)); SEED, K = d_['seed'], d_['k']
    FR, HITS, ELIMS = run(SEED, K)
else:
    SEED, K, FR, HITS, ELIMS = choose()
    json.dump({'seed': SEED, 'k': K}, open(CACHE, 'w'))
TW = ELIMS[N - 2][0]
WIN = [i for i in range(N) if FR[-1][2][i]][0]


def pulse(t, bpm=BPM):
    return math.exp(-((t * bpm / 60.0) % 1.0) * 5.0)


_f = {}
def font(sz):
    sz = int(sz)
    if sz not in _f: _f[sz] = ImageFont.truetype(FONT, sz)
    return _f[sz]


def sprite(text, size, fill=(255, 255, 255), stroke=(20, 10, 40), sw=10):
    f = font(size); tmp = Image.new('RGBA', (8, 8)); d = ImageDraw.Draw(tmp)
    bb = d.textbbox((0, 0), text, font=f, stroke_width=sw); w = bb[2] - bb[0] + 2 * sw + 4; h = bb[3] - bb[1] + 2 * sw + 4
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((sw + 2 - bb[0], sw + 2 - bb[1]), text, font=f, fill=fill + (255,), stroke_width=sw, stroke_fill=stroke + (255,))
    a = np.asarray(im); return np.dstack([a[..., 2], a[..., 1], a[..., 0], a[..., 3]])


def blit(img, spr, cx, cy, s=1.0, al=1.0):
    if s != 1.0:
        w = max(2, int(spr.shape[1] * s)); h = max(2, int(spr.shape[0] * s))
        spr = cv2.resize(spr, (w, h), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    h, w = spr.shape[:2]; x0 = int(cx - w / 2); y0 = int(cy - h / 2)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X0 >= X1 or Y0 >= Y1: return
    sp = spr[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; a = (sp[..., 3:4].astype(np.float32) / 255.0) * al
    roi = img[Y0:Y1, X0:X1]; roi[:] = (roi * (1 - a) + sp[..., :3] * a).astype(np.uint8)


class R:
    def __init__(self):
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.hypot(xx - CX, (yy - CY) * 0.75) / 950.0
        v = np.clip(1.0 - d, 0, 1) ** 1.5
        self.vig = (v[..., None] * np.array([60, 16, 34])[None, None, :]).astype(np.uint8)
        self.trail = np.zeros((H, W, 3), np.uint8)
        self.shake = 0.0; self.fl = 0.0
        self.S_name = [sprite(n, 30, (255, 255, 255), (20, 10, 40), 6) for n in NAMES]
        self.S_left = {n: sprite(f"QUEDAN {n}", 96, (255, 255, 255), (150, 20, 60), 12) for n in range(1, N + 1)}
        self.S_hook = sprite("ELEGÍ TU COLOR", 108, (255, 255, 255), (150, 20, 60), 13)
        self.S_hook2 = sprite("y mirá quién sobrevive", 54, (255, 235, 120), (70, 20, 120), 9)
        self.S_end = sprite("¿ACERTASTE? COMENTÁ", 62, (255, 255, 255), (150, 20, 60), 10)
        self.S_win = sprite(f"¡GANÓ EL {NAMES[WIN]}!", 112, COLS[WIN][::1] if False else (255, 255, 255), tuple(int(c * 0.8) for c in COLS[WIN]), 16)
        self.S_chip = [sprite(n, 40, (255, 255, 255), tuple(int(c * 0.55) for c in COLS[i]), 11) for i, n in enumerate(NAMES)]
        self.S_feed = {}
        for t, q, killer, x, y in ELIMS:
            if killer is None: killer = q
            ko = [e for e in ELIMS if e[1] == killer]
            if ko and abs(ko[0][0] - t) < 0.05: txt_ = f"{NAMES[killer]} y {NAMES[q]} se eliminaron"
            else: txt_ = f"{NAMES[killer]} eliminó a {NAMES[q]}"
            self.S_feed[q] = sprite(txt_, 46, (255, 255, 255), (30, 10, 40), 9)
        rg = random.Random(4)
        self.conf = [(rg.uniform(0, W), rg.uniform(-300, 0), rg.uniform(250, 520), rg.uniform(-60, 60), rg.randrange(N), rg.uniform(0, 6)) for _ in range(90)]
        self.parts = []
        for t, q, killer, x, y in ELIMS:
            rr = random.Random(q * 13 + 1)
            self.parts.append((t, q, x, y, [(rr.uniform(0, 2 * math.pi), rr.uniform(220, 640)) for _ in range(34)]))

    def frame(self, f):
        t = f / FPS; beat = pulse(t)
        pos, hp, alive = FR[f]
        Z = zone(t)
        el_now = [e for e in ELIMS if 0 <= t - e[0] < 0.5]
        if any(0 <= t - e[0] < 1 / FPS + 0.001 for e in ELIMS): self.shake = 1.0; self.fl = 1.0
        self.shake *= 0.86; self.fl *= 0.80
        self.trail = cv2.convertScaleAbs(self.trail, alpha=0.80)
        img = cv2.add(self.vig, (int(24 * beat), 0, int(30 * beat), 0))
        # zona
        mask = np.zeros((H, W), np.uint8); cv2.circle(mask, (CX, CY), int(Z), 255, -1, cv2.LINE_AA)
        dark = cv2.convertScaleAbs(img, alpha=0.5); cv2.copyTo(img, mask, dark); img = dark
        zc = (60, 60, 255) if t > ZT - 4 else (200, 120, 255)
        ring = np.zeros((H, W, 3), np.uint8)
        cv2.circle(ring, (CX, CY), int(Z) + 8, zc, 12 + int(6 * beat), cv2.LINE_AA)
        # bolas
        for i in range(N):
            if not alive[i]: continue
            x, y = pos[i]
            cv2.circle(self.trail, (int(x), int(y)), BR, COLS[i], -1, cv2.LINE_AA)
        img = cv2.add(img, ring); img = cv2.add(img, self.trail)
        gl = cv2.GaussianBlur(cv2.resize(cv2.add(self.trail, ring), (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 6)
        glb = cv2.resize(gl, (W, H), interpolation=cv2.INTER_LINEAR)
        img = cv2.add(img, glb)
        for i in range(N):
            if not alive[i]: continue
            x, y = int(pos[i][0]), int(pos[i][1]); c = COLS[i]
            cv2.circle(img, (x, y), BR + 4, (255, 255, 255), -1, cv2.LINE_AA)
            cv2.circle(img, (x, y), BR, tuple(int(v * 0.8) for v in c), -1, cv2.LINE_AA)
            cv2.circle(img, (x - 4, y - 5), BR - 8, c, -1, cv2.LINE_AA)
            cv2.circle(img, (x - 12, y - 14), 6, (255, 255, 255), -1, cv2.LINE_AA)
        # particulas y onda de las eliminaciones
        for (te, q, x, y, ps) in self.parts:
            dt_ = t - te
            if 0 <= dt_ < 0.9:
                for (a, v) in ps:
                    r_ = v * dt_ * (1 - 0.5 * dt_)
                    cv2.circle(img, (int(x + math.cos(a) * r_), int(y + math.sin(a) * r_)), max(1, int(9 * (1 - dt_ / 0.9))), COLS[q], -1, cv2.LINE_AA)
                cv2.circle(img, (int(x), int(y)), int(40 + 260 * dt_), (255, 255, 255), max(1, int(10 * (1 - dt_ / 0.9))), cv2.LINE_AA)
        # nombres y vida
        for i in range(N):
            if not alive[i]: continue
            x, y = pos[i]
            blit(img, self.S_name[i], x, y - BR - 40)
            hw = 70; frac = max(0.0, hp[i] / 100.0)
            cv2.rectangle(img, (int(x - hw / 2), int(y + BR + 12)), (int(x + hw / 2), int(y + BR + 22)), (30, 20, 40), -1)
            col = (60, int(60 + 195 * frac), int(255 * (1 - frac) + 60 * frac)) if False else (50, int(220 * frac + 30), int(255 * (1 - frac) + 40))
            cv2.rectangle(img, (int(x - hw / 2), int(y + BR + 12)), (int(x - hw / 2 + hw * frac), int(y + BR + 22)), col, -1)
        # confeti del final
        if t > TW:
            for (cx0, cy0, vy, vx, ci, ph) in self.conf:
                tt = t - TW
                cx_ = cx0 + vx * tt + 30 * math.sin(tt * 4 + ph); cy_ = cy0 + vy * tt
                if 0 <= cy_ < H: cv2.rectangle(img, (int(cx_), int(cy_)), (int(cx_) + 14, int(cy_) + 22), COLS[ci], -1)
        # zoom/temblor
        z = 1.0 + 0.018 * beat + 0.035 * self.shake
        ox = 14 * self.shake * math.sin(f * 2.3); oy = 14 * self.shake * math.cos(f * 3.1)
        M = np.array([[z, 0, CX * (1 - z) + ox], [0, z, CY * (1 - z) + oy]], np.float32)
        img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR)
        if self.fl > 0.05: img = cv2.addWeighted(img, 1.0, np.full_like(img, 255), 0.14 * self.fl, 0)
        # HUD
        left = sum(1 for a in alive if a)
        if t < 3.0:
            a = min(1.0, (t + 0.5) / 0.35) * (1 - max(0.0, (t - 2.6) / 0.4))
            blit(img, self.S_hook, 540, 235, max(a, 0.02) * (1 + 0.03 * beat)); blit(img, self.S_hook2, 540, 345, max(a, 0.02))
            for i in range(N):
                cx_ = 130 + (i % 5) * 205; cy_ = 450 + (i // 5) * 62
                cv2.circle(img, (cx_ - 62, cy_), 17, COLS[i], -1, cv2.LINE_AA); cv2.circle(img, (cx_ - 62, cy_), 17, (255, 255, 255), 3, cv2.LINE_AA)
                blit(img, self.S_chip[i], cx_ + 18, cy_, 0.8, a)
        elif t < TW:
            blit(img, self.S_left[left], 540, 235, 1 + 0.05 * beat)
        feed = [e for e in ELIMS if 0 <= t - e[0] < 2.6][-3:] if t < TW else []
        for k_, e in enumerate(feed):
            blit(img, self.S_feed[e[1]], 20 + self.S_feed[e[1]].shape[1] / 2, 340 + k_ * 58, 1.0, min(1.0, (2.6 - (t - e[0])) / 0.6))
        if t > TW + 0.1:
            blit(img, self.S_win, 540, 235, min(1.0, (t - TW) / 0.3 + 0.2) * (1 + 0.04 * beat) * min(1.0, 1000.0 / self.S_win.shape[1]))
            wx, wy = FR[f][0][WIN]
            cv2.circle(img, (int(wx), int(wy)), int(BR + 14 + 6 * beat), (0, 220, 255), 6, cv2.LINE_AA)
            if t > TW + 1.2: blit(img, self.S_end, 540, 345)
        return img


def make_audio(path, seed=5):
    from scipy.signal import lfilter
    sr = 44100; n = int(DUR * sr); rg = np.random.default_rng(seed)
    kb = np.zeros(n, np.float32); bb = np.zeros(n, np.float32); lb = np.zeros(n, np.float32); hb = np.zeros(n, np.float32); fx = np.zeros(n, np.float32)
    def add(buf, sig, t0, g=1.0):
        i = int(t0 * sr)
        if i >= n or i < 0: return
        e = min(n, i + len(sig)); buf[i:e] += sig[:e - i] * g
    def lp(x, fc):
        a_ = 1 - math.exp(-2 * math.pi * fc / sr); return lfilter([a_], [1, -(1 - a_)], x).astype(np.float32)
    def saw(f0, L):
        t = np.arange(int(L * sr)) / sr; return (2 * ((f0 * t) % 1.0) - 1).astype(np.float32)
    beat = 60.0 / BPM; st = beat / 4
    tk = np.arange(int(0.26 * sr)) / sr
    kick = (np.sin(2 * np.pi * (46 * tk + 110 * (1 - np.exp(-tk * 38)) / 38)) * np.exp(-tk * 9.5) + 0.35 * rg.standard_normal(len(tk)) * np.exp(-tk * 200)).astype(np.float32)
    th = np.arange(int(0.045 * sr)) / sr; chat = rg.standard_normal(len(th)).astype(np.float32) * np.exp(-th * 110)
    to = np.arange(int(0.16 * sr)) / sr; ohat = rg.standard_normal(len(to)).astype(np.float32) * np.exp(-to * 22)
    roots = [55.0, 55.0, 65.41, 49.0]
    nbeats = int(DUR / beat) + 1
    for b in range(nbeats):
        t0 = b * beat
        add(kb, kick, t0, 1.0)
        add(hb, ohat, t0 + beat / 2, 0.30)
        add(hb, chat, t0 + st, 0.07); add(hb, chat, t0 + 3 * st, 0.07)
        f0 = roots[(b // 4) % 4]
        for k in (1, 2, 3):
            L = st * 0.92; fc = 260 + 900 * (0.5 + 0.5 * math.sin(t0 * 0.9 + k))
            note = lp(saw(f0, L), fc) * np.exp(-np.arange(int(L * sr)) / sr * 7).astype(np.float32)
            add(bb, note, t0 + k * st, 0.55)
        if t0 >= 2.4:
            sc = [220.0, 261.63, 329.63, 293.66, 392.0, 329.63, 440.0, 392.0, 523.25, 440.0, 392.0, 329.63]
            for k in range(4):
                if (b + k) % 4 == 3: continue
                fr = sc[(b * 4 + k * 3) % len(sc)] * (2 if (t0 > TW - 5 and k % 2) else 1); L = st * 1.4
                env = np.exp(-np.arange(int(L * sr)) / sr * 11).astype(np.float32)
                add(lb, lp(saw(fr, L), 700 + 2600 * (0.5 + 0.5 * math.sin(t0 * 0.7))) * env, t0 + k * st, 0.30)
    # sidechain: todo menos el bombo se agacha con cada golpe
    tt = np.arange(n) / sr; ph = (tt % beat)
    duck = (1 - 0.88 * np.exp(-ph / 0.085)).astype(np.float32)
    bb *= duck; lb *= duck
    # subida de tension y redoble antes del ganador
    ln = int(4.0 * sr); nz = rg.standard_normal(ln).astype(np.float32) * (np.linspace(0, 1, ln) ** 2)
    add(fx, nz - lp(nz, 250), TW - 4.0, 0.30)
    for k in range(int(2.0 / (st / 2))):
        tr = TW - 2.0 + k * st / 2; tn = np.arange(int(0.07 * sr)) / sr
        add(fx, rg.standard_normal(len(tn)).astype(np.float32) * np.exp(-tn * 35), tr, 0.18 + 0.25 * k / 38)
    # golpes, eliminaciones y victoria
    last = -1
    for (t, x, y, dmg) in HITS:
        if t - last < 0.07: continue
        last = t; tn = np.arange(int(0.1 * sr)) / sr; fr = 180 + 4 * dmg
        add(fx, (np.sin(2 * np.pi * fr * tn) * np.exp(-tn * 32)).astype(np.float32), t, 0.22)
    for (t, q, kq, x, y) in ELIMS:
        te = np.arange(int(0.8 * sr)) / sr
        add(fx, (np.sin(2 * np.pi * (110 * te - 60 * te) * te) * np.exp(-te * 5) + 0.7 * rg.standard_normal(len(te)) * np.exp(-te * 8)).astype(np.float32), t, 0.5)
        tz = np.arange(int(0.4 * sr)) / sr
        add(fx, (np.sin(2 * np.pi * (1200 - 2000 * tz) * tz) * np.exp(-tz * 6)).astype(np.float32), t, 0.22)
    for k_, fr in enumerate([523.25, 659.25, 783.99, 1046.5, 1318.5]):
        tf = np.arange(int(0.6 * sr)) / sr
        add(fx, ((np.sin(2 * np.pi * fr * tf) + 0.4 * np.sin(2 * np.pi * 2 * fr * tf)) * np.exp(-tf * 4)).astype(np.float32), TW + 0.08 * k_, 0.26)
    add(kb, kick, TW, 1.0)
    out = kb * 0.95 + bb + lb + hb + fx
    out = np.tanh(out * 1.25); out = out / max(1e-6, np.abs(out).max()) * 0.92
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())


if __name__ == '__main__':
    cmd = sys.argv[1]
    print('seed', SEED, 'k', K, 'primera baja', round(ELIMS[0][0], 2), 'ganador a los', round(TW, 2), NAMES[WIN], 'bajas', len(ELIMS), file=sys.stderr)
    if cmd == 'preview':
        ts = [float(x) for x in sys.argv[2:]]; want = {int(t * FPS): t for t in ts}; r = R(); got = {}
        for f in range(max(want) + 1):
            im = r.frame(f)
            if f in want: got[f] = cv2.resize(im, (360, 640))
        cv2.imwrite('/home/claude/work/pv8.jpg', np.hstack([got[k] for k in sorted(got)]), [cv2.IMWRITE_JPEG_QUALITY, 88]); print('ok')
    elif cmd == 'audio':
        make_audio(sys.argv[2]); print('audio ok')
    else:
        out = sys.argv[2]; wav = sys.argv[3]; tmp = out + '.tmp.mp4'
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                                '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        r = R()
        for f in range(NF): ffm.stdin.write(r.frame(f).tobytes())
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
