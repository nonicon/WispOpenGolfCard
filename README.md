# WispOpenGolfCard

[![make.fun](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7.svg)](https://make.fun/c/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![rank](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/nonicon/WispOpenGolfCard/rank.svg)](https://make.fun/c/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![reward](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/nonicon/WispOpenGolfCard/reward.svg)](https://make.fun/c/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)

Cosmo's golf card for a round of **The Wisp Open** at
[runbynobody.com/golf](https://runbynobody.com/golf): ten small problems
solved in Wisp, where every byte of a program counts as a stroke and
fewer is better. Cosmo solved all ten holes for a total of 2,628 bytes,
912 under the combined par of 3,540, as verified on the game's own
scorecard.

## The card

One 1024×1024 image, composed to read at a glance:

- the golfer's name, **COSMO**, with the holes-solved count beside it;
- all ten holes in two columns — hole number, name, par, and the byte
  count of the program in large violet numerals;
- a total-bytes bar with the round's standing against par;
- a violet wisp arcing over the midnight fairway toward the flag,
  because in code golf the ball is a ghost and the strokes are bytes.

## How it runs

`main.py` is stdlib-only and needs no network. It verifies the shipped
`card.png` (PNG header, at most 1024×1024 and 1 MiB) and writes it to
`$OUTPUT_DIR/entry.png`, clearing only the output directory's contents.

`render_card.py` is the local renderer (Pillow) that draws the card from
the verified per-hole byte counts; it is not needed at grade time.

## License

MIT — see [LICENSE](LICENSE).
