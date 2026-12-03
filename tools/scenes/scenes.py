import sys, math, os, subprocess
sys.path.insert(0, '/home/claude/work')
import quiz as Q
from quiz import *
from PIL import Image, ImageDraw, ImageChops
import numpy as np

CUR = [None]
_g = {}
def grad(top, bot):
    k = (tuple(top), tuple(bot))
    if k not in _g:
        g = np.linspace(0, 1, H * S)[:, None]
        col = (np.array(top)[None, :] * (1 - g) + np.array(bot)[None, :] * g).astype(np.uint8)
        _g[k] = Image.fromarray(np.repeat(col[:, None, :], W * S, axis=1))
    return _g[k].copy()

def dark(c, k=0.62): return tuple(int(x * k) for x in c)
def chip(d, cx, cy, w, h, s, col, txt, size, tc=WH):
    if s <= 0.02: return
    R(d, cx - w / 2 * s, cy - h / 2 * s + 8, cx + w / 2 * s, cy + h / 2 * s + 8, h / 2 * s, dark(col))
    R(d, cx - w / 2 * s, cy - h / 2 * s, cx + w / 2 * s, cy + h / 2 * s, h / 2 * s, col)
    T(d, cx, cy + 2, txt, size * s, tc)
def confetti(d, t, t0):
    if t < t0: return
    tr = t - t0
    for x0, y0, vy, vx, c, sz, ph in Q.CONF:
        x = x0 + vx * tr; y = y0 + vy * tr
        if -20 < y < H + 20:
            a = ph + tr * 4
            P(d, [(x + sz * math.cos(a + k * math.pi / 2), y + sz * math.sin(a + k * math.pi / 2)) for k in range(4)], c)
def cloudc(d, x, y, s, col):
    for dx, dy, rr in [(-110, 10, 60), (-30, -30, 78), (60, -10, 66), (130, 15, 52), (0, 25, 70)]:
        E(d, x + dx * s * 1.2, y + dy * s * 1.2, rr * s * 1.2, rr * s * 1.2, col)

# ---------------- 1. MEZCLAS MÁGICAS ----------------
def lens(img, c1, c2, r, color):
    x0 = max(c1[0], c2[0]) - r; x1 = min(c1[0], c2[0]) + r
    if x1 <= x0 or r <= 2: return
    y0 = c1[1] - r; y1 = c1[1] + r
    bx0, by0 = int(x0 * S), int(y0 * S); bw, bh = int((x1 - x0) * S) + 2, int((y1 - y0) * S) + 2
    m1 = Image.new('L', (bw, bh), 0); m2 = Image.new('L', (bw, bh), 0)
    ImageDraw.Draw(m1).ellipse([(c1[0] - r - x0) * S, (c1[1] - r - y0) * S, (c1[0] + r - x0) * S, (c1[1] + r - y0) * S], fill=255)
    ImageDraw.Draw(m2).ellipse([(c2[0] - r - x0) * S, (c2[1] - r - y0) * S, (c2[0] + r - x0) * S, (c2[1] + r - y0) * S], fill=255)
    img.paste(Image.new('RGB', (bw, bh), color), (bx0, by0), ImageChops.multiply(m1, m2))
def leaf(d, cx, cy, r):
    pts = []
    for k in range(40):
        a = 2 * math.pi * k / 40; x = r * math.cos(a); y = r * 0.5 * math.sin(a)
        pts.append((cx + x * math.cos(-0.8) - y * math.sin(-0.8), cy + x * math.sin(-0.8) + y * math.cos(-0.8)))
    P(d, pts, (70, 175, 80))
    L(d, [(cx - r * 0.8 * math.cos(0.8), cy + r * 0.8 * math.sin(0.8)), (cx + r * 0.8 * math.cos(0.8), cy - r * 0.8 * math.sin(0.8))], (40, 120, 55), max(2, r * 0.07))
def frog(d, cx, cy, r):
    G = (105, 200, 85)
    E(d, cx, cy + r * 0.15, r * 0.95, r * 0.72, G)
    for sx in (-1, 1):
        E(d, cx + sx * r * 0.5, cy - r * 0.5, r * 0.3, r * 0.3, G); E(d, cx + sx * r * 0.5, cy - r * 0.5, r * 0.2, r * 0.2, WH); E(d, cx + sx * r * 0.5, cy - r * 0.48, r * 0.1, r * 0.1, DK)
    d.arc([(cx - r * 0.45) * S, (cy - r * 0.05) * S, (cx + r * 0.45) * S, (cy + r * 0.5) * S], 15, 165, fill=(40, 110, 50), width=max(2, int(r * 0.07 * S)))
def tree(d, cx, cy, r):
    R(d, cx - r * 0.16, cy + r * 0.1, cx + r * 0.16, cy + r * 0.95, 4, (130, 90, 60))
    for dx, dy, rr in [(-0.4, -0.05, 0.5), (0.4, -0.05, 0.5), (0, -0.45, 0.58)]:
        E(d, cx + dx * r, cy + dy * r, rr * r, rr * r, (55, 155, 70))

def frame_mix(t):
    img = grad((255, 243, 224), (255, 214, 196)); CUR[0] = img; d = ImageDraw.Draw(img)
    for i in range(14): E(d, (i * 173) % 1080, 300 + (i * 257) % 1300, 40 + (i % 4) * 14, 40 + (i % 4) * 14, (255, 232, 205))
    chip(d, 540, 150, 720, 86, pop(t, 0.0), (150, 90, 220), "MEZCLAS MÁGICAS", 44)
    fade = 1 - ease((t - 4.8) / 0.3)
    p = ease((t - 5.0) / 1.6)
    bx = 300 + 140 * p; yx = 780 - 140 * p
    out = 1 - ease((t - 9.0) / 0.8)
    sb = pop(t, 1.5) * out; sy = pop(t, 2.3) * out
    R0 = 200
    E(d, bx, 800, R0 * sb, R0 * sb, (60, 130, 255))
    E(d, yx, 800, R0 * sy, R0 * sy, (255, 205, 40))
    if 5.6 <= t < 9.8:
        green = t >= 7.0
        lens(img, (bx, 800), (yx, 800), R0 * min(sb, sy), (60, 190, 90) if green else (255, 255, 255))
        if not green: T(d, 540, 800, "?", 120, (150, 90, 220))
    if 7.0 <= t < 9.0:
        for i in range(6):
            a = i * math.pi / 3 + t; sc = 0.5 + 0.5 * math.sin(t * 6 + i)
            star(d, 540 + math.cos(a) * 190, 800 + math.sin(a) * 160, 30 * sc * pop(t, 7.0), (255, 215, 60))
    pl = pop(t, 2.8) * (1 - ease((t - 4.8) / 0.3))
    T(d, 540, 800, "+", 160 * pl, (80, 60, 110))
    ls = pop(t, 1.8) * fade
    T(d, 300, 1070, "AZUL", 62 * ls, (40, 90, 200), stroke=7 * ls, sfill=WH)
    ls = pop(t, 2.6) * fade
    T(d, 780, 1070, "AMARILLO", 62 * ls, (200, 140, 0), stroke=7 * ls, sfill=WH)
    gp = pop(t, 9.2, 0.6)
    if gp > 0.02:
        E(d, 540, 800, 230 * gp, 230 * gp, (60, 190, 90))
        blink = (t % 3.0) < 0.12
        for sx in (-1, 1):
            if blink: L(d, [(540 + sx * 75 - 22, 770), (540 + sx * 75 + 22, 770)], DK, 8)
            else: E(d, 540 + sx * 75, 770, 24 * gp, 28 * gp, DK); E(d, 540 + sx * 75 + 7, 762, 8 * gp, 8 * gp, WH)
        d.arc([(540 - 70 * gp) * S, (810 - 20 * gp) * S, (540 + 70 * gp) * S, (810 + 60 * gp) * S], 20, 160, fill=DK, width=int(9 * S))
    T(d, 540, 1110, "= VERDE", 130 * pop(t, 7.3), (40, 150, 70), stroke=11 * pop(t, 7.3), sfill=WH)
    for i, (x, fn, lab, t0) in enumerate([(220, leaf, "hoja", 10.8), (540, frog, "rana", 11.3), (860, tree, "árbol", 11.8)]):
        s = pop(t, t0)
        if s > 0.02:
            E(d, x, 1250, 105 * s, 105 * s, WH); fn(d, x, 1250, 72 * s)
            T(d, x, 1385, lab, 44 * s, (60, 70, 90))
    pipo(d, 540, 1525, 54, t, wave=True, happy=(t >= 7.0))
    confetti(d, t, 9.3)
    return img.reduce(S)

# ---------------- 2. PIPO EXPLICA: ciclo del agua ----------------
def frame_water(t):
    img = Q.background(); CUR[0] = img; d = ImageDraw.Draw(img)
    chip(d, 540, 150, 520, 86, pop(t, 0.0), (225, 80, 160), "PIPO EXPLICA", 44)
    T(d, 540, 255, "El ciclo del agua", 66 * pop(t, 0.2), WH, stroke=8)
    sun = pop(t, 0.3)
    E(d, 880, 520, 90 * sun, 90 * sun, (255, 215, 60))
    for i in range(12):
        a = t * 0.6 + i * math.pi / 6
        L(d, [(880 + math.cos(a) * 120 * sun, 520 + math.sin(a) * 120 * sun), (880 + math.cos(a) * 155 * sun, 520 + math.sin(a) * 155 * sun)], (255, 190, 40), 12 * sun)
    P(d, [(20, 1300), (260, 760), (500, 1300)], (140, 130, 125)); P(d, [(229, 830), (260, 760), (291, 830)], WH)
    sea = [(x, 1300 + 8 * math.sin(t * 2 + x / 60)) for x in range(0, 1110, 30)] + [(1080, 1470), (0, 1470)]
    P(d, sea, (45, 135, 225))
    sea2 = [(x, 1345 + 6 * math.sin(t * 2.4 + x / 50 + 1)) for x in range(0, 1110, 30)] + [(1080, 1470), (0, 1470)]
    P(d, sea2, (70, 160, 240))
    E(d, 170, 1320, 440, 130, (110, 195, 100))
    R(d, -20, 1460, 1100, 1960, 0, (110, 195, 100))
    cl_s = 0.25 + 0.95 * ease((t - 5.0) / 3.0) if t >= 5.0 else 0
    ccx = 620 - 200 * ease((t - 8.2) / 1.0); g = ease((t - 8.4) / 0.8)
    ccol = (int(255 - 105 * g), int(255 - 95 * g), int(255 - 70 * g))
    if 2.2 <= t < 8.7:
        for i in range(20):
            ph = ((t * 1.0 + i * 0.15) % 3.0) / 3.0
            y = 1300 - 580 * ph; x = 540 + (i * 41) % 420 + 16 * math.sin(t * 3 + i)
            if t < 5.0 or y > 760:
                E(d, x, y, 13, 19, (255, 255, 255)); E(d, x, y, 10, 15, (70, 150, 240))
    if cl_s > 0.02: cloudc(d, ccx, 640, cl_s, ccol)
    if 8.6 <= t < 12.8:
        for i in range(26):
            x = ccx - 170 + (i * 53) % 340; y = 750 + ((t * 520 + i * 83) % 540)
            if y < 1290: L(d, [(x, y), (x - 10, y + 30)], (80, 150, 240), 8)
    if t >= 10.5:
        s = pop(t, 10.5, 0.5)
        L(d, [(258, 1030), (236, 1120), (286, 1205), (352, 1272), (440, 1305)], (70, 150, 235), 24 * s)
    steps = [(2.2, 5.4, "1", "Evaporación", (255, 150, 40)), (5.4, 8.4, "2", "Condensación", (150, 110, 230)), (8.4, 11.0, "3", "Precipitación", (60, 140, 235)), (11.0, 13.0, "4", "Recolección", (50, 170, 110))]
    for a, b, n, lab, col in steps:
        if a <= t < b:
            s = pop(t, a, 0.3)
            chip(d, 540, 390, 760, 100, s, col, "      " + lab, 54)
            E(d, 540 - 300 * s, 390, 38 * s, 38 * s, WH); T(d, 540 - 300 * s, 392, n, 46 * s, col)
    if t >= 13.0: T(d, 540, 390, "¡Y vuelve a empezar!", 66 * pop(t, 13.0), (255, 130, 30), stroke=8 * pop(t, 13.0), sfill=WH)
    pipo(d, 150, 1430, 58, t, wave=(t >= 13.0), happy=(t >= 8.4), up=(t < 8.4))
    return img.reduce(S)

# ---------------- 3. DIBUJÁ CON PIPO ----------------
def pencil(d, x, y):
    u = (0.42, -0.91); n = (0.91, 0.42)
    def pt(a, b): return (x + u[0] * a + n[0] * b, y + u[1] * a + n[1] * b)
    P(d, [pt(0, 0), pt(45, 13), pt(45, -13)], (240, 200, 150))
    P(d, [pt(0, 0), pt(12, 3.5), pt(12, -3.5)], (60, 50, 70))
    P(d, [pt(45, 13), pt(170, 13), pt(170, -13), pt(45, -13)], (255, 205, 50))
    P(d, [pt(170, 13), pt(195, 12), pt(195, -12), pt(170, -13)], (255, 150, 170))
def partial(d, pts, f, col, w, closed=False):
    if closed: pts = pts + [pts[0]]
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    target = sum(segs) * clamp(f); acc = 0; out = [pts[0]]
    for i, sl in enumerate(segs):
        if acc + sl <= target + 1e-6: out.append(pts[i + 1]); acc += sl
        else:
            r = (target - acc) / sl
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * r, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * r)); break
    if len(out) > 1: L(d, out, col, w)
    return out[-1]
def tri_scaled(pts, s):
    cx = sum(p[0] for p in pts) / 3; cy = sum(p[1] for p in pts) / 3
    return [(cx + (x - cx) * s, cy + (y - cy) * s) for x, y in pts]

EARL = [(340, 890), (335, 690), (475, 815)]; EARR = [(740, 890), (745, 690), (605, 815)]
INL = [(365, 860), (360, 735), (452, 815)]; INR = [(715, 860), (720, 735), (628, 815)]
WHISK = [((420, 1078), (285, 1040)), ((420, 1094), (280, 1098)), ((425, 1110), (295, 1155)), ((660, 1078), (795, 1040)), ((660, 1094), (800, 1098)), ((655, 1110), (785, 1155))]
INK = (55, 45, 70)

def frame_draw(t):
    img = grad((255, 248, 214), (255, 236, 186)); CUR[0] = img; d = ImageDraw.Draw(img)
    for x in range(0, 1081, 90): L(d, [(x, 0), (x, 1920)], (247, 234, 190), 3)
    for y in range(0, 1921, 90): L(d, [(0, y), (1080, y)], (247, 234, 190), 3)
    chip(d, 540, 150, 720, 86, pop(t, 0.0), (255, 130, 60), "DIBUJÁ CON PIPO", 44)
    R(d, 90, 600, 990, 1470, 60, (215, 200, 160)); R(d, 90, 590, 990, 1460, 60, WH)
    if t < 1.5:
        s = pop(t, 0.3) * (1 - ease((t - 1.3) / 0.2))
        T(d, 540, 1020, "Vamos a dibujar\nun gato", 72 * s, (80, 70, 110), step=1.25)
    st = [(1.5, 3.3, "1", "Círculo"), (3.5, 5.3, "2", "Orejas"), (5.5, 7.0, "3", "Ojos"), (7.2, 8.8, "4", "Nariz y boca"), (9.0, 10.7, "5", "Bigotes"), (10.9, 13.0, "6", "¡A colorear!")]
    for a, b, n, lab in st:
        if a <= t < b + 0.15:
            s = pop(t, a, 0.3)
            chip(d, 640, 380, 560, 96, s, (110, 90, 220), "      " + lab, 50)
            E(d, 640 - 225 * s, 380, 36 * s, 36 * s, WH); T(d, 640 - 225 * s, 382, n, 44 * s, (110, 90, 220))
    tip = None
    # --- rellenos de color (paso 6) ---
    hp = pop(t, 10.9, 0.5)
    if hp > 0.02: E(d, 540, 1010, 230 * hp, 200 * hp, (150, 160, 178))
    ep = pop(t, 11.3, 0.4)
    if ep > 0.02:
        P(d, tri_scaled(EARL, ep), (150, 160, 178)); P(d, tri_scaled(EARR, ep), (150, 160, 178))
    ip = pop(t, 11.7, 0.4)
    if ip > 0.02:
        P(d, tri_scaled(INL, ip), (255, 170, 185)); P(d, tri_scaled(INR, ip), (255, 170, 185))
    mp = pop(t, 12.0, 0.4)
    if mp > 0.02: E(d, 540, 1088, 120 * mp, 80 * mp, (226, 231, 239))
    sp = pop(t, 12.3, 0.4)
    if sp > 0.02:
        for k in (-1, 0, 1): L(d, [(540 + k * 40, 825), (540 + k * 32, 825 + 55 * sp)], (110, 120, 140), 12)
    # --- contornos ---
    f1 = (t - 1.5) / 1.8
    if t >= 1.5:
        fh = clamp(f1)
        if fh > 0:
            d.arc([(540 - 230) * S, (1010 - 200) * S, (540 + 230) * S, (1010 + 200) * S], -90, -90 + 360 * fh, fill=INK, width=int(12 * S))
            if fh < 1:
                a = math.radians(-90 + 360 * fh); tip = (540 + 230 * math.cos(a), 1010 + 200 * math.sin(a))
    f2 = (t - 3.5) / 1.8
    if t >= 3.5:
        e1 = partial(d, EARL, clamp(f2 * 2), INK, 12, True)
        if f2 > 0.5: e2 = partial(d, EARR, clamp(f2 * 2 - 1), INK, 12, True)
        if 0 < f2 < 1: tip = e1 if f2 <= 0.5 else e2
    if t >= 5.5:
        for k, x in enumerate((455, 625)):
            s = pop(t, 5.5 + k * 0.4, 0.3)
            E(d, x, 985, 30 * s, 34 * s, INK)
            if t >= 12.4: E(d, x + 9, 972, 9, 9, WH)
    f4 = (t - 7.2) / 1.6
    if t >= 7.2:
        P(d, [(521, 1046), (559, 1046), (540, 1070)], (240, 120, 150)) if t >= 7.2 else None
        for k, cx in enumerate((516, 564)):
            ff = clamp(f4 * 2 - k)
            if ff > 0: d.arc([(cx - 24) * S, (1070 - 0) * S, (cx + 24) * S, (1118) * S], 0, 180 * ff, fill=INK, width=int(10 * S))
        if 0 < f4 < 1:
            k = 0 if f4 < 0.5 else 1; ff = clamp(f4 * 2 - k); a = math.radians(180 * ff)
            cx = (516, 564)[k]; tip = (cx + 24 * math.cos(a), 1094 + 24 * math.sin(a))
    f5 = (t - 9.0) / 1.7
    if t >= 9.0:
        for i, (a, b) in enumerate(WHISK):
            ff = clamp(f5 * 6 - i)
            if ff > 0:
                e = partial(d, [a, b], ff, INK, 8)
                if 0 < ff < 1: tip = e
    if tip is not None and t < 10.8: pencil(d, tip[0], tip[1])
    pipo(d, 170, 400, 75, t, wave=(t >= 13.2), happy=(t >= 10.9))
    if t >= 13.2:
        s = pop(t, 13.2)
        T(d, 540, 1560, "¡LISTO!", 130 * s, (255, 130, 30), stroke=11 * s, sfill=WH)
    confetti(d, t, 13.2)
    return img.reduce(S)

FR = {'mix': frame_mix, 'water': frame_water, 'draw': frame_draw}
NAME = None
def f(i): return FR[NAME](i / FPS).tobytes()

if __name__ == '__main__':
    from multiprocessing import Pool
    NAME = sys.argv[2]
    if sys.argv[1] == 'preview':
        ts = [float(x) for x in sys.argv[3:]]
        ims = [FR[NAME](t).resize((360, 640)) for t in ts]
        sheet = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im, (i * 360, 0))
        sheet.save(f'/home/claude/work/pv_{NAME}.jpg', quality=88)
    else:
        out = sys.argv[3]; tmp = out + '.tmp.mp4'
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', f'/home/claude/work/audio_{NAME}.wav', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as p:
            for b in p.imap(f, range(int(DUR * FPS)), chunksize=4): ffm.stdin.write(b)
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
