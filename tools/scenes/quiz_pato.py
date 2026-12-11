"""'¿Quién soy?' del pato (formato quiz3), 16.5 s.
Uso: python3 quiz_pato.py preview t... | events ev.json | full salida.mp4 audio.wav"""
import sys, math, os, json, subprocess
sys.path.insert(0, '/home/claude/work')
import quiz2 as Q2
import quiz3
from quiz2 import *
from quiz import *

def duck(d, cx, cy, r, t):
    YL = (255, 222, 70); OR_ = (255, 140, 30); WG = (255, 196, 45)
    for sx in (-1, 1):
        P(d, [(cx + sx * r * 0.4, cy + r * 1.35), (cx + sx * r * 0.7, cy + r * 1.75), (cx + sx * r * 0.15, cy + r * 1.75)], OR_)
    E(d, cx, cy + r * 0.85, r * 1.05, r * 0.75, YL)
    for sx in (-1, 1):
        E(d, cx + sx * r * 0.95, cy + r * 0.8 + math.sin(t * 9 + sx) * r * 0.07, r * 0.3, r * 0.45, WG)
    E(d, cx, cy - r * 0.08, r * 0.85, r * 0.82, YL)
    L(d, [(cx, cy - r * 0.85), (cx + r * 0.1, cy - r * 1.08), (cx + r * 0.25, cy - r * 1.0)], YL, r * 0.1)
    for sx in (-1, 1):
        ex = cx + sx * r * 0.34; ey = cy - r * 0.28
        E(d, ex, ey, r * 0.13, r * 0.16, DK); E(d, ex + r * 0.04, ey - r * 0.06, r * 0.045, r * 0.045, WH)
        E(d, cx + sx * r * 0.62, cy + r * 0.05, r * 0.13, r * 0.09, (255, 160, 140))
    E(d, cx, cy + r * 0.2 + abs(math.sin(t * 7)) * r * 0.08, r * 0.4, r * 0.18, (230, 110, 20))
    E(d, cx, cy + r * 0.1, r * 0.55, r * 0.22, OR_)
    for sx in (-1, 1): E(d, cx + sx * r * 0.16, cy + r * 0.04, r * 0.04, r * 0.035, (170, 80, 10))

Q2.ANSW['duck'] = duck
Q.DUR = 16.5
SPEC = {"level": "FÁCIL", "lcol": [80, 200, 120], "lines": "Nado en la laguna,\nsoy amarillo\ny digo ¡cuac!", "big": "¿QUIÉN SOY?",
        "opts": ["Pato", "Perro", "Gato"], "correct": 0, "reveal": "¡ERA EL PATO!", "fig": "duck", "next": "¡Sigue a Pipo\npor más!"}
def f(i): return Q2.frame2(i / FPS, SPEC).tobytes()

if __name__ == '__main__':
    from multiprocessing import Pool
    if sys.argv[1] == 'preview':
        ims = [Q2.frame2(float(x), SPEC).resize((360, 640)) for x in sys.argv[2:]]
        sheet = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im, (i * 360, 0))
        sheet.save('/home/claude/work/pv_pato.jpg', quality=88)
    elif sys.argv[1] == 'events':
        json.dump(quiz3.EV_QUIZ, open(sys.argv[2], 'w'))
    else:
        out, wav = sys.argv[2], sys.argv[3]; tmp = out + '.tmp.mp4'
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', wav, '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as p:
            for b in p.imap(f, range(int(Q.DUR * FPS)), chunksize=4): ffm.stdin.write(b)
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
