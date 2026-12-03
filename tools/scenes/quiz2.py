import sys, math, os, subprocess
sys.path.insert(0, '/home/claude/work')
import quiz
from quiz import *
import quiz as Q

CUR = [None]

def spider(d, cx, cy, r, t):
    PU = (95, 55, 130); LEG = (60, 35, 85)
    for sx in (-1, 1):
        for i in range(4):
            wig = math.sin(t * 5 + i + (0 if sx < 0 else 2)) * r * 0.06
            p0 = (cx + sx * r * 0.35, cy - r * 0.2 + i * r * 0.2)
            p1 = (cx + sx * r * 1.05, cy - r * 0.95 + i * r * 0.42 + wig)
            p2 = (cx + sx * r * 1.45, cy - r * 0.35 + i * r * 0.45 + wig)
            L(d, [p0, p1, p2], LEG, r * 0.1)
    E(d, cx, cy + r * 0.35, r * 0.7, r * 0.62, PU)
    E(d, cx, cy - r * 0.35, r * 0.5, r * 0.45, (120, 75, 160))
    for sx in (-1, 1):
        E(d, cx + sx * r * 0.2, cy - r * 0.42, r * 0.17, r * 0.19, WH)
        E(d, cx + sx * r * 0.2, cy - r * 0.4, r * 0.08, r * 0.1, DK)
    d.arc([(cx - r * 0.2) * S, (cy - r * 0.35) * S, (cx + r * 0.2) * S, (cy - r * 0.08) * S], 20, 160, fill=DK, width=int(r * 0.045 * S))

def jupiter(d, cx, cy, r, t):
    img = CUR[0]
    n = int(2 * r * S)
    if n < 8: return
    tile = Image.new('RGB', (n, n), (232, 196, 150))
    td = ImageDraw.Draw(tile)
    bands = [(0.08, 0.2, (205, 150, 105)), (0.28, 0.38, (245, 225, 190)), (0.45, 0.58, (196, 128, 88)), (0.66, 0.74, (240, 215, 180)), (0.8, 0.9, (206, 156, 112))]
    for a, b, c in bands: td.rectangle([0, a * n, n, b * n], fill=c)
    td.ellipse([0.58 * n, 0.5 * n, 0.82 * n, 0.64 * n], fill=(205, 85, 60))
    mask = Image.new('L', (n, n), 0); ImageDraw.Draw(mask).ellipse([0, 0, n - 1, n - 1], fill=255)
    img.paste(tile, (int((cx - r) * S), int((cy - r) * S)), mask)
    for sx in (-1, 1):
        E(d, cx + sx * r * 0.33, cy - r * 0.12, r * 0.14, r * 0.16, WH)
        E(d, cx + sx * r * 0.33, cy - r * 0.1, r * 0.07, r * 0.09, DK)
        E(d, cx + sx * r * 0.62, cy + r * 0.18, r * 0.1, r * 0.07, PK)
    d.arc([(cx - r * 0.25) * S, (cy + r * 0.05) * S, (cx + r * 0.25) * S, (cy + r * 0.42) * S], 20, 160, fill=DK, width=int(r * 0.05 * S))

ANSW = {'cat': Q.cat, 'spider': spider, 'jupiter': lambda d, cx, cy, r, t: jupiter(d, cx, cy - 10, r * 1.3, t)}

def frame2(t, sp):
    img = background(); CUR[0] = img; d = ImageDraw.Draw(img)
    for x0, y0, sp_, s in [(100, 300, 25, 1.0), (700, 520, 18, 0.8), (400, 1050, 30, 0.9)]:
        cloud(d, ((x0 + t * sp_) % (W + 500)) - 250, y0 + math.sin(t + x0) * 8, s)
    E(d, 250, 2080, 780, 480, (115, 205, 115)); E(d, 880, 2120, 800, 470, (92, 188, 102))
    if t >= 10.0:
        tr = t - 10.0
        for x0, y0, vy, vx, c, sz, ph in Q.CONF:
            x = x0 + vx * tr; y = y0 + vy * tr
            if -20 < y < H + 20:
                a = ph + tr * 4
                P(d, [(x + sz * math.cos(a + k * math.pi / 2), y + sz * math.sin(a + k * math.pi / 2)) for k in range(4)], c)
    lv, lcol = sp['level'], tuple(sp['lcol'])
    hs = pop(t, 0.0) * (1 - ease((t - 2.2) / 0.3))
    if hs > 0.02:
        T(d, 540, 540, "¿PUEDES\nACERTAR?", 140 * hs, WH, stroke=12 * hs, step=1.1)
        bs = pop(t, 0.25) * (1 - ease((t - 2.2) / 0.3))
        R(d, 540 - 300 * bs, 900 - 62 * bs, 540 + 300 * bs, 900 + 62 * bs, 60 * bs, lcol)
        T(d, 540, 902, "NIVEL " + lv, 58 * bs, WH)
        for sx in (-1, 1): star(d, 540 + sx * 270 * bs, 900, 34 * bs, (255, 215, 60))
        pipo(d, 540, 1230, 150 * hs, t, wave=True, happy=True)
    if t >= 2.5:
        cs = pop(t, 2.5)
        R(d, 540 - 190 * cs, 130 - 40 * cs, 540 + 190 * cs, 130 + 40 * cs, 40 * cs, lcol)
        T(d, 540, 132, "NIVEL " + lv, 38 * cs, WH)
        for sx in (-1, 1): star(d, 540 + sx * 150 * cs, 130, 20 * cs, (255, 215, 60))
        rs = pop(t, 2.7) if t < 12.5 else pop(t, 12.5)
        cy0 = 490; hwc, hhc = 440 * rs, 245 * rs
        R(d, 540 - hwc, cy0 - hhc + 10, 540 + hwc, cy0 + hhc + 10, 50 * rs, (45, 90, 150))
        R(d, 540 - hwc, cy0 - hhc, 540 + hwc, cy0 + hhc, 50 * rs, WH)
        if t < 12.5:
            T(d, 540, 395, sp['lines'], sp.get('lsize', 60) * rs, (50, 50, 80), step=1.22)
            T(d, 540, 640, sp['big'], 84 * rs, (255, 120, 30))
        else:
            T(d, 540, 350, "¿ACERTASTE?", 90 * rs, (255, 120, 30))
            T(d, 540, 500, "Escribe A, B o C\nen los comentarios", 56 * rs, (50, 50, 80), step=1.2)
            T(d, 540, 650, sp['next'], 50 * rs, (130, 80, 210), step=1.15)
    if t >= 4.5:
        sc = [pop(t, 4.5), pop(t, 4.65), pop(t, 4.8)]
        ys = [1020, 1170, 1320]; ok = sp['correct']
        if t >= 9.5:
            k = ease((t - 9.5) / 0.35)
            for i in range(3):
                if i != ok: sc[i] *= (1 - k)
            ys[ok] = ys[ok] + (1020 - ys[ok]) * ease((t - 9.7) / 0.35)
        cols = [(255, 107, 107), (60, 150, 255), (255, 170, 40)]
        for i in range(3):
            card_option(d, 540, ys[i], sc[i], "ABC"[i], sp['opts'][i], cols[i], 'ok' if (t >= 9.5 and i == ok) else 'n')
        if t < 9.5:
            rem = 9.5 - t; n = int(math.ceil(rem)); tp = pop(t, 4.5)
            d.ellipse([(540 - 85 * tp) * S, (880 - 85 * tp) * S, (540 + 85 * tp) * S, (880 + 85 * tp) * S], fill=WH)
            col = (255, 80, 80) if n <= 2 else (60, 170, 255)
            d.arc([(540 - 76 * tp) * S, (880 - 76 * tp) * S, (540 + 76 * tp) * S, (880 + 76 * tp) * S], -90, -90 + 360 * (rem / 5.0), fill=col, width=int(16 * S))
            T(d, 540, 884, str(n), 80 * tp * (1 + 0.18 * (1 - (rem % 1.0))), (50, 50, 80))
        else:
            ts = pop(t, 9.6, 0.4)
            T(d, 585, 880, sp['reveal'], 70 * ts, (255, 120, 30), stroke=7 * ts, sfill=WH)
        pipo(d, 125, 860, 62, t, wave=(t >= 9.5), happy=(t >= 9.5), up=(t < 9.5))
    if t >= 9.9:
        cs = pop(t, 9.9, 0.5)
        ANSW[sp['fig']](d, 540, 1355 + math.sin(t * 5) * 6, 135 * cs, t)
    return img.reduce(S)

SPEC = None
def f(i): return frame2(i / FPS, SPEC).tobytes()

if __name__ == '__main__':
    import json
    from multiprocessing import Pool
    SPEC = json.load(open(sys.argv[2]))
    if sys.argv[1] == 'preview':
        ts = [float(x) for x in sys.argv[3:]]
        ims = [frame2(t, SPEC).resize((360, 640)) for t in ts]
        sheet = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im, (i * 360, 0))
        sheet.save('/home/claude/work/preview2.jpg', quality=88)
    else:
        out = sys.argv[3]; tmp = out + '.tmp.mp4'
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', SPEC['audio'], '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as p:
            for b in p.imap(f, range(int(DUR * FPS)), chunksize=4): ffm.stdin.write(b)
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
