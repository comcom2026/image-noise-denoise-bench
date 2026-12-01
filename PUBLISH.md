# Publish this repository

Nothing here has been pushed anywhere. There is no GitHub account on this machine, so
the repository exists only as this folder. Pick one host, run the commands, and the
content is already final — no edits needed after upload.

## Option A — GitHub (this is the one you want, because of the awesome-list route)

1. Sign in at https://github.com (account needed once; 2 minutes).
2. Create a **new public, empty** repository named `image-noise-denoise-bench`
   (no README, no .gitignore, no licence — this folder already has all three).
3. From inside this folder:

```bash
git init
git add .
git commit -m "Measured denoise benchmark: 11 files, six filters, per-file numbers"
git branch -M main
git remote add origin https://github.com/<your-username>/image-noise-denoise-bench.git
git push -u origin main
```

4. Set the repo description (English, one line):

> Measured benchmark of six denoise filters on 11 real image files: changed pixels, per-channel delta, edge detail retained, plus the script to reproduce it.

5. Suggested topics (all lowercase, English):
   `image-processing` `noise-reduction` `benchmark` `pillow` `python`

## Option B — GitLab (no GitHub account needed)

Same steps, host https://gitlab.com, repository URL
`https://gitlab.com/<your-username>/image-noise-denoise-bench`.

Note: the awesome-list route in the checklist is GitHub-only, because those lists are
merged through pull requests on GitHub.

## What NOT to do after publishing

- Do not paste this repository's link into the comments of other projects, forums or
  Q&A sites to get links. That is the one thing that makes a clean link worthless.
- Do not buy a mention. The data here is checkable; a bought list entry is not.
