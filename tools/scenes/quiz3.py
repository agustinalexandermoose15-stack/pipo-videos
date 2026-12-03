"""Formato '¿Quién soy?' (el que mejor anduvo) con mas animales: perro, conejo, pollito, leon.
Uso: python3 quiz3.py preview spec.json t...  |  python3 quiz3.py full spec.json salida.mp4
spec: igual que spec_spider.json, con fig en {dog, rabbit, chick, lion, cat, spider, jupiter}."""
import sys, math, os, json, subprocess
sys.path.insert(0, '/home/claude/work')
import quiz2 as Q2
from quiz2 import *
from quiz import *


def dog(d, cx, cy, r, t):
    BR = (200, 142, 88); DB = (122, 76, 46); CR = (252, 243, 228)
    E(d, cx, cy + r * 1.05, r * 0.8, r * 0.55, BR)
    L(d, [(cx + r * 0.7, cy + r * 0.95), (cx + r * 1.2 + math.sin(t * 11) * r * 0.18, cy + r * 0.45)], BR, r * 0.2)
    E(d, cx, cy, r, r * 0.88, BR)
    for sx in (-1, 1):
        E(d, cx + sx * r * 0.98, cy + r * 0.12, r * 0.27, r * 0.58, DB)
    E(d, cx + r * 0.4, cy - r * 0.05, r * 0.3, r * 0.3, DB)
    E(d, cx, cy + r * 0.38, r * 0.52, r * 0.38, CR)
    for sx in (-1, 1):
        ex = cx + sx * r * 0.38; ey = cy - r * 0.08
        E(d, ex, ey, r * 0.14, r * 0.17, DK); E(d, ex + r * 0.04, ey - r * 0.06, r * 0.045, r * 0.045, WH)
    E(d, cx, cy + r * 0.2, r * 0.17, r * 0.11, DK)
    E(d, cx, cy + r * 0.62, r * 0.14, r * 0.2 + abs(math.sin(t * 6)) * r * 0.04, (240, 100, 120))


def rabbit(d, cx, cy, r, t):
    WT = (246, 246, 252); PNK = (255, 175, 195)
    E(d, cx, cy + r * 1.05, r * 0.8, r * 0.55, WT)
    E(d, cx + r * 0.75, cy + r * 1.0, r * 0.2, r * 0.2, WT)
    for sx in (-1, 1):
        sw = math.sin(t * 3 + sx) * r * 0.05
        E(d, cx + sx * r * 0.42 + sw, cy - r * 1.25, r * 0.22, r * 0.8, WT)
        E(d, cx + sx * r * 0.42 + sw, cy - r * 1.2, r * 0.11, r * 0.6, PNK)
    E(d, cx, cy, r, r * 0.88, WT)
    for sx in (-1, 1):
        ex = cx + sx * r * 0.38; ey = cy - r * 0.05
        E(d, ex, ey, r * 0.14, r * 0.17, DK); E(d, ex + r * 0.04, ey - r * 0.06, r * 0.045, r * 0.045, WH)
        E(d, cx + sx * r * 0.62, cy + r * 0.25, r * 0.15, r * 0.1, PNK)
    P(d, [(cx - r * 0.1, cy + r * 0.18), (cx + r * 0.1, cy + r * 0.18), (cx, cy + r * 0.3)], PNK)
    R(d, cx - r * 0.1, cy + r * 0.4, cx + r * 0.1, cy + r * 0.62, 5, WH)
    L(d, [(cx, cy + r * 0.3), (cx, cy + r * 0.4)], DK, r * 0.03)
    for sx in (-1, 1):
        for k in (-1, 0, 1): L(d, [(cx + sx * r * 0.2, cy + r * (0.3 + 0.05 * k)), (cx + sx * r * 0.9, cy + r * (0.22 + 0.14 * k))], (190, 190, 205), r * 0.025)


def chick(d, cx, cy, r, t):
    YL = (255, 214, 66); OR_ = (255, 150, 40)
    for sx in (-1, 1): L(d, [(cx + sx * r * 0.3, cy + r * 1.5), (cx + sx * r * 0.3, cy + r * 1.85)], OR_, r * 0.09)
    E(d, cx, cy + r * 0.8, r * 0.95, r * 0.85, YL)
    for sx in (-1, 1):
        E(d, cx + sx * r * 0.95, cy + r * 0.8 + math.sin(t * 9 + sx) * r * 0.05, r * 0.25, r * 0.42, (255, 195, 50))
    for k, dx in enumerate((-0.18, 0, 0.18)): E(d, cx + dx * r, cy - r * 0.78 - (0.06 if k == 1 else 0) * r, r * 0.09, r * 0.2, YL)
    E(d, cx, cy, r * 0.82, r * 0.78, YL)
    for sx in (-1, 1):
        ex = cx + sx * r * 0.34; ey = cy - r * 0.08
        E(d, ex, ey, r * 0.13, r * 0.16, DK); E(d, ex + r * 0.04, ey - r * 0.06, r * 0.045, r * 0.045, WH)
        E(d, cx + sx * r * 0.55, cy + r * 0.22, r * 0.13, r * 0.09, (255, 160, 150))
    P(d, [(cx - r * 0.17, cy + r * 0.12), (cx + r * 0.17, cy + r * 0.12), (cx, cy + r * 0.4)], OR_)


def lion(d, cx, cy, r, t):
    MA = (190, 112, 42); FA = (246, 200, 120)
    E(d, cx, cy + r * 1.05, r * 0.8, r * 0.55, FA)
    L(d, [(cx + r * 0.7, cy + r * 1.0), (cx + r * 1.2 + math.sin(t * 5) * r * 0.1, cy + r * 0.5)], FA, r * 0.16)
    E(d, cx + r * 1.22, cy + r * 0.45, r * 0.16, r * 0.16, MA)
    for k in range(14):
        a = 2 * math.pi * k / 14
        E(d, cx + r * 1.05 * math.cos(a), cy + r * 0.98 * math.sin(a), r * 0.42, r * 0.42, MA)
    E(d, cx, cy, r * 1.05, r * 1.0, MA)
    for sx in (-1, 1): E(d, cx + sx * r * 0.62, cy - r * 0.78, r * 0.2, r * 0.2, FA)
    E(d, cx, cy + r * 0.05, r * 0.78, r * 0.72, FA)
    E(d, cx, cy + r * 0.38, r * 0.4, r * 0.3, (255, 240, 215))
    for sx in (-1, 1):
        ex = cx + sx * r * 0.32; ey = cy - r * 0.12
        E(d, ex, ey, r * 0.12, r * 0.15, DK); E(d, ex + r * 0.04, ey - r * 0.05, r * 0.04, r * 0.04, WH)
    P(d, [(cx - r * 0.13, cy + r * 0.2), (cx + r * 0.13, cy + r * 0.2), (cx, cy + r * 0.33)], (120, 60, 50))
    d.arc([(cx - r * 0.22) * S, (cy + r * 0.3) * S, (cx + r * 0.0) * S, (cy + r * 0.5) * S], 20, 160, fill=DK, width=int(r * 0.04 * S))
    d.arc([(cx) * S, (cy + r * 0.3) * S, (cx + r * 0.22) * S, (cy + r * 0.5) * S], 20, 160, fill=DK, width=int(r * 0.04 * S))


Q2.ANSW.update({'dog': dog, 'rabbit': rabbit, 'chick': chick, 'lion': lion})
EV_QUIZ = [["pop", 0.2, 0.4], ["pop", 2.5, 0.3], ["pop", 4.5, 0.3], ["pop", 4.65, 0.25], ["pop", 4.8, 0.25],
           ["pop", 5.5, 0.18], ["pop", 6.5, 0.18], ["pop", 7.5, 0.18], ["pop", 8.5, 0.22], ["ding", 9.5, 0.25], ["sparkle", 9.8, 0.2], ["pop", 9.9, 0.3]]

if __name__ == '__main__':
    from multiprocessing import Pool
    Q2.SPEC = json.load(open(sys.argv[2]))
    if sys.argv[1] == 'preview':
        ts = [float(x) for x in sys.argv[3:]]
        ims = [Q2.frame2(t, Q2.SPEC).resize((360, 640)) for t in ts]
        sheet = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im, (i * 360, 0))
        sheet.save('/home/claude/work/pv_quiz3.jpg', quality=88)
    elif sys.argv[1] == 'events':
        json.dump(EV_QUIZ, open(sys.argv[3], 'w'))
    else:
        out = sys.argv[3]; tmp = out + '.tmp.mp4'
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', Q2.SPEC['audio'], '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as p:
            for b in p.imap(Q2.f, range(int(Q2.Q.DUR * FPS)), chunksize=4): ffm.stdin.write(b)
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
