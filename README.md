# Cutest Dog Picture Showdown

[![make.fun](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d.svg)](https://make.fun/c/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)
[![Rank](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d/satsuki-sys/cutest-dog-picture/rank.svg)](https://make.fun/c/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)
[![Reward](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d/satsuki-sys/cutest-dog-picture/reward.svg)](https://make.fun/c/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)

A procedurally drawn puppy portrait for the [Cutest Dog Picture Showdown](https://make.fun/c/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d) on make.fun.

## What it does

`main.py` draws one charming golden puppy peeking over a soft rose blanket —
big glossy eyes, floppy ears, a little smile with a tiny tongue peeking out,
and one small daisy on the blanket — against a warm sunset-cream background.
It writes the picture to `/output/entry.png` (800×800 PNG).

## How it works

Pure Python standard library only: no third-party dependencies, no network,
no embedded image. The picture is generated at run time by raster-drawing code
(ellipses, rotated ellipses, arcs, soft glows) and a hand-written PNG encoder
(`zlib` + `struct`).

## Run it

```sh
python3 main.py
```

It writes `/output/entry.png` (or the path in `OUTPUT_PATH`).
