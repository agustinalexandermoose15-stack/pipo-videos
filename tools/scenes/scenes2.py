import sys, math, os, subprocess
sys.path.insert(0, '/home/claude/work')
import scenes as SC
from scenes import *
from PIL import Image, ImageDraw

BPM = {'mix': 120, 'water': 110, 'draw': 124}
DURS = {'mix': 24.0, 'water': 20.0, 'draw': 18.0}
RAINBOW = [(255, 90, 100), (255, 160, 50), (255, 210, 50), (90, 200, 120), (70, 160, 255), (170, 110, 240)]
RED = (240, 70, 80); BLUE = (60, 130, 255); YEL = (255, 205, 40); GRN = (60, 190, 90); ORA = (255, 140, 30); VIO = (150, 80, 220)

def dpipo(d, cx, cy, r, t, bpm):
    beat = t * bpm / 60.0; s = math.sin(beat * math.pi); ab = abs(s)
    cy = cy - ab * r * 0.28; hx = r * 0.12 * s; cxh = cx + hx
    tw = math.sin(t * 9) * r * 0.25
    for i in range(9):
        a = i / 8
        E(d, cx + r * (0.7 + 0.85 * a), cy + r * (1.15 - 0.95 * a) + tw * a, r * (0.3 - 0.06 * a), r * (0.3 - 0.06 * a), WH if a > 0.72 else OR)
    E(d, cx, cy + r * 1.2, r * 0.72, r * 0.68, OR); E(d, cx, cy + r * 1.3, r * 0.42, r * 0.5, WH)
    lf = max(0, s) * r * 0.22; rf = max(0, -s) * r * 0.22
    E(d, cx - r * 0.35, cy + r * 1.85 - lf, r * 0.28, r * 0.15, DK); E(d, cx + r * 0.35, cy + r * 1.85 - rf, r * 0.28, r * 0.15, DK)
    ul = max(0, s); ur = max(0, -s)
    L(d, [(cx - r * 0.62, cy + r * 0.95), (cx - r * (0.95 + 0.3 * ul), cy + r * (1.45 - 2.3 * ul))], OR, r * 0.26)
    L(d, [(cx + r * 0.62, cy + r * 0.95), (cx + r * (0.95 + 0.3 * ur), cy + r * (1.45 - 2.3 * ur))], OR, r * 0.26)
    for sx in (-1, 1):
        P(d, [(cxh + sx * r * 0.85, cy - r * 0.25), (cxh + sx * r * 0.75, cy - r * 1.4), (cxh + sx * r * 0.12, cy - r * 0.8)], OR)
        P(d, [(cxh + sx * r * 0.7, cy - r * 0.45), (cxh + sx * r * 0.66, cy - r * 1.08), (cxh + sx * r * 0.28, cy - r * 0.78)], PK)
    E(d, cxh, cy, r, r * 0.88, OR); E(d, cxh, cy + r * 0.3, r * 0.72, r * 0.5, WH)
    for sx in (-1, 1):
        E(d, cxh + sx * r * 0.62, cy + r * 0.22, r * 0.14, r * 0.09, PK)
        ex = cxh + sx * r * 0.38; ey = cy - r * 0.08
        d.arc([(ex - r * 0.15) * S, (ey - r * 0.1) * S, (ex + r * 0.15) * S, (ey + r * 0.2) * S], 200, 340, fill=DK, width=int(r * 0.07 * S))
    E(d, cxh, cy + r * 0.12, r * 0.12, r * 0.08, DK); E(d, cxh, cy + r * 0.42, r * 0.2, r * 0.15, (200, 60, 70))

def rays(d, t, cx, cy, base, k=16):
    light = tuple(min(255, c + 16) for c in base)
    for i in range(0, k, 2):
        a0 = t * 0.18 + i * 2 * math.pi / k; a1 = a0 + 2 * math.pi / k
        P(d, [(cx, cy), (cx + 1900 * math.cos(a0), cy + 1900 * math.sin(a0)), (cx + 1900 * math.cos(a1), cy + 1900 * math.sin(a1))], light)

def bars(d, t, bpm):
    beat = t * bpm / 60.0
    for i in range(15):
        h = 50 + 110 * abs(math.sin(beat * math.pi * (0.5 + (i % 5) * 0.25) + i))
        R(d, i * 72 + 6, 1920 - h, i * 72 + 66, 1990, 16, RAINBOW[i % 6])

def notes(d, t, k=7):
    for i in range(k):
        y = 1560 - ((t * 150 + i * 230) % 1300); x = 80 + (i * 163) % 920 + 26 * math.sin(t * 2 + i)
        col = RAINBOW[i % 6]
        E(d, x, y, 19, 14, col); L(d, [(x + 16, y), (x + 16, y - 62)], col, 7); P(d, [(x + 16, y - 62), (x + 46, y - 42), (x + 16, y - 40)], col)

def pulse(t, bpm): return math.exp(-((t * bpm / 60.0) % 1.0) * 5)

# ---------------- MEZCLAS ----------------
def item_orange(d, cx, cy, r):
    E(d, cx, cy + r * 0.1, r * 0.8, r * 0.8, ORA); P(d, [(cx, cy - r * 0.7), (cx + r * 0.5, cy - r * 0.95), (cx + r * 0.15, cy - r * 0.55)], (60, 160, 70))
def carrot(d, cx, cy, r):
    P(d, [(cx - r * 0.45, cy - r * 0.6), (cx + r * 0.45, cy - r * 0.6), (cx, cy + r * 0.95)], ORA)
    for k in (-1, 0, 1): L(d, [(cx + k * r * 0.12, cy - r * 0.6), (cx + k * r * 0.28, cy - r * 0.98)], (70, 170, 70), r * 0.12)
def grapes(d, cx, cy, r):
    for row, n in enumerate((3, 2, 1)):
        for k in range(n): E(d, cx + (k - (n - 1) / 2) * r * 0.5, cy - r * 0.35 + row * r * 0.45, r * 0.26, r * 0.26, VIO)
    L(d, [(cx, cy - r * 0.55), (cx + r * 0.25, cy - r * 0.9)], (90, 140, 60), r * 0.1)
def flower(d, cx, cy, r):
    for i in range(6):
        a = i * math.pi / 3; E(d, cx + math.cos(a) * r * 0.5, cy + math.sin(a) * r * 0.5, r * 0.32, r * 0.32, (170, 110, 240))
    E(d, cx, cy, r * 0.28, r * 0.28, YEL)

ROUNDS = [
    (1.5, BLUE, "AZUL", (40, 90, 200), YEL, "AMARILLO", (200, 140, 0), GRN, "VERDE", (40, 150, 70), (leaf, "hoja"), (frog, "rana")),
    (7.5, RED, "ROJO", (200, 40, 55), YEL, "AMARILLO", (200, 140, 0), ORA, "NARANJA", (220, 110, 10), (carrot, "zanahoria"), (item_orange, "naranja")),
    (13.5, RED, "ROJO", (200, 40, 55), BLUE, "AZUL", (40, 90, 200), VIO, "VIOLETA", (120, 60, 190), (grapes, "uvas"), (flower, "flor")),
]

def draw_round(d, img, t, cfg, bpm):
    r0, ca, na, nca, cb, nb, ncb, cr, nr, ncr, it1, it2 = cfg
    u = t - r0
    if u < 0 or u > 6.0: return
    ex = 1 - ease((u - 5.6) / 0.4)
    pl = pulse(t, bpm)
    p = ease((u - 2.0) / 1.0)
    ax = 300 + 140 * p; bx = 780 - 140 * p
    out = 1 - ease((u - 4.5) / 0.7)
    sa = pop(u, 0.0) * out * ex * (1 + 0.04 * pl); sb = pop(u, 0.4) * out * ex * (1 + 0.04 * pl)
    R0 = 200
    E(d, ax, 800, R0 * sa, R0 * sa, ca); E(d, bx, 800, R0 * sb, R0 * sb, cb)
    if 3.0 <= u < 4.8:
        rev = u >= 3.9
        lens(img, (ax, 800), (bx, 800), R0 * min(sa, sb), cr if rev else (255, 255, 255))
        if not rev: T(d, 540, 800, "?", 120 * ex, (150, 90, 220))
    if 3.9 <= u < 5.0:
        for i in range(6):
            a = i * math.pi / 3 + t * 1.5; sc = 0.5 + 0.5 * math.sin(t * 8 + i)
            star(d, 540 + math.cos(a) * 200, 800 + math.sin(a) * 170, 30 * sc * ex, (255, 215, 60))
    ps = pop(u, 0.8) * (1 - ease((u - 1.9) / 0.3)) * ex
    T(d, 540, 800, "+", 160 * ps, (80, 60, 110))
    fade = (1 - ease((u - 1.9) / 0.3)) * ex
    ls = pop(u, 0.2) * fade
    T(d, 300, 1070, na, 62 * ls, nca, stroke=7 * ls, sfill=WH)
    ls = pop(u, 0.6) * fade
    T(d, 780, 1070, nb, 62 * ls, ncb, stroke=7 * ls, sfill=WH)
    gp = pop(u, 4.5, 0.6) * ex
    if gp > 0.02:
        bob = abs(math.sin(t * bpm / 60.0 * math.pi)) * 18
        rr = 230 * gp * (1 + 0.03 * pl)
        E(d, 540, 800 - bob, rr, rr, cr)
        for sx in (-1, 1):
            E(d, 540 + sx * 75, 770 - bob, 24 * gp, 28 * gp, DK); E(d, 540 + sx * 75 + 7, 762 - bob, 8 * gp, 8 * gp, WH)
        d.arc([(540 - 70 * gp) * S, (810 - 20 * gp - bob) * S, (540 + 70 * gp) * S, (810 + 60 * gp - bob) * S], 20, 160, fill=DK, width=int(9 * S))
    tp = pop(u, 4.0) * ex
    T(d, 540, 1110, "= " + nr, 124 * tp, ncr, stroke=11 * tp, sfill=WH)
    for x, (fn, lab), t0 in ((300, it1, 4.9), (780, it2, 5.15)):
        s = pop(u, t0) * ex
        if s > 0.02:
            E(d, x, 1250, 105 * s, 105 * s, WH); fn(d, x, 1250, 72 * s); T(d, x, 1385, lab, 44 * s, (60, 70, 90))

def frame_mix(t):
    bpm = BPM['mix']; pl = pulse(t, bpm)
    img = grad((255, 243, 224), (255, 214, 196)); CUR[0] = img; SC.CUR[0] = img; d = ImageDraw.Draw(img)
    rays(d, t, 540, 800, (255, 228, 205))
    notes(d, t)
    confetti(d, t, 21.0)
    chip(d, 540, 150, 720, 86, pop(t, 0.0) * (1 + 0.04 * pl), (150, 90, 220), "MEZCLAS MÁGICAS", 44)
    T(d, 540, 520, "¡Mira cómo cambian\nlos colores!", 70 * pop(t, 0.3) * (1 - ease((t - 1.2) / 0.3)), (110, 70, 190), stroke=7, sfill=WH, step=1.2)
    for cfg in ROUNDS: draw_round(d, img, t, cfg, bpm)
    if t >= 19.5:
        for row, (t0, a, b, c, n1, n2, n3) in enumerate([(19.6, BLUE, YEL, GRN, "azul", "amarillo", "verde"), (20.2, RED, YEL, ORA, "rojo", "amarillo", "naranja"), (20.8, RED, BLUE, VIO, "rojo", "azul", "violeta")]):
            s = pop(t, t0); y = 560 + row * 250
            if s > 0.02:
                for x, col in ((200, a), (540, b), (880, c)): E(d, x, y, 78 * s, 78 * s, col)
                T(d, 370, y, "+", 100 * s, (80, 60, 110)); T(d, 710, y, "=", 100 * s, (80, 60, 110))
                for x, n in ((200, n1), (540, n2), (880, n3)): T(d, x, y + 105, n, 36 * s, (70, 70, 100))
        T(d, 540, 1350, "¡Mezcla tus colores!", 76 * pop(t, 21.8), (255, 120, 30), stroke=9 * pop(t, 21.8), sfill=WH)
    dpipo(d, 540, 1530, 70 if t < 19.5 else 76, t, bpm)
    bars(d, t, bpm)
    return img.reduce(S)

# ---------------- CICLO DEL AGUA ----------------
def face(d, cx, cy, r, t, bpm=110):
    for sx in (-1, 1):
        E(d, cx + sx * r * 0.33, cy - r * 0.1, r * 0.12, r * 0.15, DK); E(d, cx + sx * r * 0.36, cy - r * 0.15, r * 0.045, r * 0.045, WH)
        E(d, cx + sx * r * 0.58, cy + r * 0.2, r * 0.1, r * 0.06, (255, 160, 170))
    d.arc([(cx - r * 0.25) * S, (cy + r * 0.0) * S, (cx + r * 0.25) * S, (cy + r * 0.4) * S], 20, 160, fill=DK, width=max(2, int(r * 0.05 * S)))

def frame_water(t):
    bpm = BPM['water']; pl = pulse(t, bpm)
    img = Q.background(); CUR[0] = img; SC.CUR[0] = img; d = ImageDraw.Draw(img)
    rays(d, t, 880, 520, (90, 190, 255))
    notes(d, t, 5)
    confetti(d, t, 17.2)
    chip(d, 540, 150, 520, 86, pop(t, 0.0) * (1 + 0.04 * pl), (225, 80, 160), "PIPO EXPLICA", 44)
    T(d, 540, 255, "El ciclo del agua", 66 * pop(t, 0.2), WH, stroke=8)
    sun = pop(t, 0.3) * (1 + 0.05 * pl)
    E(d, 880, 520, 92 * sun, 92 * sun, (255, 215, 60))
    for i in range(12):
        a = t * 0.8 + i * math.pi / 6
        L(d, [(880 + math.cos(a) * 125 * sun, 520 + math.sin(a) * 125 * sun), (880 + math.cos(a) * 165 * sun, 520 + math.sin(a) * 165 * sun)], (255, 190, 40), 12 * sun)
    if sun > 0.5: face(d, 880, 520, 92 * sun, t)
    P(d, [(20, 1300), (260, 760), (500, 1300)], (140, 130, 125)); P(d, [(229, 830), (260, 760), (291, 830)], WH)
    P(d, [(x, 1300 + 8 * math.sin(t * 2 + x / 60)) for x in range(0, 1110, 30)] + [(1080, 1470), (0, 1470)], (45, 135, 225))
    P(d, [(x, 1345 + 6 * math.sin(t * 2.4 + x / 50 + 1)) for x in range(0, 1110, 30)] + [(1080, 1470), (0, 1470)], (70, 160, 240))
    E(d, 170, 1320, 440, 130, (110, 195, 100)); R(d, -20, 1460, 1100, 1960, 0, (110, 195, 100))
    cl_s = 0.25 + 0.95 * ease((t - 6.0) / 3.5) if t >= 6.0 else 0
    ccx = 620 - 200 * ease((t - 10.5) / 1.3); g = ease((t - 10.8) / 1.0)
    ccol = (int(255 - 105 * g), int(255 - 95 * g), int(255 - 70 * g))
    if 2.5 <= t < 11.0:
        for i in range(20):
            ph = ((t * 1.0 + i * 0.15) % 3.0) / 3.0
            y = 1300 - 580 * ph; x = 540 + (i * 41) % 420 + 16 * math.sin(t * 3 + i)
            if t < 6.0 or y > 760: E(d, x, y, 13, 19, WH); E(d, x, y, 10, 15, (70, 150, 240))
    if cl_s > 0.02:
        bobc = math.sin(t * 2) * 8
        cloudc(d, ccx, 640 + bobc, cl_s, ccol)
        if cl_s > 0.6: face(d, ccx, 650 + bobc, 70 * cl_s, t)
    if 11.0 <= t < 17.6:
        for i in range(26):
            x = ccx - 170 + (i * 53) % 340; y = 750 + ((t * 520 + i * 83) % 540)
            if y < 1290: L(d, [(x, y), (x - 10, y + 30)], (80, 150, 240), 8)
    if t >= 14.5:
        s = pop(t, 14.5, 0.5)
        L(d, [(258, 1030), (236, 1120), (286, 1205), (352, 1272), (440, 1305)], (70, 150, 235), 24 * s)
    steps = [(2.5, 6.5, "1", "Evaporación", (255, 150, 40)), (6.5, 10.5, "2", "Condensación", (150, 110, 230)), (10.5, 14.5, "3", "Precipitación", (60, 140, 235)), (14.5, 17.0, "4", "Recolección", (50, 170, 110))]
    for a, b, n, lab, col in steps:
        if a <= t < b:
            s = pop(t, a, 0.3)
            chip(d, 540, 390, 760, 100, s, col, "      " + lab, 54)
            E(d, 540 - 300 * s, 390, 38 * s, 38 * s, WH); T(d, 540 - 300 * s, 392, n, 46 * s, col)
    if t >= 17.0: T(d, 540, 390, "¡Y vuelve a empezar!", 66 * pop(t, 17.0), (255, 130, 30), stroke=8 * pop(t, 17.0), sfill=WH)
    dpipo(d, 150, 1440, 66, t, bpm)
    bars(d, t, bpm)
    return img.reduce(S)

# ---------------- DIBUJÁ CON PIPO ----------------
def draw_cat_layer(dl, t, tip_out):
    st_h = (1.2, 2.7); st_e = (2.8, 4.3); st_eye = 4.4; st_m = (5.8, 7.1); st_w = (7.2, 8.7)
    R(dl, 90, 600, 990, 1470, 60, (215, 200, 160)); R(dl, 90, 590, 990, 1460, 60, WH)
    hp = pop(t, 8.8, 0.5)
    if hp > 0.02: E(dl, 540, 1010, 230 * hp, 200 * hp, (150, 160, 178))
    ep = pop(t, 9.2, 0.4)
    if ep > 0.02: P(dl, tri_scaled(EARL, ep), (150, 160, 178)); P(dl, tri_scaled(EARR, ep), (150, 160, 178))
    ip = pop(t, 9.6, 0.4)
    if ip > 0.02: P(dl, tri_scaled(INL, ip), (255, 170, 185)); P(dl, tri_scaled(INR, ip), (255, 170, 185))
    mp = pop(t, 9.9, 0.4)
    if mp > 0.02: E(dl, 540, 1088, 120 * mp, 80 * mp, (226, 231, 239))
    sp = pop(t, 10.2, 0.4)
    if sp > 0.02:
        for k in (-1, 0, 1): L(dl, [(540 + k * 40, 825), (540 + k * 32, 825 + 55 * sp)], (110, 120, 140), 12)
    tip = None
    if t >= st_h[0]:
        fh = clamp((t - st_h[0]) / (st_h[1] - st_h[0]))
        dl.arc([(540 - 230) * S, (1010 - 200) * S, (540 + 230) * S, (1010 + 200) * S], -90, -90 + 360 * fh, fill=INK, width=int(12 * S))
        if fh < 1:
            a = math.radians(-90 + 360 * fh); tip = (540 + 230 * math.cos(a), 1010 + 200 * math.sin(a))
    if t >= st_e[0]:
        f2 = (t - st_e[0]) / (st_e[1] - st_e[0])
        e1 = partial(dl, EARL, clamp(f2 * 2), INK, 12, True)
        if f2 > 0.5: e2 = partial(dl, EARR, clamp(f2 * 2 - 1), INK, 12, True)
        if 0 < f2 < 1: tip = e1 if f2 <= 0.5 else e2
    if t >= st_eye:
        for k, x in enumerate((455, 625)):
            s = pop(t, st_eye + k * 0.35, 0.3); E(dl, x, 985, 30 * s, 34 * s, INK)
            if t >= 10.6: E(dl, x + 9, 972, 9, 9, WH)
    if t >= st_m[0]:
        f4 = (t - st_m[0]) / (st_m[1] - st_m[0])
        P(dl, [(521, 1046), (559, 1046), (540, 1070)], (240, 120, 150))
        for k, cx in enumerate((516, 564)):
            ff = clamp(f4 * 2 - k)
            if ff > 0: dl.arc([(cx - 24) * S, 1070 * S, (cx + 24) * S, 1118 * S], 0, 180 * ff, fill=INK, width=int(10 * S))
        if 0 < f4 < 1:
            k = 0 if f4 < 0.5 else 1; a = math.radians(180 * clamp(f4 * 2 - k)); cx = (516, 564)[k]; tip = (cx + 24 * math.cos(a), 1094 + 24 * math.sin(a))
    if t >= st_w[0]:
        f5 = (t - st_w[0]) / (st_w[1] - st_w[0])
        for i, (a, b) in enumerate(WHISK):
            ff = clamp(f5 * 6 - i)
            if ff > 0:
                e = partial(dl, [a, b], ff, INK, 8)
                if 0 < ff < 1: tip = e
    if tip is not None and t < 8.8: pencil(dl, tip[0], tip[1])

def frame_draw(t):
    bpm = BPM['draw']; pl = pulse(t, bpm); beat = t * bpm / 60.0
    img = grad((255, 248, 214), (255, 236, 186)); d = ImageDraw.Draw(img)
    for x in range(0, 1081, 90): L(d, [(x, 0), (x, 1920)], (247, 234, 190), 3)
    for y in range(0, 1921, 90): L(d, [(0, y), (1080, y)], (247, 234, 190), 3)
    if t >= 11.0: notes(d, t, 6)
    confetti(d, t, 11.0)
    chip(d, 540, 150, 720, 86, pop(t, 0.0) * (1 + 0.04 * pl), (255, 130, 60), "DIBUJÁ CON PIPO", 44)
    layer = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); dl = ImageDraw.Draw(layer)
    draw_cat_layer(dl, t, None)
    if t < 1.2:
        s = pop(t, 0.3) * (1 - ease((t - 1.0) / 0.2))
        T(dl, 540, 1020, "Vamos a dibujar\nun gato", 72 * s, (80, 70, 110), step=1.25)
    ox = oy = 0
    if t >= 11.0:
        ox = 14 * math.sin(beat * math.pi); oy = -abs(math.sin(beat * math.pi)) * 22
    img.paste(layer, (int(ox * S), int(oy * S)), layer)
    st = [(1.2, 2.7, "1", "Círculo"), (2.8, 4.3, "2", "Orejas"), (4.4, 5.7, "3", "Ojos"), (5.8, 7.1, "4", "Nariz y boca"), (7.2, 8.7, "5", "Bigotes"), (8.8, 11.0, "6", "¡A colorear!")]
    for a, b, n, lab in st:
        if a <= t < b + 0.1:
            s = pop(t, a, 0.3)
            chip(d, 640, 380, 560, 96, s, (110, 90, 220), "      " + lab, 50)
            E(d, 640 - 225 * s, 380, 36 * s, 36 * s, WH); T(d, 640 - 225 * s, 382, n, 44 * s, (110, 90, 220))
    if t >= 11.0:
        T(d, 540, 1580, "¡LISTO!", 130 * pop(t, 11.0) * (1 + 0.05 * pl), (255, 130, 30), stroke=11, sfill=WH)
        dpipo(d, 170, 330, 80, t, bpm)
    else:
        pipo(d, 170, 400, 75, t, wave=(t >= 1.2), happy=(t >= 8.8))
    if t >= 11.0: bars(d, t, bpm)
    return img.reduce(S)

SC.FR.update({'mix': frame_mix, 'water': frame_water, 'draw': frame_draw})
NAME = None
def f(i): return SC.FR[NAME](i / FPS).tobytes()

if __name__ == '__main__':
    from multiprocessing import Pool
    NAME = sys.argv[2]
    if sys.argv[1] == 'preview':
        ts = [float(x) for x in sys.argv[3:]]
        ims = [SC.FR[NAME](t).resize((360, 640)) for t in ts]
        sheet = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im, (i * 360, 0))
        sheet.save(f'/home/claude/work/pv2_{NAME}.jpg', quality=88)
    else:
        out = sys.argv[3]; tmp = out + '.tmp.mp4'; n = int(DURS[NAME] * FPS)
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', f'/home/claude/work/audio4_{NAME}.wav', '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as p:
            for b in p.imap(f, range(n), chunksize=4): ffm.stdin.write(b)
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
