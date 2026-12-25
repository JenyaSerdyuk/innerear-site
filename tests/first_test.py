# The first scene: nothing moves after it has opened until the visitor moves again; the cards keep their size while the numbers and phrases change
import os,asyncio
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ui_test.py')).read().split('async def main')[0])
from playwright.async_api import async_playwright
LG=os.environ.get('LANGS','en ru de es fr it pt zh ja ko hi ar').split()
TAIL=[4,20,60,110,160,200,190,170,150,130,112,96,82,70,60,51,43,36,30,25,21,17,14,11,9,7,5,4,3,2,2,1,1,1]
WAYS={'trackpad':(TAIL,33),'slow trackpad':(TAIL,45),'two swipes':(([10,60,120,90,60,30,10,4,1]+[0]*8)*2,30),'mouse notches':([120]*4,90)}
CARDS="""async()=>{const g=()=>[...document.querySelectorAll('#intro .phrase,#intro .flowwrap,#intro .fcard')].map(e=>{const r=e.getBoundingClientRect();return[e.id||e.className,r.top,r.height]});let a=g(),o=[];for(let i=0;i<14;i++)for(let k=0;k<5;k++){__hit(k);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));const c=g();c.forEach((x,j)=>{if(Math.abs(x[1]-a[j][1])>.6||Math.abs(x[2]-a[j][2])>.6)o.push([k,x[0],a[j][2],x[2]])});a=c}return o}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
        for w in(720,1440):
            SZ['x']=(w,900,0)
            for k,(V,gap) in WAYS.items():
                pg=await page(b,'en/','x');n=f'[{w} {k}] ';await pg.mouse.move(w/2,450)
                await pg.evaluate("window.__m=[];(function f(){__m.push([scrollY,Math.abs(new DOMMatrix(getComputedStyle(document.querySelector('#intro .half')).transform).m41)]);requestAnimationFrame(f)})()")
                for v in V:
                    if v:await pg.mouse.wheel(0,v)
                    await pg.wait_for_timeout(gap)
                await pg.wait_for_timeout(1100);m=await pg.evaluate('__m');A=[x[0] for x in m if x[1]>=w/2-1];ok(n+'opens',bool(A));ok(n+'nothing moves after the opening',bool(A) and max(A)-min(A)<=1,A and (min(A),max(A)))
                y=await pg.evaluate('scrollY');await move(pg,1);await pg.wait_for_timeout(600);y2=await pg.evaluate('scrollY');ok(n+'the next movement scrolls',y2>y+100,(y,y2));await pg.context.close()
            # somebody who keeps turning the wheel is not held for long
            pg=await page(b,'en/','x');await pg.mouse.move(w/2,450)
            for _ in range(28):await pg.mouse.wheel(0,120);await pg.wait_for_timeout(90)
            await pg.wait_for_timeout(300);ok(f'[{w}] a turning wheel goes on',await pg.evaluate('scrollY')>500,await pg.evaluate('scrollY'));await pg.context.close()
        async def cards(l,w,h):
            SZ[f'x{w}']=(w,h,1);pg=await page(b,l+'/',f'x{w}');await move(pg,1);await pg.wait_for_timeout(2300);r=await pg.evaluate(CARDS);ok(f'[{l} {w}] the cards keep their size',not r,r[:3]);await pg.context.close()
        for l in LG:await asyncio.gather(*[cards(l,w,h) for w,h in((320,568),(360,740),(390,844),(412,915),(430,932),(440,956))])
        await b.close()
    node.kill();print('PASS' if not fails else 'FAILED',count-len(fails),'of',count);os._exit(bool(fails))
asyncio.run(main())
