# BEAST RIDER

Jump'n'Run für den Game Boy (DMG), geschrieben in C mit GBDK-2020.

Der Held reitet auf verschiedenen Tieren durch vier Welten: Grünwald, Kristallhöhlen, Tiefe Höhlen und Feuerberge. Jedes Reittier kann etwas anderes: Hoppel springt besonders hoch, Tanko stürmt durch Kisten, Pyro gleitet und spuckt Feuer, Fang sprintet, die Libelle macht aus einem Level ein Shoot'em-up. Am Ende jeder Welt wartet ein Boss.

## Steuerung

| Taste | Wirkung |
|---|---|
| Steuerkreuz | Laufen |
| A | Springen |
| B | Rennen / Fähigkeit des Reittiers |
| SELECT | Absteigen |
| START | Start |

## Bauen

Voraussetzungen:
- [GBDK-2020](https://github.com/gbdk-2020/gbdk-2020) 4.6.0 (Standardpfad `C:\gbdk`)
- Python 3 mit den Paketen aus `requirements.txt`
- Eine POSIX-Shell (unter Windows z. B. Git Bash)

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt
PY=.venv/Scripts/python ./build.sh          # -> build/game.gb
```

Liegt GBDK woanders: `LCC=/pfad/zu/lcc ./build.sh`.
Das Skript erzeugt Grafik, Level und Musik aus den Python-Werkzeugen in `tools/` und prüft am Ende die Größe aller ROM-Bänke.

Spielen z. B. mit `python -m pyboy build/game.gb` oder jedem anderen Game-Boy-Emulator.

## Aufbau

| Ordner | Inhalt |
|---|---|
| `src/` | Spiel-Code (C) und generierte Daten |
| `tools/` | Grafik, Level-DSL (`levels.py`, `leveldsl.py`), Musik (`make_music.py`) |
| `tests/` | Automatische Tests mit PyBoy (`tests/run_all.sh`), Bot, Ruckel-Messung |

Cartridge: MBC1 + RAM, 128 KB.

## Lizenz

MIT, siehe `LICENSE`.
