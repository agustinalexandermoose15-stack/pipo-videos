"""Video visual 'Lluvia de colores': bolitas caen entre clavijas y se ordenan por color en 6 frascos."""
import sys, math, os, subprocess, json
sys.path.insert(0, '/home/claude/work')
import numpy as np
import scenes2 as S2
import scenes as SC
from scenes2 import *
from scenes import *
from PIL import Image, ImageDraw

BPM5 = 138
DUR5 = 21.0
NF = int(DUR5 * FPS)
NB = 130
R_ = 24.0; G_ = 1900.0; SUB = 6; DT = 1.0 / (FPS * SUB)
PR = 16.0
WALL_TOP = 1290; FLOOR = 1800
BINW = 180
PEGS = []
for i in range(8):
    y = 480 + i * 100
    xs = [120 + k * 120 for k in range(8)] if i % 2 == 0 else [180 + k * 120 for k in range(7)]
    for x in xs: PEGS.append((x, y))
NPEG = len(PEGS)
for k in range(1, 6): PEGS.append((k * BINW, WALL_TOP))      # tapas de las paredes
PEGS = np.array(PEGS, dtype=float)
PALS = [((120, 200, 255), (255, 230, 150)), ((255, 160, 200), (255, 215, 140)), ((140, 230, 190), (120, 190, 255)),
        ((190, 150, 255), (255, 170, 190)), ((255, 205, 100), (255, 140, 120))]
CACHE = '/tmp/plinko_sim.npz'


def simulate():
    rg = np.random.default_rng(3)
    spawn_t = 0.4 + np.arange(NB) * (16.5 / NB)
    spawn_x = np.clip(rg.normal(540, 150, NB), 100, 980)
    P = np.full((NB, 2), np.nan); V = np.zeros((NB, 2)); alive = np.zeros(NB, bool)
    out = np.full((NF, NB, 2), np.nan, np.float32)
    hits = []; land = {}
    for f in range(NF):
        out[f] = P
        for s in range(SUB):
            t = f / FPS + s * DT
            for i in np.where((~alive) & (spawn_t <= t))[0]:
                P[i] = (spawn_x[i], -30.0); V[i] = (rg.uniform(-60, 60), 200.0); alive[i] = True
            idx = np.where(alive)[0]
            if len(idx) == 0: continue
            p = P[idx].copy(); v = V[idx].copy()
            v[:, 1] += G_ * DT; p += v * DT
            # clavijas
            d = p[:, None, :] - PEGS[None, :, :]
            dist = np.sqrt((d ** 2).sum(-1))
            ii, jj = np.where(dist < R_ + PR)
            for a, b in zip(ii, jj):
                nv = d[a, b] / max(dist[a, b], 1e-6)
                p[a] = PEGS[b] + nv * (R_ + PR)
                vn = v[a] @ nv
                if vn < 0:
                    v[a] -= 1.55 * vn * nv; v[a, 0] += rg.uniform(-25, 25)
                    if b < NPEG: hits.append((t, int(b)))
            # paredes de los frascos
            for k in range(1, 6):
                xw = k * BINW
                m = (p[:, 1] > WALL_TOP) & (np.abs(p[:, 0] - xw) < R_ + PR)
                if m.any():
                    sg = np.where(p[m, 0] >= xw, 1.0, -1.0)
                    p[m, 0] = xw + sg * (R_ + PR)
                    v[m, 0] = np.where(v[m, 0] * sg < 0, -v[m, 0] * 0.3, v[m, 0])
            m = p[:, 0] < R_; p[m, 0] = R_; v[m, 0] = np.abs(v[m, 0]) * 0.4
            m = p[:, 0] > 1080 - R_; p[m, 0] = 1080 - R_; v[m, 0] = -np.abs(v[m, 0]) * 0.4
            m = p[:, 1] > FLOOR - R_; p[m, 1] = FLOOR - R_; v[m, 1] = -np.abs(v[m, 1]) * 0.15; v[m, 0] *= 0.7
            # bolita contra bolita
            n = len(idx)
            if n > 1:
                for _ in range(2):
                    D = p[:, None, :] - p[None, :, :]
                    dd = np.sqrt((D ** 2).sum(-1)) + np.eye(n) * 1e9
                    ov = np.clip(2 * R_ - dd, 0, None)
                    nvec = D / dd[..., None]
                    p += (0.5 * ov[..., None] * nvec).sum(1) * 0.9
                    vrel = ((v[:, None, :] - v[None, :, :]) * nvec).sum(-1)
                    con = (ov > 0) & (vrel < 0)
                    v += ((-(1 + 0.25) * 0.5 * vrel * con)[..., None] * nvec).sum(1)
            v *= 0.9995
            low = (p[:, 1] > WALL_TOP) & (np.hypot(v[:, 0], v[:, 1]) < 45)
            v[low] *= 0.85
            P[idx] = p; V[idx] = v
            for j, i in enumerate(idx):
                if i not in land and p[j, 1] > 1450: land[i] = t
    return out, hits, land


def load():
    if os.path.exists(CACHE):
        z = np.load(CACHE, allow_pickle=True)
        return z['out'], [tuple(x) for x in z['hits']], dict(z['land'].item())
    out, hits, land = simulate()
    np.savez(CACHE, out=out, hits=np.array(hits, dtype=float), land=np.array(land, dtype=object))
    return out, hits, land


POS, HITS, LAND = load()
FINAL = np.nan_to_num(POS[-1][:, 0], nan=540.0)
BIN = np.clip((FINAL // BINW).astype(int), 0, 5)
GLOW = np.zeros((NF, NPEG))
for t, b in HITS:
    b = int(b)
    f0 = int(t * FPS)
    for k in range(10):
        if f0 + k < NF: GLOW[f0 + k, b] = max(GLOW[f0 + k, b], math.exp(-k / 3.0))


def post(im, t):
    z = 1 + 0.018 * pulse(t, BPM5)
    w = int(W / z); h = int(H / z); x0 = (W - w) // 2; y0 = (H - h) // 2
    return im.crop((x0, y0, x0 + w, y0 + h)).resize((W, H), Image.BILINEAR)


def frame_rain(t):
    f = min(NF - 1, int(t * FPS))
    pal = PALS[int(t / 1.9) % len(PALS)]
    img = grad(*pal); SC.CUR[0] = img; S2.CUR[0] = img; d = ImageDraw.Draw(img)
    rays(d, t, 540, 700, tuple(min(255, c + 20) for c in pal[0]))
    # frascos
    for k in range(6):
        col = RAINBOW[k]
        R(d, k * BINW + 16, WALL_TOP, (k + 1) * BINW - 16, FLOOR + 14, 20, tuple(int(c * 0.55 + 255 * 0.45) for c in col))
    for k in range(1, 6): R(d, k * BINW - PR, WALL_TOP, k * BINW + PR, FLOOR + 14, PR, (250, 250, 255))
    for k in range(6): R(d, k * BINW + 12, FLOOR - 6, (k + 1) * BINW - 12, FLOOR + 14, 8, RAINBOW[k])
    # clavijas
    for j in range(NPEG):
        g = GLOW[f, j]; x, y = PEGS[j]
        E(d, x, y, PR + 6 * g, PR + 6 * g, (255, int(255 - 25 * g), int(255 - 160 * g)))
        E(d, x - 4, y - 4, 5, 5, (255, 255, 255))
    # bolitas
    for i in range(NB):
        x, y = POS[f, i]
        if x != x: continue
        col = RAINBOW[BIN[i]]
        E(d, x, y, R_, R_, dark(col, 0.75)); E(d, x, y - 1.5, R_ - 2, R_ - 2, col); E(d, x - 8, y - 9, 7, 5, tuple(min(255, c + 90) for c in col))
    for k in range(6, 6 + 5): pass
    for k in range(5): E(d, (k + 1) * BINW, WALL_TOP, PR, PR, (250, 250, 255))
    if t < 2.2:
        fd = 1 - ease((t - 1.9) / 0.3)
        chip(d, 540, 200, 900, 120, pop(t, 0.1) * fd, (255, 120, 60), "¡LLUVIA DE COLORES!", 60)
    if t > DUR5 - 2.0:
        confetti(d, t, DUR5 - 2.0)
        T(d, 540, 250, "¡OTRA VEZ!", 120 * pop(t, DUR5 - 2.0) * (1 + 0.05 * pulse(t, BPM5)), WH, stroke=12, sfill=(60, 80, 150))
    return post(img.reduce(S), t)


SC.FR.update({'rain': frame_rain})
def f5(i): return frame_rain(i / FPS).tobytes()


def events():
    ev = [["whoosh", 0.05, 0.9, 0.25], ["pop", 0.1, 0.4]]
    last = -1
    for t in sorted(LAND.values()):
        if t - last >= 0.1: ev.append(["bubble", round(t, 3), 0.16]); last = t
    ev += [["pop", round(DUR5 - 2.0, 2), 0.35], ["ding", round(DUR5 - 2.0, 2), 0.25], ["sparkle", round(DUR5 - 1.7, 2), 0.2]]
    return ev


if __name__ == '__main__':
    from multiprocessing import Pool
    cmd = sys.argv[1]
    if cmd == 'preview':
        ts = [float(x) for x in sys.argv[2:]]
        ims = [frame_rain(t).resize((360, 640)) for t in ts]
        sheet = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im, (i * 360, 0))
        sheet.save('/home/claude/work/pv5_rain.jpg', quality=88)
        print('bins', np.bincount(BIN, minlength=6), 'aterrizadas', len(LAND), 'de', NB)
    elif cmd == 'events':
        json.dump(events(), open(sys.argv[2], 'w')); print('eventos', len(events()))
    else:
        out = sys.argv[2]; wav = sys.argv[3]; tmp = out + '.tmp.mp4'; n = int(DUR5 * FPS)
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', wav, '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as p:
            for b in p.imap(f5, range(n), chunksize=4): ffm.stdin.write(b)
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
