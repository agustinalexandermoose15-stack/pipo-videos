"""16/12: pipo_27 quiz elefante, pipo_28 domino de colores (visual), pipo_29 escondidas Pipo y Luna.
Uso: python3 new1216.py preview NOMBRE t... | events NOMBRE ev.json | full NOMBRE salida.mp4 audio.wav"""
import sys, math, os, json, subprocess, random
sys.path.insert(0, '/home/claude/work')
import quiz2 as Q2
import quiz3
from quiz2 import *
from quiz import *
from scenes import grad, dark, chip, confetti
from scenes2 import dpipo, rays, RAINBOW
from scenes4 import gomi
from nuevos import luna

DURS = {'elefante': 16.5, 'domino': 21.0, 'escondidas': 21.0}
NAVY = (50, 60, 130)

# ---------------- QUIZ ELEFANTE ----------------
def elephant(d, cx, cy, r, t):
    GR = (150, 170, 200); DG = (118, 138, 172); PN = (255, 170, 185)
    for sx in (-1, 1):
        fl = math.sin(t * 6) * r * 0.08
        E(d, cx + sx * (r * 1.12 + fl), cy - r * 0.05, r * 0.66, r * 0.8, DG)
        E(d, cx + sx * (r * 1.14 + fl), cy - r * 0.02, r * 0.45, r * 0.58, PN)
    E(d, cx, cy + r * 1.05, r * 0.82, r * 0.58, GR)
    for sx in (-1, 1): R(d, cx + sx * r * 0.45 - r * 0.22, cy + r * 1.2, cx + sx * r * 0.45 + r * 0.22, cy + r * 1.75, r * 0.16, DG)
    E(d, cx, cy - r * 0.05, r * 0.92, r * 0.9, GR)
    sw = math.sin(t * 5) * r * 0.28
    pts = [(cx, cy + r * 0.15), (cx, cy + r * 0.62), (cx + sw * 0.4, cy + r * 0.98), (cx + r * 0.25 + sw, cy + r * 1.12), (cx + r * 0.48 + sw, cy + r * 0.92)]
    for k, (a, b) in enumerate(zip(pts, pts[1:])): L(d, [a, b], DG, r * (0.54 - 0.07 * k))
    for k, (a, b) in enumerate(zip(pts, pts[1:])): L(d, [a, b], (170, 190, 216), r * (0.42 - 0.07 * k))
    for sx in (-1, 1):
        ex = cx + sx * r * 0.4; ey = cy - r * 0.2
        E(d, ex, ey, r * 0.13, r * 0.16, DK); E(d, ex + r * 0.04, ey - r * 0.06, r * 0.045, r * 0.045, WH)
        E(d, cx + sx * r * 0.6, cy + r * 0.15, r * 0.14, r * 0.09, PN)

Q2.ANSW['elephant'] = elephant
SPEC = {"level": "FÁCIL", "lcol": [80, 200, 120], "lines": "Soy gris y enorme\ny tomo agua\ncon mi trompa", "big": "¿QUIÉN SOY?",
        "opts": ["Ratón", "Elefante", "Jirafa"], "correct": 1, "reveal": "¡EL ELEFANTE!", "fig": "elephant", "next": "¡Seguí a Pipo\npor más!", "lsize": 58}
def fr_elefante(t):
    Q.DUR = 16.5
    return Q2.frame2(t, SPEC)

# ---------------- DOMINÓ DE COLORES ----------------
def resample(pts, step):
    out = [pts[0]]; acc = 0
    for a, b in zip(pts, pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]; ln = math.hypot(dx, dy)
        if ln == 0: continue
        s = step - acc
        while s <= ln:
            out.append((a[0] + dx * s / ln, a[1] + dy * s / ln)); s += step
        acc = (acc + ln) % step
    return out
def path_snake():
    p = []
    for row in range(6):
        y = 330 + row * 260; d_ = 1 if row % 2 == 0 else -1
        p += [(540 - d_ * 330 + d_ * 660 * k / 20, y) for k in range(21)]
        if row < 5: p += [(540 + d_ * (330 + 120 * math.sin(math.pi * k / 16)), y + 260 * (1 - math.cos(math.pi * k / 16)) / 2) for k in range(1, 16)]
    return p
def path_spiral():
    p = []
    for k in range(700):
        u = k / 699; a = u * 3.4 * 2 * math.pi; r = 470 - 390 * u
        p.append((540 + r * math.cos(a), 960 + r * 1.35 * math.sin(a)))
    return p
def path_heart():
    p = []
    for scale in (29, 19, 9):
        for k in range(201):
            a = math.pi + 2 * math.pi * k / 200
            p.append((540 + scale * 16 * math.sin(a) ** 3, 930 - scale * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))))
    return p
def path_waves():
    p = []
    for col in range(5):
        x = 180 + col * 180; d_ = 1 if col % 2 == 0 else -1
        p += [(x + 45 * math.sin(k / 40 * 4 * math.pi), 960 - d_ * 650 + d_ * 1300 * k / 40) for k in range(41)]
    return p
SEGS = [(0.0, 5.6, resample(path_snake(), 62), ((35, 30, 100), (110, 40, 150))),
        (5.6, 10.8, resample(path_spiral(), 60), ((0, 90, 130), (0, 160, 150))),
        (10.8, 16.0, resample(path_heart(), 56), ((150, 30, 100), (240, 90, 120))),
        (16.0, 21.0, resample(path_waves(), 64), ((30, 40, 110), (50, 120, 210)))]
def seg_of(t):
    for i, s in enumerate(SEGS):
        if s[0] <= t < s[1]: return i
    return len(SEGS) - 1
def fall_time(i, j):
    a, b, pts, _ = SEGS[i]
    t0, t1 = a + (0.15 if i == 0 else 0.5), b - 0.7
    u = j / max(1, len(pts) - 1)
    return t0 + (t1 - t0) * (0.55 * u + 0.45 * u * u)

def block(d, c, ang, lw, ln, col, lift):
    ca, sa = math.cos(ang), math.sin(ang)
    def q(x, y, dy=0): return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca + dy)
    base = [q(-ln / 2, -lw / 2), q(ln / 2, -lw / 2), q(ln / 2, lw / 2), q(-ln / 2, lw / 2)]
    top = [(x, y - lift) for x, y in base]
    P(d, [(x + 10, y + 12) for x, y in base], (20, 15, 50))
    for k in range(4):
        P(d, [base[k], base[(k + 1) % 4], top[(k + 1) % 4], top[k]], dark(col, 0.68))
    P(d, top, col)
    return (c[0], c[1] - lift)

def fr_domino(t):
    i = seg_of(t); a, b, pts, bg = SEGS[i]; lt = t - a
    img = grad(*bg); d = ImageDraw.Draw(img)
    for k in range(26):
        x = (k * 397) % 1080; y = (k * 733 - t * (60 + k * 4)) % 1980 - 30
        E(d, x, y, 7 + k % 5 * 3, 7 + k % 5 * 3, tuple(min(255, c + 45) for c in bg[1]))
    front = None; done = []
    for j, p in enumerate(pts):
        q = pts[min(j + 1, len(pts) - 1)]; o = pts[max(j - 1, 0)]
        ang = math.atan2(q[1] - o[1], q[0] - o[0])
        col = RAINBOW[(j // 4 + i * 2) % 6]
        ap = pop(t, a + 0.3 * j / len(pts), 0.25) if i else 1.0
        if ap <= 0: continue
        ft = fall_time(i, j); k = clamp((t - ft) / 0.22)
        k2 = k * k
        ln = 26 + 46 * k2; lift = 58 * (1 - k2) + 8
        if 0 < k < 1: col = tuple(min(255, c + 90) for c in col)
        ca, sa = math.cos(ang), math.sin(ang)
        c = (p[0] + ca * 20 * k2, p[1] + sa * 20 * k2)
        block(d, c, ang, 68 * ap, ln * ap, col, lift * ap)
        if t >= ft: front = p; done.append((ft, p, j))
    for ft, p, j in done:
        u = (t - ft) / 0.5
        if u < 1 and j % 3 == 0:
            for k in range(5):
                an = k * 1.256 + j; r = 25 + 110 * u
                star(d, p[0] + r * math.cos(an), p[1] - 30 + r * math.sin(an), 22 * (1 - u) + 3, (255, 245, 150) if k % 2 else WH)
    if front and t < b - 0.65:
        x, y = front
        E(d, x, y - 40, 34, 34, WH); E(d, x, y - 40, 22, 22, (255, 225, 60))
    if t >= b - 0.7:
        u = t - (b - 0.7)
        cx, cy = 540, 960
        for k in range(36):
            an = k * math.pi / 18 + u; r = 1300 * u * (0.6 + (k % 3) * 0.2)
            star(d, cx + r * math.cos(an), cy + r * math.sin(an), 40, RAINBOW[k % 6])
    if t < 2.0:
        s = pop(t, 0.05) * (1 - ease((t - 1.7) / 0.3))
        T(d, 540, 150, "¡MIRÁ!", 150 * s, (255, 230, 70), stroke=14 * s, sfill=NAVY)
    out = img.reduce(S)
    z = 1 + 0.22 * math.exp(-lt * 6) + (0.03 * math.sin(lt * 2.2))**2
    if front and t < b - 0.6: fx, fy = 540 + (front[0] - 540) * 0.5, 960 + (front[1] - 960) * 0.5
    else: fx, fy = 540, 960
    z = max(1.0, z + 0.05)
    w, h = W / z, H / z
    x0 = max(0, min(W - w, fx - w / 2)); y0 = max(0, min(H - h, fy - h / 2))
    return out.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))

# ---------------- ESCONDIDAS ----------------
def scenery(t, top, bot):
    img = grad(top, bot); d = ImageDraw.Draw(img)
    rays(d, t, 540, 800, tuple(min(255, c + 10) for c in top))
    for x0, y0, sp, s in [(100, 330, 30, 1.0), (700, 560, 22, 0.8)]:
        cloud(d, ((x0 + t * sp) % (W + 500)) - 250, y0, s)
    E(d, 250, 2000, 780, 600, (115, 205, 105)); E(d, 880, 2060, 800, 600, (92, 188, 92))
    return img, d
def bush(d, cx, cy, s, sh):
    for dx, dy, r in [(-170, 30, 120), (-60, -60, 150), (90, -50, 145), (180, 40, 115), (0, 50, 170)]:
        E(d, cx + dx * s + sh, cy + dy * s, r * s, r * s, (50, 160, 80))
    for k in range(9):
        E(d, cx + ((k * 97) % 360 - 180) * s + sh, cy + ((k * 53) % 170 - 80) * s, 18 * s, 18 * s, (255, 90, 120))
def box(d, cx, cy, op, sh):
    R(d, cx - 220 + sh, cy - 150, cx + 220 + sh, cy + 190, 30, (215, 150, 80))
    R(d, cx - 40 + sh, cy - 150, cx + 40 + sh, cy + 190, 6, (240, 90, 110))
    y = cy - 180 - 260 * op
    R(d, cx - 250 + sh, y - 36, cx + 250 + sh, y + 36, 20, (185, 120, 60))
def pot(d, cx, cy, sh):
    for k, (dx, h, col) in enumerate([(-130, 250, (255, 90, 150)), (0, 330, (255, 200, 50)), (130, 240, (150, 110, 240))]):
        L(d, [(cx + dx * 0.5, cy), (cx + dx + sh * 1.5, cy - h)], (60, 160, 80), 26)
        for j in range(6):
            an = j * 1.047
            E(d, cx + dx + sh * 1.5 + 62 * math.cos(an), cy - h + 62 * math.sin(an), 48, 48, col)
        E(d, cx + dx + sh * 1.5, cy - h, 40, 40, WH)
    P(d, [(cx - 200, cy - 20), (cx + 200, cy - 20), (cx + 140, cy + 220), (cx - 140, cy + 220)], (225, 110, 70))
    R(d, cx - 230, cy - 50, cx + 230, cy + 20, 24, (245, 135, 90))
def tree(d, sh):
    R(d, 470, 900, 610, 1660, 40, (140, 90, 55))
    for dx, dy, r in [(-260, 40, 190), (260, 40, 190), (-130, -170, 220), (140, -170, 220), (0, 60, 250)]:
        E(d, 540 + dx + sh, 760 + dy, r, r, (45, 155, 90))
def butterfly(d, x, y, t, col):
    f = 0.35 + 0.65 * abs(math.sin(t * 16))
    for sx in (-1, 1):
        E(d, x + sx * 38 * f, y - 18, 40 * f, 42, col); E(d, x + sx * 30 * f, y + 28, 28 * f, 28, col)
    E(d, x, y, 9, 46, DK)
def title(d, t, t0, txt, col=(255, 120, 60), size=62):
    chip(d, 540, 230, 920, 140, pop(t, t0), col, txt, size)

def fr_escondidas(t):
    if t < 2.0:
        img, d = scenery(t, (150, 110, 250), (255, 170, 200))
        x = -200 + 1480 * ease(t / 1.9); y = 1000 - 260 * math.sin(t * 4)
        luna(d, x, y, 140, t, flap=1.6)
        dpipo(d, 540, 1350, 160, t, 130)
        s = pop(t, 0.0)
        T(d, 540, 430, "¡A LAS\nESCONDIDAS!", 120 * s, WH, stroke=14 * s, sfill=NAVY)
    elif t < 4.4:
        lt = t - 2.0
        img, d = scenery(t, (90, 90, 200), (150, 140, 240))
        pipo(d, 540, 1150, 220, t)
        for sx in (-1, 1):
            L(d, [(540 + sx * 170, 1360), (540 + sx * 90, 1135)], OR, 75); E(d, 540 + sx * 85, 1132, 75, 62, (255, 160, 70))
        n = 3 - int(lt / 0.8)
        u = (lt % 0.8) / 0.8
        T(d, 540, 560, str(max(1, n)), 380 * (0.6 + 0.4 * ob(clamp(u * 2.5))), (255, 230, 70), stroke=20, sfill=NAVY)
        title(d, t, 2.0, "¡Pipo cuenta!")
    elif t < 14.0:
        i = 0 if t < 7.6 else (1 if t < 10.8 else 2)
        a = [4.4, 7.6, 10.8][i]; lt = t - a; op = 1.5
        cols = [((110, 200, 255), (200, 240, 255)), ((255, 180, 90), (255, 225, 160)), ((190, 140, 255), (255, 190, 230))][i]
        img, d = scenery(t, *cols)
        sh = math.sin(t * 45) * 18 if 0.6 < lt < op else 0
        o = pop(t, a + op, 0.4) if lt >= op else 0
        if i == 0:
            if o: gomi(d, 640, 1180 - 330 * o, 150, t, 130)
            bush(d, 650, 1350, 1.2, sh)
            q, ans = "¿Está en el arbusto?", "¡No! ¡Es Gomi!"
        elif i == 1:
            box(d, 660, 1350, o, sh)
            if o:
                for k, col in enumerate(RAINBOW):
                    x = 660 + (k - 2.5) * 120; y = 1150 - (lt - op) * (380 + k * 50) - 80 * o
                    L(d, [(x, y + 90), (x + 14 * math.sin(t * 6 + k), y + 210)], WH, 6); E(d, x, y, 72, 90, col); E(d, x - 24, y - 30, 16, 24, WH)
            q, ans = "¿Está en la caja?", "¡No! ¡Son globos!"
        else:
            pot(d, 660, 1340, sh)
            if o:
                for k in range(9):
                    u = lt - op
                    butterfly(d, 660 + math.sin(k * 2.1 + u * 3) * (90 + 190 * o) + (k - 4) * 25, 1020 - u * (130 + k * 35) + math.sin(t * 7 + k) * 30, t + k, RAINBOW[k % 6])
            q, ans = "¿Está en las flores?", "¡No! ¡Mariposas!"
        px = -150 + 400 * ease(lt / 0.6)
        dpipo(d, px, 1470, 115, t, 130)
        title(d, t, a, q if lt < op else ans, (60, 130, 240) if lt < op else (240, 80, 110))
    elif t < 18.3:
        lt = t - 14.0
        img, d = scenery(t, (100, 190, 255), (255, 235, 170))
        found = lt >= 1.5
        sh = math.sin(t * 40) * 12 if 0.7 < lt < 1.5 else 0
        tree(d, sh)
        o = pop(t, 15.5, 0.45)
        if not found:
            blink = (t % 0.9) < 0.12
            for sx in (-1, 1):
                E(d, 540 + sx * 55 + sh, 720, 46, 8 if blink else 46, WH); E(d, 540 + sx * 55 + sh, 720, 22, 4 if blink else 24, DK)
        else:
            luna(d, 540, 760 + 20 * math.sin(t * 8), 190 * o, t)
        dpipo(d, 260, 1450, 135, t, 130)
        confetti(d, t, 15.5)
        title(d, t, 14.0, "¡TE ENCONTRÉ!" if found else "¿Y en el árbol?", (80, 190, 110) if found else (60, 130, 240), 72 if found else 62)
        if found: T(d, 660, 1230, "¡LUNA!", 130 * pop(t, 15.8), (255, 230, 70), stroke=13, sfill=NAVY)
    else:
        lt = t - 18.3
        img, d = scenery(t, (150, 110, 250), (255, 170, 200))
        luna(d, 790, 850 + 30 * math.sin(t * 7), 150, t)
        # Pipo se esconde detrás de una flor chiquita (y se lo ve entero)
        k = ease(lt / 0.8)
        px = 200 + 260 * k
        dpipo(d, px, 1250, 160, t, 130)
        L(d, [(460, 1660), (460, 1440)], (60, 160, 80), 22)
        for j in range(6): E(d, 460 + 55 * math.cos(j * 1.047 + t), 1440 + 55 * math.sin(j * 1.047 + t), 42, 42, (255, 90, 150))
        E(d, 460, 1440, 36, 36, (255, 220, 60))
        title(d, t, 18.3, "¡Ahora me escondo yo!", (255, 120, 60), 60)
        if lt > 1.3: T(d, 540, 500, "¿ME VES?", 140 * pop(t, 19.6), WH, stroke=14, sfill=NAVY)
    return img.reduce(S)

FR = {'elefante': fr_elefante, 'domino': fr_domino, 'escondidas': fr_escondidas}
NAME = None
def fr(i): return FR[NAME](i / FPS).tobytes()

def events(name):
    if name == 'elefante': return quiz3.EV_QUIZ
    if name == 'domino':
        ev = [["pop", 0.05, 0.4]]
        for i, s in enumerate(SEGS):
            for j in range(0, len(s[2]), 5): ev.append(["pop", round(fall_time(i, j), 3), 0.12])
            ev += [["whoosh", round(s[1] - 0.7, 2), round(s[1], 2), 0.25], ["sparkle", round(s[1] - 0.65, 2), 0.18]]
        return ev
    return [["whoosh", 0.0, 1.6, 0.3], ["pop", 0.1, 0.35], ["pop", 2.0, 0.3], ["pop", 2.8, 0.3], ["pop", 3.6, 0.3],
            ["whoosh", 4.4, 5.0, 0.2], ["bubble", 5.9, 0.25], ["pop", 6.0, 0.35], ["whoosh", 7.6, 8.2, 0.2], ["pop", 9.1, 0.4], ["bubble", 9.3, 0.2],
            ["whoosh", 10.8, 11.4, 0.2], ["sparkle", 12.3, 0.22], ["pop", 14.0, 0.3], ["ding", 15.5, 0.28], ["sparkle", 15.8, 0.2], ["whoosh", 18.3, 19.1, 0.22], ["pop", 19.6, 0.35]]

if __name__ == '__main__':
    from multiprocessing import Pool
    cmd, NAME = sys.argv[1], sys.argv[2]
    if cmd == 'preview':
        ims = [FR[NAME](float(x)).resize((360, 640)) for x in sys.argv[3:]]
        sheet = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im, (i * 360, 0))
        sheet.save(f'/home/claude/work/pv_{NAME}.jpg', quality=88)
    elif cmd == 'events':
        json.dump(events(NAME), open(sys.argv[3], 'w'))
    else:
        out, wav = sys.argv[3], sys.argv[4]; tmp = out + '.tmp.mp4'
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', wav, '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as p:
            for b in p.imap(fr, range(int(DURS[NAME] * FPS)), chunksize=4): ffm.stdin.write(b)
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
