"""Video para todo publico: 'Bolas en el aro' - bolas neon rebotan en un aro, cada rebote suena una nota; cada 0,4 s nace una bola nueva."""
import sys, math, os, subprocess, json, random, wave
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
DUR = 20.0
NF = int(DUR * FPS)
CX, CY = 540, 1000
RIN = 470
BR = 21
G = 650.0
SUB = 10
BPM = 120
FONT = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'


def hsv(h, s=255, v=255):
    return tuple(int(x) for x in cv2.cvtColor(np.uint8([[[h % 180, s, v]]]), cv2.COLOR_HSV2BGR)[0, 0])


PAL = [hsv(i * 29) for i in range(60)]


def simulate():
    rng = random.Random(7)
    spawn = [0.0, 0.0] + [0.9 + k * 0.4 for k in range(60) if 0.9 + k * 0.4 < DUR - 1.2]
    balls = []  # [x,y,vx,vy]
    pos = []; hits = []; nxt = 0; dt = 1.0 / (FPS * SUB)
    for f in range(NF):
        for s in range(SUB):
            t = f / FPS + s * dt
            while nxt < len(spawn) and spawn[nxt] <= t:
                a = rng.uniform(0, 2 * math.pi); r = rng.uniform(0, 170)
                v = rng.uniform(420, 620); b = rng.uniform(0, 2 * math.pi)
                balls.append([CX + r * math.cos(a), CY + r * math.sin(a), v * math.cos(b), v * math.sin(b)]); nxt += 1
            for i, b in enumerate(balls):
                b[3] += G * dt; b[0] += b[2] * dt; b[1] += b[3] * dt
                dx, dy = b[0] - CX, b[1] - CY; d = math.hypot(dx, dy)
                if d > RIN - BR:
                    nx, ny = dx / d, dy / d
                    b[0] = CX + nx * (RIN - BR); b[1] = CY + ny * (RIN - BR)
                    vn = b[2] * nx + b[3] * ny
                    if vn > 0:
                        b[2] -= 2 * vn * nx; b[3] -= 2 * vn * ny
                        sp = math.hypot(b[2], b[3])
                        if sp < 760: b[2] *= 1.04; b[3] *= 1.04
                        hits.append((t, i, b[0], b[1]))
        pos.append([(b[0], b[1]) for b in balls])
    return pos, hits, spawn


POS, HITS, SPAWN = simulate()
HIT_F = [[] for _ in range(NF)]
for t, i, x, y in HITS:
    f = min(NF - 1, int(t * FPS)); HIT_F[f].append((i, x, y))


def pulse(t, bpm=BPM):
    ph = (t * bpm / 60.0) % 1.0
    return math.exp(-ph * 5.0)


_fonts = {}
def font(sz):
    sz = int(sz)
    if sz not in _fonts: _fonts[sz] = ImageFont.truetype(FONT, sz)
    return _fonts[sz]


def pop(t, t0, d=0.35):
    x = (t - t0) / d
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    return 1 + 0.25 * math.sin(math.pi * x) * (1 - x) - (1 - x) ** 3 * 0.0 if x > 0.35 else (x / 0.35) * 1.18


class R:
    def __init__(self):
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.hypot(xx - CX, (yy - CY) * 0.7) / 900.0
        v = np.clip(1.0 - d, 0, 1) ** 1.6
        self.vig = (v[..., None] * np.array([46, 14, 30])[None, None, :]).astype(np.uint8)  # BGR
        self.trail = np.zeros((H, W, 3), np.uint8)
        self.flash = 0.0
        self.prev = {}

    def frame(self, f):
        t = f / FPS
        beat = pulse(t)
        hs = HIT_F[f]
        self.flash = max(self.flash * 0.82, 1.0 if hs else 0.0)
        self.trail = cv2.convertScaleAbs(self.trail, alpha=0.84)
        cur = POS[f]
        for i, (x, y) in enumerate(cur):
            col = PAL[i % len(PAL)]
            if i in self.prev:
                px, py = self.prev[i]
                if (x - px) ** 2 + (y - py) ** 2 < 220 ** 2:
                    cv2.line(self.trail, (int(px), int(py)), (int(x), int(y)), col, 22, cv2.LINE_AA)
            cv2.circle(self.trail, (int(x), int(y)), BR + 3, col, -1, cv2.LINE_AA)
            self.prev[i] = (x, y)
        # fondo con latido de color
        img = cv2.add(self.vig, (int(18 * beat), 0, int(26 * beat), 0))
        # aro
        ring = np.zeros((H, W, 3), np.uint8)
        rc = hsv(int(t * 40), 230, 255)
        rc = tuple(min(255, int(c * (0.75 + 0.25 * self.flash))) for c in rc)
        cv2.circle(ring, (CX, CY), RIN + 12, rc, 12 + int(8 * self.flash), cv2.LINE_AA)
        cv2.circle(ring, (CX, CY), RIN + 44, tuple(int(c * 0.35) for c in rc), 5, cv2.LINE_AA)
        img = cv2.add(img, ring)
        img = cv2.add(img, self.trail)
        # brillo (blur a un cuarto de tamano)
        src = cv2.add(self.trail, ring)
        small = cv2.GaussianBlur(cv2.resize(src, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 6)
        img = cv2.add(img, cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR))
        img = cv2.add(img, cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR) // 2)
        for i, (x, y) in enumerate(cur):
            cv2.circle(img, (int(x), int(y)), 8, (255, 255, 255), -1, cv2.LINE_AA)
        # zoom con el ritmo
        z = 1.0 + 0.022 * beat + 0.03 * self.flash * 0.3
        M = np.array([[z, 0, CX * (1 - z)], [0, z, CY * (1 - z)]], np.float32)
        img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR)
        # texto (zona de arriba)
        reg = Image.fromarray(cv2.cvtColor(img[0:560], cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(reg)
        def txt(y, s, size, fill=(255, 255, 255), sf=(110, 20, 160), sw=12):
            d.text((540, y), s, font=font(size), fill=fill, anchor='mm', stroke_width=sw, stroke_fill=sf)
        n = len(cur)
        if t < 2.4:
            a = min(1.0, (t + 0.5) / 0.35) * (1 - max(0.0, (t - 2.0) / 0.4))
            txt(240, "MIRÁ CÓMO CRECE", 108 * max(a, 0.01))
            txt(350, "esperá al final", 58 * max(a, 0.01), (255, 235, 120), (70, 20, 120), 9)
        else:
            txt(230, f"{n} BOLAS", 112 * (1 + 0.06 * beat))
        if t > DUR - 2.0:
            txt(380, "¿OTRA VEZ?", 100 * min(1.0, (t - (DUR - 2.0)) / 0.3 + 0.2))
        img[0:560] = cv2.cvtColor(np.asarray(reg), cv2.COLOR_RGB2BGR)
        return img


def make_audio(path, seed=3):
    sr = 44100; n = int(DUR * sr); out = np.zeros(n, np.float32)
    rg = np.random.default_rng(seed)
    def add(sig, t0, g=1.0):
        i = int(t0 * sr)
        if i >= n or i < 0: return
        e = min(n, i + len(sig)); out[i:e] += sig[:e - i] * g
    beat = 60.0 / BPM
    # bombo + hi-hat + bajo
    tk = np.arange(int(0.28 * sr)) / sr
    kick = np.sin(2 * np.pi * (45 * tk + 90 * (1 - np.exp(-tk * 30)) / 30)) * np.exp(-tk * 11)
    th = np.arange(int(0.05 * sr)) / sr
    hat = rg.standard_normal(len(th)).astype(np.float32) * np.exp(-th * 90)
    bass_notes = [55.0, 55.0, 65.41, 49.0]
    nb = int(DUR / beat) + 1
    for b in range(nb):
        t0 = b * beat
        add(kick, t0, 0.9)
        add(hat, t0 + beat / 2, 0.22)
        if b % 2 == 1: add(hat, t0, 0.0)
        f0 = bass_notes[(b // 4) % 4]
        tb = np.arange(int(beat * 0.9 * sr)) / sr
        add(np.sin(2 * np.pi * f0 * tb) * np.exp(-tb * 4) * 0.35, t0 + beat / 2, 1.0)
    # notas por rebote, cuantizadas a semicorcheas (0.125 s)
    scale = [220.0, 261.63, 293.66, 329.63, 392.0, 440.0, 523.25, 587.33, 659.25, 783.99, 880.0]
    step = beat / 4.0
    slots = {}
    for t, i, x, y in HITS:
        k = int(round(t / step)); slots.setdefault(k, []).append((i, x, y))
    for k, hs in slots.items():
        for (i, x, y) in hs[:2]:
            fr = scale[(i * 3 + int(y / 90)) % len(scale)]
            tn = np.arange(int(0.34 * sr)) / sr
            sig = (np.sin(2 * np.pi * fr * tn) + 0.35 * np.sin(2 * np.pi * 2 * fr * tn) + 0.12 * np.sin(2 * np.pi * 3 * fr * tn)) * np.exp(-tn * 9)
            add(sig.astype(np.float32), k * step, 0.16)
    # pops al nacer cada bola
    for s in SPAWN:
        tp = np.arange(int(0.12 * sr)) / sr
        add((np.sin(2 * np.pi * (500 + 1800 * tp) * tp) * np.exp(-tp * 35)).astype(np.float32), s, 0.25)
    # golpe final
    tc = np.arange(int(0.9 * sr)) / sr
    add((rg.standard_normal(len(tc)) * np.exp(-tc * 4)).astype(np.float32), DUR - 2.0, 0.25)
    add(kick, DUR - 2.0, 1.0)
    out = np.tanh(out * 1.1)
    out = out / max(1e-6, np.abs(out).max()) * 0.9
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'preview':
        ts = [float(x) for x in sys.argv[2:]]; want = {int(t * FPS): t for t in ts}
        r = R(); got = {}
        for f in range(max(want) + 1):
            im = r.frame(f)
            if f in want: got[f] = cv2.resize(im, (360, 640))
        sheet = np.hstack([got[k] for k in sorted(got)])
        cv2.imwrite('/home/claude/work/pv7.jpg', sheet, [cv2.IMWRITE_JPEG_QUALITY, 88]); print('ok', len(HITS), 'hits')
    elif cmd == 'audio':
        make_audio(sys.argv[2]); print('audio ok')
    else:
        out = sys.argv[2]; wav = sys.argv[3]; tmp = out + '.tmp.mp4'
        ffm = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', wav, '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        r = R()
        for f in range(NF): ffm.stdin.write(r.frame(f).tobytes())
        ffm.stdin.close()
        if ffm.wait() == 0: os.rename(tmp, out); print('ok', out)
