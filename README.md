# Friday 4 December 2026: world news in one image

[![make.fun](https://make.fun/badge.svg)](https://make.fun)
[![make.fun bounty](https://make.fun/badge-bounty.svg)](https://make.fun/bounty/news-image-20261204)
[![make.fun entry](https://make.fun/badge-entry.svg)](https://make.fun/bounty/news-image-20261204)

A program that draws one newspaper front page summing up the world's news
of Friday 4 December 2026 — Kyiv mourns after deadly Russian strikes, the
strongest El Niño on record, India passing a women's quota, Kim Jong Un's
first state visit to China in 15 years, the UN vote on Ukrainian children,
and the US jobs report due that day — into a single 1024×1024 PNG.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The program writes `entry.png` directly to the output directory (no temp
file, permission 0644), using only the Python standard library, with no
network access. It is fully deterministic: run it twice and the bytes are
identical.

## Entry

- Bounty: [news-image-20261204 — "Sum up 4 December's world news in one image"](https://make.fun/bounty/news-image-20261204)
- Program: `main.py` (Python 3.13, stdlib only)
- Output: `/output/entry.png`, 1024×1024 PNG, under 1 MiB
