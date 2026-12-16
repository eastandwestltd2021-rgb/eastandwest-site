"""Responsive image derivatives + placeholders for the East & West site."""
import os, json, base64, io
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC_DIR = os.path.join(ROOT, "media/photos")
OUT_DIR = os.path.join(ROOT, "media/p")
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img-cache.json")
WIDTHS = (640, 1024, 1600)
_cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}

def _save_cache():
    json.dump(_cache, open(CACHE, "w"))

def info(stem):
    """Make sure derivatives exist for media/photos/<stem>.jpg; return metadata."""
    src = os.path.join(SRC_DIR, stem + ".jpg")
    mtime = int(os.path.getmtime(src))
    c = _cache.get(stem)
    if c and c["mtime"] == mtime and all(os.path.exists(os.path.join(OUT_DIR, f"{stem}-{w}.avif")) for w in c["widths"]):
        return c
    os.makedirs(OUT_DIR, exist_ok=True)
    im = Image.open(src).convert("RGB")
    W, H = im.size
    widths = [w for w in WIDTHS if w <= W] or [W]
    for w in widths:
        r = im if w == W else im.resize((w, round(H * w / W)), Image.LANCZOS)
        r.save(os.path.join(OUT_DIR, f"{stem}-{w}.avif"), "AVIF", quality=42, speed=5)
    fb = 1024 if 1024 in widths else widths[-1]
    im.resize((fb, round(H * fb / W)), Image.LANCZOS).save(os.path.join(OUT_DIR, f"{stem}-{fb}.webp"), "WEBP", quality=70, method=5)
    tiny = im.resize((24, max(1, round(H * 24 / W))), Image.LANCZOS)
    buf = io.BytesIO(); tiny.save(buf, "WEBP", quality=45, method=6)
    avg = im.resize((1, 1), Image.BOX).getpixel((0, 0))
    # darken the average a little so text over it stays legible while loading
    col = "#%02x%02x%02x" % tuple(int(v * 0.8) for v in avg)
    c = {"mtime": mtime, "w": W, "h": H, "widths": widths, "fallback": fb, "color": col,
         "lqip": "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()}
    _cache[stem] = c
    _save_cache()
    return c

if __name__ == "__main__":
    import sys, glob, time
    stems = sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(SRC_DIR, "*.jpg")))
    t = time.time()
    for s in stems:
        c = info(s)
    tot = sum(os.path.getsize(os.path.join(OUT_DIR, f)) for f in os.listdir(OUT_DIR))
    print(len(stems), "images,", round(tot / 1e6, 1), "MB in media/p,", round(time.time() - t), "s")
