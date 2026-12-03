import sys, math, os, subprocess
sys.path.insert(0, '/home/claude/work')
import scenes2 as S2
import scenes as SC
from scenes2 import *
from scenes import *
from PIL import Image, ImageDraw

BPM3 = {'truck': 118, 'candy': 122, 'count': 116}
DURS3 = {'truck': 22.0, 'candy': 24.0, 'count': 22.0}
S2.BPM.update(BPM3); S2.DURS.update(DURS3)
PAL = [RED, ORA, YEL, GRN, BLUE, VIO]

def pipo_head(d, cx, cy, r):
    for sx in (-1, 1):
        P(d, [(cx + sx * r * 0.85, cy - r * 0.25), (cx + sx * r * 0.75, cy - r * 1.4), (cx + sx * r * 0.12, cy - r * 0.8)], OR)
        P(d, [(cx + sx * r * 0.7, cy - r * 0.45), (cx + sx * r * 0.66, cy - r * 1.08), (cx + sx * r * 0.28, cy - r * 0.78)], PK)
    E(d, cx, cy, r, r * 0.88, OR); E(d, cx, cy + r * 0.3, r * 0.72, r * 0.5, WH)
    for sx in (-1, 1):
        E(d, cx + sx * r * 0.38, cy - r * 0.08, r * 0.15, r * 0.17, DK); E(d, cx + sx * r * 0.43, cy - r * 0.14, r * 0.05, r * 0.05, WH)
    E(d, cx, cy + r * 0.12, r * 0.12, r * 0.08, DK)
    d.arc([(cx - r * 0.2) * S, (cy + r * 0.12) * S, (cx + r * 0.2) * S, (cy + r * 0.42) * S], 20, 160, fill=DK, width=max(2, int(r * 0.06 * S)))

def shape_pts(kind, cx, cy, s, ang):
    if kind == 'square': pts = [(s * 0.9 * math.cos(ang + math.pi / 4 + k * math.pi / 2), s * 0.9 * math.sin(ang + math.pi / 4 + k * math.pi / 2)) for k in range(4)]
    elif kind == 'tri': pts = [(s * 1.1 * math.cos(ang - math.pi / 2 + k * 2 * math.pi / 3), s * 1.1 * math.sin(ang - math.pi / 2 + k * 2 * math.pi / 3)) for k in range(3)]
    elif kind == 'star': pts = [((s * (1.15 if k % 2 == 0 else 0.55)) * math.cos(ang - math.pi / 2 + k * math.pi / 5), (s * (1.15 if k % 2 == 0 else 0.55)) * math.sin(ang - math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    else: pts = [(s * math.cos(k * math.pi / 20), s * math.sin(k * math.pi / 20)) for k in range(40)]
    return [(cx + x, cy + y) for x, y in pts]
def wheel(d, kind, cx, cy, s, ang):
    P(d, shape_pts(kind, cx, cy, s, ang), (55, 55, 70)); P(d, shape_pts(kind, cx, cy, s * 0.62, ang), (205, 210, 225)); E(d, cx, cy, s * 0.14, s * 0.14, (55, 55, 70))

TR = [(1.5, 'square', "CUADRADAS", ORA, 2.5, 4, 16), (6.0, 'tri', "TRIANGULARES", VIO, 1.8, 3, 28), (10.5, 'star', "DE ESTRELLA", (230, 60, 140), 3.0, 5, 22), (15.0, 'circle', "REDONDAS", GRN, 0, 0, 0)]

def frame_truck(t):
    bpm = BPM3['truck']; pl = pulse(t, bpm)
    img = Q.background(); SC.CUR[0] = img; S2.CUR[0] = img; d = ImageDraw.Draw(img)
    rays(d, t, 540, 700, (90, 190, 255)); notes(d, t, 5)
    E(d, 200, 1400, 600, 220, (110, 195, 100)); E(d, 900, 1430, 600, 240, (92, 188, 102))
    cur = None; kind = None
    for r in TR:
        if r[0] <= t < r[0] + 4.5 or (r[1] == 'circle' and t >= r[0]): cur = r
    u = 0.0
    if cur:
        u = t - cur[0]; kind = cur[1]
    speed = 700 if kind == 'circle' and cur else 160
    if t < 1.5: speed = 0
    road_x = (t * speed) % 120
    R(d, -10, 1190, 1100, 1370, 0, (80, 80, 95))
    for k in range(-1, 11): R(d, k * 120 - road_x, 1272, k * 120 - road_x + 60, 1288, 4, YEL)
    chip(d, 540, 150, 640, 86, pop(t, 0.0) * (1 + 0.04 * pl), (255, 120, 60), "EL CAMIÓN DE PIPO", 44)
    if t < 1.5:
        T(d, 540, 480, "¡Ayuda a Pipo con\nlas ruedas!", 72 * pop(t, 0.2) * (1 - ease((t - 1.3) / 0.2)), (60, 80, 150), stroke=8, sfill=WH, step=1.2)
    dy = 0; dx = 0; ang = 0
    if cur:
        _, kind, name, col, fb, nsym, amp = cur
        if kind != 'circle':
            dy = abs(math.sin(math.pi * fb * u)) * amp if u < 2.2 else 0
            dx = 5 * math.sin(u * fb * 4 * math.pi) if u < 2.2 else 0
            ang = (u if u < 2.2 else 2.2) * fb * math.pi * 2 / nsym * 0.9
        else: ang = u * 6
        s = pop(t, cur[0], 0.4)
        chip(d, 540, 390, 800, 100, s, col, "RUEDAS " + name, 56)
        sp = shape_pts(kind, 540, 690, 105 * s, t * 0.8)
        P(d, sp, col); P(d, shape_pts(kind, 540, 690, 62 * s, t * 0.8), WH)
        if kind != 'circle' and u > 2.3:
            T(d, 540, 820, "¡Uy! Así no rueda…", 66 * pop(t, cur[0] + 2.3), (220, 50, 60), stroke=7, sfill=WH)
        if kind == 'circle':
            T(d, 540, 820, "¡Así sí! ¡Rueda genial!", 66 * pop(t, cur[0] + 0.4), (40, 150, 70), stroke=7, sfill=WH)
    by = 1110 - dy; bx = 540 + dx
    R(d, bx - 210, by - 235, bx + 100, by - 25, 18, RED)
    R(d, bx + 100, by - 165, bx + 250, by - 25, 18, BLUE); R(d, bx + 135, by - 140, bx + 225, by - 70, 10, (200, 230, 255))
    pipo_head(d, bx + 182, by - 100, 30)
    R(d, bx - 190, by - 215, bx + 80, by - 205, 4, (255, 255, 255))
    for xo in (-110, 160):
        wheel(d, kind if cur else 'circle', bx + xo, by, 70, ang)
    confetti(d, t, 17.0)
    dpipo(d, 180, 1545, 60, t, bpm)
    bars(d, t, bpm)
    return img.reduce(S)

# ---------------- CARAMELOS ----------------
JN = ["ROJO", "NARANJA", "AMARILLO", "VERDE", "AZUL", "VIOLETA"]
JX = [200, 540, 880]; JY = [1010, 1340]
def jar_pos(i): return JX[i % 3], JY[i // 3]
def candy(d, cx, cy, r, col):
    dk = dark(col, 0.8)
    for sx in (-1, 1): P(d, [(cx + sx * r * 0.9, cy), (cx + sx * r * 1.7, cy - r * 0.6), (cx + sx * r * 1.7, cy + r * 0.6)], dk)
    E(d, cx, cy, r, r, col); E(d, cx - r * 0.3, cy - r * 0.3, r * 0.25, r * 0.15, WH)
    L(d, [(cx - r * 0.3, cy + r * 0.1), (cx + r * 0.3, cy + r * 0.1)], dk, max(2, r * 0.12))
FIRST = [(1.5 + 2.3 * i, i) for i in range(6)]
SECOND = [(16.0 + 0.27 * j, (j * 5) % 6) for j in range(18)]

def frame_candy(t):
    bpm = BPM3['candy']; pl = pulse(t, bpm)
    img = grad((255, 238, 250), (255, 214, 235)); SC.CUR[0] = img; d = ImageDraw.Draw(img)
    rays(d, t, 540, 600, (255, 222, 242)); notes(d, t, 5)
    chip(d, 540, 150, 800, 86, pop(t, 0.0) * (1 + 0.04 * pl), (230, 70, 150), "CARAMELOS DE COLORES", 44)
    counts = [0] * 6; bump = [0.0] * 6
    for ts, i in FIRST:
        if t >= ts + 1.9: counts[i] += 1; bump[i] = max(bump[i], math.exp(-(t - ts - 1.9) * 7))
    for ts, i in SECOND:
        if t >= ts: counts[i] += 1; bump[i] = max(bump[i], math.exp(-(t - ts) * 7))
    for i in range(6):
        jx, jy = jar_pos(i); sc = 1 + 0.08 * bump[i]; col = PAL[i]
        R(d, jx - 125 * sc, jy - 105 * sc, jx + 125 * sc, jy + 105 * sc, 30, (235, 245, 255))
        for k in range(min(counts[i], 15)):
            E(d, jx - 90 + (k % 5) * 45, jy + 78 - (k // 5) * 42, 21 * sc, 21 * sc, col)
        R(d, jx - 135 * sc, jy - 125 * sc, jx + 135 * sc, jy - 100 * sc, 8, col)
        T(d, jx, jy + 140, JN[i], 38, dark(col, 0.8), stroke=5, sfill=WH)
    for ts, i in FIRST:
        u = t - ts; col = PAL[i]; jx, jy = jar_pos(i)
        if 0 <= u < 1.2:
            s = pop(u, 0.0, 0.35) * (1 + 0.06 * pl)
            candy(d, 360, 560, 80 * s, col)
            T(d, 540, 730, JN[i], 100 * pop(u, 0.2), col, stroke=10, sfill=WH)
        elif 1.2 <= u < 1.9:
            p = ((u - 1.2) / 0.7) ** 2
            candy(d, 360 + (jx - 360) * p, 560 + (jy - 60 - 560) * p, (80 - 56 * p), col)
    for ts, i in SECOND:
        u = t - (ts - 0.5)
        if 0 <= u < 0.5:
            jx, jy = jar_pos(i); p = (u / 0.5) ** 2
            candy(d, jx + 20, -50 + (jy - 60 + 50) * p, 24, PAL[i])
    if t >= 21.0:
        T(d, 540, 650, "¡Los colores!", 100 * pop(t, 21.0), (230, 70, 150), stroke=10, sfill=WH)
        for k in range(6): E(d, 150 + k * 156, 800, 46 * pop(t, 21.2 + 0.1 * k), 46 * pop(t, 21.2 + 0.1 * k), PAL[k])
    confetti(d, t, 21.0)
    dpipo(d, 880, 560, 66, t, bpm)
    bars(d, t, bpm)
    return img.reduce(S)

# ---------------- CONTAMOS ----------------
NUMS = ["UNO", "DOS", "TRES", "CUATRO", "CINCO", "SEIS", "SIETE", "OCHO", "NUEVE", "DIEZ"]
def ball(d, cx, cy, r, col):
    E(d, cx, cy, r, r, col); E(d, cx - r * 0.35, cy - r * 0.4, r * 0.22, r * 0.14, WH)
    for sx in (-1, 1): E(d, cx + sx * r * 0.32, cy - r * 0.05, r * 0.12, r * 0.15, DK)
    d.arc([(cx - r * 0.3) * S, (cy + r * 0.0) * S, (cx + r * 0.3) * S, (cy + r * 0.5) * S], 20, 160, fill=DK, width=max(2, int(r * 0.07 * S)))

def frame_count(t):
    bpm = BPM3['count']; pl = pulse(t, bpm)
    img = grad((226, 244, 255), (200, 226, 255)); SC.CUR[0] = img; d = ImageDraw.Draw(img)
    rays(d, t, 540, 560, (205, 232, 255)); notes(d, t, 5)
    chip(d, 540, 150, 700, 86, pop(t, 0.0) * (1 + 0.04 * pl), (60, 140, 235), "CONTAMOS CON PIPO", 44)
    n = 0
    for k in range(10):
        if t >= 1.5 + 1.7 * k: n = k + 1
    if n:
        t0 = 1.5 + 1.7 * (n - 1); col = PAL[(n - 1) % 6]
        s = pop(t, t0, 0.35) * (1 + 0.05 * pl)
        T(d, 540, 470, str(n), 330 * s, col, stroke=14 * s, sfill=WH)
        T(d, 540, 700, NUMS[n - 1], 96 * pop(t, t0 + 0.1), col, stroke=9, sfill=WH)
        rows = 2 if n > 5 else 1
        for k in range(n):
            ps = pop(t, t0 + 0.35 + 0.12 * k, 0.3)
            if ps > 0.02:
                r_, c_ = divmod(k, 5); inrow = 5 if (k < 5 or n >= 10) else n - 5
                cnt_row = min(5, n - r_ * 5)
                x = 540 + (c_ - (cnt_row - 1) / 2) * 175; y = 930 + r_ * 175 + (0 if rows == 2 else 90)
                bob = abs(math.sin((t * bpm / 60 + k * 0.15) * math.pi)) * 14
                ball(d, x, y - bob, 66 * ps, col)
    if t >= 18.6:
        T(d, 540, 1300, "¡Muy bien!", 100 * pop(t, 18.7), (255, 120, 30), stroke=10, sfill=WH)
    confetti(d, t, 18.8)
    dpipo(d, 540, 1545, 62, t, bpm)
    bars(d, t, bpm)
    return img.reduce(S)

SC.FR.update({'truck': frame_truck, 'candy': frame_candy, 'count': frame_count})
NAME = None
def f3(i): return SC.FR[NAME](i / FPS).tobytes()

if __name__ == '__main__':
    from multiprocessing import Pool
    NAME = sys.argv[2]
    if sys.argv[1] == 'preview':
        ts = [float(x) for x in sys.argv[3:]]
        ims = [SC.FR[NAME](t).resize((360, 640)) for t in ts]
        sheet = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im, (i * 360, 0))
        sheet.save(f'/home/claude/work/pv3_{NAME}.jpg', quality=88)
    else:
        out = sys.argv[3]; tmp = out + '.tmp.mp4'; n = int(DURS3[NAME] * FPS)
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', f'/home/claude/work/audio4_{NAME}.wav', '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as p:
            for b in p.imap(f3, range(n), chunksize=4): ffm.stdin.write(b)
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
