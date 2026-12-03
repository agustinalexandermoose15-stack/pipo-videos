#!/usr/bin/env python3
"""Musica variada para los Shorts de Pipo.

Uso:
  python3 pipo_music.py auto N DUR salida.wav [--sfx eventos.json]
      N = numero de video. El estilo rota solo (nunca dos seguidos iguales) y la melodia cambia por N.
  python3 pipo_music.py STYLE DUR SEED salida.wav [--sfx eventos.json]
  python3 pipo_music.py --list

eventos.json: [["pop",1.5,0.35],["bubble",3.0,0.16],["ding",17.0,0.22],["sparkle",17.3,0.16],["whoosh",6.0,7.5,0.3]]
  (pop/bubble/ding/sparkle: nombre, tiempo, volumen; whoosh: nombre, desde, hasta, volumen)
"""
import numpy as np, wave, sys, json

SR = 44100
STYLES = ['pop', 'chiptune', 'cumbia', 'musicbox', 'funk', 'swing', 'electro', 'polka']


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


SIN = [(1, 1.0)]
SQ = [(k, 1.0 / k) for k in (1, 3, 5, 7, 9, 11)]
SQ25 = [(k, abs(np.sin(np.pi * k * 0.25)) / k) for k in range(1, 12)]
SAW = [(k, 1.0 / k) for k in range(1, 9)]
TRI = [(k, 1.0 / k ** 2) for k in (1, 3, 5, 7)]
MARIMBA = [(1, 1.0), (4, 0.35), (10, 0.1)]
BOX = [(1, 1.0), (2, 0.35), (3, 0.15), (5, 0.08)]
PIANO = [(1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15), (5, 0.08)]
BRASS = [(1, 1.0), (2, 0.6), (3, 0.5), (4, 0.3), (5, 0.2)]


class Mix:
    def __init__(self, dur, seed):
        self.dur = dur
        self.N = int(dur * SR)
        self.y = np.zeros(self.N)
        self.rng = np.random.default_rng(seed)

    def add(self, sig, t, v=1.0):
        i = int(t * SR)
        if i < 0 or i >= self.N:
            return
        n = min(len(sig), self.N - i)
        self.y[i:i + n] += sig[:n] * v


def synth(f, d, harm, a=0.004, r=0.2, dh=0.0):
    t = np.arange(int(max(d, 0.02) * SR)) / SR
    y = np.zeros_like(t)
    for k, amp in harm:
        if f * k > SR / 2.2:
            continue
        y += amp * np.sin(2 * np.pi * f * k * t) * np.exp(-t * dh * (k - 1))
    env = np.minimum(1, t / a) * np.exp(-t / r) * np.minimum(1, np.maximum(0, (d - t) / 0.012))
    return y * env


# ---------- percusion ----------
def kick(m, t, v=0.55):
    d = 0.22; x = np.arange(int(d * SR)) / SR
    f = 140 * np.exp(-x * 18) + 42
    m.add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x / 0.09), t, v)


def snare(m, t, v=0.3):
    d = 0.16; x = np.arange(int(d * SR)) / SR
    n = np.diff(m.rng.standard_normal(len(x)), prepend=0)
    m.add(n * np.exp(-x / 0.05) * 0.5 + np.sin(2 * np.pi * 190 * x) * np.exp(-x / 0.06) * 0.4, t, v)


def clap(m, t, v=0.3):
    for k in range(3):
        x = np.arange(int(0.05 * SR)) / SR
        n = np.diff(m.rng.standard_normal(len(x)), prepend=0)
        m.add(n * np.exp(-x / 0.02), t + k * 0.012, v * 0.6)
    x = np.arange(int(0.14 * SR)) / SR
    n = np.diff(m.rng.standard_normal(len(x)), prepend=0)
    m.add(n * np.exp(-x / 0.05), t + 0.036, v * 0.5)


def hat(m, t, v=0.13, d=0.05):
    x = np.arange(int(d * SR)) / SR
    n = np.diff(m.rng.standard_normal(len(x)), prepend=0)
    m.add(n * np.exp(-x / (d * 0.3)), t, v)


def rim(m, t, v=0.25):
    x = np.arange(int(0.05 * SR)) / SR
    m.add((np.sin(2 * np.pi * 1700 * x) + np.sin(2 * np.pi * 2400 * x)) * np.exp(-x / 0.012), t, v * 0.5)


def conga(m, t, f=260, v=0.3):
    x = np.arange(int(0.16 * SR)) / SR
    fr = f * (1 + 0.5 * np.exp(-x * 40))
    m.add(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-x / 0.07), t, v)


# ---------- efectos ----------
def sfx_pop(m, t, v=0.35):
    d = 0.14; x = np.arange(int(d * SR)) / SR; f = 380 + 620 * (x / d)
    m.add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x / 0.05), t, v)


def sfx_bubble(m, t, v=0.16):
    d = 0.09; x = np.arange(int(d * SR)) / SR; f = 700 + 900 * (x / d)
    m.add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x / 0.03), t, v)


def sfx_ding(m, t, v=0.22):
    for k, f in enumerate([1046.5, 1318.5, 1568, 2093]):
        m.add(synth(f, 0.9, SIN, a=0.003, r=0.28), t + k * 0.07, v)


def sfx_sparkle(m, t, v=0.16):
    for k, f in enumerate([1318.5, 1568, 2093, 2637]):
        m.add(synth(f, 0.7, SIN, a=0.003, r=0.22), t + k * 0.08, v)


def sfx_whoosh(m, t0, t1, v=0.3):
    n = int((t1 - t0) * SR); L = 30
    x = np.convolve(m.rng.standard_normal(n + L), np.ones(L) / L, 'valid')[:n]
    tt = np.arange(n) / SR
    e = np.sin(np.pi * np.clip(tt / (t1 - t0), 0, 1)) * np.minimum(1, tt / 0.02) * np.minimum(1, (t1 - t0 - tt) / 0.03)
    m.add(x / np.max(np.abs(x)) * e, t0, v)


SFX = {'pop': sfx_pop, 'bubble': sfx_bubble, 'ding': sfx_ding, 'sparkle': sfx_sparkle}

# ---------- estilos ----------
# prog: (raiz en semitonos desde la tonica, 'M' mayor / 'm' menor)
# patrones en pasos de semicorchea (16 por compas)
# bass: (paso, nota 0=raiz 1=quinta 2=octava, duracion en pasos)
S = {
    'pop': dict(bpm=118, prog=[(0, 'M'), (7, 'M'), (9, 'm'), (5, 'M')], minor=False,
                kick=[0, 4, 8, 12], snare=[4, 12], hat=[2, 6, 10, 14],
                bass=[(0, 0, 3), (6, 0, 2), (8, 0, 3), (14, 1, 2)], bass_h=SIN, bass_r=0.3,
                pad=0.05, lead=(2, TRI, 0.11, 0.17, 0.0), arp=None, comp=None),
    'chiptune': dict(bpm=138, prog=[(9, 'm'), (5, 'M'), (0, 'M'), (7, 'M')], minor=True,
                     kick=[0, 8, 10], snare=[4, 12], hat=[2, 6, 10, 14], hat_d=0.03,
                     bass=[(0, 0, 2), (2, 2, 2), (4, 0, 2), (6, 2, 2), (8, 0, 2), (10, 2, 2), (12, 0, 2), (14, 1, 2)],
                     bass_h=SQ, bass_r=0.12, pad=0.0, lead=(2, SQ25, 0.07, 0.14, 0.0),
                     arp=dict(steps=list(range(16)), h=SQ, v=0.03, r=0.08), comp=None),
    'cumbia': dict(bpm=94, prog=[(0, 'M'), (5, 'M'), (7, 'M'), (0, 'M')], minor=False,
                   kick=[0, 8], snare=[], hat=[], rim=[4, 12], conga=[3, 7, 11, 15], shaker=list(range(1, 16, 2)),
                   bass=[(0, 0, 3), (3, 1, 2), (8, 0, 3), (11, 1, 2)], bass_h=[(1, 1.0), (2, 0.3)], bass_r=0.25,
                   pad=0.0, lead=(2, MARIMBA, 0.2, 0.16, 0.0),
                   comp=dict(steps=[2, 6, 10, 14], h=MARIMBA, v=0.07, r=0.14, d=0.2), arp=None),
    'musicbox': dict(bpm=84, prog=[(0, 'M'), (9, 'm'), (5, 'M'), (7, 'M')], minor=False,
                     kick=[], snare=[], hat=[], bass=[(0, 0, 8), (8, 0, 8)], bass_h=SIN, bass_r=0.6,
                     pad=0.035, lead=(4, BOX, 0.16, 0.5, 0.0),
                     arp=dict(steps=[0, 2, 4, 6, 8, 10, 12, 14], h=BOX, v=0.05, r=0.5, oct=0), comp=None),
    'funk': dict(bpm=104, prog=[(9, 'm'), (9, 'm'), (2, 'm'), (7, 'M')], minor=True,
                 kick=[0, 3, 10], snare=[4, 12], hat=list(range(0, 16, 2)),
                 bass=[(0, 0, 1), (3, 0, 1), (6, 2, 1), (8, 0, 1), (10, 1, 1), (12, 0, 1), (14, 2, 1)],
                 bass_h=[(1, 1.0), (2, 0.5), (3, 0.2)], bass_r=0.14, pad=0.0,
                 lead=(2, SAW, 0.07, 0.12, 0.0), comp=dict(steps=[3, 6, 10, 13], h=SQ25, v=0.05, r=0.07, d=0.12), arp=None),
    'swing': dict(bpm=128, prog=[(0, 'M'), (9, 'm'), (2, 'm'), (7, 'M')], minor=False, swing=True,
                  kick=[0, 8], snare=[], hat=[0, 4, 6, 8, 12, 14], hat_v=0.1,
                  bass=[(0, 0, 3), (4, 1, 3), (8, 2, 3), (12, 1, 3)], bass_h=[(1, 1.0), (2, 0.4)], bass_r=0.3,
                  pad=0.0, lead=(2, BRASS, 0.08, 0.2, 1.5),
                  comp=dict(steps=[4, 12], h=PIANO, v=0.06, r=0.6, d=0.5, dh=1.5), arp=None),
    'electro': dict(bpm=126, prog=[(9, 'm'), (5, 'M'), (0, 'M'), (7, 'M')], minor=True,
                    kick=[0, 4, 8, 12], snare=[], clap=[4, 12], hat=[2, 6, 10, 14], hat_d=0.06,
                    bass=[(2, 0, 2), (6, 0, 2), (10, 0, 2), (14, 0, 2)], bass_h=SAW, bass_r=0.14, pad=0.03,
                    lead=(2, SAW, 0.05, 0.18, 3.0), arp=dict(steps=list(range(16)), h=SAW, v=0.035, r=0.1, dh=3.0), comp=None),
    'polka': dict(bpm=128, prog=[(0, 'M'), (7, 'M'), (7, 'M'), (0, 'M')], minor=False,
                  kick=[], snare=[4, 12], snare_v=0.12, hat=[],
                  bass=[(0, 0, 3), (8, 1, 3)], bass_h=[(1, 1.0), (2, 0.4)], bass_r=0.22, pad=0.0,
                  lead=(2, MARIMBA, 0.2, 0.15, 0.0), comp=dict(steps=[4, 12], h=PIANO, v=0.07, r=0.15, d=0.18, dh=1.5), arp=None),
}


def chord_midi(tonic, root, q, base=60):
    r = tonic + base + root
    return [r, r + (4 if q == 'M' else 3), r + 7]


def make_melody(rng, nb, pent, prog, tonic, rate, minor):
    """Una lista por compas con (paso, midi) usando pentatonica y notas de acorde en los tiempos fuertes."""
    pool = [tonic + 72 + d for d in pent] + [tonic + 84 + d for d in pent]
    per_bar = 16 // rate

    def phrase():
        idx = int(rng.integers(2, 6)); out = []
        for b in range(4):
            bar = []
            for k in range(per_bar):
                if k > 0 and rng.random() < 0.16:
                    bar.append(None); continue
                idx = int(np.clip(idx + rng.choice([-2, -1, -1, 0, 1, 1, 2]), 0, len(pool) - 1))
                if k == 0:
                    ch = chord_midi(tonic, *prog[b % 4], base=60)
                    tones = {(c % 12) for c in ch}
                    cand = [i for i, p in enumerate(pool) if p % 12 in tones]
                    if cand:
                        idx = min(cand, key=lambda i: abs(i - idx))
                bar.append(pool[idx])
            out.append(bar)
        return out
    A, B = phrase(), phrase()
    bars = []
    for g in range((nb + 3) // 4):
        ph = [list(b) for b in (A if g % 2 == 0 else B)]
        if g >= 2:
            ph[3] = [pool[int(rng.integers(0, len(pool)))] if rng.random() < 0.5 else n for n in ph[3]]
        bars.extend(ph)
    return bars[:nb], per_bar


def build(style, dur, seed, sfx=None):
    st = S[style]
    m = Mix(dur, seed)
    rng = m.rng
    tonic = int(rng.integers(-3, 5))
    bt = 60.0 / st['bpm']; step = bt / 4; barlen = bt * 4
    nb = int(dur / barlen) + 1
    prog = st['prog']
    pent = [0, 3, 5, 7, 10] if st['minor'] else [0, 2, 4, 7, 9]
    mel_tonic = tonic + (9 if st['minor'] else 0) - (12 if st['minor'] else 0)
    melody, per_bar = make_melody(rng, nb, pent, prog, mel_tonic if st['minor'] else tonic, st['lead'][0], st['minor'])
    swing = st.get('swing', False)

    def T(bar, s):
        t = bar * barlen + s * step
        if swing and s % 4 == 2:
            t += step * 0.66
        return t

    for bar in range(nb):
        root, q = prog[bar % 4]
        ch = chord_midi(tonic, root, q)
        for s in st.get('kick', []): kick(m, T(bar, s))
        for s in st.get('snare', []): snare(m, T(bar, s), st.get('snare_v', 0.3))
        for s in st.get('clap', []): clap(m, T(bar, s))
        for s in st.get('hat', []): hat(m, T(bar, s), st.get('hat_v', 0.12), st.get('hat_d', 0.05))
        for s in st.get('rim', []): rim(m, T(bar, s))
        for s in st.get('conga', []): conga(m, T(bar, s), 230 if s % 8 == 3 else 300)
        for s in st.get('shaker', []): hat(m, T(bar, s), 0.06, 0.04)
        # bajo
        broot = ch[0] - 24
        if broot - (tonic + 36) > 6: broot -= 12
        notes = [broot, broot + 7, broot + 12]
        for s, ni, dl in st['bass']:
            m.add(synth(hz(notes[ni]), dl * step, st['bass_h'], a=0.006, r=st['bass_r']), T(bar, s), 0.2)
        if st.get('pad'):
            for n in ch: m.add(synth(hz(n), barlen * 0.95, SIN, a=0.03, r=1.8), T(bar, 0), st['pad'])
        cp = st.get('comp')
        if cp:
            for s in cp['steps']:
                for n in ch: m.add(synth(hz(n), cp['d'], cp['h'], a=0.004, r=cp['r'], dh=cp.get('dh', 0)), T(bar, s), cp['v'])
        ar = st.get('arp')
        if ar:
            seq = [ch[0], ch[1], ch[2], ch[1] + 12] if ar.get('oct', 12) else [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 24]
            if ar.get('oct', 12): seq = [n + 12 for n in seq]
            for k, s in enumerate(ar['steps']):
                m.add(synth(hz(seq[k % 4]), step * 1.6, ar['h'], a=0.003, r=ar['r'], dh=ar.get('dh', 0)), T(bar, s), ar['v'])
        rate, h, v, r, dh = st['lead']
        for k, n in enumerate(melody[bar]):
            if n is None: continue
            m.add(synth(hz(n), rate * step * 0.9, h, a=0.004, r=r, dh=dh), T(bar, k * rate), v)
    # efectos
    for ev in (sfx or []):
        if ev[0] == 'whoosh': sfx_whoosh(m, ev[1], ev[2], ev[3] if len(ev) > 3 else 0.3)
        elif ev[0] in SFX: SFX[ev[0]](m, ev[1], ev[2] if len(ev) > 2 else 0.3)
    y = m.y / (np.max(np.abs(m.y)) * 1.08)
    y *= np.minimum(1, (dur * SR - np.arange(m.N)) / (0.4 * SR))
    return y


def save(y, path):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((y * 32767).astype(np.int16).tobytes())


def style_for(n):
    return STYLES[int(n) % len(STYLES)]


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == '--list':
        print(' '.join(STYLES)); sys.exit()
    sfx = None
    if '--sfx' in a:
        i = a.index('--sfx'); sfx = json.load(open(a[i + 1])); a = a[:i] + a[i + 2:]
    if a[0] == 'auto':
        n, dur, out = int(a[1]), float(a[2]), a[3]
        style, seed = style_for(n), n * 7 + 3
    else:
        style, dur, seed, out = a[0], float(a[1]), int(a[2]), a[3]
    save(build(style, dur, seed, sfx), out)
    print('musica', style, 'seed', seed, '->', out)
