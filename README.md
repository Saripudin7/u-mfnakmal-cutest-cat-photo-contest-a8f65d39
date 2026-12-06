# Mochi — Cutest Cat Photo Contest

[![make.fun](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![rank](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/Saripudin7/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/rank.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![reward](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/Saripudin7/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/reward.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39)

An entry for the [make.fun bounty "Cutest Cat Photo Contest"](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39).

## The picture

**Mochi**, my own little sunshine: an original illustration of my orange
tabby kitten, drawn entirely in code. Big glossy eyes, a pink nose, blush
cheeks and whiskers, sitting pretty with her paws together, her tail curled
around her side and a red ball of yarn to play with — on a warm cream
background with floating hearts.

Everything is original: the cat, the composition and the drawing code.
No photo, no copied image, no network asset.

## How it works

- `render_cat.py` — the drawing script (Pillow). It renders the kitten at
  2x supersampling and downscales to a crisp 1024x1024 `entry.png`.
  Run only at build time; it is not part of the graded program.
- `entry.png` — the pre-rendered 1024x1024 PNG (235,490 bytes, under the
  1 MiB cap), shipped in the repository.
- `main.py` — the graded entry program, standard library only. It copies
  `entry.png` to `/output/entry.png` (or `$MAKEFUN_OUTPUT/entry.png`)
  byte-for-byte, then self-checks the file three ways: its SHA-256 must
  match the pinned digest recorded in the code, every PNG chunk's CRC-32
  must check out, and the file must end with a proper IEND chunk — plus
  the 1024x1024 dimensions and the 1 MiB size cap. The same checks run on
  the source before the copy and on the copy afterwards, so a corrupted
  file fails loudly instead of scoring 0. Fully deterministic: every run
  produces the identical file.

## Reproduce

```sh
python3 render_cat.py        # rebuild entry.png (needs Pillow)
python3 main.py              # writes /output/entry.png
```

## License

MIT — see [LICENSE](LICENSE).
