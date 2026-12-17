import numpy as np, cv2, math, sys, os, subprocess, wave
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920; FPS = 30; BPM = 128; BEAT = 60.0 / BPM; NB = 50; DUR = NB * BEAT; NF = int(DUR * FPS)
FONT = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
CUT = 2 * BEAT; DROP = 32 * BEAT
def pulse(t, k=5.0): return math.exp(-((t % BEAT) / BEAT) * k)
def rgb(h): return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))  # 'RRGGBB' -> BGR
# ---------------- iconos (mascaras 900x900) ----------------
S2 = 2; LW = 38
def mk(fn):
    im = Image.new('L', (900 * S2, 900 * S2), 0); d = ImageDraw.Draw(im); fn(d); return np.array(im.resize((900, 900), Image.LANCZOS))
def ln(d, pts, closed=False, w=LW):
    p = [(x * S2, y * S2) for x, y in pts]
    if closed: p = p + [p[0]]
    d.line(p, fill=255, width=w, joint='curve')
    for x, y in p: d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255)
def el(d, box, w=LW): d.ellipse([c * S2 for c in box], outline=255, width=w)
def circ_pts(cx, cy, rx, ry, a0=0, a1=360, n=60): return [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
def i_skull(d):
    ln(d, circ_pts(450, 360, 270, 260, 160, 380), False); ln(d, [(300, 560), (300, 740), (600, 740), (600, 560)])
    el(d, (270, 300, 410, 440)); el(d, (490, 300, 630, 440)); ln(d, [(450, 470), (415, 545), (485, 545)], True)
    for x in (375, 450, 525): ln(d, [(x, 640), (x, 740)])
def i_swords(d):
    ln(d, [(150, 150), (750, 750)]); ln(d, [(750, 150), (150, 750)]); ln(d, [(250, 400), (400, 250)]); ln(d, [(500, 250), (650, 400)])
    ln(d, [(150, 750), (110, 790)]); ln(d, [(750, 750), (790, 790)])
def i_cat(d):
    ln(d, circ_pts(450, 500, 260, 230, 0, 360), True); ln(d, [(210, 400), (230, 150), (400, 290)]); ln(d, [(690, 400), (670, 150), (500, 290)])
    for cx in (345, 555): ln(d, [(cx - 50, 420), (cx + 50, 510)]); ln(d, [(cx + 50, 420), (cx - 50, 510)])
    ln(d, [(420, 570), (480, 570), (450, 610)], True); ln(d, [(450, 610), (450, 650)]); ln(d, circ_pts(405, 650, 45, 40, 0, 180)); ln(d, circ_pts(495, 650, 45, 40, 0, 180))
def i_heart(d):
    pts = [(450 + 16 * math.sin(t) ** 3 * 24, 400 - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * 24) for t in np.linspace(0, 2 * math.pi, 90)]
    ln(d, pts, True); ln(d, [(90, 450), (290, 450), (350, 330), (430, 600), (490, 290), (550, 450), (810, 450)], w=LW - 6)
def i_crown(d):
    ln(d, [(150, 650), (150, 300), (310, 470), (450, 220), (590, 470), (750, 300), (750, 650)], True); ln(d, [(150, 760), (750, 760)])
    for x, y in [(150, 280), (450, 200), (750, 280)]: el(d, (x - 28, y - 28, x + 28, y + 28), 30)
def i_bolt(d): ln(d, [(540, 70), (250, 500), (430, 500), (340, 830), (660, 380), (470, 380)], True)
def i_flame(d):
    ln(d, [(450, 70), (560, 230), (680, 400), (720, 570), (650, 740), (520, 820), (380, 820), (250, 740), (190, 590), (240, 440), (330, 330), (360, 470), (400, 300)], True)
    ln(d, [(450, 520), (520, 620), (500, 720), (400, 720), (380, 630)], True)
def i_planet(d):
    el(d, (260, 260, 640, 640)); ln(d, circ_pts(450, 450, 400, 120, 0, 360), True, 26)
def i_alien(d):
    ln(d, circ_pts(450, 360, 250, 270, 0, 360), True); ln(d, [(320, 600), (360, 780), (540, 780), (580, 600)])
    ln(d, [(220, 360), (400, 440), (330, 540), (240, 470)], True); ln(d, [(680, 360), (500, 440), (570, 540), (660, 470)], True)
def i_ghost(d):
    ln(d, circ_pts(450, 340, 250, 240, 180, 360)); ln(d, [(200, 340), (200, 800), (280, 730), (360, 800), (450, 730), (540, 800), (620, 730), (700, 800), (700, 340)])
    el(d, (330, 300, 400, 380), 30); el(d, (500, 300, 570, 380), 30); ln(d, circ_pts(450, 470, 50, 50, 20, 160))
def i_eye(d):
    ln(d, circ_pts(450, 480, 360, 260, 205, 335, 30), False); ln(d, circ_pts(450, 420, 360, 260, 25, 155, 30), False); el(d, (350, 350, 550, 550)); el(d, (410, 410, 490, 490), 50)
def i_star(d):
    pts = []
    for k in range(10):
        r = 400 if k % 2 == 0 else 170; a = math.radians(-90 + 36 * k); pts.append((450 + r * math.cos(a), 470 + r * math.sin(a)))
    ln(d, pts, True)
ICONS = [mk(f) for f in (i_skull, i_swords, i_cat, i_heart, i_crown, i_bolt, i_flame, i_planet, i_alien, i_ghost, i_eye, i_star)]
A_SEQ = [0, 6, 2, 3, 5, 7, 1, 8]          # calavera, llama, gato, corazon, rayo, planeta, espadas, alien
B_SEQ = [4, 9, 10, 11]                    # corona, fantasma, ojo, estrella
A_COL = ['00d4ff', 'ff7a1a', 'ff3df2', '00ff66', 'ffe14d', '9d5cff', 'ff3b3b', '5dff3a']
B_COL = ['00a3ff', 'ff2d95', '00c853', 'ff9100']
def font(sz): return ImageFont.truetype(FONT, sz)
def sprite(text, size, fill=(255, 255, 255), stroke=(0, 0, 0), sw=10):
    f = font(size); im = Image.new('RGBA', (1, 1)); d = ImageDraw.Draw(im); bb = d.textbbox((0, 0), text, font=f, stroke_width=sw)
    w, h = bb[2] - bb[0] + 20, bb[3] - bb[1] + 20; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((10 - bb[0], 10 - bb[1]), text, font=f, fill=fill + (255,), stroke_width=sw, stroke_fill=stroke + (255,)); a = np.array(im)
    return np.dstack([a[..., 2], a[..., 1], a[..., 0], a[..., 3]])
def blit(img, spr, cx, cy, s=1.0, al=1.0):
    if s != 1.0: spr = cv2.resize(spr, (max(1, int(spr.shape[1] * s)), max(1, int(spr.shape[0] * s))), interpolation=cv2.INTER_AREA)
    h, w = spr.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2); xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return
    s_ = spr[ya - y0:yb - y0, xa - x0:xb - x0]; a = s_[..., 3:4].astype(np.float32) / 255 * al
    r = img[ya:yb, xa:xb].astype(np.float32); img[ya:yb, xa:xb] = (r * (1 - a) + s_[..., :3] * a).astype(np.uint8)
def place_mask(m, cx, cy, s):
    n = max(2, int(900 * s)); m2 = cv2.resize(m, (n, n), interpolation=cv2.INTER_LINEAR); full = np.zeros((H, W), np.uint8)
    x0, y0 = int(cx - n / 2), int(cy - n / 2); xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + n), min(H, y0 + n)
    full[ya:yb, xa:xb] = m2[ya - y0:yb - y0, xa - x0:xb - x0]; return full
def tint(mask, bgr): return cv2.merge([cv2.convertScaleAbs(mask, alpha=bgr[i] / 255.0) for i in range(3)])
def glow(img, k=1.0, sig=7):
    g = cv2.GaussianBlur(cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), sig); return cv2.addWeighted(img, 1, cv2.resize(g, (W, H)), k, 0)
def ease(x): x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3
# ---------------- fondos ----------------
def make_bgA():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H / 2) / H) ** 2)
    v = np.clip(1 - r * 1.6, 0, 1) ** 2; bg = np.dstack([v * 40, v * 14, v * 22]).astype(np.uint8)
    for gx in range(0, W, 90): bg[:, gx:gx + 2] = np.clip(bg[:, gx:gx + 2].astype(int) + 14, 0, 255)
    for gy in range(0, H, 90): bg[gy:gy + 2, :] = np.clip(bg[gy:gy + 2, :].astype(int) + 14, 0, 255)
    return bg
BGA = make_bgA()
def rgbsplit(img, d):
    if d < 1: return img
    o = img.copy(); o[:, :, 0] = np.roll(img[:, :, 0], d, axis=1); o[:, :, 2] = np.roll(img[:, :, 2], -d, axis=1); return o
# ---------------- escenas ----------------
S_ESPERA = sprite('ESPERÁ EL DROP', 84, (255, 255, 255), (30, 0, 50), 12)
S_NUM = [sprite(s, 420, (255, 255, 255), (60, 0, 90), 18) for s in ('3', '2', '1')]
S_FIN = sprite('SEGUÍ PARA MÁS', 100, (255, 255, 255), (30, 0, 60), 14)
def scene_A(t):
    k = int(t / CUT); tc = t - k * CUT; idx = A_SEQ[k % len(A_SEQ)]; col = rgb(A_COL[k % len(A_COL)])
    s = (0.72 + 0.28 * ease(tc / 0.14)) * (1 + 0.07 * pulse(t))
    img = cv2.convertScaleAbs(BGA, alpha=1 + 0.9 * pulse(t))
    m = place_mask(ICONS[idx], 540, 960, s)
    img = cv2.add(img, tint(m, col))
    img = glow(img, 1.1)
    img = cv2.add(img, tint(m, (255, 255, 255)) // 5 * 1)
    img = rgbsplit(img, int(14 * math.exp(-tc * 14)))
    if t < 2 * CUT: blit(img, S_ESPERA, 540, 230, 1 + 0.04 * pulse(t), min(1, t / 0.2) * (1 if t < 2 * CUT - 0.3 else (2 * CUT - t) / 0.3))
    return img
def scene_B(t):
    tb = t - 16 * BEAT; k = int(tb / CUT); tc = tb - k * CUT; idx = B_SEQ[k % 4]; col = rgb(B_COL[k % 4])
    s = (0.7 + 0.3 * ease(tc / 0.14)) * (1 + 0.06 * pulse(t))
    img = np.full((H, W, 3), 250, np.uint8)
    ms = place_mask(ICONS[idx], 540 + 14, 960 + 14, s); img = np.where(ms[..., None] > 0, (cv2.merge([ms] * 3).astype(np.float32) / 255 * np.array(col, np.float32) + (1 - cv2.merge([ms] * 3).astype(np.float32) / 255) * img).astype(np.uint8), img)
    m = place_mask(ICONS[idx], 540, 960, s); a = cv2.merge([m] * 3).astype(np.float32) / 255
    img = (img.astype(np.float32) * (1 - a) + 18 * a).astype(np.uint8)
    img = rgbsplit(img, int(10 * math.exp(-tc * 12)) + (4 if pulse(t) > 0.6 else 0)); return img
COLS_C = ['ff3df2', '00d4ff', 'ffe14d', '5dff3a', 'ff7a1a', '9d5cff', 'ff3b3b', '00d4ff']
def scene_C(t):
    b = (t / BEAT) - 24; bi = int(b); ph = b - bi
    img = np.zeros((H, W, 3), np.uint8)
    img[:] = np.array(rgb(COLS_C[bi % 8]), np.float32) * (0.10 + 0.45 * math.exp(-ph * 5))
    r = int(900 * (1 - ph) ** 1.4 + 40); cv2.circle(img, (540, 960), r, rgb(COLS_C[(bi + 1) % 8]), 14 + int(10 * (1 - ph)), cv2.LINE_AA)
    img = glow(img, 1.0)
    if bi < 4:
        for q in range(bi + 1): cv2.circle(img, (270 + q * 180, 1600), 26, (255, 255, 255), -1, cv2.LINE_AA)
    elif bi < 7:
        blit(img, S_NUM[bi - 4], 540, 960, (0.8 + 0.5 * ease(ph * 3)) , 1.0)
    return img
rng = np.random.default_rng(3)
VN = 520; VA = rng.uniform(0, 2 * np.pi, VN); VR = rng.uniform(0.05, 1.0, VN); VZ = rng.uniform(0, 1, VN)
def proj_vortex(z, a, r, tw): rad = r * 70 / (z + 0.05); return 540 + math.cos(a + tw * z) * rad if False else None
def tun_vortex(t, col):
    img = np.zeros((H, W, 3), np.uint8); z = (VZ - t * 0.9) % 1.0; z2 = (z + 0.035) % 1.0
    a = VA + t * 0.8 + z * 2.6; a2 = VA + t * 0.8 + z2 * 2.6
    rad = np.minimum(VR * 60 / (z + 0.05), 1500); rad2 = np.minimum(VR * 60 / (z2 + 0.05), 1500)
    x1 = 540 + np.cos(a) * rad; y1 = 960 + np.sin(a) * rad * 1.6; x2 = 540 + np.cos(a2) * rad2; y2 = 960 + np.sin(a2) * rad2 * 1.6
    for i in range(VN):
        if z[i] < z2[i] - 0.0: pass
        br = (1 - z[i]) ** 0.6
        if abs(z[i] - z2[i]) > 0.1: continue
        c = (int(col[0] * br), int(col[1] * br), int(col[2] * br))
        cv2.line(img, (int(x2[i]), int(y2[i])), (int(x1[i]), int(y1[i])), c, 2 + int((1 - z[i]) * 7), cv2.LINE_AA)
    cv2.circle(img, (540, 960), int(60 + 40 * pulse(t)), col, 6, cv2.LINE_AA); return img
def tun_squares(t, col):
    img = np.zeros((H, W, 3), np.uint8); sp = 7.0; n = 26
    for k in range(n):
        d = ((k + t * sp) % n) / n; size = 14 * math.exp(d * 5.2); ang = d * 1.4 + t * 0.35
        c, s_ = math.cos(ang), math.sin(ang); pts = np.array([[540 + (sx * c - sy * s_) * size, 960 + (sx * s_ + sy * c) * size * 1.0] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], np.int32)
        br = min(1.0, d * 1.6 + 0.2) * (1 - max(0, d - 0.9) * 10); br = max(0, br)
        cv2.polylines(img, [pts], True, (int(col[0] * br), int(col[1] * br), int(col[2] * br)), 3 + int(d * 9), cv2.LINE_AA)
    return img
TU, TV = np.meshgrid(np.linspace(0, 2 * np.pi, 30, endpoint=False), np.linspace(0, 2 * np.pi, 14, endpoint=False), indexing='ij')
def tun_torus(t, col):
    img = np.zeros((H, W, 3), np.uint8); R, r = 1.0, 0.46
    X = (R + r * np.cos(TV)) * np.cos(TU); Y = (R + r * np.cos(TV)) * np.sin(TU); Z = r * np.sin(TV)
    ax, ay = t * 0.9 + 0.9, t * 0.6; cx_, sx_ = math.cos(ax), math.sin(ax); cy_, sy_ = math.cos(ay), math.sin(ay)
    Y2 = Y * cx_ - Z * sx_; Z2 = Y * sx_ + Z * cx_; X2 = X * cy_ + Z2 * sy_; Z3 = -X * sy_ + Z2 * cy_
    sc = 700 * (1 + 0.12 * pulse(t)); f = 3.4 / (3.4 + Z3 * 0.9); px = 540 + X2 * sc * f; py = 960 + Y2 * sc * f
    for i in range(30):
        pts = np.stack([px[i], py[i]], 1).astype(np.int32); cv2.polylines(img, [pts], True, col, 3, cv2.LINE_AA)
    for j in range(14):
        pts = np.stack([px[:, j], py[:, j]], 1).astype(np.int32); cv2.polylines(img, [pts], True, tuple(int(c * 0.65) for c in col), 3, cv2.LINE_AA)
    return img
def tun_waves(t, col):
    img = np.zeros((H, W, 3), np.uint8); xs = np.linspace(0, W, 90); amp = 70 + 110 * pulse(t, 4)
    for i in range(34):
        y0 = 220 + i * 46; ph = i * 0.35
        ys = y0 + amp * np.sin(xs * 0.011 + t * 5 + ph) * np.sin(xs * 0.0035 + t * 1.3 + i * 0.12)
        k = i / 33; c = (int(col[0] * (1 - k) + 255 * k * 0.4), int(col[1] * (1 - k) + 60 * k), int(col[2] * (1 - k) + 255 * k * 0.6))
        cv2.polylines(img, [np.stack([xs, ys], 1).astype(np.int32)], False, c, 4, cv2.LINE_AA)
    return img
def tun_grid(t, col):
    img = np.zeros((H, W, 3), np.uint8); rg = np.random.default_rng(int(t * 14))
    for _ in range(14): x = int(rg.integers(0, W)); cv2.line(img, (x, 0), (x, H), col, int(rg.integers(2, 8)), cv2.LINE_AA)
    for _ in range(10): y = int(rg.integers(0, H)); cv2.line(img, (0, y), (W, y), tuple(int(c * 0.8) for c in col), int(rg.integers(2, 6)), cv2.LINE_AA)
    for _ in range(5):
        y0 = int(rg.integers(0, H - 120)); h = int(rg.integers(30, 120)); sh = int(rg.integers(-60, 60)); img[y0:y0 + h] = np.roll(img[y0:y0 + h], sh, axis=1)
    cv2.circle(img, (540, 960), int(240 + 60 * pulse(t)), (255, 255, 255), 4, cv2.LINE_AA); return img
D_SEQ = [(tun_vortex, '9d5cff'), (tun_torus, '00d4ff'), (tun_squares, 'ffe14d'), (tun_waves, '5dff3a'), (tun_grid, 'ff3df2'), (tun_vortex, 'ff7a1a'), (tun_squares, '00d4ff'), (tun_torus, 'ff3b92')]
def scene_D(t):
    td = t - DROP; k = int(td / CUT); tc = td - k * CUT; fn, c = D_SEQ[k % len(D_SEQ)]
    img = fn(t, rgb(c)); img = glow(img, 1.2, 8)
    img = cv2.addWeighted(img, 1, np.full_like(img, 255), 0.35 * math.exp(-tc * 12), 0)
    return rgbsplit(img, int(16 * math.exp(-tc * 12)))
def scene_E(t):
    te = t - 48 * BEAT; img = scene_D(t if False else 47.9 * BEAT)
    img = tun_waves(t, rgb('00d4ff')); img = glow(img, 1.2, 8)
    rg = np.random.default_rng(int(t * 20))
    for _ in range(6):
        y0 = int(rg.integers(0, H - 80)); h = int(rg.integers(20, 90)); img[y0:y0 + h] = np.roll(img[y0:y0 + h], int(rg.integers(-80, 80)), axis=1)
    img[::6] = (img[::6] * 0.6).astype(np.uint8)
    blit(img, S_FIN, 540, 960, 1 + 0.03 * pulse(t), min(1, te / 0.25))
    f = max(0.0, 1 - max(0.0, te - (2 * BEAT - 0.5)) / 0.5); return (img * f).astype(np.uint8)
def frame(f):
    t = f / FPS
    if t < 16 * BEAT: return scene_A(t)
    if t < 24 * BEAT: return scene_B(t)
    if t < 32 * BEAT: return scene_C(t)
    if t < 48 * BEAT: return scene_D(t)
    return scene_E(t)
# ---------------- audio ----------------
def make_audio(path, seed=9):
    from scipy.signal import lfilter
    sr = 44100; n = int(DUR * sr); rg = np.random.default_rng(seed)
    K, B, H_, C, X = [np.zeros(n, np.float32) for _ in range(5)]
    def add(buf, sig, t0, g=1.0):
        i = int(t0 * sr)
        if i >= n or i < 0: return
        e = min(n, i + len(sig)); buf[i:e] += sig[:e - i] * g
    def lp(x, fc):
        a_ = 1 - math.exp(-2 * math.pi * fc / sr); return lfilter([a_], [1, -(1 - a_)], x).astype(np.float32)
    tk = np.arange(int(0.3 * sr)) / sr
    kick = (np.sin(2 * np.pi * (45 * tk + 120 * (1 - np.exp(-tk * 30)) / 30)) * np.exp(-tk * 8) + 0.3 * rg.standard_normal(len(tk)) * np.exp(-tk * 220)).astype(np.float32)
    th = np.arange(int(0.05 * sr)) / sr; hat = rg.standard_normal(len(th)).astype(np.float32) * np.exp(-th * 100)
    tc_ = np.arange(int(0.2 * sr)) / sr; clap = (rg.standard_normal(len(tc_)) * np.exp(-tc_ * 22)).astype(np.float32); clap = clap - lp(clap, 700)
    def cowbell(f0, L=0.22):
        tt = np.arange(int(L * sr)) / sr; s = np.sign(np.sin(2 * np.pi * f0 * tt)) + np.sign(np.sin(2 * np.pi * f0 * 1.48 * tt)); return (lp(s.astype(np.float32), 3200) * np.exp(-tt * 14)).astype(np.float32)
    def sub(f0, L):
        tt = np.arange(int(L * sr)) / sr; fr = f0 * (1 + 0.9 * np.exp(-tt * 28)); return (np.sin(2 * np.pi * np.cumsum(fr) / sr) * np.exp(-tt * 2.4)).astype(np.float32)
    roots = [55.0, 55.0, 65.41, 49.0]; mel = [392.0, 0, 466.16, 392.0, 0, 349.23, 392.0, 0]
    for b in range(NB):
        t0 = b * BEAT; drop = 32 <= b < 48
        if b < 31 or drop or b >= 48: 
            if b < 48 or b < 49: add(K, kick, t0, 1.0)
        if b < 16: 
            add(H_, hat, t0 + BEAT / 2, 0.12)
        elif b < 32 or drop:
            for q in range(4): add(H_, hat, t0 + q * BEAT / 4, 0.10 if q % 2 == 0 else 0.05)
            if drop:
                for q in (6,): pass
            add(C, clap, t0 + BEAT * (1 if b % 2 == 0 else 1), 0.0)
            if b % 2 == 1: add(C, clap, t0, 0.5)
        if b >= 4 and b < 31 and b % 2 == 0: add(X, cowbell(mel[(b // 2) % 8] or 392.0), t0 + BEAT * 0.5, 0.20)
        if drop:
            f0 = roots[((b - 32) // 4) % 4]
            for off in (0.0, 0.75, 1.5, 2.5): pass
            for off in (0.5, 1.25):
                add(B, sub(f0, BEAT * 1.0), t0 + off * BEAT, 0.9)
            add(B, sub(f0, BEAT * 0.8), t0, 0.0)
            for off in (0, 0.5):
                add(X, cowbell([392.0, 466.16, 523.25, 392.0][(b + int(off * 2)) % 4]), t0 + off * BEAT + 0.25 * BEAT, 0.16)
    # subida
    ln_ = int(8 * BEAT * sr); nz = rg.standard_normal(ln_).astype(np.float32) * (np.linspace(0, 1, ln_) ** 2.2)
    add(X, nz - lp(nz, 500), 24 * BEAT, 0.28)
    for k in range(int(4 * BEAT / (BEAT / 4))):
        tt = 28 * BEAT + k * BEAT / 4; tn = np.arange(int(0.07 * sr)) / sr; add(X, rg.standard_normal(len(tn)).astype(np.float32) * np.exp(-tn * 30), tt, 0.10 + 0.25 * k / 16)
    for q, fr in enumerate((880.0, 987.8, 1108.7)):
        tp = np.arange(int(0.25 * sr)) / sr; add(X, (np.sin(2 * np.pi * fr * tp) * np.exp(-tp * 9)).astype(np.float32), (28 + q) * BEAT, 0.35)
    ti = np.arange(int(0.9 * sr)) / sr; add(X, (np.sin(2 * np.pi * (80 - 40 * ti) * ti) * np.exp(-ti * 4)).astype(np.float32), 32 * BEAT - 0.02, 1.0)
    add(X, rg.standard_normal(len(ti)).astype(np.float32) * np.exp(-ti * 7) * 0.5, 32 * BEAT - 0.02, 0.35)
    tt = np.arange(n) / sr; duck = (1 - 0.8 * np.exp(-(tt % BEAT) / 0.09)).astype(np.float32); B *= duck
    B = np.tanh(B * 2.2) * 0.8
    out = K * 0.95 + B + H_ + C + X; out = np.tanh(out * 1.2); out = out / max(1e-6, np.abs(out).max()) * 0.92
    fo = np.minimum(1.0, (DUR - tt) / 0.5).astype(np.float32); out = out * fo
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'preview':
        ts = [float(x) for x in sys.argv[2:]]; ims = [cv2.resize(frame(int(t * FPS)), (270, 480)) for t in ts]
        rows = [np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]
        if len(rows[-1][0]) < len(rows[0][0]): rows[-1] = np.hstack([rows[-1], np.zeros((480, rows[0].shape[1] - rows[-1].shape[1], 3), np.uint8)])
        cv2.imwrite('/home/claude/work/pv9.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85]); print('ok')
    elif cmd == 'audio': make_audio(sys.argv[2]); print('audio ok', DUR)
    else:
        out, wav = sys.argv[2], sys.argv[3]; tmp = out + '.tmp.mp4'
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        for f in range(NF): ffm.stdin.write(frame(f).tobytes())
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
