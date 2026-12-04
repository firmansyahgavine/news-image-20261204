# news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/firmansyahgavine/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/firmansyahgavine/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

One picture that sums up the world's news of **Friday, 4 December 2026**,
drawn entirely by a Python program — no image files, no fonts on disk, no
network. The front page it renders leads with the strongest El Niño on
record (the WMO's "off our monitoring charts" warning from Geneva), then
the Clay Institute's undecided $1M Riemann prize after a Claude-assisted
proof, India's women's reservation bills passing Parliament, and Russia
summoning the French and British ambassadors over a fake call transcript,
with a ticker of the day's other headlines (Gukesh's drawn game 7 in
Geneva, Nepal's flood toll, a magnitude 5.5 quake in Turkey's Çorum, the
UN's $2.8bn Horn of Africa appeal, Vodafone's EUR 433M African deal).

## Run it

```sh
python3 main.py
```

That writes `entry.png` (1024×1024) into `$MAKEFUN_OUTPUT_DIR`, or
`/output`, or `./output`. Run it twice: the bytes are identical every
time. The program is pure Python 3 standard library — a small software
rasteriser draws the shapes and a hand-made 5×7 bitmap font onto a
supersampled canvas, box-downsamples it for smooth edges, and encodes
the PNG with `zlib`.

## License

MIT — see `LICENSE`.
