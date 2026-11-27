"""Records title + World-1 music from the emulator into build/audio/*.wav."""
import os, wave, numpy as np
from pyboy import PyBoy
from gbtest import BUILD, SYM
OUT = os.path.join(BUILD, 'audio'); os.makedirs(OUT, exist_ok=True)

def record(pb, frames):
    chunks = []
    for _ in range(frames):
        pb.tick(); chunks.append(pb.sound.ndarray.copy())
    return np.concatenate(chunks)

def save(name, data, rate):
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(1 if data.dtype == np.int8 else 2); w.setframerate(rate)
        d = data.astype(np.int16) * 256 if data.dtype == np.int8 else data
        if data.dtype == np.int8: w.setsampwidth(2)
        w.writeframes(d.astype(np.int16).tobytes())
    a = data.astype(np.float32)
    print('%-10s %5.1fs  rms %.1f  peak %d  silent %.0f%%' % (name, len(data) / rate, np.sqrt((a ** 2).mean()),
          np.abs(a).max(), 100 * (np.abs(a).max(axis=1) < 2).mean()))

pb = PyBoy(os.path.join(BUILD, 'game.gb'), window='null', sound_emulated=True)
rate = pb.sound.sample_rate
save('title', record(pb, 60 * 12), rate)
pb.button_press('start'); [pb.tick() for _ in range(5)]; pb.button_release('start')
[pb.tick() for _ in range(140)]
pb.button_press('right')
save('w1_level', record(pb, 60 * 16), rate)
pb.stop(save=False)
