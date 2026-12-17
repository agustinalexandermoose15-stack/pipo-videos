"""Video para todo publico: 'Orden perfecto' - bolitas neon se ordenan solas (reusa la fisica de scenes5)."""
import sys, math, os, subprocess, json
sys.path.insert(0, '/home/claude/work')
import numpy as np
import cv2
import scenes5 as S5
import scenes as SC
import scenes2 as S2
from scenes5 import *
from PIL import Image, ImageDraw

NEON = [(255, 60, 110), (255, 150, 40), (255, 230, 60), (60, 255, 140), (50, 200, 255), (170, 90, 255)]
BG_TOP = (6, 8, 28); BG_BOT = (34, 8, 62)


def neon(c, k=1.0):
    return tuple(min(255, int(v * k)) for v in c)


def frame_neon(t):
    f = min(NF - 1, int(t * FPS))
    beat = pulse(t, BPM5)
    base = grad(BG_TOP, tuple(int(BG_BOT[i] + 25 * beat * (1, 0.4, 1)[i]) for i in range(3)))
    SC.CUR[0] = base; S2.CUR[0] = base; d = ImageDraw.Draw(base)
    rays(d, t, 540, 560, (40, 22, 90))
    for k in range(6):
        col = NEON[k]
        R(d, k * BINW + 14, WALL_TOP, (k + 1) * BINW - 14, FLOOR + 14, 18, neon(col, 0.16))
    for k in range(1, 6): R(d, k * BINW - 6, WALL_TOP, k * BINW + 6, FLOOR + 14, 6, (190, 205, 255))
    for k in range(6): R(d, k * BINW + 14, FLOOR - 4, (k + 1) * BINW - 14, FLOOR + 14, 8, NEON[k])
    for j in range(NPEG):
        g = GLOW[f, j]; x, y = PEGS[j]
        E(d, x, y, 11 + 5 * g, 11 + 5 * g, (150 + int(105 * g), 170 + int(85 * g), 255))
    # capa de brillo
    gl = Image.new('RGB', base.size, (0, 0, 0)); SC.CUR[0] = gl; S2.CUR[0] = gl; dg = ImageDraw.Draw(gl)
    for j in range(NPEG):
        g = GLOW[f, j]
        if g > 0.05:
            x, y = PEGS[j]; E(dg, x, y, 22 + 18 * g, 22 + 18 * g, neon((90, 170, 255), g))
    SC.CUR[0] = base; S2.CUR[0] = base
    for i in range(NB):
        x, y = POS[f, i]
        if x != x: continue
        col = NEON[BIN[i]]
        E(dg, x, y, R_ + 10, R_ + 10, neon(col, 0.55))
        E(d, x, y, R_, R_, neon(col, 0.8)); E(d, x - 1, y - 2, R_ - 5, R_ - 5, col); E(d, x - 7, y - 8, 6, 4, (255, 255, 255))
    for k in range(5): E(d, (k + 1) * BINW, WALL_TOP, 9, 9, (230, 240, 255))
    # brillo de los frascos segun cuantas bolitas cayeron
    out = base.reduce(S); glo = gl.reduce(S)
    a = np.asarray(out); b = np.asarray(glo)
    small = cv2.resize(b, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 7)
    bl = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    res = cv2.add(a, bl)
    res = cv2.add(res, cv2.GaussianBlur(cv2.resize(b, (W, H)), (0, 0), 3) // 2)
    img = Image.fromarray(res)
    d2 = ImageDraw.Draw(img)
    return img


def overlay_text(img, t):
    # texto aparte, a escala 1x, con zoom suave
    big = img.resize((W * S, H * S), Image.BILINEAR) if False else img
    d = ImageDraw.Draw(big)
    return big


OFF = 1.0
DURV = DUR5 - OFF


def frame_full(t):
    base = frame_neon(t + OFF)
    # texto: se dibuja sobre un lienzo supersampleado para que quede nitido
    lay = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
    SC.CUR[0] = lay; S2.CUR[0] = lay; d = ImageDraw.Draw(lay)
    if t < 2.4:
        a = pop(t + 0.2, 0.0) * (1 - ease((t - 2.0) / 0.4))
        T(d, 540, 250, "ORDEN PERFECTO", 104 * a, (255, 255, 255), stroke=14, sfill=(120, 30, 200))
        T(d, 540, 372, "mirá cómo se acomodan", 56 * a, (255, 235, 120), stroke=10, sfill=(60, 20, 120))
    if t > DURV - 2.0:
        T(d, 540, 250, "¿OTRA VEZ?", 112 * pop(t, DURV - 2.0) * (1 + 0.05 * pulse(t, BPM5)), (255, 255, 255), stroke=14, sfill=(120, 30, 200))
    lay = lay.reduce(S)
    base = base.convert('RGBA'); base.alpha_composite(lay)
    return post(base.convert('RGB'), t + OFF)


def f6(i): return frame_full(i / FPS).tobytes()


def events():
    ev = []
    for e in S5.events():
        e = list(e); e[1] = round(e[1] - OFF, 3)
        if len(e) == 4 and e[0] == 'whoosh': e[2] = round(e[2] - OFF, 3)
        if e[1] >= 0: ev.append(e)
    return [['whoosh', 0.02, 0.7, 0.3], ['pop', 0.05, 0.4]] + ev


if __name__ == '__main__':
    from multiprocessing import Pool
    cmd = sys.argv[1]
    if cmd == 'preview':
        ts = [float(x) for x in sys.argv[2:]]
        ims = [frame_full(t).resize((360, 640)) for t in ts]
        sheet = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im, (i * 360, 0))
        sheet.save('/home/claude/work/pv6_neon.jpg', quality=88)
        print('ok preview')
    elif cmd == 'events':
        json.dump(events(), open(sys.argv[2], 'w')); print('eventos', len(events()))
    else:
        out = sys.argv[2]; wav = sys.argv[3]; tmp = out + '.tmp.mp4'; n = int(DURV * FPS)
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', wav, '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as p:
            for b in p.imap(f6, range(n), chunksize=4): ffm.stdin.write(b)
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
