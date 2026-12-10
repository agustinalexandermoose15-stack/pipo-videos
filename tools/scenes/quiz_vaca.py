"""'¿Quién soy?' de la vaca, mismo formato que quiz3.
Uso: python3 quiz_vaca.py preview spec.json t... | events spec.json ev.json | full spec.json salida.mp4"""
import sys, math, os, json, subprocess
sys.path.insert(0, '/home/claude/work')
import quiz2 as Q2
import quiz3
from quiz2 import *
from quiz import *


def cow(d, cx, cy, r, t):
    WT = (250, 250, 250); BK = (60, 50, 55); MZ = (255, 190, 200)
    # cuerpo con manchas
    E(d, cx, cy + r * 1.1, r * 0.95, r * 0.6, WT)
    E(d, cx - r * 0.45, cy + r * 1.05, r * 0.28, r * 0.22, BK)
    E(d, cx + r * 0.5, cy + r * 1.25, r * 0.22, r * 0.17, BK)
    L(d, [(cx + r * 0.9, cy + r * 1.0), (cx + r * 1.25 + math.sin(t * 6) * r * 0.12, cy + r * 1.35)], WT, r * 0.09)
    E(d, cx + r * 1.27 + math.sin(t * 6) * r * 0.12, cy + r * 1.4, r * 0.1, r * 0.12, BK)
    # cuernos y orejas
    for sx in (-1, 1):
        P(d, [(cx + sx * r * 0.35, cy - r * 0.7), (cx + sx * r * 0.55, cy - r * 1.15), (cx + sx * r * 0.6, cy - r * 0.62)], (245, 225, 170))
        ang = math.sin(t * 4 + sx) * r * 0.05
        E(d, cx + sx * r * 1.0, cy - r * 0.35 + ang, r * 0.32, r * 0.16, WT)
        E(d, cx + sx * r * 1.0, cy - r * 0.35 + ang, r * 0.2, r * 0.08, MZ)
    E(d, cx, cy, r * 0.85, r * 0.85, WT)
    E(d, cx + r * 0.38, cy - r * 0.38, r * 0.3, r * 0.25, BK)
    for sx in (-1, 1):
        ex = cx + sx * r * 0.32; ey = cy - r * 0.15
        E(d, ex, ey, r * 0.13, r * 0.16, DK); E(d, ex + r * 0.04, ey - r * 0.06, r * 0.045, r * 0.045, WH)
    E(d, cx, cy + r * 0.45, r * 0.62, r * 0.38, MZ)
    for sx in (-1, 1): E(d, cx + sx * r * 0.24, cy + r * 0.42, r * 0.08, r * 0.11, (200, 110, 130))
    d.arc([(cx - r * 0.22) * S, (cy + r * 0.5) * S, (cx + r * 0.22) * S, (cy + r * 0.72) * S], 20, 160, fill=DK, width=max(2, int(r * 0.04 * S)))


Q2.ANSW['cow'] = cow

if __name__ == '__main__':
    from multiprocessing import Pool
    Q2.SPEC = json.load(open(sys.argv[2]))
    if sys.argv[1] == 'preview':
        ts = [float(x) for x in sys.argv[3:]]
        ims = [Q2.frame2(t, Q2.SPEC).resize((360, 640)) for t in ts]
        sheet = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im, (i * 360, 0))
        sheet.save('/home/claude/work/pv_vaca.jpg', quality=88)
    elif sys.argv[1] == 'events':
        json.dump(quiz3.EV_QUIZ, open(sys.argv[3], 'w'))
    else:
        out = sys.argv[3]; tmp = out + '.tmp.mp4'
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', Q2.SPEC['audio'], '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as p:
            for b in p.imap(Q2.f, range(int(Q2.Q.DUR * FPS)), chunksize=4): ffm.stdin.write(b)
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
