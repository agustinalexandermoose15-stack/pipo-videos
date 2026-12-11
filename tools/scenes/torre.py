"""Pipo + Gomi arman una torre gigante. 21 s.
Uso: python3 torre.py preview t... | events ev.json | full salida.mp4 audio.wav"""
import sys, math, os, json, subprocess
sys.path.insert(0, '/home/claude/work')
from PIL import Image, ImageDraw
from quiz import W, H, S, FPS, E, R, P, L, T, star, pipo, pop, ease, clamp, WH
from nuevos import grad, dark, lerp, sky, chip, sparkles, heart
from scenes4 import gomi

DUR = 21.0
C = [(255, 70, 90), (255, 160, 30), (255, 210, 40), (50, 195, 100), (45, 145, 245), (165, 90, 230)]
FLOOR = 1520; BW, BH = 210, 125
PX, GX = 190, 890

def block(d, x, y, w, h, col, a=0.0, face=True):
    ca, sa = math.cos(a), math.sin(a)
    def rp(px, py): return (x + px * ca - py * sa, y + px * sa + py * ca)
    def rr(hw, hh, c, oy=0):
        k = 24
        pts = []
        for (cx, cy, a0) in [(hw - k, -hh + k, -90), (hw - k, hh - k, 0), (-hw + k, hh - k, 90), (-hw + k, -hh + k, 180)]:
            for i in range(5):
                g = math.radians(a0 + i * 22.5); pts.append(rp(cx + k * math.cos(g), cy + k * math.sin(g) + oy))
        P(d, pts, c)
    rr(w / 2, h / 2, dark(col, 0.7)); rr(w / 2 - 7, h / 2 - 11, col, -5)
    if face:
        for sx in (-1, 1):
            ex, ey = rp(sx * 34, -12); E(d, ex, ey, 11, 14, (60, 35, 50)); E(d, ex + 3, ey - 5, 4, 4, (255, 255, 255))
        L(d, [rp(-20, 14), rp(-8, 24), rp(8, 24), rp(20, 14)], (60, 35, 50), 7)

# torre alta (1 de ancho): 6 bloques
TALL = [(540 + off, FLOOR - BH / 2 - i * (BH - 6)) for i, off in enumerate([0, 14, -12, 20, -18, 26])]
LAND = [2.1 + i * 1.05 + 0.55 for i in range(6)]
# pila tras la caida (el ultimo cae en la cabeza de Pipo)
PILE = [(540, FLOOR - 62, 0.0), (380, FLOOR - 62, -0.25), (710, FLOOR - 66, 0.3), (480, FLOOR - 180, 0.5), (640, FLOOR - 178, -0.4), (PX, 1175, -0.12)]
# base ancha: piramide 3-2-1
PYR = [(540 - 214, 0), (540, 0), (540 + 214, 0), (540 - 107, 1), (540 + 107, 1), (540, 2)]
PYR = [(x, FLOOR - BH / 2 - lv * (BH - 6)) for x, lv in PYR]
FLY = [13.0 + i * 0.52 for i in range(6)]
FALL = 10.4

def arc(t, t0, t1, p0, p1, h):
    k = clamp((t - t0) / (t1 - t0))
    return lerp(p0[0], p1[0], ease(k)), lerp(p0[1], p1[1], k) - math.sin(math.pi * k) * h

def blocks(d, t):
    for i in range(6):
        col = C[i]
        src = (PX + 90, 1230) if i % 2 == 0 else (GX - 90, 1230)
        t0 = 2.1 + i * 1.05
        if t < t0: continue
        if t < LAND[i]:
            x, y = arc(t, t0, LAND[i], src, TALL[i], 330)
            block(d, x, y, BW, BH, col, (1 - (t - t0) / 0.55) * 2 * (1 if i % 2 else -1))
        elif t < FALL:
            x, y = TALL[i]
            wob = 0.0
            if t > 8.7: wob = math.sin((t - 8.7) * 9) * clamp((t - 8.7) / 1.7) * 55
            q = (t - LAND[i]) / 0.25
            sq = math.sin(math.pi * q) * 0.18 if 0 <= q < 1 else 0
            x += wob * i / 5
            block(d, x, y + BH * sq / 2, BW * (1 + sq), BH * (1 - sq), col, wob / 700 * i / 3)
        elif t < FLY[i]:
            if i == 5 and t >= FALL + 1.12: continue   # ese lo lleva Pipo de sombrero
            px, py, pa = PILE[i]
            dur = 0.7 + i * 0.07
            x, y = arc(t, FALL, FALL + dur, TALL[i], (px, py), 60 + i * 25)
            k = clamp((t - FALL) / dur)
            a = lerp(0, pa + (2 * math.pi if i % 2 else -2 * math.pi), k)
            q = (t - FALL - dur) / 0.4
            if 0 <= q < 1: y -= math.sin(math.pi * q) * 60
            block(d, x, y, BW, BH, col, a)
        else:
            px, py, pa = PILE[i]; tx, ty = PYR[i]
            k = clamp((t - FLY[i]) / 0.42)
            x, y = arc(t, FLY[i], FLY[i] + 0.42, (px, py), (tx, ty), 340)
            q = (t - FLY[i] - 0.42) / 0.25
            sq = math.sin(math.pi * q) * 0.18 if 0 <= q < 1 else 0
            if t > 19.9:   # despegan para volver a empezar
                y -= ease((t - 19.9 - i * 0.04) / 0.7) * 1900
            else: y += BH * sq / 2
            block(d, x, y, BW * (1 + sq), BH * (1 - sq), col, lerp(pa, 0, k))

def flag(d, x, y, t, s):
    L(d, [(x, y), (x, y - 150 * s)], (110, 80, 60), 12)
    w = math.sin(t * 9) * 14
    P(d, [(x, y - 150 * s), (x + 120 * s, y - 120 * s + w), (x, y - 85 * s)], (255, 70, 90))

def title(d, t, a, b, txt, y, size, col):
    if a <= t < b:
        s = pop(t, a, 0.3) * (1 - ease((t - b + 0.2) / 0.2))
        if s > 0.02: T(d, 540, y, txt, size * s, WH, stroke=11 * s, sfill=col, step=1.1)

BG = [(0.0, (90, 180, 255), (210, 240, 255)), (4.2, (255, 150, 190), (255, 225, 180)), (8.7, (120, 100, 230), (255, 170, 200)),
      (12.7, (40, 190, 190), (200, 250, 210)), (17.0, (255, 170, 60), (255, 235, 150))]

def frame(t):
    t0, top, bot = [b for b in BG if b[0] <= t][-1]
    img = grad(top, bot); d = ImageDraw.Draw(img)
    sky(d, t, ground=False)
    R(d, -10, FLOOR, W + 10, H + 10, 0, (105, 200, 105)); R(d, -10, FLOOR, W + 10, FLOOR + 34, 0, (85, 175, 90))
    for k in range(10):
        fx = 60 + k * 108; fy = 1700 + (k * 79) % 170
        for j in range(5):
            a = j * 2 * math.pi / 5 + t
            E(d, fx + math.cos(a) * 17, fy + math.sin(a) * 17, 13, 13, C[k % 6])
        E(d, fx, fy, 10, 10, (255, 240, 120))
    blocks(d, t)
    # Pipo
    laughing = 11.2 < t < 12.9
    happy = t < 2.0 or laughing or t > 17.2
    throw = any(2.1 + i * 1.05 - 0.15 < t < 2.1 + i * 1.05 + 0.25 for i in (0, 2, 4)) or 13.0 < t < 16.2
    jy = -abs(math.sin(t * 7)) * 45 if (t < 2.0 or t > 17.6) else 0
    py = 1330 + jy + (math.sin(t * 28) * 8 if laughing else 0)
    pipo(d, PX, py, 100, t, wave=throw or happy, happy=happy, up=6 < t < 11)
    if FALL + 1.12 <= t < FLY[5]:   # el bloque violeta queda de sombrero
        block(d, PILE[5][0], PILE[5][1] + (py - 1330) - 5, BW * 0.85, BH * 0.8, C[5], PILE[5][2] + (math.sin(t * 20) * 0.05 if laughing else 0))
    # Gomi (salta a la cima en el final)
    gx, gy = GX, 1325 + jy
    if 16.4 < t < 20.0:
        top_y = TALL[0][1] - 2 * (BH - 6) - BH / 2 - 135
        gx, gy = arc(t, 16.4, 17.2, (GX, 1325), (540, top_y), 300)
    if t >= 20.0:
        top_y = TALL[0][1] - 2 * (BH - 6) - BH / 2 - 135
        gx, gy = arc(t, 20.0, 20.8, (540, top_y), (GX, 1325), 250)
    gomi(d, gx, gy, 98, t, 120)
    if 17.2 < t < 19.9: flag(d, 665, 1215, t, pop(t, 17.2, 0.4))
    if laughing:
        for k, (x, y) in enumerate([(250, 1020), (840, 1030), (540, 920)]):
            s = pop(t, 11.2 + k * 0.25, 0.3)
            T(d, x, y + math.sin(t * 14 + k) * 14, "¡JA JA!", 76 * s, WH, stroke=8 * s, sfill=C[5 if k else 3])
    # textos
    title(d, t, 0.0, 2.1, "¡TORRE\nGIGANTE!", 520, 150, (60, 90, 210))
    for i in range(6):
        if LAND[i] <= t < min(LAND[i] + 1.05, 8.7):
            s = pop(t, LAND[i], 0.25)
            T(d, 540, 330, str(i + 1), 250 * s, WH, stroke=16 * s, sfill=C[i])
    title(d, t, 8.7, 10.5, "¡UY, UY, UY!", 380, 125, (230, 60, 90))
    title(d, t, 10.7, 12.8, "¡PLOP!", 420, 190, (150, 80, 220))
    title(d, t, 12.9, 16.3, "¡AHORA CON\nBASE ANCHA!", 480, 100, (20, 130, 140))
    title(d, t, 17.3, 20.0, "¡LO LOGRAMOS!", 520, 112, (230, 100, 30))
    if t > 17.2:
        for n in range(70):
            x = (n * 157) % 1080 + math.sin(t * 4 + n) * 25
            y = -40 - (n * 83) % 700 + (t - 17.2) * (430 + n % 7 * 70)
            if y < H: star(d, x, y, 18, C[n % 6])
        sparkles(d, t, 17.2, 540, 1150, 460, 14)
    img = img.reduce(S)
    z = 1.12; cx, cy = 540, 1040; ox = 0
    if 8.7 <= t < 10.4: z = 1.12 + 0.1 * ease((t - 8.7) / 0.5); cy = 1040 - 180 * ease((t - 8.7) / 0.5)
    for ev in LAND + [f_ + 0.42 for f_ in FLY]:
        q = t - ev
        if 0 <= q < 0.18: z = max(z, 1.15); ox = math.sin(q * 90) * 7
    if FALL + 0.7 <= t < FALL + 1.2: z = 1.17; ox = math.sin(t * 80) * 16
    if z > 1.001:
        w, h = int(W / z), int(H / z)
        x0 = int(clamp(cx - w / 2 + ox, 0, W - w)); y0 = int(clamp(cy - h / 2, 0, H - h))
        img = img.crop((x0, y0, x0 + w, y0 + h)).resize((W, H), Image.BILINEAR)
    return img

def events():
    ev = [["pop", 0.05, 0.4]]
    for i in range(6):
        ev += [["whoosh", 2.1 + i * 1.05, LAND[i], 0.18], ["pop", round(LAND[i], 2), 0.32]]
    ev += [["bubble", 8.8, 0.25], ["bubble", 9.4, 0.25], ["bubble", 9.9, 0.25], ["whoosh", FALL, FALL + 0.9, 0.3]]
    ev += [["pop", round(FALL + 0.7 + i * 0.08, 2), 0.22] for i in range(6)]
    ev += [["bubble", 11.2, 0.2], ["bubble", 11.45, 0.2], ["bubble", 11.7, 0.2]]
    ev += [["pop", round(f_ + 0.42, 2), 0.3] for f_ in FLY]
    ev += [["whoosh", 16.4, 17.2, 0.25], ["ding", 17.2, 0.25], ["sparkle", 17.4, 0.22], ["whoosh", 19.9, 20.7, 0.3]]
    return ev

def f(i): return frame(i / FPS).tobytes()

if __name__ == '__main__':
    from multiprocessing import Pool
    if sys.argv[1] == 'preview':
        ims = [frame(float(x)).resize((360, 640)) for x in sys.argv[2:]]
        sheet = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im, (i * 360, 0))
        sheet.save('/home/claude/work/pv_torre.jpg', quality=88)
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
