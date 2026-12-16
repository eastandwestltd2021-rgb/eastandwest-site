import sys,asyncio
from playwright.sync_api import sync_playwright
# usage: shot.py name path width height [full]
jobs=[a.split(",") for a in sys.argv[1:]]
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",args=["--no-sandbox","--allow-file-access-from-files"])
    for name,path,w,h,full in jobs:
        pg=b.new_page(viewport={"width":int(w),"height":int(h)})
        errs=[]
        pg.on("console",lambda m:errs.append(m.text) if m.type=="error" else None)
        pg.on("pageerror",lambda e:errs.append(str(e)))
        pg.goto("http://localhost:8765/"+path);pg.wait_for_timeout(1400)
        if full=="1":
            h=pg.evaluate("document.documentElement.scrollHeight")
            for y in range(0,h,600):
                pg.evaluate(f"window.scrollTo(0,{y})");pg.wait_for_timeout(120)
            pg.evaluate("window.scrollTo(0,0)");pg.wait_for_timeout(500)
        pg.screenshot(path=f"/home/claude/shots/{name}.jpg",full_page=(full=="1"),type="jpeg",quality=70)
        ov=pg.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
        print(name,"overflowX",ov,"errors",errs[:3])
        pg.close()
    b.close()
