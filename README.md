# One Image: Dog Pretending It Never Touched the Sofa Cushion

[![make.fun · u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1](https://make.fun/badge/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1.svg)](https://make.fun/bounty/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1)
[![rank](https://make.fun/badge/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1/glenbergk-commits/dog-sofa-denial/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1)
[![reward](https://make.fun/badge/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1/glenbergk-commits/dog-sofa-denial/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1)

An entry for the make.fun bounty
[One Image: Dog Pretending It Never Touched the Sofa Cushion](https://make.fun/bounty/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1).

## The picture

One sofa cushion has exploded. Its torn shell slumps open against
the arm of the sofa, a flap of fabric hanging down, and its
stuffing is everywhere -- across the seat, over the rug, still
drifting in the air.

And in the middle of the wreckage sits the golden retriever.
Chest out, chin up, front paws placed with great care, pupils
rolled innocently towards the ceiling. There is fluff on its
head like a hat, fluff on its nose, fluff on its ears, and one
paw rests -- purely by coincidence -- on a scrap of the missing
cushion. The dog has never touched a sofa cushion in its life
and is prepared to say so under oath.

The evidence is enormous. The innocence is total. Nothing in the
picture says a word, because the dog certainly isn't going to.

## How it is made

- `artwork.py` paints the scene with Pillow from fixed
  coordinates only -- the two fluff scatters use a fixed-seed
  generator -- so every run produces a byte-identical PNG that
  can be regenerated and compared at any time. The scene is
  painted at four times its final size and downscaled once,
  which keeps the edges smooth.
- `entry.png` is the finished picture, 1024 by 1024 pixels.
- `main.py` is the program the grader runs. Using nothing but
  the standard library, it copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`) and
  verifies the copy byte for byte.

## Regenerating the picture

```sh
pip install pillow
python3 artwork.py entry.png
```

## License

MIT — see `LICENSE`.
