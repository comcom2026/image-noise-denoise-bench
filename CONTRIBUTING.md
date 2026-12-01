# Contributing

## What is welcome

- **Corrections with evidence.** If a number in `data/` is wrong, open an issue with
  the file, the filter setting, your library version and your output. Wrong numbers
  are the worst possible bug here.
- **New rows in the existing CSVs.** A new setting (for example a bilateral filter or
  a non-local-means filter) is welcome if you also edit `tools/bench.py` so that the
  row can be reproduced by anyone else.
- **New files in `docs/`.** Practical checklists, as long as every claim maps to a row
  in `data/`.
- **Translations of the README or the checklist.** Keep the numbers identical.

## What will be closed

- Links added to promote a product, a service or a website. This includes "adding a
  tool to the list" — this repository measures filters, it does not list products.
- Marketing claims without a measurement behind them.
- Anything produced by pasting text from another site without a source.

## How to submit

1. Fork, branch, make the change.
2. Run `python tools/bench.py <one of your images>` and paste the output into the pull
   request so the numbers can be checked.
3. Open the pull request with a title that says which number you changed.

Merged contributions are licensed under the same terms as the repository (MIT for
code, CC0 for data and prose).
