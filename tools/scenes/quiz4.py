"""Quiz '¿Quién soy?' v2 (14 s): el animal en sombra desde el primer cuadro, sin intro ni pedido de comentarios.
Uso: python3 quiz4.py preview ANIMAL t... | events ev.json | full ANIMAL salida.mp4 audio.wav"""
import sys, math, os, json, subprocess
sys.path.insert(0, '/home/claude/work')
import quiz as Q
from quiz import *
from quiz_pato import duck
from new1216 import elephant

DUR = 14.0; REV = 7.0; NAVY = (45, 55, 120)
SPECS = {
    'pato': dict(fig=duck, clue="Nado en la laguna\ny digo ¡cuac!", opts=["Pato", "Perro", "Gato"], ok=0, rev="¡ERA EL PATO!"),
    'elefante': dict(fig=elephant, clue="Soy enorme\ny tengo trompa", opts=["Ratón", "Elefante", "Jirafa"], ok=1, rev="¡ERA EL ELEFANTE!"),
}
def animal(img, sp, t, cx, cy, r, shadow):
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    sp['fig'](ImageDraw.Draw(lay), cx, cy, r, t)
    a = lay.getchannel('A')
    if shadow: img.paste(Image.new('RGB', img.size, NAVY), (0, 0), a)
    else: img.paste(lay.convert('RGB'), (0, 0), a)

def frame(sp, t):
    img = background(); d = ImageDraw.Draw(img)
    shadow = t < REV or t >= DUR - 0.5
    # rayos de color que giran
    col = (255, 214, 90) if not shadow else (150, 215, 255)
    for i in range(12):
        a0 = t * 0.5 + i * math.pi / 6; a1 = a0 + math.pi / 12
        P(d, [(540, 880), (540 + 1600 * math.cos(a0), 880 + 1600 * math.sin(a0)), (540 + 1600 * math.cos(a1), 880 + 1600 * math.sin(a1))], col)
    E(d, 540, 900, 370, 370, WH)
    z = 1 + 0.05 * math.exp(-((t * 2) % 1.0) * 5)
    if REV <= t < DUR - 0.5: z = 0.85 + 0.15 * pop(t, REV, 0.45)
    wob = math.sin(t * 14) * 14 if t < 1.0 else 0
    animal(img, sp, t, 540 + wob, 860, 172 * z, shadow)
    d = ImageDraw.Draw(img)
    if shadow:
        T(d, 540, 190, "¿QUIÉN SOY?", 122, (255, 225, 60), stroke=14, sfill=NAVY)
        R(d, 90, 300, 990, 530, 50, WH)
        T(d, 540, 415, sp['clue'], 64, NAVY, step=1.25)
    else:
        confetti_(d, t)
        T(d, 540, 210, sp['rev'], 96 * pop(t, REV), (255, 120, 30), stroke=13, sfill=WH)
        msg = "¿Lo adivinaste?\n¡Decilo fuerte!" if t < 10.8 else "¡Otro animal\ncon Pipo!"
        k = pop(t, 8.2 if t < 10.8 else 10.8)
        R(d, 540 - 450 * k, 415 - 115 * k, 540 + 450 * k, 415 + 115 * k, 50 * k, WH)
        T(d, 540, 415, msg, 64 * k, NAVY, step=1.25)
    cols = [(255, 107, 107), (60, 150, 255), (255, 170, 40)]
    for i, y in enumerate((1290, 1430, 1570)):
        if t >= DUR - 0.5: s = 1.0; st = 'n'
        elif t < REV: s = 1.0 + 0.04 * math.exp(-((t - 1.0 - i * 0.35) % 2.0) * 6); st = 'n'
        elif i == sp['ok']: s = 1.0 + 0.07 * math.exp(-(t - REV) * 3); st = 'ok'
        else: s = 1.0 - ease((t - REV) / 0.35); st = 'n'
        card_option(d, 540, y, s, "ABC"[i], sp['opts'][i], cols[i], st)
    if 2.0 <= t < REV:
        rem = REV - t; n = int(math.ceil(rem)); c = (255, 80, 80) if n <= 2 else (60, 170, 255)
        E(d, 935, 660, 78, 78, WH)
        d.arc([(935 - 68) * S, (660 - 68) * S, (935 + 68) * S, (660 + 68) * S], -90, -90 + 360 * rem / 5.0, fill=c, width=14 * S)
        T(d, 935, 664, str(n), 72 * (1 + 0.2 * (1 - rem % 1.0)), NAVY)
    pipo(d, 120, 1085, 66, t, wave=not shadow, happy=not shadow, up=shadow)
    return img.reduce(S)

def confetti_(d, t):
    tr = t - REV
    for x0, y0, vy, vx, c, sz, ph in Q.CONF:
        x = x0 + vx * tr; y = y0 + 500 + vy * tr * 1.3
        if -20 < y < H + 20:
            a = ph + tr * 4
            P(d, [(x + sz * math.cos(a + k * math.pi / 2), y + sz * math.sin(a + k * math.pi / 2)) for k in range(4)], c)

EV = [["pop", 0.0, 0.45], ["whoosh", 0.05, 0.8, 0.25], ["pop", 2.0, 0.22], ["pop", 3.0, 0.22], ["pop", 4.0, 0.22], ["pop", 5.0, 0.25], ["pop", 6.0, 0.3],
      ["ding", 7.0, 0.3], ["sparkle", 7.3, 0.22], ["pop", 8.2, 0.3], ["pop", 10.8, 0.3], ["whoosh", 13.2, 13.9, 0.25]]
NAME = None
def fr(i): return frame(SPECS[NAME], i / FPS).tobytes()

if __name__ == '__main__':
    from multiprocessing import Pool
    cmd = sys.argv[1]
    if cmd == 'events': json.dump(EV, open(sys.argv[2], 'w'))
    elif cmd == 'preview':
        ims = [frame(SPECS[sys.argv[2]], float(x)).resize((360, 640)) for x in sys.argv[3:]]
        sheet = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im, (i * 360, 0))
        sheet.save('/home/claude/work/pv_q4.jpg', quality=88)
    else:
        NAME, out, wav = sys.argv[2], sys.argv[3], sys.argv[4]; tmp = out + '.tmp.mp4'
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', wav, '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as p:
            for b in p.imap(fr, range(int(DUR * FPS)), chunksize=4): ffm.stdin.write(b)
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
