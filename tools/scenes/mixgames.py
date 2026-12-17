import numpy as np, math, wave, subprocess, os, sys
from scipy.signal import lfilter
sr = 44100; BPM = 145; DUR = 25.5
CUTS = [7.75, 15.5]; WINT = 22.5
def audio(path, seed=11):
    n = int(DUR * sr); rg = np.random.default_rng(seed)
    kb, bb, lb, hb, fx = [np.zeros(n, np.float32) for _ in range(5)]
    def add(buf, sig, t0, g=1.0):
        i = int(t0 * sr)
        if i >= n or i < 0: return
        e = min(n, i + len(sig)); buf[i:e] += sig[:e - i] * g
    def lp(x, fc):
        a_ = 1 - math.exp(-2 * math.pi * fc / sr); return lfilter([a_], [1, -(1 - a_)], x).astype(np.float32)
    def saw(f0, L):
        t = np.arange(int(L * sr)) / sr; return (2 * ((f0 * t) % 1.0) - 1).astype(np.float32)
    beat = 60.0 / BPM; st = beat / 4
    tk = np.arange(int(0.26 * sr)) / sr
    kick = (np.sin(2 * np.pi * (46 * tk + 110 * (1 - np.exp(-tk * 38)) / 38)) * np.exp(-tk * 9.5) + 0.35 * rg.standard_normal(len(tk)) * np.exp(-tk * 200)).astype(np.float32)
    th = np.arange(int(0.045 * sr)) / sr; chat = rg.standard_normal(len(th)).astype(np.float32) * np.exp(-th * 110)
    to = np.arange(int(0.16 * sr)) / sr; ohat = rg.standard_normal(len(to)).astype(np.float32) * np.exp(-to * 22)
    sections = [(0, 7.75, [55.0, 55.0, 65.41, 49.0], 1.0), (7.75, 15.5, [61.74, 61.74, 73.42, 55.0], 1.35), (15.5, DUR, [49.0, 55.0, 65.41, 73.42], 1.7)]
    sc = [220.0, 261.63, 329.63, 293.66, 392.0, 329.63, 440.0, 392.0, 523.25, 440.0, 392.0, 329.63]
    for b in range(int(DUR / beat) + 1):
        t0 = b * beat
        if any(abs(t0 - c) < beat * 0.6 for c in CUTS) and t0 < c if False else False: pass
        add(kb, kick, t0, 1.0)
        add(hb, ohat, t0 + beat / 2, 0.30); add(hb, chat, t0 + st, 0.07); add(hb, chat, t0 + 3 * st, 0.07)
        sec = [s for s in sections if s[0] <= t0 < s[1]]
        if not sec: continue
        _, _, roots, oct_ = sec[0]
        f0 = roots[(b // 4) % 4]
        # silencio de graves justo antes de cada corte (1 beat) para que el golpe pegue
        pre = any(0 < c - t0 < beat * 1.0 for c in CUTS)
        for k in (1, 2, 3):
            if pre: continue
            L = st * 0.92; fc = 260 + 900 * (0.5 + 0.5 * math.sin(t0 * 0.9 + k))
            add(bb, lp(saw(f0, L), fc) * np.exp(-np.arange(int(L * sr)) / sr * 7).astype(np.float32), t0 + k * st, 0.55)
        if t0 >= 1.2:
            for k in range(4):
                if (b + k) % 4 == 3: continue
                fr = sc[(b * 4 + k * 3) % len(sc)] * (2 if (sec[0][3] > 1.2 and k % 2) else 1); L = st * 1.4
                env = np.exp(-np.arange(int(L * sr)) / sr * 11).astype(np.float32)
                add(lb, lp(saw(fr, L), 700 + 2600 * (0.5 + 0.5 * math.sin(t0 * 0.7))) * env, t0 + k * st, 0.30)
    tt = np.arange(n) / sr; ph = tt % beat
    duck = (1 - 0.88 * np.exp(-ph / 0.085)).astype(np.float32); bb *= duck; lb *= duck
    # subidas antes de cada corte + impacto en el corte
    for c in CUTS:
        ln = int(1.6 * sr); nz = rg.standard_normal(ln).astype(np.float32) * (np.linspace(0, 1, ln) ** 2)
        add(fx, nz - lp(nz, 300), c - 1.6, 0.32)
        tb = np.arange(int(0.9 * sr)) / sr
        add(fx, (np.sin(2 * np.pi * (70 - 35 * tb) * tb) * np.exp(-tb * 4.5)).astype(np.float32), c - 0.05, 0.9)
        add(fx, rg.standard_normal(len(tb)).astype(np.float32) * np.exp(-tb * 9) * 0.5, c - 0.05, 0.35)
    # redoble y fanfarria del ganador
    ln = int(3.0 * sr); nz = rg.standard_normal(ln).astype(np.float32) * (np.linspace(0, 1, ln) ** 2)
    add(fx, nz - lp(nz, 250), WINT - 3.0, 0.30)
    for k in range(int(1.5 / (st / 2))):
        tn = np.arange(int(0.07 * sr)) / sr
        add(fx, rg.standard_normal(len(tn)).astype(np.float32) * np.exp(-tn * 35), WINT - 1.5 + k * st / 2, 0.18 + 0.25 * k / 28)
    for k_, fr in enumerate([523.25, 659.25, 783.99, 1046.5, 1318.5]):
        tf = np.arange(int(0.6 * sr)) / sr
        add(fx, ((np.sin(2 * np.pi * fr * tf) + 0.4 * np.sin(2 * np.pi * 2 * fr * tf)) * np.exp(-tf * 4)).astype(np.float32), WINT + 0.08 * k_, 0.26)
    add(kb, kick, WINT, 1.0)
    out = kb * 0.95 + bb + lb + hb + fx
    out = np.tanh(out * 1.25); out = out / max(1e-6, np.abs(out).max()) * 0.92
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())

def video(out, wav):
    O = '/home/claude/out/'; F = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
    segs = [('gral_01_orden_perfecto', 0.0, 8.0, 'JUEGO 1 · PLINKO', 'ffe14d'), ('gral_02_bolas_en_el_aro', 8.0, 8.0, 'JUEGO 2 · EL ARO', '4df0ff'), ('gral_03_battle_royale', 8.56, 10.0, 'JUEGO 3 · ¿QUIÉN SOBREVIVE?', 'ff5ec8')]
    ins = []; fc = []
    for i, (nm, ss, d, tag, col) in enumerate(segs):
        ins += ['-ss', str(ss), '-t', str(d), '-i', O + nm + '.mp4']
        fc.append(f"[{i}:v]setpts=PTS-STARTPTS,fps=30,drawtext=fontfile={F}:text='{tag}':fontsize=58:fontcolor=0x{col}:borderw=8:bordercolor=black:x=(w-tw)/2:y=70:alpha='if(lt(t,0.15),t/0.15,if(lt(t,2.2),1,max(0,1-(t-2.2)/0.3)))'[v{i}]")
    fc.append("[v0][v1]xfade=transition=fadewhite:duration=0.25:offset=7.75[x1]")
    fc.append("[x1][v2]xfade=transition=pixelize:duration=0.25:offset=15.5[vv]")
    cmd = ['ffmpeg', '-y', '-v', 'error'] + ins + ['-i', wav, '-filter_complex', ';'.join(fc), '-map', '[vv]', '-map', '3:a', '-t', str(DUR),
           '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out + '.tmp.mp4']
    subprocess.check_call(cmd); os.rename(out + '.tmp.mp4', out)

if __name__ == '__main__':
    audio('/tmp/mix.wav'); video('/home/claude/out/gral_04_mix_3_juegos.mp4', '/tmp/mix.wav'); print('ok')
