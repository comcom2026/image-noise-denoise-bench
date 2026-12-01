# What a denoise filter actually changes — measured on 11 test images

Every number in this repository comes from running the six filters listed in
`data/filter-settings.csv` on the 12 files listed in `data/test-corpus.csv` with
**Pillow 13.0.0 / numpy 2.5.4 / Python 3.13.14** on Windows 11, and measuring the
output pixel by pixel. Nothing is estimated inside the CSVs. Where a figure is a
model or an inference, it says so in the same sentence.

Measurements were re-run twice; both runs produced identical SHA-256 hashes for the
output files, so the numbers are deterministic, not a one-off.

## What is in the test set, and what is not

This matters more than any percentage below, so it comes first.

| Type | Files | Note |
|---|---|---|
| Synthetic test fixtures | 10 | Generated for a file-format test suite (JPEG, PNG with alpha, 16-bit grey, WebP, animated GIF, EXIF-rotated, a deliberately truncated file). Large pixel counts, simple content. |
| Real photographs | 1 | A landscape JPEG, 4000x3000. |

**No portrait photograph, no product photograph, and no RAW or HEIC file was
measured.** The numbers below describe what these filters do to *pixels of these
kinds*. They are not a claim about your photographs.

## The short version

| Claim | Number | Where it comes from |
|---|---|---|
| A 3x3 median (the default on most "remove noise" tools) changes this share of pixels across the whole batch | **38.9434 %** | `data/filter-settings.csv`, row `median3` |
| …and changes almost nothing in flat or transparent images | logo 0.0004 %, 6-frame GIF 0.0033 %, 16-bit grey PNG 0.0227 % | `data/test-corpus.csv`, column `changed_pct_median3` |
| …but 38.9 % of the batch is not the typical file: the same filter changes **39.9 – 54.5 %** of a real photograph or icon | 39.9 % photo, 40.7 % portrait, 50.4 % PNG photo, 54.5 % 128 px icon | same column |
| Aggressive settings do not "change more pixels", they move them further | 3x3 median 38.94 % / mean 2.14 levels; Gaussian σ2 51.08 % / mean 6.79 levels | `data/filter-settings.csv` |
| Detail loss is the real cost, and it is measurable | edge energy retained: 3x3 median **67.01 %**, 5x5 median 46.00 %, Gaussian σ2 **29.02 %** | `data/filter-settings.csv` |
| Setting a gamma of exactly 1.0 changes nothing at all | 0 pixels of 63,016,384 | `data/gamma-sweep.csv` |
| A file that cannot be decoded is reported, not silently skipped | 1 of 12 files failed: `image file is truncated (2 bytes not processed)` | `data/test-corpus.csv`, row `broken.jpg` |

## Why "38.9 %" and "40 %" are both true

The batch figure is a pixel-weighted average over 63,016,384 pixels, and the pixels
are not shared out evenly: four 12-megapixel photographs are 76 % of the pixels
(19.04 % each), while a 128 px icon is 0.03 %. So the batch number is dominated by
large photographs, and the per-file numbers are what a user actually sees.

Both are correct; quoting only one is where most articles go wrong. If you cite a
batch percentage, say which files and how many pixels it covers.

## The six settings, ranked by what they cost you

| Setting | Pixels changed | Mean change per channel | Edge detail retained |
|---|---|---|---|
| 3x3 median (default) | 38.94 % | 2.14 levels | 67.01 % |
| Gaussian σ 1.0 | 37.45 % | 3.85 levels | 54.16 % |
| 5x5 median | 49.62 % | 4.64 levels | 46.00 % |
| 3x3 box, 3 passes | 49.23 % | 5.49 levels | 39.29 % |
| Gaussian σ 2.0 | 51.08 % | 6.79 levels | 29.02 % |
| 3x3 median, luma only | 29.70 % | 2.12 levels | 67.18 % |

Read the table by rows, not columns: a setting that changes *fewer* pixels can still
be the destructive one if it moves them further (Gaussian σ2 changes fewer pixels
than a 5x5 median but keeps a third less edge detail).

**Caveat on the luma-only row:** keeping edge energy while changing 29.7 % of pixels
sounds free, but this measurement only counts luminance gradients. Coloured noise
(chroma noise) survives untouched, which is often the noise people are trying to
remove from a phone photo. This repository does not measure chroma noise — that gap
is real, not hidden.

## Reproduce it

```bash
pip install pillow numpy
python tools/bench.py /path/to/your/photos --out results.csv
```

Same Pillow version plus the same input files gives the same numbers to four decimal
places — verified by re-running the batch and comparing SHA-256 hashes of the output
images.

## Estimate before you run

`tools/denoise_estimate.py` predicts the 3x3 median's "pixels changed" share from two
things it can read off the file: **bytes per pixel** and **edge energy**.

```
changed_pct = 18.338 + 10.651 * log10(bytes/pixel) + 4.570 * edge_energy
```

Fitted on the 11 decodable files in this repo: in-sample R² 0.951, leave-one-out mean
absolute error **5.34 percentage points** (worst file 9.26 pp). It is a direction,
not a promise: a flat 8 KB logo and a 10 MB PNG are not the same job, but two of the
eleven files are still off by 6–9 points. Confirm one sample with `tools/bench.py`
before quoting the estimate anywhere.

## What this repo does NOT claim

- **No chroma-noise measurement.** Only luma-based edge energy is measured.
- **No claim about how a specific commercial tool behaves.** These are six named
  filters run in Pillow, not any product's implementation.
- **No claim that a clean output file is a good photograph.** Every setting here
  lowers measured detail; whether the result looks better is a human judgement this
  repository does not make.
- **No benchmarks on phone-camera RAW or HEIC.** Those formats were not in the test
  corpus.
- **No claim to be typical of a photo library.** 10 of the 11 measurable files are
  synthetic fixtures. A batch of 11 real photographs would produce different
  per-file numbers. The model in `tools/denoise_estimate.py` is one way to extrapolate
  to your own file, and it carries a 5.34 pp leave-one-out error precisely because the
  sample is this small.

## Reference

The same filter set, on the same corpus, is also what the browser-side batch tool at
[HandyVale](https://handyvale.com/bulk-remove-noise-image) runs — locally, without an
upload, which is why it could be measured end to end.

## License

Data and prose: CC0-1.0. Code: MIT.
