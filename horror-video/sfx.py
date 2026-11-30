"""Effetti sonori sintetizzati col codice (nessun file esterno).

Uso: python3 sfx.py uscita.wav [p1|p2a|p2b|t3d] [mappa_warp.json]
Gli orari degli eventi coincidono con la regia delle pagine HTML della serie "El mensaje":
  p1  = storia2_lunga.html / el_mensaje_es.html
  p2a = el_mensaje_p2a.html
  p2b = el_mensaje_p2b.html
"""
import sys
import wave

import numpy as np

SR = 44100
DURS = {'p1': 69.0, 'p2a': 68.0, 'p2b': 68.5, 't3d': 10.5}
PART = sys.argv[2] if len(sys.argv) > 2 else 'p1'
DUR = DURS[PART]
# mappa tempi opzionale (da voce.py): gli eventi seguono il video adattato alla voce
WARP = None
if len(sys.argv) > 3:
    import json
    WARP = json.load(open(sys.argv[3]))
    DUR = WARP['duration']


def W(t):
    """tempo originale -> tempo nuovo"""
    if not WARP:
        return t
    k = WARP['knots']
    for (n0, o0), (n1, o1) in zip(k, k[1:]):
        if o0 <= t <= o1:
            return n0 + (t - o0) * (n1 - n0) / (o1 - o0 if o1 > o0 else 1)
    return t + k[-1][0] - k[-1][1]
rng = np.random.default_rng(7)
out = np.zeros(int(SR * DUR) + SR)


def tt(d):
    return np.arange(int(SR * d)) / SR


def add(t0, sig, gain=1.0):
    i = int(W(t0) * SR)
    out[i:i + len(sig)] += sig[: len(out) - i] * gain


def band(sig, lo, hi):
    """Filtro passa-banda via FFT."""
    f = np.fft.rfft(sig)
    fr = np.fft.rfftfreq(len(sig), 1 / SR)
    f[(fr < lo) | (fr > hi)] = 0
    return np.fft.irfft(f, len(sig))


def env(n, a=0.005, r=0.1):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e


def norm(x):
    m = np.max(np.abs(x))
    return x / m if m else x


# ---------- suoni ----------
def beep():
    t = tt(0.08)
    s = np.sin(2 * np.pi * 2100 * t) * env(len(t), 0.002, 0.02)
    return np.concatenate([s, np.zeros(int(0.07 * SR)), s])


def buzz(d=0.9):
    """Vibrazione del telefono sul letto: due impulsi."""
    t = tt(d)
    motor = np.sign(np.sin(2 * np.pi * 165 * t)) * 0.6 + np.sin(2 * np.pi * 330 * t) * 0.4
    gate = ((t % 0.5) < 0.33).astype(float)
    rattle = band(rng.standard_normal(len(t)), 100, 900) * 0.6
    s = band(motor + rattle, 60, 1200) * gate
    return norm(s) * env(len(t), 0.01, 0.05)


def pop(f=1150):
    t = tt(0.18)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 28) + 0.5 * np.sin(2 * np.pi * f * 1.5 * t) * np.exp(-t * 40)
    return norm(s) * env(len(t), 0.002, 0.03)


def dark_ping():
    t = tt(1.2)
    s = np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 415 * t) + 0.5 * np.sin(2 * np.pi * 220 * t)
    s = np.tanh(s * 1.5) * np.exp(-t * 3)
    return norm(s) * env(len(t), 0.003, 0.2)


def sting(d=2.2):
    """Colpo basso + rumore: momenti di tensione."""
    t = tt(d)
    f = 70 * np.exp(-t * 0.8) + 32
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    hiss = band(rng.standard_normal(len(t)), 200, 3000) * np.exp(-t * 4) * 0.25
    high = (np.sin(2 * np.pi * 1870 * t) + np.sin(2 * np.pi * 1990 * t)) * 0.08 * np.exp(-t * 1.2)
    return norm(boom + hiss + high) * env(len(t), 0.004, 0.3)


def tap():
    t = tt(0.04)
    return norm(band(rng.standard_normal(len(t)), 1500, 8000)) * np.exp(-t * 120)


def creak(d):
    """Cigolio dell'anta: impulsi stick-slip filtrati in risonanza."""
    n = int(d * SR)
    s = np.zeros(n)
    pos = 0.0
    while pos < d - 0.02:
        k = pos / d
        rate = 28 + 40 * np.sin(np.pi * k) + rng.normal(0, 4)
        s[int(pos * SR)] = rng.uniform(0.6, 1.0)
        pos += 1 / max(rate, 8)
    tr = tt(0.03)
    res = (np.sin(2 * np.pi * 620 * tr) + 0.6 * np.sin(2 * np.pi * 1130 * tr) + 0.3 * np.sin(2 * np.pi * 2300 * tr)) * np.exp(-tr * 140)
    s = np.convolve(s, res)[:n]
    swell = np.sin(np.pi * np.linspace(0, 1, n)) ** 0.6
    return norm(s) * swell


def door_close():
    t = tt(0.5)
    thump = np.sin(2 * np.pi * 85 * t) * np.exp(-t * 14)
    click = np.zeros(len(t)); click[int(0.03 * SR):int(0.03 * SR) + 300] = band(rng.standard_normal(300), 2000, 7000)
    return norm(thump + click * 0.5)


def heartbeat(t0, t1, bpm0, bpm1):
    t = t0
    while t < t1:
        k = (t - t0) / (t1 - t0)
        bpm = bpm0 + (bpm1 - bpm0) * k
        for off, g in ((0, 1.0), (0.17, 0.7)):
            d = tt(0.18)
            beat = np.sin(2 * np.pi * 55 * d) * np.exp(-d * 22)
            add(t + off, beat, 0.55 * g * (0.6 + 0.4 * k))
        t += 60 / bpm


def breath(t0, t1):
    """Respiro con lo stesso ritmo del video: sin(t * 2.2)."""
    t = np.arange(int((t1 - t0) * SR)) / SR + t0
    noise = band(rng.standard_normal(len(t)), 300, 2200)
    amp = np.clip(np.sin(t * 2.2), 0, 1) ** 1.6 + 0.35 * np.clip(-np.sin(t * 2.2), 0, 1) ** 2
    s = norm(noise) * amp * env(len(t), 0.5, 0.5)
    add(t0, s, 0.22)


def whoosh(d=0.9, up=True):
    t = tt(d)
    s = band(rng.standard_normal(len(t)), 250, 2500)
    shape = np.sin(np.pi * np.linspace(0, 1, len(t))) ** 2
    return norm(s) * shape


def riser(d):
    t = tt(d)
    f = 90 + 380 * (t / d) ** 2
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + band(rng.standard_normal(len(t)), 400, 5000) * 0.4 * (t / d)
    return norm(s) * (t / d) ** 1.5


def static(d):
    t = tt(d)
    s = rng.standard_normal(len(t))
    gate = np.repeat(rng.random(int(d * 40) + 1) > 0.35, int(SR / 40) + 1)[: len(t)]
    s = np.round(s * 4) / 4 * gate
    return norm(band(s, 300, 9000))


# ---------- partiture ----------
def p1():
    add(1.2, beep(), 0.25)                       # sveglia 3:11 -> 3:12
    add(6.8, buzz(), 0.5)                        # il telefono si illumina
    add(9.6, pop(), 0.3)                         # "¿Estás despierto?"
    add(13.2, sting(), 0.6)                      # è il tuo numero
    add(18.55, tap(), 0.5); add(18.8, pop(900), 0.2)   # blocchi il numero
    add(23.0, buzz(), 0.5)                       # si illumina di nuovo
    add(25.2, pop(), 0.3)                        # "No puedes bloquearme."
    add(27.8, pop(), 0.3)                        # "No mires el armario."
    add(30.8, creak(3.7), 0.35)                  # l'anta si apre
    add(34.9, whoosh(), 0.25)                    # entra il ricordo
    add(35.4, creak(1.15), 0.25)                 # ieri sera: la chiudi
    add(36.55, door_close(), 0.5)
    add(39.6, whoosh(), 0.2)                     # esce il ricordo
    add(41.0, buzz(0.6), 0.4); add(41.2, dark_ping(), 0.45)   # "Demasiado tarde."
    heartbeat(44.0, 56.0, 68, 96)                # battito che accelera
    add(45.25, sting(2.6), 0.75)                 # si aprono gli occhi
    breath(50.0, 56.2)                           # respiro dall'armadio
    for i in range(19):                          # "Ahora te toca a ti." (19 caratteri)
        add(58.6 + i * 0.11, tap(), 0.25)
    add(61.0, riser(1.6), 0.35)
    add(62.6, static(0.7), 0.45)                 # glitch
    add(63.3, sting(3.0), 0.8)                   # schermata delle scelte



def hum(t0, t1, level):
    """Ronzio della lampadina, modulato da level(t) array."""
    t = np.arange(int((t1 - t0) * SR)) / SR + t0
    s = (np.sin(2 * np.pi * 100 * t) + 0.5 * np.sin(2 * np.pi * 200 * t) + 0.25 * np.sign(np.sin(2 * np.pi * 300 * t))
         + 0.15 * band(rng.standard_normal(len(t)), 2000, 6000))
    add(t0, norm(s) * level(t), 0.08)


def light(t):
    """Stessa funzione light(t) di el_mensaje_p2b.html (vettorizzata)."""
    t = np.asarray(t, dtype=float)
    out_ = np.ones_like(t)
    n = np.floor(t * 7)
    r = np.sin(n * 12.9898) * 43758.5453
    r = r - np.floor(r)
    th = np.where(t < 41.5, 0.35 + 0.25 * (t - 33.5) / 8, 0.88)
    fl = (r > th).astype(float)
    inside = (t >= 33.5) & (t < 49.0) & ~((t >= 41.5) & (t < 45.0))
    out_ = np.where(inside, fl, out_)
    start = (t >= 6.3) & (t < 6.65)
    out_ = np.where(start, np.where(np.floor((t - 6.3) * 20) % 2 == 1, 0.4, 1.0), out_)
    buzzing = (t > 57) & (t < 60)
    out_ = np.where(buzzing, 0.82 + 0.18 * np.sin(t * 50), out_)
    return np.where(t < 6.3, 0.0, out_)


def p2a():
    add(0.2, sting(2.0), 0.35)                               # titolo
    for i in range(19): add(6.8 + i * 0.055, tap(), 0.15)    # cancella "Ahora te toca a ti."
    for i in range(12): add(8.6 + i * 0.12, tap(), 0.22)     # scrive "¿Quién eres?"
    add(10.9, pop(700), 0.3)                                 # invio
    add(13.3, pop(), 0.3)                                    # "Soy tú."
    add(16.2, pop(), 0.3); add(16.6, sting(1.8), 0.4)        # "…encerraste en el armario."
    add(19.9, whoosh(), 0.25)                                # ricordo
    add(20.3, creak(1.2), 0.25); add(21.45, door_close(), 0.5)
    add(24.8, whoosh(), 0.2)
    heartbeat(25.0, 61.5, 60, 104)
    add(30.3, creak(4.6), 0.45)                              # l'anta si spalanca
    add(36.1, sting(2.6), 0.7)                               # la mano
    add(49.2, buzz(0.6), 0.4); add(49.4, dark_ping(), 0.45)  # "Un paso más."
    add(52.6, dark_ping(), 0.45)                             # "Te toca."
    add(60.0, riser(1.6), 0.35)
    add(61.6, static(0.7), 0.45)
    add(62.3, sting(3.0), 0.8)                               # scelte


def p2b():
    add(0.2, sting(2.0), 0.35)                               # titolo
    heartbeat(3.0, 6.3, 92, 100)
    add(6.3, tap(), 0.8); add(6.3, door_close() * 0.3, 0.4)  # clic dell'interruttore
    hum(6.3, 62.0, light)                                    # lampadina accesa / sfarfallio
    hum(57.0, 60.0, lambda t: 2.5 * (0.6 + 0.4 * np.sin(t * 50)) * np.clip((t - 57) * 2, 0, 1))  # "zumba"
    add(21.4, buzz(0.6), 0.4); add(21.6, pop(), 0.3)         # "Gracias."
    add(24.6, pop(), 0.3)                                    # "Ahora sé dónde está el interruptor."
    tt_ = np.arange(33.5, 49.0, 1 / 70)                      # clic a ogni cambio di luce
    lv = light(tt_)
    first_dark = None
    for k in range(1, len(tt_)):
        if lv[k] != lv[k - 1]:
            add(tt_[k], tap(), 0.25)
            if lv[k] == 0 and first_dark is None:
                first_dark = tt_[k]
    if first_dark: add(first_dark, sting(2.0), 0.55)         # primi occhi nel buio
    heartbeat(33.5, 49.0, 80, 124)
    add(45.0, sting(2.6), 0.75)                              # a due passi dal letto
    add(49.8, buzz(0.6), 0.4); add(50.0, dark_ping(), 0.45)  # "No puedes tener la luz…"
    add(60.4, dark_ping(), 0.45)                             # "Te toca."
    add(60.5, riser(1.5), 0.35)
    add(62.0, static(0.8), 0.45)
    add(62.8, sting(3.0), 0.8)                               # scelte


def t3d():
    add(1.4, buzz(), 0.5)                                    # il telefono si illumina
    add(3.3, pop(500), 0.15)                                 # apre gli occhi
    heartbeat(6.0, 10.2, 70, 100)
    add(6.3, whoosh(0.6), 0.15)                              # si siede
    add(7.0, creak(1.6), 0.45)                               # l'anta si apre
    add(8.9, sting(1.6), 0.75)                               # occhi rossi


{'p1': p1, 'p2a': p2a, 'p2b': p2b, 't3d': t3d}[PART]()

mix = np.tanh(out[: int(SR * DUR)] * 0.9)
pcm = (mix * 0.89 * 32767).astype(np.int16)
with wave.open(sys.argv[1] if len(sys.argv) > 1 else 'sfx.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print('ok')
