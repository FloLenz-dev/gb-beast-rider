"""Original BEAST RIDER compositions -> src/music_data.c/.h
Notation: <Note><Octave>/<16ths>, r/<16ths> rest, '|' bar line (checked = 16).
Drums: K kick, S snare, H hat, O open hat (pattern repeats to song length).
Channels: lead (CH2), bass (CH3 wave), harmony (CH1), drums (CH4)."""
import os


def write_if_changed(path, text):
    """Only touch the file if its content differs (keeps make-style timestamps)."""
    try:
        if open(path).read() == text: return
    except OSError: pass
    open(path, 'w').write(text)
ROOT = os.path.join(os.path.dirname(__file__), '..')
NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
DRUM = {'K': 1, 'S': 2, 'H': 3, 'O': 4, 'r': 0}


def nidx(tok):
    o = int(tok[-1]); n = NAMES.index(tok[:-1])
    return (o - 2) * 12 + n + 1


def freq(i):
    hz = 65.406 * 2 ** ((i - 1) / 12)
    return max(0, min(2047, round(2048 - 131072 / hz)))


def parse(s, name, drums=False):
    out = []; bar = 0; total = 0
    for tok in s.replace('\n', ' ').split():
        if tok == '|':
            assert bar in (0, 16), '%s: bar length %d (at %d)' % (name, bar, total); bar = 0; continue
        n, d = tok.split('/'); d = int(d)
        if drums: out += [DRUM[n], d]
        else: out += [0 if n == 'r' else nidx(n), d]
        bar += d; total += d
    return out, total


def repeat_to(seq, total, length):
    out = []; t = 0
    while t < length:
        for i in range(0, len(seq), 2):
            if t >= length: break
            d = min(seq[i + 1], length - t)
            out += [seq[i], d]; t += d
    return out


def stabs(chords):
    """Off-beat chord stabs: one (t1, t2) pair per half bar."""
    return ' '.join('r/2 %s/2 r/2 %s/2' % c for c in chords)


def auto_harm(bass, shift=19):
    """Plucked harmony = bass transposed up (octave + fifth)."""
    out = []
    for i in range(0, len(bass), 2):
        n = bass[i]; out += [n + shift if n else 0, bass[i + 1]]
    return out


SONGS = []
# instrument: (lead_duty, lead_env, harm_duty, harm_env, bass_vol, lead_cut, bass_cut)
PLUCK = (0x80, 0xB3, 0x40, 0x72, 0x20, 2, 3)
SOFT = (0x40, 0x96, 0x00, 0x53, 0x40, 1, 1)
HARD = (0xC0, 0xC2, 0x80, 0x81, 0x20, 2, 2)


def song(name, tempo, lead, bass, harm=None, drums=None, inst=PLUCK, loop=True, autoharm=False):
    SONGS.append((name, tempo, lead, bass, harm, drums, inst, loop, autoharm))


# ---- World 1: Gruenwald - bright, bouncy (C major)
W1_CHORDS = [('E4', 'G4'), ('E4', 'G4'), ('F4', 'A4'), ('G4', 'B4'), ('E4', 'G4'), ('E4', 'G4'),
             ('F4', 'A4'), ('G4', 'B4'), ('A4', 'C5'), ('G4', 'C5'), ('F4', 'A4'), ('G4', 'B4'),
             ('F4', 'A4'), ('G4', 'B4'), ('E4', 'G4'), ('E4', 'G4')]
song('w1', 6, """
E5/2 G5/2 C6/2 G5/2 A5/4 G5/2 E5/2 | F5/2 A5/2 G5/2 E5/2 D5/4 r/2 G4/2 |
E5/2 G5/2 C6/2 G5/2 A5/2 B5/2 C6/4 | B5/2 G5/2 A5/2 F5/2 G5/6 r/2 |
A5/2 A5/1 A5/1 G5/2 F5/2 E5/4 C5/4 | D5/2 E5/2 F5/2 A5/2 G5/6 r/2 |
C6/2 B5/2 A5/2 G5/2 F5/2 E5/2 D5/2 E5/2 | C5/4 G4/2 C5/2 r/8 |""", """
C3/2 r/2 G3/2 r/2 E3/2 r/2 G3/2 r/2 | F3/2 r/2 C4/2 r/2 G3/2 r/2 B2/2 r/2 |
C3/2 r/2 G3/2 r/2 E3/2 r/2 G3/2 r/2 | F3/2 r/2 D3/2 r/2 G3/2 r/2 G2/2 r/2 |
A2/2 r/2 E3/2 r/2 C3/2 r/2 G3/2 r/2 | D3/2 r/2 A3/2 r/2 G3/2 r/2 B2/2 r/2 |
F3/2 r/2 G3/2 r/2 E3/2 r/2 A3/2 r/2 | C3/2 r/2 G2/2 r/2 C3/4 r/4 |""",
     harm=stabs(W1_CHORDS), drums="K/2 H/2 S/2 H/2 K/2 K/2 S/2 H/2")

# ---- World 2: Kristallhoehlen - mysterious (A minor, arpeggios)
song('w2', 8, """
A4/2 C5/2 E5/2 A5/2 G5/4 E5/4 | F5/2 E5/2 D5/2 C5/2 B4/8 |
A4/2 C5/2 E5/2 A5/2 B5/4 C6/4 | B5/2 G5/2 E5/2 D5/2 E5/8 |
F5/4 A5/4 G5/4 E5/4 | D5/2 F5/2 E5/2 C5/2 B4/8 |
C5/2 E5/2 A5/2 C6/2 B5/4 G#5/4 | A5/12 r/4 |""", """
A2/8 E3/8 | D3/8 E3/8 | A2/8 C3/8 | G2/8 E3/8 |
F2/8 C3/8 | D3/8 E3/8 | A2/8 E3/8 | A2/12 r/4 |""",
     drums="K/4 r/4 H/4 r/2 H/2", inst=SOFT, autoharm=True)

# ---- World 3: Feuerberge - driving (D minor)
song('w3', 6, """
D5/2 D5/2 F5/2 D5/2 G5/2 F5/2 E5/2 C5/2 | D5/2 D5/2 A5/2 D5/2 C6/2 A5/2 G5/4 |
D5/2 D5/2 F5/2 D5/2 G5/2 A5/2 A#5/2 A5/2 | G5/2 F5/2 E5/2 C5/2 D5/8 |
A#5/4 A5/4 G5/4 F5/4 | E5/2 F5/2 G5/2 E5/2 A5/8 |
D6/2 C6/2 A#5/2 A5/2 G5/2 F5/2 E5/2 C5/2 | D5/8 r/2 A4/2 D5/4 |""", """
D3/2 D3/2 D4/2 D3/2 D3/2 D3/2 C4/2 C3/2 | D3/2 D3/2 D4/2 D3/2 A#2/2 A#2/2 C3/2 C3/2 |
D3/2 D3/2 D4/2 D3/2 D3/2 D3/2 C4/2 C3/2 | A#2/2 A#2/2 C3/2 C3/2 D3/4 D3/4 |
A#2/4 A#3/4 G2/4 G3/4 | C3/4 C4/4 A2/4 A3/4 |
A#2/4 F3/4 C3/4 G3/4 | D3/4 A2/4 D3/8 |""",
     drums="K/2 H/2 S/2 H/2 K/2 H/2 S/2 K/2", inst=HARD, autoharm=True)

# ---- World 4: Schattenburg - dark, slow (E minor)
song('w4', 9, """
E5/4 G5/4 F#5/4 D#5/4 | E5/4 B4/4 C5/6 r/2 |
A4/4 C5/4 B4/4 G4/4 | F#4/4 D#5/4 E5/6 r/2 |
G5/4 B5/4 A5/4 F#5/4 | G5/4 E5/4 C5/6 r/2 |
D5/4 C5/4 B4/4 A4/4 | B4/12 r/4 |""", """
E2/8 B2/8 | C3/8 A2/8 | A2/8 E2/8 | B2/8 E2/8 |
E3/8 B2/8 | C3/8 G2/8 | D3/8 A2/8 | B2/8 B2/8 |""",
     drums="K/8 S/8", inst=SOFT, autoharm=True)

# ---- Boss - urgent
song('boss', 5, """
E5/1 r/1 E5/1 r/1 G5/2 E5/2 A#5/2 A5/2 G5/2 E5/2 | E5/1 r/1 E5/1 r/1 G5/2 E5/2 D5/4 D#5/4 |
E5/1 r/1 E5/1 r/1 G5/2 E5/2 A#5/2 A5/2 B5/2 C6/2 | B5/2 A#5/2 A5/2 G5/2 E5/8 |""", """
E2/2 E3/2 E2/2 E3/2 E2/2 E3/2 E2/2 E3/2 | C3/2 C4/2 C3/2 C4/2 D3/2 D4/2 D#3/2 D#4/2 |
E2/2 E3/2 E2/2 E3/2 E2/2 E3/2 E2/2 E3/2 | F2/2 F3/2 F#2/2 F#3/2 B2/2 B3/2 B2/4 |""",
     drums="K/2 H/2 S/2 H/2 K/1 K/1 H/2 S/2 S/2", inst=HARD, autoharm=True)

# ---- Title - heroic fanfare (G major)
song('title', 7, """
G4/2 B4/2 D5/2 G5/4 r/2 F#5/2 E5/2 | D5/4 B4/2 G4/2 A4/8 |
C5/2 E5/2 G5/2 C6/4 r/2 B5/2 A5/2 | G5/4 F#5/2 A5/2 G5/8 |
E5/4 F#5/4 G5/4 A5/4 | B5/4 A5/2 G5/2 F#5/8 |
G5/2 F#5/2 E5/2 D5/2 C5/2 B4/2 A4/2 F#4/2 | G4/12 r/4 |""", """
G2/4 D3/4 G2/4 D3/4 | G2/4 D3/4 D3/4 F#3/4 |
C3/4 G3/4 C3/4 G3/4 | D3/4 A3/4 G2/8 |
C3/4 G3/4 C3/4 G3/4 | G2/4 D3/4 D3/8 |
C3/4 A2/4 D3/4 D2/4 | G2/12 r/4 |""",
     harm="""B4/4 D5/4 B4/4 D5/4 | B4/4 D5/4 F#4/4 A4/4 | E4/4 G4/4 E4/4 G4/4 | F#4/4 A4/4 B4/8 |
G4/4 C5/4 G4/4 C5/4 | D5/4 B4/4 A4/8 | E4/4 C5/4 F#4/4 A4/4 | B4/12 r/4 |""",
     drums="K/4 H/4 S/4 H/2 K/2", inst=SOFT)

# ---- Victory - jingle (no loop)
song('victory', 6, """
C5/2 E5/2 G5/2 C6/4 G5/2 C6/4 | A#5/2 D6/2 F6/2 A#5/2 C6/8 | r/16 |""", """
C3/4 G3/4 C3/4 G3/4 | A#2/4 F3/4 C3/8 | r/16 |""",
     harm="E4/4 G4/4 E4/4 G4/4 | F4/4 D5/4 E5/8 | r/16 |", drums="K/4 S/4 K/2 K/2 S/4", loop=False)

# ---- Game over
song('gameover', 10, """
G4/4 F#4/4 F4/4 E4/4 | D#4/4 D4/4 C4/8 |""", """
C3/8 B2/8 | A#2/8 C2/8 |""", inst=SOFT, loop=False)

# ---- 1-2 Baumkronen - airy, swinging treetop waltz-feel (G major, 3+3+2 groove, rolling arpeggios)
LEAFY = (0x40, 0xC3, 0x80, 0x62, 0x20, 1, 2)


def arps(chords):
    """rolling harmony: one 3-note chord per half bar (low-mid-high-mid in 8ths)"""
    return ' '.join('%s/2 %s/2 %s/2 %s/2' % (a, b, c, b) for a, b, c in chords)


song('w1_trees', 7, """
G5/3 B5/3 D6/2 B5/3 G5/3 A5/2 | B5/3 A5/3 G5/2 E5/6 r/2 |
C6/3 B5/3 A5/2 G5/3 E5/3 D5/2 | E5/3 F#5/3 G5/2 A5/8 |
G5/3 B5/3 D6/2 E6/3 D6/3 B5/2 | C6/3 B5/3 A5/2 G5/4 E5/4 |
D5/2 G5/2 B5/2 D6/2 C6/2 A5/2 F#5/2 A5/2 | G5/12 r/4 |""", """
G2/3 D3/3 G3/2 G2/3 D3/3 G3/2 | E2/3 B2/3 E3/2 E2/3 B2/3 E3/2 |
C3/3 G3/3 C4/2 C3/3 G3/3 C4/2 | D3/3 A3/3 D4/2 D3/3 A3/3 F#3/2 |
G2/3 D3/3 G3/2 G2/3 D3/3 G3/2 | C3/3 G3/3 C4/2 E2/3 B2/3 E3/2 |
D3/3 A3/3 D4/2 D3/3 A3/3 D4/2 | G2/3 D3/3 G3/2 G2/8 |""",
     harm=arps([('G4', 'B4', 'D5'), ('G4', 'B4', 'D5'), ('E4', 'G4', 'B4'), ('E4', 'G4', 'B4'),
                ('E4', 'G4', 'C5'), ('E4', 'G4', 'C5'), ('D4', 'F#4', 'A4'), ('D4', 'F#4', 'A4'),
                ('G4', 'B4', 'D5'), ('G4', 'B4', 'D5'), ('E4', 'G4', 'C5'), ('E4', 'G4', 'B4'),
                ('D4', 'F#4', 'A4'), ('D4', 'F#4', 'C5'), ('G4', 'B4', 'D5'), ('G4', 'B4', 'D5')]),
     drums="K/3 H/3 H/2 S/3 H/3 H/2", inst=LEAFY)

# ---- 1-3 Wolfswiese - moonlit gallop (A minor, galloping bass, long pad counter-line)
NIGHT = (0x80, 0xA5, 0x40, 0x67, 0x20, 2, 1)
song('w1_night', 5, """
A5/4 E5/2 A5/2 C6/4 B5/2 A5/2 | G5/2 A5/2 E5/4 D5/2 E5/2 C5/4 |
A5/4 E5/2 A5/2 C6/4 D6/2 E6/2 | D6/2 C6/2 B5/2 G5/2 A5/8 |
F5/4 A5/4 C6/4 A5/4 | G5/4 B5/4 D6/4 B5/4 |
E6/2 D6/2 C6/2 B5/2 A5/2 G#5/2 B5/4 | A5/12 r/4 |""", """
A2/1 A2/1 A3/2 A2/1 A2/1 A3/2 A2/1 A2/1 A3/2 A2/1 A2/1 E3/2 |
G2/1 G2/1 G3/2 G2/1 G2/1 G3/2 C3/1 C3/1 C4/2 C3/1 C3/1 C4/2 |
A2/1 A2/1 A3/2 A2/1 A2/1 A3/2 A2/1 A2/1 A3/2 A2/1 A2/1 E3/2 |
D3/1 D3/1 D4/2 D3/1 D3/1 D4/2 E2/1 E2/1 E3/2 E2/1 E2/1 E3/2 |
F2/1 F2/1 F3/2 F2/1 F2/1 F3/2 F2/1 F2/1 F3/2 F2/1 F2/1 C3/2 |
G2/1 G2/1 G3/2 G2/1 G2/1 G3/2 G2/1 G2/1 G3/2 G2/1 G2/1 D3/2 |
A2/1 A2/1 A3/2 A2/1 A2/1 A3/2 E2/1 E2/1 E3/2 E2/1 E2/1 G#2/2 |
A2/1 A2/1 A3/2 A2/1 A2/1 A3/2 A2/4 r/4 |""",
     harm="""E4/8 C5/8 | D4/8 E4/8 | E4/8 C5/8 | F4/8 E4/8 |
A4/8 C5/8 | B4/8 D5/8 | C5/8 B4/8 | C5/12 r/4 |""",
     drums="K/2 H/1 H/1 S/2 H/1 H/1 K/2 H/1 H/1 S/2 O/2", inst=NIGHT)


# ---- 2-2 Tiefschlucht - soaring flight over the abyss (E dorian, open fifths, long pad)
AIRY = (0x80, 0xB4, 0x00, 0x67, 0x30, 1, 1)
song('w2_gorge', 6, """
E5/4 B5/4 A5/2 G5/2 F#5/4 | G5/2 A5/2 B5/8 r/4 |
E5/4 B5/4 C#6/2 D6/2 E6/4 | D6/2 B5/2 A5/4 B5/8 |
C6/4 B5/4 A5/4 G5/4 | A5/2 G5/2 F#5/4 D5/8 |
E5/2 G5/2 B5/2 E6/2 D6/4 B5/4 | E6/12 r/4 |""", """
E2/2 B2/2 E3/2 B2/2 E2/2 B2/2 E3/2 B2/2 | A2/2 E3/2 A3/2 E3/2 A2/2 E3/2 A3/2 E3/2 |
E2/2 B2/2 E3/2 B2/2 E2/2 B2/2 E3/2 B2/2 | D2/2 A2/2 D3/2 A2/2 D2/2 A2/2 D3/2 A2/2 |
C3/2 G3/2 C4/2 G3/2 C3/2 G3/2 C4/2 G3/2 | D3/2 A3/2 D4/2 A3/2 D3/2 A3/2 D4/2 A3/2 |
E2/2 B2/2 E3/2 B2/2 E2/2 B2/2 E3/2 B2/2 | E2/2 B2/2 E3/2 B2/2 E2/8 |""",
     harm="""G4/16 | A4/8 C#5/8 | G4/16 | F#4/16 |
E4/8 G4/8 | F#4/8 A4/8 | G4/8 B4/8 | G4/12 r/4 |""",
     drums="K/4 H/2 H/2 S/4 H/4", inst=AIRY)

# ---- 2-3 Alte Mine - pickaxe rhythm (D minor, knocking ostinato, clank on the snare)
MINE = (0x40, 0xB2, 0x80, 0x72, 0x20, 2, 2)
song('w2_mine', 7, """
D5/2 r/2 D5/2 F5/2 E5/4 C5/4 | D5/2 r/2 D5/2 A5/2 G5/8 |
F5/2 r/2 F5/2 A5/2 G5/4 E5/4 | F5/2 E5/2 D5/2 C#5/2 D5/8 |
A#5/4 A5/4 G5/4 F5/4 | G5/2 F5/2 E5/2 C5/2 D5/8 |
D6/4 A5/4 F5/4 D5/4 | E5/2 C#5/2 A4/4 D5/8 |""", """
D3/2 D3/2 A2/2 D3/2 D3/2 D3/2 A2/2 D3/2 | D3/2 D3/2 A2/2 D3/2 D3/2 D3/2 A2/2 D3/2 |
F2/2 F2/2 C3/2 F2/2 F2/2 F2/2 C3/2 F2/2 | A2/2 A2/2 E3/2 A2/2 D3/2 D3/2 A2/2 D3/2 |
A#2/2 A#2/2 F3/2 A#2/2 F2/2 F2/2 C3/2 F2/2 | C3/2 C3/2 G3/2 C3/2 D3/2 D3/2 A2/2 D3/2 |
D3/2 D3/2 A2/2 D3/2 F2/2 F2/2 C3/2 F2/2 | A2/2 A2/2 E3/2 A2/2 D3/8 |""",
     drums="K/2 H/2 S/2 H/2 K/2 K/2 S/2 H/2", inst=MINE, autoharm=True)

# ---- World 3 Tiefe Hoehlen - slow, eerie, dripping (C minor / phrygian touches, long bass)
DEEP = (0x40, 0x94, 0x00, 0x53, 0x40, 1, 1)
song('w3_deep', 8, """
C5/6 D#5/2 G5/8 | G#5/4 G5/4 D#5/4 D5/4 |
C5/6 D#5/2 G5/4 C6/4 | B5/4 G#5/4 G5/8 |
F5/6 G#5/2 C6/8 | C#6/4 C6/4 G#5/4 G5/4 |
F5/4 D#5/4 D5/4 B4/4 | C5/12 r/4 |""", """
C3/8 G2/8 | G#2/8 G2/8 | C3/8 D#3/8 | G2/16 |
F2/8 C3/8 | C#3/8 G#2/8 | F2/8 G2/8 | C3/12 r/4 |""",
     drums="K/8 r/4 H/2 H/2", inst=DEEP, autoharm=True)

# 3-2 SCHWARZER SEE: same key and sound as w3_deep, but rippling arpeggios like waves on dark water
song('w3_lake', 9, """
C5/2 G5/2 D#5/2 G5/2 C6/4 G5/4 | G#5/2 D#5/2 C5/2 D#5/2 G5/8 |
F5/2 C6/2 G#5/2 C6/2 D#6/4 C6/4 | B5/2 G5/2 D5/2 G5/2 B5/8 |
C6/4 A#5/4 G#5/4 G5/4 | F5/2 G#5/2 C6/2 G#5/2 G5/8 |
D#5/4 D5/4 C5/4 B4/4 | C5/12 r/4 |""", """
C3/16 | G#2/16 | F2/16 | G2/16 |
G#2/8 A#2/8 | F2/8 G2/8 | G#2/8 G2/8 | C3/12 r/4 |""",
     drums="r/8 H/2 r/4 H/2", inst=DEEP, autoharm=True)

# 3-3 ABGRUND: same family, lower and more driving - the descent into the depths
song('w3_abyss', 7, """
G4/4 G#4/4 G4/4 F4/4 | D#4/2 F4/2 G4/4 C5/8 |
C5/4 C#5/4 C5/4 A#4/4 | G#4/2 A#4/2 C5/4 G4/8 |
D#5/6 D5/2 C5/8 | C#5/6 C5/2 A#4/8 |
G#4/4 G4/4 F4/4 D4/4 | C4/12 r/4 |""", """
C3/4 G2/4 C3/4 G2/4 | C3/4 G2/4 D#3/4 G2/4 | F2/4 C3/4 F2/4 C3/4 | G#2/4 D#3/4 G2/4 D3/4 |
G#2/4 D#3/4 G#2/4 D#3/4 | A#2/4 F3/4 A#2/4 F3/4 | F2/4 C3/4 G2/4 D3/4 | C3/12 r/4 |""",
     drums="K/4 H/2 H/2 S/4 H/2 K/2", inst=DEEP, autoharm=True)

# ---- 4-1 GLUTSCHLOT - shoot'em-up in the volcano: pumping octave bass, E phrygian.
# Note density kept like world 1 (8ths): every note event costs CPU in the sound driver (lag test!)
VENT = (0x80, 0xC2, 0x00, 0x74, 0x20, 1, 2)
song('w4_vent', 6, """
E5/2 E5/2 B5/2 E5/2 C6/2 B5/2 G5/2 F5/2 | E5/2 E5/2 B5/2 E5/2 D6/2 C6/2 B5/4 |
E5/2 E5/2 B5/2 E5/2 C6/2 B5/2 G5/2 A5/2 | B5/2 A5/2 G5/2 F5/2 E5/8 |
C6/4 B5/2 A5/2 G5/4 A5/2 B5/2 | C6/2 D6/2 E6/4 D6/2 C6/2 B5/4 |
A5/2 B5/2 C6/2 A5/2 F5/2 G5/2 A5/2 F5/2 | E5/2 F5/2 G5/2 F5/2 E5/4 r/4 |""", """
E2/2 E3/2 E2/2 E3/2 E2/2 E3/2 E2/2 E3/2 | E2/2 E3/2 E2/2 E3/2 F2/2 F3/2 F2/2 F3/2 |
E2/2 E3/2 E2/2 E3/2 E2/2 E3/2 E2/2 E3/2 | D2/2 D3/2 D2/2 D3/2 E2/2 E3/2 E2/2 E3/2 |
C3/2 C4/2 C3/2 C4/2 G2/2 G3/2 G2/2 G3/2 | A2/2 A3/2 A2/2 A3/2 E2/2 E3/2 E2/2 E3/2 |
F2/2 F3/2 F2/2 F3/2 D2/2 D3/2 D2/2 D3/2 | E2/2 E3/2 E2/2 E3/2 E2/4 B2/4 |""",
     harm="""B4/8 B4/8 | B4/8 C5/8 | B4/8 B4/8 | A4/8 B4/8 |
C5/8 B4/8 | C5/8 B4/8 | C5/8 A4/8 | B4/8 G4/8 |""",
     drums="K/2 H/2 S/2 H/2 K/2 K/2 S/2 H/2", inst=VENT)

# ---- 4-2 ADLERHORST - majestic flight over the volcano: D mixolydian, wing-beat gallop (3+3+2)
EYRIE = (0x80, 0xB5, 0x40, 0x67, 0x20, 1, 1)
song('w4_eyrie', 7, """
D5/4 A5/4 G5/2 F#5/2 E5/4 | F#5/2 G5/2 A5/8 r/4 |
D5/4 A5/4 B5/2 C6/2 D6/4 | C6/2 A5/2 G5/4 A5/8 |
G5/4 B5/4 D6/4 B5/4 | C6/4 A5/2 F#5/2 E5/8 |
D6/2 C6/2 A5/2 G5/2 F#5/2 E5/2 D5/2 E5/2 | D5/12 r/4 |""", """
D2/3 A2/3 D3/2 D2/3 A2/3 D3/2 | D2/3 A2/3 D3/2 D2/3 A2/3 D3/2 |
D2/3 A2/3 D3/2 G2/3 D3/3 G3/2 | C3/3 G3/3 C4/2 D3/3 A3/3 D4/2 |
G2/3 D3/3 G3/2 G2/3 D3/3 G3/2 | C3/3 G3/3 C4/2 A2/3 E3/3 A3/2 |
D3/3 A3/3 D4/2 C3/3 G3/3 C4/2 | D2/3 A2/3 D3/2 D2/8 |""",
     harm="""F#4/16 | A4/16 | F#4/8 G4/8 | G4/8 F#4/8 |
B4/16 | G4/8 E4/8 | F#4/8 E4/8 | F#4/12 r/4 |""",
     drums="K/3 H/3 S/2 K/3 H/3 S/2", inst=EYRIE)

# ---- 4-3 LAVASEE - night over the lava lake: slow shuffle blues (A minor, blue note D#),
# walking bass in quarters, off-beat stabs. Density <= 8ths (sound driver cost, see 4-1)
LAKE = (0x40, 0xB4, 0x80, 0x52, 0x20, 2, 2)
song('w4_lake', 7, """
A4/3 C5/1 E5/3 A5/1 G5/4 E5/4 | D5/3 E5/1 G5/3 E5/1 D5/2 C5/2 A4/4 |
A4/3 C5/1 E5/3 A5/1 C6/4 B5/2 A5/2 | G5/3 E5/1 D5/3 E5/1 A5/8 |
D6/4 C6/3 A5/1 G5/4 E5/4 | G5/3 A5/1 G5/3 E5/1 D5/4 C5/4 |
A4/3 C5/1 D5/3 D#5/1 E5/4 G5/4 | A5/12 r/4 |""", """
A2/4 C3/4 E3/4 G3/4 | D3/4 F3/4 A3/4 F3/4 | A2/4 C3/4 E3/4 G3/4 | E2/4 G#2/4 B2/4 E3/4 |
D3/4 F3/4 A3/4 C4/4 | G2/4 B2/4 D3/4 G3/4 | A2/4 C3/4 D3/4 D#3/4 | E3/4 E2/4 A2/8 |""",
     harm=stabs([('A4', 'C5'), ('A4', 'E5'), ('A4', 'D5'), ('F4', 'D5'), ('A4', 'C5'), ('A4', 'E5'),
                 ('G#4', 'D5'), ('G#4', 'B4'), ('A4', 'D5'), ('F4', 'C5'), ('G4', 'D5'), ('G4', 'B4'),
                 ('A4', 'C5'), ('A4', 'D#5'), ('G#4', 'D5'), ('A4', 'C5')]),
     drums="K/3 H/1 S/3 H/1 K/3 K/1 S/3 H/1", inst=LAKE)

h = ['#ifndef MUSIC_DATA_H\n#define MUSIC_DATA_H\n#include <stdint.h>\n',
     'typedef struct { const uint8_t *ch[4]; uint8_t tempo, lead_duty, lead_env, harm_duty, harm_env,\n'
     '  bass_vol, lead_cut, bass_cut; } Song;\n',
     'extern const Song songs[];\nextern const uint16_t note_freq[];\n#endif\n']
c = ['#pragma bank 7\n#include "music_data.h"\n\n', 'const uint16_t note_freq[] = {0']   # bank 7: sound.c switches it in
c.append(''.join(',%d' % freq(i) for i in range(1, 73)) + '};\n\n')
defs = []
for name, tempo, lead, bass, harm, drums, inst, loop, autoharm in SONGS:
    l, tl = parse(lead, name + ' lead'); b, tb = parse(bass, name + ' bass')
    assert tl == tb, '%s: lead %d != bass %d' % (name, tl, tb)
    if harm:
        hm, th = parse(harm, name + ' harm'); assert th == tl, '%s: harm %d != %d' % (name, th, tl)
    elif autoharm:
        hm = auto_harm(b)
    else:
        hm = [0, tl] if tl <= 255 else repeat_to([0, 16], 16, tl)
    if drums:
        dp, td = parse(drums, name + ' drums', True); dr = repeat_to(dp, td, tl)
    else:
        dr = repeat_to([0, 16], 16, tl)
    assert max(n for n in hm[::2]) <= 72
    end = [0xFF, 1] if loop else [0xFF, 0]
    for nm, d in (('lead', l), ('bass', b), ('harm', hm), ('drum', dr)):
        c.append('static const uint8_t %s_%s[] = {%s};\n' % (name, nm, ','.join(map(str, d + end))))
    defs.append('{{%s_lead,%s_bass,%s_harm,%s_drum},%d,%s}' % (
        name, name, name, name, tempo, ','.join('0x%02X' % v for v in inst)))
    print('song %-9s %4d ticks' % (name, tl))
c.append('const Song songs[] = {\n  ' + ',\n  '.join(defs) + '};\n')
write_if_changed(os.path.join(ROOT, 'src', 'music_data.c'), ''.join(c))
write_if_changed(os.path.join(ROOT, 'src', 'music_data.h'), ''.join(h))
