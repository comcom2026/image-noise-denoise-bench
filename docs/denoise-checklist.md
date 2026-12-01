# Before / after checklist for "remove noise from photo"

Print it, or copy it into your own notes. Ten checks, each one backed by a measured
number from `data/` in this repository — not by a blog rule of thumb.

| # | Check | Why (measured) |
|---|---|---|
| 1 | Did the tool say it uploaded your file? | If it did, the file left your machine. Whether a browser-only tool uploads is observable in the network panel — not in the marketing text. |
| 2 | Is the output the **same pixel dimensions** as the input? | Filters do not resize; a changed size means the tool cropped, scaled or re-encoded on the way out. |
| 3 | Is 30–55 % of the image actually different? | A 3x3 median changes 38.9 % of pixels on a large photograph batch; on one photo it was 39.9 %. Far below 30 % usually means the strength setting barely engaged. |
| 4 | Did you check a flat wall / sky area at 100 % zoom? | That is where noise shows. 3x3 median changes 2.1 levels on average, and the same filter left 61.06 % of pixels completely untouched. |
| 5 | Did edges survive? | Edge energy retained: 67.0 % (3x3 median) → 46.0 % (5x5 median) → 29.0 % (Gaussian σ2). Below ~50 % the picture reads "soft", not "clean". |
| 6 | Text, hair, fabric weave, brick — still crisp? | These are high-frequency detail. They fall in the same measurement as #5; look at them at 100 %, not on a thumbnail. |
| 7 | Colour noise: gone, or just the grain? | Luma-only filtering keeps 67.2 % edge energy but does not touch colour noise — a real, documented gap in this repo's measurement. |
| 8 | Is a transparent PNG/logo still transparent? | A 3x3 median changed 0.0004 % of a transparent logo — i.e. it did nothing there. If your logo picks up noise, a spatial filter is the wrong tool. |
| 9 | Animated GIF still animated? | Filters operate on one frame. A 6-frame GIF was measured as a single frame — export will not restore animation. |
| 10 | Did the file get much bigger? | Denoised output re-encoded as PNG grows: measured batch went from 20.9 MB in to 47.3 MB out at the default setting (2.26x). |

## The two settings most people should try first

1. **3x3 median** — the default almost everywhere; 67 % of edge detail retained.
2. **Luma-only 3x3 median** — changes fewer pixels (29.7 % vs 38.9 %) and keeps the
   most edges, but leaves colour noise alone.

Move to a 5x5 median or a Gaussian only after those two look too weak at 100 % zoom —
each step roughly halves the edge detail that survives.

## What this list will not tell you

Whether the photo *looks* better. Every filter here measurably removes detail; the
trade is yours to make. Numbers above come from `data/filter-settings.csv` and
`data/test-corpus.csv`, produced with Pillow 13.0.0 on 11 decodable files.

Method and full tables: see the repository README. Site that runs the same filter set
in the browser: [handyvale.com](https://handyvale.com/).
