"""Voce narrante generata in locale con Kokoro (open source, nessun servizio a pagamento).

Uso: python3 voce.py p1 voz_p1.wav
Modello: cartella in TTS_DIR (default /home/user/tts) con kokoro-v1.0.onnx e voices-v1.0.bin
(scaricabili dalle release GitHub di thewh1teagle/kokoro-onnx, "model-files-v1.0").

Ogni battuta va nel suo spazio (stessi orari dei sottotitoli nel video).
'n' = narratore, 'e' = l'entità: la stessa voce, più grave e con eco (è una copia di te).
Le "emozioni" si rendono con velocità, pause e volume.
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

TTS_DIR = os.environ.get('TTS_DIR', '/home/user/tts')
VOICE = os.environ.get('VOZ', 'em_alex')
SR = 44100

# (inizio, fine, [(tipo, testo, velocità, volume)])
P1 = [
    (0.3, 3.5,   [('n', 'Son las tres y doce de la madrugada.', 0.88, 0.9)]),                # calma, voce bassa
    (3.5, 6.4,   [('n', 'Vives solo. A estas horas… nadie te escribe.', 0.9, 0.9)]),          # un po' triste
    (6.4, 8.5,   [('n', 'Y aun así… el móvil se ilumina.', 0.95, 1.0)]),                      # sorpresa contenuta
    (8.5, 12.4,  [('n', 'Un mensaje:', 0.95, 0.9), ('e', '¿Estás despierto?', 0.85, 0.8)]),  # sussurro
    (12.4, 16.0, [('n', 'El remitente… es tu propio número.', 0.85, 1.0)]),                   # confusione -> paura
    (16.0, 18.4, [('n', 'Piensas que es una broma. Tiene que ser una broma.', 1.12, 1.0)]),   # risata nervosa
    (18.4, 21.0, [('n', 'Bloqueas el número. Dejas el móvil.', 1.08, 1.0)]),                  # deciso, veloce
    (21.0, 24.0, [('n', 'Diez segundos de silencio…', 0.82, 0.85), ('n', 'y se ilumina otra vez.', 1.05, 1.1)]),
    (24.0, 27.3, [('e', 'No puedes bloquearme.', 0.8, 1.0)]),                                # voce fredda
    (27.3, 30.0, [('n', 'Y justo después:', 1.0, 0.95), ('e', 'No mires el armario.', 0.82, 1.0)]),
    (30.0, 32.5, [('n', 'Y claro… miras.', 0.85, 0.9)]),                                     # rassegnato
    (32.5, 35.0, [('n', 'La puerta está entreabierta.', 0.9, 1.0)]),                          # paura crescente
    (35.0, 37.6, [('n', 'Anoche la cerraste.', 0.92, 1.0)]),
    (37.6, 40.0, [('n', 'Siempre la cierras. Estás seguro… ¿verdad?', 1.05, 0.95)]),         # dubbio
    (40.0, 44.0, [('n', 'El móvil vibra:', 1.05, 1.1), ('e', 'Demasiado tarde.', 0.78, 1.0)]),
    (44.0, 50.0, [('n', 'En la oscuridad del armario… se abren dos ojos rojos.', 0.82, 0.85)]),  # terrore
    (50.0, 53.0, [('n', 'Oyes una respiración. Viene de ahí dentro.', 0.88, 0.8)]),           # trattenendo il fiato
    (53.0, 56.0, [('n', 'Y tiene… tu mismo ritmo.', 0.8, 0.8)]),                             # panico in silenzio
    (56.0, 58.5, [('n', 'Entonces el móvil empieza a escribir solo…', 1.0, 0.9)]),          # voce tremante
    (58.5, 62.5, [('e', 'Ahora… te toca… a ti.', 0.7, 1.0)]),                                # fredda, lentissima
]
PARTS = {'p1': (P1, 69.0)}


def ffmpeg_filter(x, sr, filt):
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, 'a.wav'), os.path.join(d, 'b.wav')
        sf.write(a, x, sr)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', a, '-af', filt, '-ar', str(SR), '-ac', '1', b], check=True)
        y, _ = sf.read(b)
    return y


def main():
    part, out = sys.argv[1], sys.argv[2]
    lines, dur = PARTS[part]
    k = Kokoro(os.path.join(TTS_DIR, 'kokoro-v1.0.onnx'), os.path.join(TTS_DIR, 'voices-v1.0.bin'))
    # 1) genera ogni battuta
    segs_audio = []
    for t0, t1, segs in lines:
        pieces = []
        for kind, text, speed, vol in segs:
            s, sr = k.create(text, voice=VOICE, speed=speed, lang='es')
            if kind == 'e':
                # stessa voce, 3 semitoni più grave, eco cupa
                filt = 'asetrate=%d,atempo=%.4f,aresample=%d,lowpass=f=5000,aecho=0.8:0.6:60|140:0.35|0.2' % (sr * 0.84, 1 / 0.84 * 0.97, SR)
            else:
                filt = 'aresample=%d' % SR
            pieces += [ffmpeg_filter(s, sr, filt) * vol, np.zeros(int(0.18 * SR))]
        segs_audio.append(np.concatenate(pieces[:-1]))
    # 2) il video si adatta alla voce: ogni spazio dura almeno quanto la sua battuta (+ respiro)
    knots = [(0.0, 0.0), (lines[0][0], lines[0][0])]
    starts, new_t = [], lines[0][0]
    for (t0, t1, _), a in zip(lines, segs_audio):
        starts.append(new_t)
        new_t += max(t1 - t0, len(a) / SR + 0.35)
        knots.append((round(new_t, 3), t1))
    total = new_t + (dur - lines[-1][1])
    knots.append((round(total, 3), dur))
    track = np.zeros(int(SR * total) + SR)
    for st, a in zip(starts, segs_audio):
        i = int(st * SR); track[i:i + len(a)] += a
    track = track[: int(SR * total)]
    track = track / max(1e-6, np.max(np.abs(track))) * 0.9
    sf.write(out, track, SR, subtype='PCM_16')
    # mappa dei tempi (nuovo -> originale) per il video e per gli effetti
    base = os.path.splitext(out)[0]
    with open(base + '_warp.js', 'w') as f:
        f.write('window.WARP = ' + json.dumps({'knots': knots, 'duration': round(total, 3)}) + ';\n')
    with open(base + '_warp.json', 'w') as f:
        json.dump({'knots': knots, 'duration': round(total, 3)}, f)
    print(f'ok -> {out}  durata {total:.1f}s (prima {dur:.1f}s)')


if __name__ == '__main__':
    main()
