# The last scene: a pull up on the closed scene opens it, and the page does not move until it is open; the next movement scrolls.
# ROOT is taken by ui_test.py; LANGS="en ru" picks the languages
import os,asyncio
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ui_test.py')).read().split('async def main')[0]
exec(src)
from playwright.async_api import async_playwright
LG=os.environ.get('LANGS','en').split()
WATCH="""()=>{const f=document.querySelector('#final'),h=f.querySelector('.half'),b=[];let run=true;(function s(){if(!run)return;b.push([Math.round(f.getBoundingClientRect().top),Math.abs(new DOMMatrix(getComputedStyle(h).transform).m41)]);requestAnimationFrame(s)})();window.__stop=()=>{run=false;const w=innerWidth/2-3,i=b.findIndex(x=>x[1]>=w);return{open:i,early:Math.max(...b.slice(0,i<0?b.length:i+1).map(x=>x[0])),last:b[b.length-1],n:b.length}}}"""
async def shut(pg):
    for _ in range(4):
        await pg.evaluate("scrollTo(0,document.documentElement.scrollHeight)");await pg.wait_for_timeout(900)
        await move(pg,1);await pg.wait_for_timeout(1500)
        s=await st(pg)
        if s['h'][2]==0:return True
    return False
async def drag(pg,dist,steps,gap,hold=0,lift=True):
    T=lambda t,y:pg.cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':pg.w/2,'y':y}]})
    a=pg.h*.2;await T('touchStart',a)
    for i in range(1,steps+1):await T('touchMove',a+dist*pg.h*i/steps);await pg.wait_for_timeout(gap)
    if hold:await pg.wait_for_timeout(hold)
    if lift:await T('touchEnd',0)
async def wheel(pg,vals,gap):
    await pg.mouse.move(pg.w/2,pg.h/2)
    for v in vals:await pg.mouse.wheel(0,v);await pg.wait_for_timeout(gap)
async def case(b,l,size,name,go):
    pg=await page(b,l+'/',size);n=f'[{l} {size} {name}] '
    await move(pg,1);await pg.wait_for_timeout(1500)
    if not await shut(pg):ok(n+'the scene closes at the end',False,await st(pg));await pg.context.close();return
    await pg.evaluate(WATCH);await go(pg);await pg.wait_for_timeout(1500);r=await pg.evaluate('__stop()')
    ok(n+'the pull opens the scene',r['open']>=0,r);ok(n+'the page stands while it opens',r['early']<=2,r)
    if name!='two quick pulls':ok(n+'the page still stands after this pull',r['last'][0]<=2,r)
    y=await pg.evaluate('scrollY');await move(pg,-1);await pg.wait_for_timeout(700);y2=await pg.evaluate('scrollY');ok(n+'the next movement scrolls up',y2<y-100,(y,y2))
    ok(n+'it closes again',await shut(pg));ok(n+'no errors',not pg.errs,pg.errs[:2]);await pg.context.close()
TOUCH={'slow pull':lambda p:drag(p,.5,30,16),'flick':lambda p:drag(p,.6,4,8),'short pull':lambda p:drag(p,.12,6,16),'finger stays':lambda p:drag(p,.6,20,16,1500)}
async def two(p):await drag(p,.6,5,8);await p.wait_for_timeout(60);await drag(p,.6,5,8)
TOUCH['two quick pulls']=two
WHEEL={'trackpad':lambda p:wheel(p,[-8,-30,-80,-120,-110,-95,-80,-66,-54,-44,-36,-29,-23,-18,-14,-11,-8,-6,-4,-3,-2,-1,-1],30),'mouse notches':lambda p:wheel(p,[-120]*3,60),'one notch':lambda p:wheel(p,[-120],10)}
for k in('ArrowUp','PageUp','Shift+Space'):WHEEL[k]=lambda p,k=k:p.keyboard.press(k)
async def home(b,size):
    pg=await page(b,'en/',size);await move(pg,1);await pg.wait_for_timeout(1500);ok(f'[{size}] closes',await shut(pg));await pg.keyboard.press('Home');await pg.wait_for_timeout(2500);ok(f'[{size}] Home from the closed scene reaches the top',await pg.evaluate('scrollY')<=2,await pg.evaluate('scrollY'))
    await shut(pg)
    for _ in range(40):await pg.keyboard.press('PageUp');await pg.wait_for_timeout(350)
    ok(f'[{size}] Page Up walks to the top',await pg.evaluate('scrollY')<=2,await pg.evaluate('scrollY'))
    # the button up in the closed scene and the photo window
    await shut(pg);await pg.click('#foot > a');await pg.wait_for_timeout(1500);ok(f'[{size}] back to top',await pg.evaluate('scrollY')<=2);await pg.context.close()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox']);jobs=[]
        for l in LG:
            for s in('390','320') if l=='en' else('390',):jobs+=[case(b,l,s,k,f) for k,f in TOUCH.items() if l=='en' or k in('flick','slow pull')]
            jobs+=[case(b,l,'1440',k,f) for k,f in WHEEL.items() if l=='en' or k=='trackpad']
        if 'en' in LG:jobs+=[home(b,'1440')]
        for j in jobs:
            try:await j
            except Exception as e:ok('crash',False,repr(e)[:300])
        await b.close()
    node.kill();print('PASS' if not fails else 'FAILED',count-len(fails),'of',count);os._exit(bool(fails))
asyncio.run(main())
