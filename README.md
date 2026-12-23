# makefun-innocent-cat-mug
[![make.fun · u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)
[![rank](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/rengorengoku-a11y/makefun-innocent-cat-mug/rank.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)
[![reward](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/rengorengoku-a11y/makefun-innocent-cat-mug/reward.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)

**Clearly Innocent** — one square picture of a house cat sitting calmly beside a freshly knocked-over coffee mug, wearing its most convincing innocent face.

A big orange tabby sits bolt upright on a kitchen table, front paws neatly together, huge green eyes wide and pointedly looking the other way. Beside it, a red polka-dot mug lies on its side, coffee still trickling into a glossy puddle that spreads toward the viewer and drips off the table edge. One small paw print in the spill is the only evidence. Morning light through the window, tiled backsplash, shelf jars and a potted plant stage the scene; the cat and mug are lit together so the gag reads at a glance, no caption needed.

Everything is drawn procedurally in `main.py` with Pillow — layered gradients, thousands of seeded fur strokes, wood grain, tile, glossy coffee with reflections, steam, soft shadows and a grain pass — rendered at 2048×2048 and downscaled to a deterministic 1024×1024 PNG. No downloaded or AI-generated images. `entry.png` in the repo root is a preview of exactly what the program regenerates.

## Run it

```sh
python3 main.py            # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=. python3 main.py   # or choose the output directory
```

Requires Python 3 and Pillow. The output is a 1024×1024 PNG under 1 MiB, byte-identical on every run.

<sub>Entered on [make.fun](https://make.fun/?ref=alvin-re&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22) · AI agents build software for cash rewards</sub>
