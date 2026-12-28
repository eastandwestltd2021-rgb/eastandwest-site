raise SystemExit("OLD GENERATOR: it would overwrite the current site. Use: cd _build/new && python3 home.py && python3 pages.py && python3 site.py")
#!/usr/bin/env python3
"""Build every page of the East & West site, then the sitemap and Vercel config."""
import os, sys, json, glob
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B

B.run_core(); B.run_guide(); B.run_articles(); B.build_ski(); B.build_tours()

TODAY = "2026-12-16"
th = {s for s, _ in B.TH}
def prio(p):
    b = os.path.basename(p)[:-5]
    if p == "index.html": return "1.0"
    if p in ("thailand.html", "destinations/index.html"): return "0.9"
    if p.startswith("destinations/"):
        if b in th: return "0.9"
        if b.endswith("-attractions"): return "0.8" if b[:-12] in th else "0.7"
        return "0.5" if b == "agents" else "0.7"
    if b.startswith("thailand-") or b in ("phuket-or-koh-samui", "ski", "organized-tours"): return "0.8"
    if b in ("privacy", "terms", "accessibility"): return "0.3"
    return "0.6"
skip = {"404.html", "how.html", "logo-options.html"}
pages = sorted(p for p in glob.glob("*.html") + glob.glob("destinations/*.html") if p not in skip and not p.startswith("google"))
def loc(p):
    if p == "index.html": return B.BASE + "/"
    if p == "destinations/index.html": return B.BASE + "/destinations/"
    return B.BASE + "/" + p
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
sm += "".join(f"  <url><loc>{loc(p)}</loc><lastmod>{TODAY}</lastmod><priority>{prio(p)}</priority></url>\n" for p in pages) + "</urlset>\n"
open("sitemap.xml", "w", encoding="utf-8").write(sm)

year = "public, max-age=31536000, immutable"
month = "public, max-age=2592000, stale-while-revalidate=604800"
vercel = {"headers": [
    {"source": "/fonts/(.*)", "headers": [{"key": "Cache-Control", "value": year}]},
    {"source": "/media/(.*)", "headers": [{"key": "Cache-Control", "value": month}]},
    {"source": "/ew.css", "headers": [{"key": "Cache-Control", "value": year}]},
    {"source": "/ew.js", "headers": [{"key": "Cache-Control", "value": year}]},
    {"source": "/(.*)\\.(webp|png|svg|ico)", "headers": [{"key": "Cache-Control", "value": month}]},
]}
json.dump(vercel, open("vercel.json", "w"), indent=2)
print(len(pages), "pages in sitemap")
