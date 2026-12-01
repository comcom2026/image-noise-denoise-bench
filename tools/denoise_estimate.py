#!/usr/bin/env python3
"""denoise_estimate.py — estimate how much of an image a denoise filter will change, before running it.

The estimator reads only what a filter can act on: bytes per pixel and edge energy.
Both are computed from the file itself, no upload, no network.

    python denoise_estimate.py photos/
    python denoise_estimate.py a.jpg b.png --json

Model (fitted on data/test-corpus.csv, 11 decoded files, 3x3 median, Pillow 13.0.0):

    changed_pct = 18.338 + 10.651 * log10(bytes/pixel) + 4.570 * edge_energy_in

Validation on the same 11 files:
    R^2 in-sample 0.951
    leave-one-out mean absolute error 5.34 percentage points, worst case 9.26

That is a useful direction (a flat 8 KB logo and a 10 MB PNG are not the same job)
and NOT a promise per file — two of the eleven files sit off by 6-9 points, and the
transparent logo is predicted negative, which is reported as 0. Always confirm on one
sample with tools/bench.py before quoting a number from this script.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

try:
    import numpy as np
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.exit("Needs Pillow and numpy:  pip install pillow numpy")

COEF = {"intercept": 18.338, "log10_bpp": 10.651, "edge_energy": 4.570}
VALIDATION = {"r2": 0.951, "loo_mae": 5.34, "loo_max": 9.26, "fitted_on": 11}


def edge_energy(im: Image.Image) -> float:
    """Mean gradient magnitude of luma, in levels per pixel. Identical definition to bench.py."""
    g = np.asarray(im.convert("RGB"), dtype=np.float32).mean(axis=2)
    if min(g.shape) < 3:
        return 0.0
    return float((np.abs(np.diff(g, axis=1)).mean() + np.abs(np.diff(g, axis=0)).mean()) / 2.0)


def estimate(path: str) -> dict:
    with Image.open(path) as im:
        px = im.width * im.height
        e = edge_energy(im)
        mode = im.mode
    size = os.path.getsize(path)
    bpp = size / px if px else 0.0
    raw = (COEF["intercept"] + COEF["log10_bpp"] * math.log10(min(bpp, 1.0))
           + COEF["edge_energy"] * e)
    return {
        "file": os.path.basename(path),
        "pixels": px,
        "megapixels": round(px / 1e6, 2),
        "bytes_per_pixel": round(bpp, 4),
        "edge_energy_in": round(e, 4),
        "mode": mode,
        "raw_estimate_pct": round(raw, 1),
        "clamped_estimate_pct": round(max(0.0, min(100.0, raw)), 1),
        "uncertainty_pp": VALIDATION["loo_mae"],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Estimate the share of pixels a 3x3 median would change.")
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args()

    files = []
    for item in args.inputs:
        if os.path.isdir(item):
            files += [os.path.join(item, n) for n in sorted(os.listdir(item))
                      if n.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"))]
        else:
            files.append(item)

    out, failed = [], []
    for f in files:
        try:
            out.append(estimate(f))
        except Exception as exc:
            failed.append({"file": os.path.basename(f), "error": str(exc)})

    if args.json:
        print(json.dumps({"model": COEF, "validation": VALIDATION, "files": out, "failed": failed},
                         indent=2, ensure_ascii=False))
        return 0

    print("model: changed_pct = %.3f + %.3f*log10(bytes/px) + %.3f*edge_energy"
          % (COEF["intercept"], COEF["log10_bpp"], COEF["edge_energy"]))
    print("fitted on %d files: R^2 %.3f, leave-one-out MAE %.2f pp (worst %.2f pp)"
          % (VALIDATION["fitted_on"], VALIDATION["r2"], VALIDATION["loo_mae"], VALIDATION["loo_max"]))
    print()
    print("%-26s %7s %7s %8s %7s" % ("file", "Mpx", "B/px", "edge", "est %"))
    for r in out:
        print("%-26s %7.2f %7.4f %8.3f %6.1f +/-%.1f"
              % (r["file"], r["megapixels"], r["bytes_per_pixel"], r["edge_energy_in"],
                 r["clamped_estimate_pct"], r["uncertainty_pp"]))
    for f in failed:
        print("%-26s cannot decode: %s" % (f["file"], f["error"]))
    print()
    print("Confirm on one sample before quoting:  python tools/bench.py <file>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
