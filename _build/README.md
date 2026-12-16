# Site generator

Every page of the site is generated. Do not edit the HTML by hand: change the
generator and rebuild, otherwise the next build overwrites the edit.

    python3 _build/run.py

- `build.py`   page templates and the core content (reads the original copy from git commit 5cfc96c)
- `content.py` attractions, day trips, tips and FAQs for the 15 destinations
- `imglib.py`  responsive AVIF/WebP derivatives in `media/p/` (cached in `img-cache.json`)
- `run.py`     builds all pages, `sitemap.xml` and `vercel.json`

`ew.css` and `ew.js` in the repo root are edited directly.
This folder is excluded from the deployment by `.vercelignore`.
