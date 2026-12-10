"""Seis Shorts nuevos de Pipo (2D).
Uso: python3 nuevos.py preview NOMBRE t... | events NOMBRE ev.json | full NOMBRE salida.mp4 audio.wav
NOMBRE: blanco, sano, pintura, luna, formas, tito"""
import sys, math, os, json, subprocess, random
sys.path.insert(0, '/home/claude/work')
import numpy as np
from PIL import Image, ImageDraw
import quiz as Q
from quiz import W, H, S, FPS, E, R, P, L, T, star, pipo, pop, ease, clamp, WH, DK, OR, PK, font

DURS = {'blanco': 20.0, 'sano': 21.0, 'pintura': 21.0, 'luna': 21.0, 'formas': 20.0, 'tito': 21.0}
INK = (50, 50, 80)
RAIN = [(255, 80, 100), (255, 150, 40), (255, 210, 50), (80, 200, 110), (60, 160, 255), (160, 100, 240)]

_g = {}
def grad(top, bot):
    k = (top, bot)
    if k not in _g:
        g = np.linspace(0, 1, H * S)[:, None]
        col = (np.array(top)[None, :] * (1 - g) + np.array(bot)[None, :] * g).astype(np.uint8)
        _g[k] = Image.fromarray(np.repeat(col[:, None, :], W * S, axis=1))
    return _g[k].copy()

def lerp(a, b, k): return a + (b - a) * k
def lc(c1, c2, k): return tuple(int(lerp(a, b, clamp(k))) for a, b in zip(c1, c2))
def dark(c, k=0.7): return tuple(int(x * k) for x in c)
def rot(pts, cx, cy, a):
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]
def chip(d, cx, cy, s, txt, col, size=54, tc=WH):
    if s <= 0.05: return
    w = (len(txt) * size * 0.36 + 60) * s; h = size * 0.95 * s
    R(d, cx - w, cy - h + 8, cx + w, cy + h + 8, h, dark(col))
    R(d, cx - w, cy - h, cx + w, cy + h, h, col)
    T(d, cx, cy + 2, txt, size * s, tc)
def win(t, a, b, fi=0.3, fo=0.25):
    """escala de entrada/salida de un elemento visible entre a y b"""
    if t < a or t > b: return 0.0
    return pop(t, a, fi) * (1 - ease((t - (b - fo)) / fo))
def heart(d, cx, cy, r, fill):
    E(d, cx - r * 0.5, cy - r * 0.2, r * 0.55, r * 0.55, fill); E(d, cx + r * 0.5, cy - r * 0.2, r * 0.55, r * 0.55, fill)
    P(d, [(cx - r * 1.02, cy - r * 0.05), (cx + r * 1.02, cy - r * 0.05), (cx, cy + r * 1.05)], fill)
def tick(d, cx, cy, s, col=WH):
    L(d, [(cx - 60 * s, cy), (cx - 15 * s, cy + 45 * s), (cx + 70 * s, cy - 50 * s)], col, 26 * s)
def cross(d, cx, cy, s, col=(235, 70, 80)):
    L(d, [(cx - 55 * s, cy - 55 * s), (cx + 55 * s, cy + 55 * s)], col, 24 * s)
    L(d, [(cx + 55 * s, cy - 55 * s), (cx - 55 * s, cy + 55 * s)], col, 24 * s)
def sparkles(d, t, t0, cx, cy, rad, n=10, col=(255, 220, 60)):
    k = clamp((t - t0) / 0.8)
    if k <= 0 or k >= 1: return
    for i in range(n):
        a = i * 2 * math.pi / n + t0
        star(d, cx + math.cos(a) * rad * ease(k), cy + math.sin(a) * rad * ease(k), 26 * (1 - k), col)
def shape(d, kind, cx, cy, r, fill, a=0.0):
    if r < 1: return
    if kind == 'circle': E(d, cx, cy, r, r, fill); return
    if kind == 'heart':
        heart(d, cx, cy, r * 0.85, fill); return
    if kind == 'star':
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5 + a; rr = r if i % 2 == 0 else r * 0.47
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        P(d, pts, fill); return
    n = {'triangle': 3, 'square': 4, 'diamond': 4, 'pentagon': 5, 'hexagon': 6}[kind]
    off = {'triangle': -math.pi / 2, 'square': math.pi / 4, 'diamond': 0, 'pentagon': -math.pi / 2, 'hexagon': 0}[kind]
    rr = r * (1.25 if kind == 'square' else 1.12 if kind == 'triangle' else 1.0)
    cyy = cy + (r * 0.2 if kind == 'triangle' else 0)
    P(d, [(cx + rr * math.cos(off + a + i * 2 * math.pi / n), cyy + rr * math.sin(off + a + i * 2 * math.pi / n)) for i in range(n)], fill)
def sky(d, t, ground=True):
    for x0, y0, sp, s in [(100, 300, 25, 1.0), (700, 520, 18, 0.8)]:
        Q.cloud(d, ((x0 + t * sp) % (W + 500)) - 250, y0 + math.sin(t + x0) * 8, s)
    if ground:
        E(d, 250, 2080, 780, 480, (115, 205, 115)); E(d, 880, 2120, 800, 470, (92, 188, 102))

# ------------------------------------------------------------------ personajes amigos
def luna(d, cx, cy, r, t, flap=1.0):
    VI = (165, 115, 225); LV = (225, 205, 250); BE = (255, 160, 50)
    f = math.sin(t * 14 * flap) * 0.5 + 0.5
    for sx in (-1, 1):
        P(d, [(cx + sx * r * 0.75, cy + r * 0.1), (cx + sx * r * (1.5 + 0.2 * f), cy + r * (0.2 - 0.9 * f)), (cx + sx * r * 1.25, cy + r * 0.95)], dark(VI, 0.85))
    E(d, cx, cy + r * 0.35, r * 0.85, r * 0.95, VI)
    E(d, cx, cy + r * 0.55, r * 0.55, r * 0.65, LV)
    for sx in (-1, 1):
        P(d, [(cx + sx * r * 0.35, cy - r * 0.55), (cx + sx * r * 0.75, cy - r * 1.05), (cx + sx * r * 0.8, cy - r * 0.35)], VI)
    for sx in (-1, 1):
        E(d, cx + sx * r * 0.33, cy - r * 0.15, r * 0.3, r * 0.3, WH)
        E(d, cx + sx * r * 0.33, cy - r * 0.13, r * 0.15, r * 0.16, DK)
        E(d, cx + sx * r * 0.37, cy - r * 0.2, r * 0.05, r * 0.05, WH)
    P(d, [(cx - r * 0.12, cy + r * 0.08), (cx + r * 0.12, cy + r * 0.08), (cx, cy + r * 0.3)], BE)
    for sx in (-1, 1): E(d, cx + sx * r * 0.62, cy + r * 0.15, r * 0.12, r * 0.08, PK)
    for sx in (-1, 1): E(d, cx + sx * r * 0.25, cy + r * 1.28, r * 0.15, r * 0.08, BE)

def tito(d, cx, cy, r, t, arm=None):
    CE = (110, 200, 245); CD = (70, 160, 215)
    for i in range(6):
        bx = cx + (i - 2.5) * r * 0.32
        pts = []
        for k in range(7):
            u = k / 6
            pts.append((bx + math.sin(t * 5 + i + u * 3) * r * 0.12 * u + (i - 2.5) * r * 0.12 * u, cy + r * 0.45 + u * r * 0.95))
        L(d, pts, CE, r * 0.2)
    if arm is not None:   # brazo extendido hacia (ax, ay)
        ax, ay = arm
        L(d, [(cx + r * 0.6, cy + r * 0.3), ((cx + ax) / 2 + 20, (cy + ay) / 2 - 40), (ax, ay)], CE, r * 0.2)
    E(d, cx, cy - r * 0.1, r * 0.9, r * 0.85, CE)
    for dx, dy in [(-0.45, -0.55), (0.5, -0.45), (0.1, -0.75)]: E(d, cx + r * dx, cy + r * dy, r * 0.09, r * 0.09, CD)
    for sx in (-1, 1):
        E(d, cx + sx * r * 0.32, cy - r * 0.05, r * 0.16, r * 0.19, WH)
        E(d, cx + sx * r * 0.32, cy - r * 0.02, r * 0.09, r * 0.11, DK)
        E(d, cx + sx * r * 0.6, cy + r * 0.22, r * 0.12, r * 0.08, PK)
    d.arc([(cx - r * 0.25) * S, (cy + r * 0.05) * S, (cx + r * 0.25) * S, (cy + r * 0.4) * S], 20, 160, fill=DK, width=max(2, int(r * 0.06 * S)))

def hop(t, a, b, r):
    """saltito de festejo"""
    if a <= t <= b: return -abs(math.sin((t - a) * 7)) * r * 0.35
    return 0.0

# ================================================================== 11 BLANCO + ROJO
WHITE = (250, 250, 250); RED = (235, 55, 70); BLU = (50, 120, 240); PINK = (255, 150, 185); CELE = (130, 205, 255)

def blob(d, cx, cy, r, col, t, ph=0.0):
    pts = []
    for i in range(24):
        a = i * 2 * math.pi / 24
        rr = r * (1 + 0.06 * math.sin(a * 3 + t * 5 + ph))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    P(d, pts, dark(col, 0.85) if col != WHITE else (215, 220, 230))
    P(d, [(x, y - r * 0.05) for x, y in pts], col)
    E(d, cx - r * 0.35, cy - r * 0.4, r * 0.18, r * 0.12, WH)

def mix_round(d, t, t0, c1, n1, c2, n2, cr, nr):
    lt = t - t0
    if lt < 0 or lt > 7.6: return
    out = 1 - ease((lt - 7.2) / 0.4)
    # ecuacion arriba
    s1, s2, s3 = pop(t, t0, 0.3) * out, pop(t, t0 + 0.25, 0.3) * out, pop(t, t0 + 4.3, 0.35) * out
    chip(d, 185, 300, s1, n1, c1, 44, INK if c1 == WHITE else WH)
    T(d, 378, 302, "+", 90 * s1, WH, stroke=8 * s1, sfill=(200, 60, 110))
    chip(d, 520, 300, s2, n2, c2, 44, WH)
    T(d, 682, 302, "=", 90 * s2, WH, stroke=8 * s2, sfill=(200, 60, 110))
    if lt < 4.3:
        T(d, 880, 302, "?", 110 * s2 * (1 + 0.1 * math.sin(t * 10)), WH, stroke=9, sfill=(200, 60, 110))
    else:
        chip(d, 895, 300, s3, nr, cr, 44, WH)
    # tazon
    bx, by = 540, 1180
    R(d, bx - 300, by - 30, bx + 300, by + 10, 20, (200, 210, 230))
    d.chord([(bx - 300) * S, (by - 250) * S, (bx + 300) * S, (by + 250) * S], 0, 180, fill=(235, 240, 250))
    # gotas que llegan
    for i, (col, x0) in enumerate([(c1, 250), (c2, 830)]):
        if lt < 3.0:
            sc = pop(t, t0 + 0.2 + i * 0.25, 0.35)
            k = ease((lt - 1.4 - i * 0.2) / 0.7)
            x = lerp(x0, bx + (i - 0.5) * 120, k); y = lerp(820, by + 40, k) - math.sin(math.pi * k) * 220
            blob(d, x, y, 120 * sc * (1 - 0.45 * k), col, t, i)
    # mezcla girando
    if 2.0 <= lt < 4.4:
        k = ease((lt - 2.0) / 0.5)
        for j in range(10):
            a = j * 2 * math.pi / 10 + lt * 6
            rr = 170 * k
            d.pieslice([(bx - rr) * S, (by + 60 - rr * 0.55) * S, (bx + rr) * S, (by + 60 + rr * 0.55) * S], math.degrees(a), math.degrees(a + math.pi / 5), fill=c1 if j % 2 else c2)
        n = 3 - int((lt - 2.0) / 0.8)
        if lt > 2.0 and n >= 1:
            fr = ((lt - 2.0) % 0.8) / 0.8
            T(d, 540, 760, str(n), 200 * (1.2 - 0.3 * fr), WH, stroke=12)
    if lt >= 4.3:
        k = pop(t, t0 + 4.3, 0.45)
        E(d, bx, by + 60, 190 * k, 105 * k, cr)
        E(d, bx - 60, by + 30, 40 * k, 18 * k, lc(cr, WH, 0.5))
        sparkles(d, t, t0 + 4.3, bx, by - 60, 380, 12)
        ts = pop(t, t0 + 4.5, 0.4) * out
        T(d, 540, 760, "¡" + nr + "!", 150 * ts, cr, stroke=12 * ts, sfill=WH)
    hy = hop(t, t0 + 4.4, t0 + 6.0, 120)
    pipo(Dbox[0], 860, 1560 + hy, 110, t, wave=lt > 4.4, happy=lt > 4.4, up=lt < 4.4)

Dbox = [None]
def frame_blanco(t):
    img = grad((255, 205, 225), (190, 225, 255)); d = ImageDraw.Draw(img); Dbox[0] = d
    for i in range(14):
        x = (i * 160 + t * 40) % (W + 200) - 100; y = 1750 + 40 * math.sin(i + t)
        E(d, x, y, 70, 70, RAIN[i % 6])
    R(d, -10, 1720, W + 10, 1940, 0, (255, 255, 255))
    if t < 1.6:
        s = pop(t, 0.0, 0.35) * (1 - ease((t - 1.35) / 0.25))
        T(d, 540, 560, "BLANCO\n+ ROJO\n= ¿?", 170 * s, WH, stroke=14 * s, sfill=(200, 60, 110), step=1.05)
        blob(d, 300, 1150, 150 * s, WHITE, t); blob(d, 780, 1150, 150 * s, RED, t, 1)
        pipo(d, 540, 1450, 110 * s, t, wave=True, happy=True)
    mix_round(d, t, 1.5, WHITE, "BLANCO", RED, "ROJO", PINK, "ROSA")
    mix_round(d, t, 9.1, WHITE, "BLANCO", BLU, "AZUL", CELE, "CELESTE")
    if t >= 16.7:
        s = pop(t, 16.7, 0.4)
        R(d, 90, 420, 990, 1250, 60, (255, 255, 255))
        T(d, 540, 540, "Con BLANCO\nel color se aclara", 74 * s, INK, step=1.15)
        for i, (a, b) in enumerate([(RED, PINK), (BLU, CELE)]):
            y = 830 + i * 250; ss = pop(t, 17.0 + i * 0.3, 0.35)
            blob(d, 300, y, 85 * ss, a, t, i); L(d, [(450, y), (620, y)], INK, 18 * ss); P(d, [(600, y - 40 * ss), (660, y), (600, y + 40 * ss)], INK); blob(d, 780, y, 85 * ss, b, t, i + 2)
        pipo(d, 540, 1450 + hop(t, 17.5, 19.6, 110), 110, t, wave=True, happy=True)
        sparkles(d, t, 18.2, 540, 900, 450, 14)
    return img.reduce(S)

EV = {}
EV['blanco'] = [["pop", 0.05, 0.4]] + sum([[["pop", t0, 0.3], ["pop", t0 + 0.25, 0.3], ["whoosh", t0 + 1.3, t0 + 2.1, 0.3], ["bubble", t0 + 2.2, 0.2],
               ["pop", t0 + 2.4, 0.2], ["pop", t0 + 3.2, 0.2], ["pop", t0 + 4.0, 0.22], ["ding", t0 + 4.3, 0.25], ["sparkle", t0 + 4.4, 0.2]] for t0 in (1.5, 9.1)], []) + \
    [["pop", 16.7, 0.3], ["pop", 17.0, 0.2], ["pop", 17.3, 0.2], ["sparkle", 18.2, 0.2]]

# ================================================================== 12 ¿CUAL ES MAS SANO?
def apple(d, cx, cy, r):
    E(d, cx - r * 0.35, cy, r * 0.65, r * 0.75, (230, 50, 60)); E(d, cx + r * 0.35, cy, r * 0.65, r * 0.75, (230, 50, 60))
    E(d, cx - r * 0.35, cy - r * 0.3, r * 0.18, r * 0.12, (255, 140, 140))
    L(d, [(cx, cy - r * 0.6), (cx + r * 0.1, cy - r * 1.0)], (120, 80, 40), r * 0.1)
    E(d, cx + r * 0.35, cy - r * 0.85, r * 0.28, r * 0.13, (80, 190, 80))
def lolly(d, cx, cy, r):
    L(d, [(cx, cy + r * 0.2), (cx, cy + r * 1.25)], (245, 245, 245), r * 0.14)
    E(d, cx, cy - r * 0.25, r * 0.8, r * 0.8, (255, 90, 170))
    for k, c in enumerate([(255, 230, 90), (90, 200, 255), WH]):
        rr = r * (0.6 - k * 0.18)
        d.arc([(cx - rr) * S, (cy - r * 0.25 - rr) * S, (cx + rr) * S, (cy - r * 0.25 + rr) * S], 0, 300, fill=c, width=int(r * 0.12 * S))
def fries(d, cx, cy, r):
    for i in range(7):
        x = cx + (i - 3) * r * 0.2; h = r * (0.9 + 0.25 * ((i * 37) % 3))
        R(d, x - r * 0.08, cy - h, x + r * 0.08, cy, 6, (255, 205, 60))
    P(d, [(cx - r * 0.8, cy - r * 0.3), (cx + r * 0.8, cy - r * 0.3), (cx + r * 0.6, cy + r * 0.9), (cx - r * 0.6, cy + r * 0.9)], (230, 50, 60))
    E(d, cx, cy + r * 0.25, r * 0.22, r * 0.22, (255, 210, 60))
def broccoli(d, cx, cy, r):
    P(d, [(cx - r * 0.2, cy), (cx + r * 0.2, cy), (cx + r * 0.3, cy + r), (cx - r * 0.3, cy + r)], (150, 210, 100))
    for dx, dy, rr in [(-0.5, -0.1, 0.45), (0.5, -0.1, 0.45), (0, -0.45, 0.5), (-0.25, 0.1, 0.38), (0.25, 0.1, 0.38)]:
        E(d, cx + r * dx, cy + r * dy, r * rr, r * rr, (60, 160, 70))
    for dx, dy in [(-0.5, -0.25), (0.1, -0.6), (0.45, -0.2)]: E(d, cx + r * dx, cy + r * dy, r * 0.1, r * 0.1, (110, 200, 100))
def soda(d, cx, cy, r):
    R(d, cx - r * 0.5, cy - r * 0.95, cx + r * 0.5, cy + r * 0.95, r * 0.15, (220, 40, 50))
    R(d, cx - r * 0.42, cy - r * 1.05, cx + r * 0.42, cy - r * 0.9, 8, (200, 200, 210))
    R(d, cx - r * 0.5, cy - r * 0.15, cx + r * 0.5, cy + r * 0.25, 0, WH)
    for k in range(4): E(d, cx - r * 0.25 + k * r * 0.16, cy - r * 0.5 + (k % 2) * r * 0.15, r * 0.05, r * 0.05, (255, 200, 200))
def water(d, cx, cy, r):
    P(d, [(cx - r * 0.6, cy - r * 0.9), (cx + r * 0.6, cy - r * 0.9), (cx + r * 0.45, cy + r * 0.95), (cx - r * 0.45, cy + r * 0.95)], (215, 240, 255))
    P(d, [(cx - r * 0.52, cy - r * 0.3), (cx + r * 0.52, cy - r * 0.3), (cx + r * 0.45, cy + r * 0.95), (cx - r * 0.45, cy + r * 0.95)], (90, 185, 250))
    E(d, cx, cy - r * 0.3, r * 0.52, r * 0.08, (150, 215, 255))
    E(d, cx - r * 0.2, cy + r * 0.3, r * 0.07, r * 0.07, WH); E(d, cx + r * 0.15, cy + r * 0.55, r * 0.05, r * 0.05, WH)

ROUNDS = [(2.0, (apple, "Manzana"), (lolly, "Chupetín"), 0, "¡LA MANZANA!"),
          (8.2, (fries, "Papas fritas"), (broccoli, "Brócoli"), 1, "¡EL BRÓCOLI!"),
          (14.4, (water, "Agua"), (soda, "Gaseosa"), 0, "¡EL AGUA!")]

def frame_sano(t):
    img = grad((120, 215, 160), (255, 240, 170)); d = ImageDraw.Draw(img)
    for i in range(10):
        a = t * 0.3 + i * 0.63
        E(d, 540 + math.cos(a) * 620, 960 + math.sin(a) * 900, 45, 45, (235, 250, 225))
    if t < 2.1:
        s = pop(t, 0.0, 0.35) * (1 - ease((t - 1.85) / 0.25))
        T(d, 540, 560, "¿CUÁL ES\nMÁS SANO?", 150 * s, WH, stroke=13 * s, sfill=(40, 130, 80), step=1.08)
        apple(d, 330, 1080, 140 * s); lolly(d, 750, 1060, 140 * s)
        T(d, 540, 1080, "VS", 90 * s, (255, 90, 90), stroke=8 * s, sfill=WH)
        pipo(d, 540, 1450, 120 * s, t, wave=True, happy=True)
    for k, (t0, a, b, ok, txt) in enumerate(ROUNDS):
        lt = t - t0
        if lt < 0 or lt > 6.0: continue
        out = 1 - ease((lt - 5.6) / 0.35)
        chip(d, 540, 240, pop(t, t0, 0.3) * out, f"RONDA {k + 1}", (255, 120, 60), 52)
        for i, (fn, name) in enumerate((a, b)):
            cx = 290 if i == 0 else 790; cy = 860
            s = pop(t, t0 + 0.15 + i * 0.2, 0.4) * out
            good = (i == ok); rev = lt >= 3.4
            if rev and not good: s *= 1 - 0.18 * ease((lt - 3.4) / 0.3)
            if rev and good: s *= 1 + 0.12 * ease((lt - 3.4) / 0.3)
            ring = (90, 210, 120) if (rev and good) else (200, 200, 205) if rev else ((255, 110, 110) if i == 0 else (90, 160, 255))
            E(d, cx, cy + 12, 230 * s, 230 * s, dark(ring, 0.8)); E(d, cx, cy, 230 * s, 230 * s, ring); E(d, cx, cy, 195 * s, 195 * s, WH)
            fn(d, cx, cy + 10, 120 * s)
            T(d, cx, cy + 300 * s, name, 58 * s, INK if not (rev and not good) else (150, 150, 160))
            if rev and good:
                ts = pop(t, t0 + 3.4, 0.35) * out
                E(d, cx + 160 * s, cy - 160 * s, 70 * ts, 70 * ts, (90, 210, 120)); tick(d, cx + 160 * s, cy - 155 * s, 0.8 * ts)
                sparkles(d, t, t0 + 3.4, cx, cy, 330, 10)
            if rev and not good:
                cross(d, cx, cy, 1.4 * pop(t, t0 + 3.4, 0.3) * out)
        T(d, 540, 870, "VS", 80 * pop(t, t0 + 0.5, 0.3) * out, (255, 90, 90), stroke=8, sfill=WH)
        if lt < 3.4 and lt > 0.6:
            n = 3 - int((lt - 0.6) / 0.95)
            fr = ((lt - 0.6) % 0.95) / 0.95
            E(d, 540, 1330, 90, 90, WH)
            d.arc([450 * S, 1240 * S, 630 * S, 1420 * S], -90, -90 + 360 * (1 - fr), fill=(255, 90, 90) if n == 1 else (60, 160, 255), width=int(16 * S))
            T(d, 540, 1335, str(max(1, n)), 100 * (1.15 - 0.2 * fr), INK)
        if lt >= 3.5:
            ts = pop(t, t0 + 3.5, 0.4) * out
            T(d, 540, 1340, txt, 100 * ts, (40, 150, 80), stroke=9 * ts, sfill=WH)
        pipo(d, 540, 1560 + hop(t, t0 + 3.4, t0 + 5.2, 105), 105, t, wave=lt > 3.4, happy=lt > 3.4, up=lt < 3.4)
    if t >= 20.4:
        s = pop(t, 20.4, 0.3)
        T(d, 540, 800, "¡3 DE 3!\n¿Y vos?", 130 * s, WH, stroke=12 * s, sfill=(40, 130, 80), step=1.1)
        pipo(d, 540, 1350, 130 * s, t, wave=True, happy=True)
    return img.reduce(S)

EV['sano'] = [["pop", 0.05, 0.4]] + sum([[["pop", t0, 0.3], ["pop", t0 + 0.15, 0.25], ["pop", t0 + 0.35, 0.25], ["pop", t0 + 0.6, 0.18],
             ["pop", t0 + 1.55, 0.18], ["pop", t0 + 2.5, 0.2], ["ding", t0 + 3.4, 0.25], ["sparkle", t0 + 3.5, 0.2]] for t0, *_ in ROUNDS], []) + [["pop", 20.4, 0.3]]

# ================================================================== 19 PINTURA MAGICA (visual)
PCOL = [(255, 80, 120), (255, 170, 40), (80, 205, 120), (60, 160, 255), (170, 100, 240), (255, 220, 60)]
DROPS = [(0.25 + i * 1.3, 220 + (i * 270) % 640, PCOL[i % 6]) for i in range(5)]

def drop(d, cx, cy, r, col):
    E(d, cx, cy, r, r, col)
    P(d, [(cx - r * 0.92, cy - r * 0.35), (cx + r * 0.92, cy - r * 0.35), (cx, cy - r * 2.2)], col)
    E(d, cx - r * 0.35, cy - r * 0.2, r * 0.2, r * 0.25, WH)

def paint_seg(d, t):
    base = (255, 245, 230)
    d.rectangle([0, 0, W * S, H * S], fill=base)
    for i, (t0, x, col) in enumerate(DROPS):
        land = t0 + 0.5
        if t < t0: break
        if t < land:
            k = (t - t0) / 0.5
            drop(d, x, lerp(-120, 980, k * k), 70, col)
        else:
            k = ease((t - land) / 0.7)
            E(d, x, 980, 2300 * k, 2300 * k, col)
            for j in range(8):
                a = j * math.pi / 4 + i
                q = clamp((t - land) / 0.5)
                if q < 1: E(d, x + math.cos(a) * 260 * q, 980 + math.sin(a) * 260 * q - 120 * math.sin(math.pi * q), 22 * (1 - q), 22 * (1 - q), lc(col, WH, 0.4))

RAMPS = [(130, 520, 760, 620), (950, 760, 320, 860), (130, 1000, 760, 1100), (950, 1240, 320, 1340), (130, 1480, 760, 1580)]
def ball_pos(u):
    """u en rampas: cada rampa 0.9 s, caida 0.25 s"""
    seg = 1.15; i = int(u // seg); f = u - i * seg
    if i >= len(RAMPS): return None
    x0, y0, x1, y1 = RAMPS[i]
    if f < 0.9:
        k = f / 0.9; k = k * k * 0.4 + k * 0.6
        return lerp(x0, x1, k), lerp(y0, y1, k) - 34
    k = (f - 0.9) / 0.25
    nx = RAMPS[i + 1][0] if i + 1 < len(RAMPS) else x1
    return lerp(x1, x1 + (40 if x1 > x0 else -40), k), lerp(y1, y1 + 240, k * k) - 34

def ramps_seg(d, t):
    lt = t - 7.0
    n = 12; sw = W / n
    off = (lt * 120) % (6 * sw)
    for i in range(-6, n + 1):
        x0 = i * sw + off
        d.rectangle([x0 * S, 0, (x0 + sw + 1) * S, H * S], fill=lc(PCOL[i % 6], WH, 0.55))
    for x0, y0, x1, y1 in RAMPS:
        L(d, [(x0, y0), (x1, y1)], (255, 255, 255), 30)
        L(d, [(x0, y0 + 10), (x1, y1 + 10)], (220, 220, 235), 10)
    for j in range(22):
        st = j * 0.34
        u = lt - st
        if u < 0: continue
        p = ball_pos(u)
        if p is None: continue
        col = PCOL[j % 6]
        E(d, p[0], p[1] + 6, 32, 32, dark(col)); E(d, p[0], p[1], 32, 32, col); E(d, p[0] - 10, p[1] - 10, 9, 9, WH)
    # frascos abajo
    for k in range(6):
        cx = 100 + k * 176
        R(d, cx - 70, 1650, cx + 70, 1880, 26, (255, 255, 255))
        fill = clamp((lt - 1.5 - k * 0.3) / 5.0)
        R(d, cx - 58, 1868 - 200 * fill, cx + 58, 1868, 20, PCOL[k])

def spiral_seg(d, t):
    lt = t - 14.0
    d.rectangle([0, 0, W * S, H * S], fill=(25, 20, 50))
    cx, cy = 540, 960
    for ring in range(9, 0, -1):
        rr = ring * 130 * (1 + 0.06 * math.sin(lt * 6 - ring))
        a0 = lt * (1.4 if ring % 2 else -1.4) * 60
        for k in range(12):
            col = PCOL[(k + ring + int(lt * 3)) % 6]
            d.pieslice([(cx - rr) * S, (cy - rr) * S, (cx + rr) * S, (cy + rr) * S], a0 + k * 30, a0 + k * 30 + 30, fill=col)
    E(d, cx, cy, 90 + 20 * math.sin(lt * 8), 90 + 20 * math.sin(lt * 8), WH)
    star(d, cx, cy, 60, (255, 210, 60))

def frame_pintura(t):
    img = Image.new('RGB', (W * S, H * S)); d = ImageDraw.Draw(img)
    if t < 7.0: paint_seg(d, t)
    elif t < 14.0: ramps_seg(d, t)
    else: spiral_seg(d, t)
    # transiciones con circulo
    for tt, col in [(7.0, (255, 255, 255)), (14.0, (25, 20, 50))]:
        k = (t - tt + 0.35) / 0.7
        if 0 < k < 1:
            r = 1400 * math.sin(math.pi * k)
            E(d, 540, 960, r, r, col)
    if t > 20.3:
        k = (t - 20.3) / 0.7
        drop(d, 540, lerp(-120, 980, k * k), 70, PCOL[0])
    if t < 1.0:
        s = 1 - ease((t - 0.6) / 0.4)
        T(d, 540, 300, "¡MIRÁ!", 130 * s, WH, stroke=11 * s, sfill=(255, 80, 120))
    return img.reduce(S)

EV['pintura'] = [["bubble", t0 + 0.5, 0.25] for t0, _, _ in DROPS] + [["whoosh", 6.6, 7.4, 0.3], ["whoosh", 13.6, 14.4, 0.3]] + \
    [["pop", 7.0 + j * 0.34 + 0.9, 0.12] for j in range(18)] + [["sparkle", 15.0 + k * 1.2, 0.15] for k in range(5)] + [["bubble", 21.0, 0.2]]

# ================================================================== 20 PIPO Y LUNA
def frame_luna(t):
    dim = clamp((t - 5.6) / 0.6) * (1 - clamp((t - 10.6) / 0.8))
    img = grad(lc((110, 200, 255), (120, 130, 160), dim), lc((215, 240, 255), (180, 185, 200), dim)); d = ImageDraw.Draw(img)
    # sol
    sun_k = 1 + 0.25 * clamp((t - 12) / 0.6)
    sx, sy = 860, 320
    for k in range(14):
        a = k * 2 * math.pi / 14 + t * (0.4 + 1.2 * (t > 12))
        L(d, [(sx + math.cos(a) * 130 * sun_k, sy + math.sin(a) * 130 * sun_k), (sx + math.cos(a) * 185 * sun_k, sy + math.sin(a) * 185 * sun_k)], (255, 200, 40), 22)
    E(d, sx, sy, 110 * sun_k, 110 * sun_k, (255, 215, 60))
    E(d, sx - 35, sy - 10, 12, 16, DK); E(d, sx + 35, sy - 10, 12, 16, DK)
    d.arc([(sx - 40) * S, (sy) * S, (sx + 40) * S, (sy + 45) * S], 20, 160, fill=DK, width=10)
    E(d, 250, 1900, 780, 480, (115, 205, 115)); E(d, 880, 1940, 800, 470, (92, 188, 102))
    # nube gris
    if 5.4 < t < 11.8:
        if t < 7.0: cx = lerp(-400, 640, ease((t - 5.4) / 1.6))
        elif t < 10.0: cx = 640 + math.sin(t * 3) * 15
        else: cx = lerp(640, 1500, ease((t - 10.0) / 1.5))
        for dx, dy, rr in [(0, 0, 120), (110, -40, 140), (230, 0, 120), (110, 50, 110)]:
            E(d, cx - 120 + dx, 340 + dy, rr, rr * 0.85, (150, 155, 170))
        if 7.0 < t < 10.0:
            for k in range(6):
                x = cx - 80 + k * 45; y = 470 + ((t * 600 + k * 70) % 260)
                L(d, [(x, y), (x - 6, y + 30)], (120, 170, 230), 8)
    # maceta y planta
    px, py = 540, 1500
    P(d, [(px - 150, py - 160), (px + 150, py - 160), (px + 115, py + 40), (px - 115, py + 40)], (215, 110, 70))
    R(d, px - 170, py - 190, px + 170, py - 140, 16, (235, 130, 85))
    gh = 70 + 80 * ease((t - 2.4) / 2.6) + 560 * ease((t - 12.2) / 3.4)
    droop = 0.6 * dim
    top = (px + math.sin(t * 2) * 10 + droop * 60, py - 190 - gh)
    L(d, [(px, py - 190), (px + droop * 40, py - 190 - gh * 0.5), top], (70, 170, 70), 22)
    nl = 1 + int(clamp((gh - 80) / 560) * 5)
    for i in range(nl):
        f = (i + 1) / (nl + 1); yy = py - 190 - gh * f; side = -1 if i % 2 else 1
        lsz = 60 * (1 - droop * 0.4)
        E(d, px + side * 55 + droop * 30, yy + droop * 25, lsz, lsz * 0.42, (90, 195, 80))
    if t > 15.8:
        k = pop(t, 15.8, 0.6)
        fx, fy = top
        for j in range(8):
            a = j * math.pi / 4 + t * 0.6
            E(d, fx + math.cos(a) * 95 * k, fy + math.sin(a) * 95 * k, 62 * k, 62 * k, (255, 120, 170) if j % 2 else (255, 160, 200))
        E(d, fx, fy, 70 * k, 70 * k, (255, 215, 60))
        E(d, fx - 22 * k, fy - 10 * k, 9 * k, 12 * k, DK); E(d, fx + 22 * k, fy - 10 * k, 9 * k, 12 * k, DK)
        d.arc([(fx - 28 * k) * S, (fy) * S, (fx + 28 * k) * S, (fy + 32 * k) * S], 20, 160, fill=DK, width=max(2, int(7 * k * S)))
        sparkles(d, t, 15.9, fx, fy, 320, 12)
    # Pipo regando
    happy = t > 15.9 or t < 2.0
    hy = hop(t, 16.2, 21, 100)
    pipo(d, 210, 1310 + hy, 100, t, wave=happy, happy=happy, up=(5.6 < t < 10.5))
    if 1.9 < t < 5.6:
        k = pop(t, 1.9, 0.3) * (1 - ease((t - 5.3) / 0.3))
        cx, cy = 345, 1260
        R(d, cx - 55 * k, cy - 40 * k, cx + 55 * k, cy + 45 * k, 16, (70, 160, 230))
        L(d, [(cx + 50 * k, cy - 10 * k), (cx + 120 * k, cy - 60 * k)], (70, 160, 230), 16 * k)
        if t > 2.3:
            for j in range(7):
                q = ((t * 1.6 + j / 7) % 1.0)
                E(d, lerp(cx + 125, px - 20, q), lerp(cy - 60, py - 210, q) - math.sin(math.pi * q) * 90, 11, 15, (90, 180, 255))
    # Luna
    if t < 8.4: lx, ly = 860 + math.sin(t * 2) * 20, 900 + math.sin(t * 3) * 25
    elif t < 9.4: lx, ly = lerp(860, 760, ease(t - 8.4)), lerp(900, 560, ease(t - 8.4))
    elif t < 11.0: lx, ly = 760 + math.sin(t * 20) * 12, 560
    elif t < 12.5: lx, ly = lerp(760, 860, ease((t - 11) / 1.5)), lerp(560, 900, ease((t - 11) / 1.5))
    else: lx, ly = 860 + math.sin(t * 2) * 20, 900 + math.sin(t * 3) * 25 + hop(t, 16.2, 21, 100)
    luna(d, lx, ly, 95, t, 2.2 if 8.4 < t < 11.2 else 1.0)
    if 9.4 < t < 11.2:
        for k in range(4):
            q = ((t * 2.5 + k / 4) % 1.0)
            L(d, [(lx - 120 - 260 * q, ly - 120 + k * 50), (lx - 220 - 260 * q, ly - 120 + k * 50)], (255, 255, 255), 10)
        chip(d, 540, 1000, win(t, 9.5, 11.2), "¡FUERA, NUBE!", (165, 115, 225), 54)
    chip(d, 540, 1000, win(t, 6.6, 8.4), "¡OH, NO!", (120, 125, 150), 58)
    if t < 2.0:
        s = pop(t, 0, 0.35) * (1 - ease((t - 1.75) / 0.25))
        T(d, 540, 640, "¡PIPO Y LUNA\nCUIDAN UNA\nPLANTITA!", 112 * s, WH, stroke=11 * s, sfill=(60, 140, 70), step=1.08)
    if t > 17.0:
        s = pop(t, 17.0, 0.4)
        T(d, 540, 200, "¡LO LOGRAMOS!", 110 * s, WH, stroke=11 * s, sfill=(220, 80, 140))
        for k in range(8):
            q = ((t - 17.0) * 0.45 + k / 8) % 1.0
            heart(d, 120 + k * 120, 1650 - q * 1300, 30 * (1 - q * 0.5), (255, 110, 150))
    return img.reduce(S)

EV['luna'] = [["pop", 0.05, 0.4], ["bubble", 2.4, 0.2], ["bubble", 3.3, 0.18], ["bubble", 4.2, 0.18], ["whoosh", 5.4, 7.0, 0.25], ["pop", 6.6, 0.25],
              ["whoosh", 8.4, 9.4, 0.25], ["whoosh", 9.6, 11.4, 0.35], ["pop", 9.5, 0.25], ["sparkle", 12.2, 0.18], ["pop", 13.0, 0.15], ["pop", 13.8, 0.15],
              ["pop", 14.6, 0.15], ["ding", 15.8, 0.25], ["sparkle", 16.0, 0.2], ["pop", 17.0, 0.3]]

# ================================================================== 22 FORMAS QUE ENCAJAN (visual)
BOARDS = [((255, 120, 150), ['circle', 'square', 'triangle', 'star']),
          ((80, 180, 255), ['heart', 'hexagon', 'circle', 'diamond']),
          ((120, 210, 110), ['star', 'triangle', 'pentagon', 'heart']),
          ((255, 180, 50), ['square', 'circle', 'hexagon', 'star']),
          ((170, 110, 240), ['diamond', 'heart', 'triangle', 'pentagon'])]
SLOTS = [(330, 750), (750, 750), (330, 1170), (750, 1170)]
FROM = [(-200, 200), (1280, 300), (-200, 1800), (1280, 1700)]
def board(d, bx, b, t, lt):
    col, kinds = BOARDS[b]
    R(d, bx - 450, 500 + 16, bx + 450, 1420 + 16, 70, dark(col, 0.7))
    R(d, bx - 450, 500, bx + 450, 1420, 70, col)
    for i, (sx, sy) in enumerate(SLOTS):
        shape(d, kinds[i], bx - 540 + sx, sy, 140, dark(col, 0.6))
    for i, (sx, sy) in enumerate(SLOTS):
        ts = 0.25 + i * 0.75
        if lt < ts: continue
        k = clamp((lt - ts) / 0.55); e = ease(k)
        fx, fy = FROM[(i + b) % 4]
        x = lerp(fx, bx - 540 + sx, e); y = lerp(fy, sy, e) - math.sin(math.pi * k) * 180
        ang = (1 - e) * 4 * (1 if i % 2 else -1)
        sc = 1.0
        if k >= 1:
            q = clamp((lt - ts - 0.55) / 0.25); sc = 1 + 0.18 * math.sin(math.pi * q)
            if q < 1:
                rr = 150 + 120 * q
                d.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], outline=WH, width=int(10 * (1 - q) * S) + 1)
        c = RAIN[(i + b * 2) % 6]
        if c == col: c = RAIN[(i + b * 2 + 1) % 6]
        shape(d, kinds[i], x, y + 8, 128 * sc, dark(c), ang if kinds[i] != 'circle' else 0)
        shape(d, kinds[i], x, y, 128 * sc, c, ang if kinds[i] != 'circle' else 0)
    if lt > 3.3:
        sparkles(d, t, b * 4 + 3.3, bx, 960, 520, 14, WH)

def frame_formas(t):
    b = min(4, int(t // 4)); lt = t - b * 4
    bg = lc(BOARDS[b][0], WH, 0.6)
    img = Image.new('RGB', (W * S, H * S), bg); d = ImageDraw.Draw(img)
    for i in range(16):
        a = i * 0.9 + t * 0.5
        shape(d, BOARDS[(b + i) % 5][1][i % 4], (i * 97 + t * 30) % 1200 - 60, (i * 211 + t * 60) % 2000 - 40, 40, lc(BOARDS[b][0], WH, 0.4), a)
    bx = 540
    if lt > 3.65: bx = 540 - ease((lt - 3.65) / 0.35) * 1200
    board(d, bx, b, t, lt)
    if lt > 3.65 and b < 4:
        board(d, bx + 1200, b + 1, t, -1)
    if b == 4 and lt > 3.65:
        board(d, bx + 1200, 0, t, -1)
    # contador de tableros
    for k in range(5):
        E(d, 380 + k * 80, 1600, 22, 22, WH if k <= b else lc(BOARDS[b][0], WH, 0.3))
    return img.reduce(S)

EV['formas'] = sum([[["whoosh", b * 4 + 0.25 + i * 0.75, b * 4 + 0.75 + i * 0.75, 0.15] for i in range(4)] +
                    [["pop", b * 4 + 0.8 + i * 0.75, 0.35] for i in range(4)] + [["sparkle", b * 4 + 3.3, 0.22], ["whoosh", b * 4 + 3.65, b * 4 + 4.0, 0.2]] for b in range(5)], [])

# ================================================================== 23 PIPO Y TITO ARMAN UNA CASA
HX, GY = 540, 1450   # base de la casa
def fly(t, a, b, p0, p1, arc=200):
    k = ease((t - a) / (b - a))
    return lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k) - math.sin(math.pi * k) * arc, k

def frame_tito(t):
    img = grad((120, 205, 255), (215, 240, 255)); d = ImageDraw.Draw(img)
    sky(d, t, ground=False)
    R(d, -10, GY - 10, W + 10, H + 10, 0, (110, 200, 110)); R(d, -10, GY - 10, W + 10, GY + 25, 0, (90, 180, 95))
    for k in range(9):
        fx = 70 + k * 120 + (k % 2) * 40; fy = 1600 + (k * 73) % 260; sw_ = math.sin(t * 3 + k) * 6
        L(d, [(fx, fy + 40), (fx + sw_, fy)], (70, 160, 70), 8)
        for j in range(5):
            a = j * 2 * math.pi / 5
            E(d, fx + sw_ + math.cos(a) * 16, fy + math.sin(a) * 16, 13, 13, RAIN[k % 6])
        E(d, fx + sw_, fy, 10, 10, (255, 230, 90))
    pc, tc = (200, 1330), (880, 1300)
    # paredes (cuadrado)
    if t > 2.2:
        x, y, k = fly(t, 2.2, 3.0, (pc[0] + 80, pc[1] - 80), (HX, GY - 170), 260)
        sq = 0.5 + 0.5 * k
        R(d, x - 210 * sq, y - 170 * sq, x + 210 * sq, y + 170 * sq, 18, (70, 140, 240))
        R(d, x - 210 * sq, y + 120 * sq, x + 210 * sq, y + 170 * sq, 0, (60, 120, 215))
    # ventanas (circulos)
    for i, wx in enumerate((HX - 110, HX + 110)):
        a = 4.8 + i * 0.4
        if t > a:
            x, y, k = fly(t, a, a + 0.7, (tc[0] - 60, tc[1] - 80), (wx, GY - 230), 300)
            E(d, x, y, 58, 58, WH); E(d, x, y, 46, 46, (255, 215, 70))
            L(d, [(x - 46, y), (x + 46, y)], WH, 8); L(d, [(x, y - 46), (x, y + 46)], WH, 8)
    # puerta (rectangulo)
    if t > 7.9:
        x, y, k = fly(t, 7.9, 8.7, (pc[0] + 80, pc[1] - 80), (HX, GY - 90), 240)
        R(d, x - 55, y - 90, x + 55, y + 90, 14, (170, 100, 55)); E(d, x + 30, y + 5, 9, 9, (255, 215, 70))
    # techo (triangulo): llega al reves y Tito lo da vuelta
    if t > 10.2:
        cx, cy = HX, 995
        if t < 11.0:
            x, y, k = fly(t, 10.2, 11.0, (tc[0] - 40, tc[1] - 120), (cx, cy), 320); a = math.pi
        else:
            x, y = cx, cy
            a = math.pi * (1 - ease((t - 13.6) / 0.8)) + (math.sin(t * 8) * 0.08 if t < 13.6 else 0)
        pts = [(x - 270, y + 115), (x + 270, y + 115), (x, y - 115)]
        P(d, rot(pts, x, y, a), (235, 70, 80))
        P(d, rot([(x - 230, y + 95), (x + 230, y + 95), (x, y - 85)], x, y, a), (250, 105, 100))
    # humo y festejo
    if t > 15.0:
        for k in range(5):
            q = ((t - 15.0) * 0.6 + k / 5) % 1.0
            E(d, HX + 170 + math.sin(q * 6) * 25, 920 - q * 500, 30 + 40 * q, 30 + 40 * q, (240, 240, 245))
        sparkles(d, t, 14.6, HX, 1150, 480, 16)
    # chips de formas
    for a, b, txt, col in [(3.0, 4.6, "CUADRADO", (70, 140, 240)), (5.9, 7.7, "CÍRCULOS", (240, 175, 30)), (8.8, 10.1, "RECTÁNGULO", (170, 100, 55)), (14.4, 16.0, "TRIÁNGULO", (235, 70, 80))]:
        chip(d, 540, 560, win(t, a, b), txt, col, 62)
    if 11.2 < t < 13.6:
        s = pop(t, 11.2, 0.35)
        T(d, 540, 560, "¡ESTÁ AL REVÉS!", 96 * s, WH, stroke=10 * s, sfill=(235, 70, 80))
        T(d, 540, 760, "?", 160 * s * (1 + 0.1 * math.sin(t * 9)), (255, 200, 40), stroke=10, sfill=WH)
    # personajes
    cheer = t > 14.6 or t < 1.9
    pipo(d, pc[0], pc[1] + hop(t, 14.8, 21, 95), 95, t, wave=cheer or 2.0 < t < 3.0 or 7.8 < t < 8.8, happy=cheer, up=11.2 < t < 13.6)
    arm = None
    if 4.7 < t < 6.0 or 10.1 < t < 11.0: arm = (tc[0] - 200, tc[1] - 180)
    if 13.4 < t < 14.5: arm = (HX + 200, 960)
    tito(d, tc[0], tc[1] + hop(t, 14.8, 21, 95), 105, t, arm)
    if t < 1.9:
        s = pop(t, 0, 0.35) * (1 - ease((t - 1.65) / 0.25))
        T(d, 540, 640, "¡PIPO Y TITO\nARMAN UNA\nCASA!", 120 * s, WH, stroke=11 * s, sfill=(50, 110, 200), step=1.08)
    if t > 16.2:
        s = pop(t, 16.2, 0.4)
        T(d, 540, 560, "¡CASA LISTA!", 120 * s, WH, stroke=11 * s, sfill=(50, 110, 200))
        for k in range(6):
            q = ((t - 16.2) * 0.5 + k / 6) % 1.0
            heart(d, 140 + k * 160, 1700 - q * 900, 28, (255, 110, 150))
    return img.reduce(S)

EV['tito'] = [["pop", 0.05, 0.4], ["whoosh", 2.2, 3.0, 0.25], ["pop", 3.0, 0.35], ["whoosh", 4.8, 5.5, 0.2], ["pop", 5.5, 0.3], ["pop", 5.9, 0.3],
              ["whoosh", 7.9, 8.7, 0.2], ["pop", 8.7, 0.35], ["whoosh", 10.2, 11.0, 0.25], ["pop", 11.0, 0.35], ["bubble", 11.3, 0.25],
              ["whoosh", 13.6, 14.4, 0.3], ["ding", 14.4, 0.25], ["sparkle", 14.6, 0.22], ["pop", 16.2, 0.3]]

FR = {'blanco': frame_blanco, 'sano': frame_sano, 'pintura': frame_pintura, 'luna': frame_luna, 'formas': frame_formas, 'tito': frame_tito}
NAME = None
def fr(i): return FR[NAME](i / FPS).tobytes()

if __name__ == '__main__':
    cmd, NAME = sys.argv[1], sys.argv[2]
    if cmd == 'preview':
        ts = [float(x) for x in sys.argv[3:]]
        ims = [FR[NAME](t).resize((270, 480)) for t in ts]
        sheet = Image.new('RGB', (270 * len(ims), 480))
        for i, im in enumerate(ims): sheet.paste(im, (i * 270, 0))
        sheet.save(f'/home/claude/work/pv_{NAME}.jpg', quality=85)
    elif cmd == 'events':
        json.dump(EV[NAME], open(sys.argv[3], 'w'))
    else:
        from multiprocessing import Pool
        out, wav = sys.argv[3], sys.argv[4]; tmp = out + '.tmp.mp4'
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', wav, '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as p:
            for b in p.imap(fr, range(int(DURS[NAME] * FPS)), chunksize=4): ffm.stdin.write(b)
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
