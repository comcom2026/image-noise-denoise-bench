#!/usr/bin/env python3
"""bench.py — run the same six filters this project's CSV files describe, on your own images.

Why this exists
---------------
Blog posts and tool pages say "noise reduction smooths the image". They do not say
*how much of the image changes, how far each pixel moves, and how much edge detail
survives*. This script answers those three numbers per file and per setting, so a
number you quote is a number you measured yourself.

It is the exact script used to produce data/filter-settings.csv and the per-file
columns of data/test-corpus.csv. Same inputs, same Pillow version => same numbers.

Usage
-----
    python bench.py photos/                      # walk a folder
    python bench.py photo.jpg logo.png           # or name files
    python bench.py photos/ --out results.csv

Requirements: Pillow, numpy. No network access, no upload.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
import time

try:
    import numpy as np
    from PIL import Image, ImageFilter
except ImportError:  # pragma: no cover
    sys.exit("This script needs Pillow and numpy:  pip install pillow numpy")


SETTINGS = {
    # name: (label, callable applied to a PIL image)
    "median3": ("3x3 median (typical default)", lambda im: im.filter(ImageFilter.MedianFilter(3))),
    "median5": ("5x5 median", lambda im: im.filter(ImageFilter.MedianFilter(5))),
    "gauss1": ("Gaussian sigma 1.0", lambda im: im.filter(ImageFilter.GaussianBlur(1.0))),
    "gauss2": ("Gaussian sigma 2.0", lambda im: im.filter(ImageFilter.GaussianBlur(2.0))),
    "box3x3": ("3x3 box blur, 1 pass", lambda im: im.filter(ImageFilter.BoxBlur(1))),
    "box3x3_x3": ("3x3 box blur, 3 passes", lambda im: im.filter(ImageFilter.BoxBlur(1))
                  .filter(ImageFilter.BoxBlur(1)).filter(ImageFilter.BoxBlur(1))),
    "luma_median3": ("3x3 median on luma only", None),  # handled specially
}


def to_rgb_array(im: Image.Image) -> np.ndarray:
    """Normalise anything (P, L, I;16, RGBA) to uint8 RGB so the comparison is like-for-like."""
    if im.mode in ("RGBA", "LA", "PA"):
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        bg.alpha_composite(im.convert("RGBA"))
        im = bg
    elif im.mode == "I;16" or im.mode == "I":
        im = im.point(lambda v: v * (1 / 256.0)).convert("L")
    return np.asarray(im.convert("RGB"), dtype=np.int16)


def edge_energy(a: np.ndarray) -> float:
    """Mean gradient magnitude. Falls as detail is destroyed. Same definition in every row."""
    g = a.astype(np.float32).mean(axis=2)
    gx = np.abs(np.diff(g, axis=1)).mean()
    gy = np.abs(np.diff(g, axis=0)).mean()
    return float((gx + gy) / 2.0)


def luma_median(im: Image.Image) -> Image.Image:
    """Median filter applied to luminance only, chroma untouched."""
    rgb = np.asarray(im.convert("RGB"), dtype=np.float32)
    weights = np.array([0.299, 0.587, 0.114], dtype=np.float32)
    y = rgb @ weights
    y8 = Image.fromarray(np.clip(y, 0, 255).astype(np.uint8), "L").filter(ImageFilter.MedianFilter(3))
    y2 = y + (np.asarray(y8, dtype=np.float32) - y)  # add back only the filtered luma delta
    out = rgb.copy()
    for c in range(3):
        out[:, :, c] = np.clip(y2 + (rgb[:, :, c] - y), 0, 255)
    return Image.fromarray(out.astype(np.uint8), "RGB")


def measure(path: str) -> list[dict]:
    t0 = time.time()
    with Image.open(path) as src:
        im = src.copy()
        frames = getattr(src, "n_frames", 1)
        mode, size = src.mode, src.size
    a = to_rgb_array(im)
    e_in = edge_energy(a)
    px = a.shape[0] * a.shape[1]
    rows = []
    for key, (label, fn) in SETTINGS.items():
        out = luma_median(im) if key == "luma_median3" else fn(im)
        b = to_rgb_array(out)
        diff = np.abs(a - b)
        per_px = diff.max(axis=2)  # a pixel "changed" if any channel moved
        changed = int((per_px > 0).sum())
        e_out = edge_energy(b)
        rows.append({
            "file": os.path.basename(path),
            "width": size[0], "height": size[1], "pixels": px,
            "source_mode": mode, "frames": frames,
            "setting": key, "label": label,
            "changed_px": changed,
            "changed_pct": round(100.0 * changed / px, 4),
            "mean_abs_diff": round(float(diff.mean()), 4),
            "max_diff": int(per_px.max()),
            "edge_energy_in": round(e_in, 5),
            "edge_energy_out": round(e_out, 5),
            "edge_energy_retained": round(e_out / e_in, 4) if e_in else "",
            "seconds": round(time.time() - t0, 3),
        })
    return rows


def collect(args) -> list[str]:
    files = []
    for item in args.inputs:
        if os.path.isdir(item):
            for root, _, names in os.walk(item):
                files += [os.path.join(root, n) for n in sorted(names)
                          if n.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"))]
        else:
            files.append(item)
    return files


def main() -> int:
    ap = argparse.ArgumentParser(description="Measure changed pixels, per-pixel delta and edge retention for six denoise settings.")
    ap.add_argument("inputs", nargs="+", help="image files and/or folders")
    ap.add_argument("--out", default="results.csv", help="CSV to write (default results.csv)")
    args = ap.parse_args()

    files = collect(args)
    if not files:
        print("No images found.", file=sys.stderr)
        return 1

    all_rows = []
    for i, f in enumerate(files, 1):
        try:
            rows = measure(f)
        except Exception as exc:  # a truncated or corrupt file is data too
            print(f"[{i}/{len(files)}] {os.path.basename(f)}: FAILED TO DECODE ({exc})", file=sys.stderr)
            continue
        print(f"[{i}/{len(files)}] {os.path.basename(f)}  median3 changes "
              f"{rows[0]['changed_pct']}% of pixels", file=sys.stderr)
        all_rows += rows

    if not all_rows:
        print("Nothing decoded.", file=sys.stderr)
        return 1

    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(all_rows[0].keys()))
        w.writeheader()
        w.writerows(all_rows)
    print(f"Wrote {len(all_rows)} rows to {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
