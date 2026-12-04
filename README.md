[![make.fun · u-akun-cuan-first-note-badge-presentation-sprint-43a29b52](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![rank](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/huahhhas/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/rank.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![reward](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/huahhhas/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/reward.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)

# FIRST NOTE: Badge Presentation Sprint

A program that renders the FIRST NOTE stamp from the Detail Passport section
of a Soundcheck profile page as a single 1024×1024 image: the big circular
FIRST NOTE stamp as the unmistakable subject, with the entrant's name
(`hua-haha`), Prelude Pass number (`Nº 0042`) and personal 8-note melody
(`C4 E4 G4 A4 G4 E4 D4 C4`, drawn on a small staff) all large and legible.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (PNG, 1024×1024, well under 1 MiB).
Deterministic: repeated runs produce byte-identical output.

Python standard library only — no third-party packages, no network at run time.
The PNG is encoded by hand with `zlib` + `struct`, and the text is drawn with
a built-in bitmap font.

## Entry

- Competition: [FIRST NOTE: Badge Presentation Sprint](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
- Entrant: [@hua-haha](https://make.fun)
