import asyncio, sys
from playwright.async_api import async_playwright
B="http://localhost:8765/"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(channel="chrome",args=["--no-sandbox"]) if False else await p.chromium.launch(args=["--no-sandbox"])
        errs=[]
        for w,h in((1440,900),(390,844)):
            pg=await b.new_page(viewport={"width":w,"height":h})
            pg.on("console",lambda m: errs.append(m.text) if m.type=="error" else None)
            pg.on("pageerror",lambda e: errs.append(str(e)))
            await pg.goto(B+"destinations/phuket.html"); await pg.wait_for_timeout(600)
            r={}
            r["rv_all"]=await pg.evaluate("document.documentElement.classList.contains('rv-all')")
            # lightbox
            await pg.evaluate("document.querySelector('.g-item').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(500)
            await pg.click(".g-item"); await pg.wait_for_timeout(400)
            r["lb_open"]=await pg.evaluate("!!document.querySelector('dialog.lb[open]')")
            await pg.keyboard.press("ArrowLeft"); await pg.wait_for_timeout(200)
            await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
            r["lb_closed"]=await pg.evaluate("!document.querySelector('dialog.lb[open]')")
            # subnav spy
            await pg.evaluate("document.querySelector('#hotels').scrollIntoView()"); await pg.wait_for_timeout(700)
            r["spy"]=await pg.evaluate("(document.querySelector('.subnav a.is-on,.subnav a[aria-current]')||{}).textContent||null")
            r["head"]=await pg.evaluate("document.querySelector('.site-head').className")
            # all reveal targets visible after full scroll
            await pg.evaluate("(async()=>{for(let y=0;y<document.body.scrollHeight;y+=400){scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}})()"); await pg.wait_for_timeout(900)
            r["hidden_h2"]=await pg.evaluate("[...document.querySelectorAll('main h2')].filter(e=>!e.classList.contains('is-in')&&getComputedStyle(e).clipPath!=='none').length")
            if w<800:
                await pg.evaluate("scrollTo(0,0)"); await pg.wait_for_timeout(400)
                await pg.click(".burger"); await pg.wait_for_timeout(400)
                r["menu"]=await pg.evaluate("(()=>{const n=document.querySelector('.site-nav');const b=n.getBoundingClientRect();return [getComputedStyle(n).visibility,Math.round(b.height),Math.round(b.top)]})()")
                await pg.screenshot(path="/home/claude/shots/m-menu.jpg",type="jpeg",quality=70)
            # home: rail + slideshow + nav to dest
            await pg.goto(B+"index.html"); await pg.wait_for_timeout(700)
            r["slides"]=await pg.evaluate("document.querySelectorAll('.hero .slide').length")
            r["rail_btn"]=await pg.evaluate("document.querySelectorAll('.rail-btn').length")
            x0=await pg.evaluate("(document.querySelector('.rail')||{}).scrollLeft")
            if w>800:
                await pg.evaluate("document.querySelector('.rail').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(400)
                await pg.click(".rail-btn[data-dir='next']"); await pg.wait_for_timeout(800)
                r["rail_moved"]=(await pg.evaluate("document.querySelector('.rail').scrollLeft"))!=x0
            r["vt"]=await pg.evaluate("CSS.supports('view-transition-name','x') && [...document.styleSheets].some(s=>{try{return [...s.cssRules].some(c=>c.cssText.startsWith('@view-transition'))}catch(e){return false}})")
            r["spec"]=await pg.evaluate("!!document.querySelector('script[type=speculationrules]')")
            print(w,r)
            await pg.close()
        print("errors",errs)
        await b.close()
asyncio.run(main())
