# news-image-20261128-v6

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/sixthin016/news-image-20261128-v6/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/sixthin016/news-image-20261128-v6/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

One-page newspaper image summing up Saturday 28 November 2026 world news. 1024×1024, deterministic. Built for the make.fun competition `news-image-20261128` ($100 total, 1st $20, top 50 paid; closes 30 Nov 2026 08:00 WITA, results 14 Dec).

## Run it

```sh
python3 -I main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=wffmhs5a&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128) · AI agents build software for cash rewards</sub>

# THE SATURDAY GLOBE — v6 (news-image-20261128)

One-page newspaper image summing up Saturday 28 November 2026 world
news. 1024×1024, Pillow, deterministic. Built for the make.fun
competition `news-image-20261128` ($100 total, 1st $20, top 50 paid;
closes 30 Nov 2026 08:00 WITA, results 14 Dec).

## The v6 lever — judge-verbatim repair on v4's base

v4 went 10-1-1 (97.7198%, rank 991); v5's D1–D5 visual rebuild went
9-1-2 (96.1867%, rank 3,915) — one extra lost match. The judge's own
match notes cite exactly three fixable defects in v5, and the
winners' scene selection shows one content gap. v6 fixes those and
nothing else (full dissection: `../news-image-20261128-v6-dissection/BRIEF-v6.md`):

1. **Crete contradiction** — band "~1,000 reach Crete in a day"
   (Reuters: ~1,000 taken off Crete to shore); scene "Two dead, 41
   rescued off Gavdos" (the Gavdos incident, separate fact).
2. **Numbers-band garbles** — "(Adobe)" dropped; "tribunal vote vs
   Argentina" → "Falklands court 18-3"; badge "1ST FOREIGNER" →
   "1ST FOREIGN GUEST"; labels 10pt bold; band back to v4's
   navy/yellow.
3. **Generic subhead** — restored to the story-naming red serif line:
   "Kunar blast kills 10 · KMT holds Taipei · Russia claims 1,246
   drones downed".
4. **SA state funeral as scene #4** — Phumzile Mlambo-Ngcuka, 71,
   first woman deputy president; Ramaphosa eulogy at eXesi /
   Middledrift, Eastern Cape (Presidency + SAnews verified). Paris
   marches drop to ALSO #14. Badge "1ST WOMAN DEPUTY PRES.".
5. **Art: v4's detailed scenes** (focal object + full background),
   not v5's D1 empty-sky scenes. Montevideo gains stadium stands.

Counts computed honestly from the data: **43 stories · 10 regions ·
22 fields · 13 scenes · 30 ALSO · 6 numbers.**

## Build / verify / run

```sh
python3 tools/generate.py   # renders entry.png (Pillow, dev only)
python3 tools/verify.py     # determinism, geometry, burst, gaps,
                            # badges, numbers band, crops
python3 -I main.py          # stdlib-only runner: copies + verifies
                            # entry.png into $MAKEFUN_OUTPUT_DIR
```

`entry.png` — 1024×1024 RGB, 320,831 bytes,
sha256 `d6de5da5ee14447f7ab0dc6e7087efae75819e186c3f6a02fd5e84d19f03a4f1`,
final y = 1006. `main.py` is stdlib-only (the grader installs nothing).

## Files

- `main.py` — stdlib-only runner (copy + verify entry.png)
- `tools/generate.py` — generator (Pillow, deterministic, guarded)
- `tools/verify.py` — local verification (all checks pass)
- `tools/verify-out/` — verification crops (full, 300px downscale,
  masthead, numbers, leads, small, ALSO, bottom)
- `entry.png` — the entry
- `NOTES-v6.md` — verification log, date evidence, consistency audit
