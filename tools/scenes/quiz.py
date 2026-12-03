import math, sys, os, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, S, FPS, DUR = 1080, 1920, 2, 30, 15.0
FONT = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
_fc = {}
def font(px):
    k = max(1, int(px * S))
    if k not in _fc: _fc[k] = ImageFont.truetype(FONT, k)
    return _fc[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ob(x):
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def pop(t, t0, dur=0.35):
    x = clamp((t - t0) / dur)
    return ob(x) if x > 0 else 0.0
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)

def E(d, cx, cy, rx, ry, fill):
    d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=fill)
def R(d, x0, y0, x1, y1, r, fill):
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=fill)
def P(d, pts, fill): d.polygon([(x * S, y * S) for x, y in pts], fill=fill)
def L(d, pts, fill, w):
    d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(w * S), joint='curve')
    for x, y in pts: E(d, x, y, w / 2, w / 2, fill)
def T(d, x, y, txt, size, fill, stroke=0, sfill=(30, 60, 120), anchor='mm', step=1.18):
    if size < 2: return
    lines = txt.split('\n')
    y0 = y - (len(lines) - 1) * size * step / 2
    for i, ln in enumerate(lines):
        d.text((x * S, (y0 + i * size * step) * S), ln, font=font(size), fill=fill, anchor=anchor,
               stroke_width=int(stroke * S), stroke_fill=sfill)
def star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    P(d, pts, fill)

OR = (255, 140, 40); DK = (70, 40, 30); WH = (255, 250, 240); PK = (255, 170, 170)

def pipo(d, cx, cy, r, t, wave=False, happy=False, up=False):
    cy += math.sin(t * 6) * r * 0.05
    tw = math.sin(t * 5) * r * 0.2
    for i in range(9):
        a = i / 8
        E(d, cx + r * (0.7 + 0.85 * a), cy + r * (1.15 - 0.95 * a) + tw * a, r * (0.3 - 0.06 * a), r * (0.3 - 0.06 * a), WH if a > 0.72 else OR)
    E(d, cx, cy + r * 1.2, r * 0.72, r * 0.68, OR)
    E(d, cx, cy + r * 1.3, r * 0.42, r * 0.5, WH)
    E(d, cx - r * 0.35, cy + r * 1.85, r * 0.28, r * 0.15, DK)
    E(d, cx + r * 0.35, cy + r * 1.85, r * 0.28, r * 0.15, DK)
    L(d, [(cx - r * 0.62, cy + r * 0.95), (cx - r * 0.95, cy + r * 1.45)], OR, r * 0.26)
    if wave:
        L(d, [(cx + r * 0.62, cy + r * 0.95), (cx + r * 1.05, cy + r * 0.4 + math.sin(t * 11) * r * 0.22)], OR, r * 0.26)
    else:
        L(d, [(cx + r * 0.62, cy + r * 0.95), (cx + r * 0.95, cy + r * 1.45)], OR, r * 0.26)
    for sx in (-1, 1):
        P(d, [(cx + sx * r * 0.85, cy - r * 0.25), (cx + sx * r * 0.75, cy - r * 1.4), (cx + sx * r * 0.12, cy - r * 0.8)], OR)
        P(d, [(cx + sx * r * 0.7, cy - r * 0.45), (cx + sx * r * 0.66, cy - r * 1.08), (cx + sx * r * 0.28, cy - r * 0.78)], PK)
    E(d, cx, cy, r, r * 0.88, OR)
    E(d, cx, cy + r * 0.3, r * 0.72, r * 0.5, WH)
    for sx in (-1, 1): E(d, cx + sx * r * 0.62, cy + r * 0.22, r * 0.14, r * 0.09, PK)
    blink = (t % 3.0) < 0.12
    ey = cy - r * (0.22 if up else 0.08)
    for sx in (-1, 1):
        ex = cx + sx * r * 0.38
        if blink or happy:
            d.arc([(ex - r * 0.15) * S, (ey - r * 0.1) * S, (ex + r * 0.15) * S, (ey + r * 0.2) * S], 200, 340, fill=DK, width=int(r * 0.07 * S))
        else:
            E(d, ex, ey, r * 0.15, r * 0.17, DK)
            E(d, ex + r * 0.05, ey - r * 0.06, r * 0.05, r * 0.05, WH)
    E(d, cx, cy + r * 0.12, r * 0.12, r * 0.08, DK)
    if happy:
        E(d, cx, cy + r * 0.42, r * 0.2, r * 0.15, (200, 60, 70))
    else:
        d.arc([(cx - r * 0.2) * S, (cy + r * 0.12) * S, (cx + r * 0.2) * S, (cy + r * 0.42) * S], 20, 160, fill=DK, width=int(r * 0.06 * S))

def cat(d, cx, cy, r, t):
    GR = (150, 160, 178); LG = (226, 231, 239); PN = (255, 160, 175)
    E(d, cx, cy + r * 1.05, r * 0.8, r * 0.55, GR)
    for sx in (-1, 1):
        P(d, [(cx + sx * r * 0.9, cy - r * 0.1), (cx + sx * r * 0.85, cy - r * 1.35), (cx + sx * r * 0.15, cy - r * 0.75)], GR)
        P(d, [(cx + sx * r * 0.72, cy - r * 0.35), (cx + sx * r * 0.7, cy - r * 1.05), (cx + sx * r * 0.3, cy - r * 0.72)], PN)
    E(d, cx, cy, r, r * 0.88, GR)
    for k in (-1, 0, 1): L(d, [(cx + k * r * 0.18, cy - r * 0.85), (cx + k * r * 0.14, cy - r * 0.55)], (110, 120, 140), r * 0.07)
    E(d, cx, cy + r * 0.38, r * 0.52, r * 0.36, LG)
    for sx in (-1, 1):
        ex = cx + sx * r * 0.4; ey = cy - r * 0.08
        E(d, ex, ey, r * 0.21, r * 0.25, (140, 215, 120))
        E(d, ex, ey, r * 0.07, r * 0.2, DK)
        E(d, ex + r * 0.05, ey - r * 0.08, r * 0.045, r * 0.045, WH)
    P(d, [(cx - r * 0.1, cy + r * 0.2), (cx + r * 0.1, cy + r * 0.2), (cx, cy + r * 0.3)], PN)
    for sx in (-1, 1):
        d.arc([(cx + (sx - 1) * r * 0.16 + (0 if sx < 0 else r * 0.16) - r * 0.0) * S, (cy + r * 0.28) * S, (cx + (sx + 1) * r * 0.16 + (r * 0.16 if sx < 0 else 0)) * S, (cy + r * 0.5) * S], 20, 160, fill=DK, width=int(r * 0.04 * S))
        for k in (-1, 0, 1):
            L(d, [(cx + sx * r * 0.4, cy + r * (0.36 + 0.07 * k)), (cx + sx * r * 1.15, cy + r * (0.28 + 0.16 * k))], WH, r * 0.03)

_bg = None
def background():
    global _bg
    if _bg is None:
        top = np.array([90, 190, 255]); bot = np.array([200, 235, 255])
        g = np.linspace(0, 1, H * S)[:, None]
        col = (top[None, :] * (1 - g) + bot[None, :] * g).astype(np.uint8)
        _bg = Image.fromarray(np.repeat(col[:, None, :], W * S, axis=1))
    return _bg.copy()

def cloud(d, x, y, s):
    for dx, dy, rr in [(0, 0, 60), (70, -20, 75), (150, 0, 60), (60, 25, 55), (110, 25, 55)]:
        E(d, x + dx * s, y + dy * s, rr * s, rr * s, (255, 255, 255))

CONF = []
rnd = random.Random(7)
for i in range(70):
    CONF.append((rnd.uniform(40, 1040), rnd.uniform(-600, -20), rnd.uniform(380, 800), rnd.uniform(-60, 60),
                 rnd.choice([(255, 90, 100), (255, 200, 40), (90, 210, 120), (80, 160, 255), (190, 110, 240)]), rnd.uniform(10, 20), rnd.uniform(0, 6)))

def card_option(d, cx, cy, sc, letter, label, col, state='n'):
    if sc <= 0.15: return
    hw, hh = 410 * sc, 62 * sc
    fill = WH if state == 'n' else (90, 210, 120)
    R(d, cx - hw, cy - hh + 9, cx + hw, cy + hh + 9, 40 * sc, (45, 90, 150))
    R(d, cx - hw, cy - hh, cx + hw, cy + hh, 40 * sc, fill)
    E(d, cx - 345 * sc, cy, 40 * sc, 40 * sc, col if state == 'n' else WH)
    T(d, cx - 345 * sc, cy + 2, letter, 46 * sc, WH if state == 'n' else (60, 170, 100))
    T(d, cx - 270 * sc, cy + 2, label, 56 * sc, (50, 50, 80) if state == 'n' else WH, anchor='lm')
    if state != 'n':
        L(d, [(cx + 330 * sc - 24, cy), (cx + 330 * sc - 6, cy + 20), (cx + 330 * sc + 28, cy - 20)], WH, 11)

def frame(t):
    img = background(); d = ImageDraw.Draw(img)
    for x0, y0, sp, s in [(100, 300, 25, 1.0), (700, 520, 18, 0.8), (400, 1050, 30, 0.9)]:
        cloud(d, ((x0 + t * sp) % (W + 500)) - 250, y0 + math.sin(t + x0) * 8, s)
    E(d, 250, 2080, 780, 480, (115, 205, 115)); E(d, 880, 2120, 800, 470, (92, 188, 102))

    # confeti
    if t >= 10.0:
        tr = t - 10.0
        for x0, y0, vy, vx, c, sz, ph in CONF:
            x = x0 + vx * tr; y = y0 + vy * tr
            if -20 < y < H + 20:
                a = ph + tr * 4
                P(d, [(x + sz * math.cos(a + k * math.pi / 2), y + sz * math.sin(a + k * math.pi / 2)) for k in range(4)], c)
    # --- gancho 0 – 2.5 ---
    hs = pop(t, 0.0) * (1 - ease((t - 2.2) / 0.3))
    if hs > 0.02:
        T(d, 540, 540, "¿PUEDES\nACERTAR?", 140 * hs, WH, stroke=12 * hs, step=1.1)
        bs = pop(t, 0.25) * (1 - ease((t - 2.2) / 0.3))
        R(d, 540 - 300 * bs, 900 - 62 * bs, 540 + 300 * bs, 900 + 62 * bs, 60 * bs, (80, 200, 120))
        T(d, 540, 902, "NIVEL FÁCIL", 58 * bs, WH)
        for sx in (-1, 1): star(d, 540 + sx * 270 * bs, 900, 34 * bs, (255, 215, 60))
        pipo(d, 540, 1230, 150 * hs, t, wave=True, happy=True)

    # --- cabecera + adivinanza 2.5 – 12.5 ---
    if t >= 2.5:
        cs = pop(t, 2.5)
        R(d, 540 - 190 * cs, 130 - 40 * cs, 540 + 190 * cs, 130 + 40 * cs, 40 * cs, (80, 200, 120))
        T(d, 540, 132, "NIVEL FÁCIL", 38 * cs, WH)
        for sx in (-1, 1): star(d, 540 + sx * 150 * cs, 130, 20 * cs, (255, 215, 60))
        rs = pop(t, 2.7) if t < 12.5 else 1.0
        endp = pop(t, 12.5)
        cy0 = 490; hwc, hhc = 440 * rs, 245 * rs
        if t >= 12.5: rs = endp; hwc, hhc = 440 * rs, 245 * rs
        R(d, 540 - hwc, cy0 - hhc + 10, 540 + hwc, cy0 + hhc + 10, 50 * rs, (45, 90, 150))
        R(d, 540 - hwc, cy0 - hhc, 540 + hwc, cy0 + hhc, 50 * rs, WH)
        if t < 12.5:
            T(d, 540, 395, "Tengo bigotes y\nme encanta dormir.\nDigo ¡miau!", 60 * rs, (50, 50, 80), step=1.22)
            T(d, 540, 640, "¿QUIÉN SOY?", 84 * rs, (255, 120, 30), stroke=0)
        else:
            T(d, 540, 350, "¿ACERTASTE?", 90 * rs, (255, 120, 30))
            T(d, 540, 500, "Escribe A, B o C\nen los comentarios", 56 * rs, (50, 50, 80), step=1.2)
            T(d, 540, 650, "¡Sigue para el\nnivel DIFÍCIL!", 50 * rs, (130, 80, 210), step=1.15)

    # --- opciones + cuenta regresiva 4.5 – ---
    if t >= 4.5:
        sA, sB, sC = pop(t, 4.5), pop(t, 4.65), pop(t, 4.8)
        ys = [1020, 1170, 1320]
        if t >= 9.5:
            k = ease((t - 9.5) / 0.35)
            sA = sA * (1 - k); sC = sC * (1 - k)
            ys[1] = 1170 + (1020 - 1170) * ease((t - 9.7) / 0.35)
        card_option(d, 540, ys[0], sA, "A", "Perro", (255, 107, 107))
        card_option(d, 540, ys[2], sC, "C", "Pez", (255, 170, 40))
        card_option(d, 540, ys[1], sB, "B", "Gato", (60, 150, 255), 'n' if t < 9.5 else 'ok')
        if t < 9.5:
            rem = 9.5 - t; n = int(math.ceil(rem))
            tp = pop(t, 4.5)
            d.ellipse([(540 - 85 * tp) * S, (880 - 85 * tp) * S, (540 + 85 * tp) * S, (880 + 85 * tp) * S], fill=WH)
            col = (255, 80, 80) if n <= 2 else (60, 170, 255)
            d.arc([(540 - 76 * tp) * S, (880 - 76 * tp) * S, (540 + 76 * tp) * S, (880 + 76 * tp) * S], -90, -90 + 360 * (rem / 5.0), fill=col, width=int(16 * S))
            T(d, 540, 884, str(n), 80 * tp * (1 + 0.18 * (1 - ((rem % 1.0)))), (50, 50, 80))
        else:
            ts = pop(t, 9.6, 0.4)
            T(d, 585, 880, "¡ERA EL GATO!", 70 * ts, (255, 120, 30), stroke=7 * ts, sfill=WH)
        pipo(d, 125, 860, 62, t, wave=(t >= 9.5), happy=(t >= 9.5), up=(t < 9.5))
    # gato
    if t >= 9.9:
        cs = pop(t, 9.9, 0.5)
        cat(d, 540, 1355 + math.sin(t * 5) * 6 * 1, 135 * cs, t)
    return img.reduce(S)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'preview':
        ts = [float(x) for x in sys.argv[2:]]
        ims = [frame(t).resize((360, 640)) for t in ts]
        sheet = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im, (i * 360, 0))
        sheet.save('/home/claude/work/preview.jpg', quality=88)
    elif mode == 'full':
        from multiprocessing import Pool
        out = sys.argv[2]; tmp = out + '.tmp.mp4'
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', '/home/claude/work/audio.wav', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        def f(i): return frame(i / FPS).tobytes()
        with Pool(os.cpu_count()) as p:
            for b in p.imap(f, range(int(DUR * FPS)), chunksize=4): ffm.stdin.write(b)
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
