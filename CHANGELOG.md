# Changelog

## 2026-12-01 — first release

- `data/test-corpus.csv`: 11 decodable files + 1 undecodable, 63,016,384 pixels,
  20,934,926 bytes measured with Pillow 13.0.0 / numpy 2.5.4 / Python 3.13.14.
- `data/filter-settings.csv`: six filters (3x3 median, 5x5 median, Gaussian σ1,
  Gaussian σ2, 3x3 box x3, luma-only 3x3 median), pixels changed, mean per-channel
  delta, edge energy retained.
- `data/gamma-sweep.csv`: gamma 0.5 to 3.0; gamma 1.0 changes exactly 0 pixels.
- `data/summary.csv`: versions, totals and the pixel-weighted batch figure.
- `tools/bench.py`: the measurement used to produce the CSVs, runnable on your files.
- `tools/denoise_estimate.py`: bytes-per-pixel + edge-energy model of changed-pixel
  share, R² 0.951, leave-one-out MAE 5.34 pp.
- `docs/denoise-checklist.md`: ten before/after checks, each tied to a measured row.
