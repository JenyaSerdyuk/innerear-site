# the scenes under a real trackpad movement (one gesture with a beginning and an end): the browser starts its own scroll, which page.mouse.wheel does not show
import asyncio,functools,http.server,os,sys,threading
from playwright.async_api import async_playwright
ROOT=os.environ.get('ROOT',os.path.dirname(os.path.dirname(os.path.abspath(__file__))));LG=os.environ.get('LANGS','en ru de es fr it pt zh ja ko hi ar').split();bad=n=0
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
def ok(t,c,i=''):
    global bad,n
    n+=1
    if not c:bad+=1;print('FAIL',t,i)
REC="()=>{window.__R=[];const s=document.querySelectorAll('.split .stage'),h=[...document.querySelectorAll('#intro .half,#final .half')],f=document.querySelector('#intro .flowwrap'),t0=performance.now(),id=window.__rid=(window.__rid||0)+1;(function k(){const m=h.map(e=>Math.abs(new DOMMatrix(getComputedStyle(e).transform).m41));__R.push([Math.round(performance.now()-t0),scrollY,s[0].getBoundingClientRect().top,s[1].getBoundingClientRect().top,m[0],m[2],+getComputedStyle(f).opacity]);if(id===__rid)requestAnimationFrame(k)})()}"
async def main():
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
        for l in LG:
            for w,h in((1440,900),(711,700),(390,844)) if l=='en' else ((1440,900),):
                for dist,sp in((300,300),(1500,1500),(3000,3000),(4000,6000)) if l=='en' else ((4000,6000),):
                    c=await b.new_context(viewport={'width':w,'height':h});await c.route(lambda u:not u.startswith('http://127.0.0.1'),lambda r:r.abort());g=await c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)))
                    await g.goto(f'http://127.0.0.1:{s.server_port}/{l}/index.html?own');await g.wait_for_timeout(2000);cd=await c.new_cdp_session(g);t=f'[{l} {w} {dist}/{sp}] '
                    pull=lambda d,v=sp:cd.send('Input.synthesizeScrollGesture',{'x':w//2,'y':h//2,'yDistance':-d,'speed':v,'gestureSourceType':'mouse','preventFling':True})
                    await g.evaluate(REC);await pull(dist);await g.wait_for_timeout(2600);R=await g.evaluate('__R')
                    ok(t+'opens',R[-1][4]>w*.4,R[-1]);ok(t+'the scene stands still while it opens',all(abs(r[2])<1 for r in R),max(R,key=lambda r:abs(r[2])));ok(t+'the picture is there',R[-1][6]>.99)
                    await pull(500,900);await g.wait_for_timeout(700);ok(t+'the next movement scrolls',await g.evaluate('scrollY')>200,await g.evaluate('scrollY'))
                    await g.evaluate(REC);await pull(-dist-600);await g.wait_for_timeout(2200);R=await g.evaluate('__R');ok(t+'closes on the way back',R[-1][4]<1 and R[-1][1]<=8,R[-1])
                    i=next((k for k,r in enumerate(R) if r[4]<w*.4),0);ok(t+'stands still while it closes',all(abs(r[2])<1 for r in R[i:]),max(R[i:],key=lambda r:abs(r[2])))
                    # the last scene: go to the end, close it, pull up
                    await g.evaluate("scrollTo(0,12)");await g.wait_for_timeout(2600);await g.evaluate("scrollTo(0,document.documentElement.scrollHeight)");await g.wait_for_timeout(1200);await pull(200,800);await g.wait_for_timeout(1900)
                    await g.evaluate(REC);await pull(-dist);await g.wait_for_timeout(1900);R=await g.evaluate('__R');k=[r for r in R if r[5]<w*.4];ok(t+'the last scene was closed',abs(R[0][5])<1 or R[0][5]>w*.4,R[0]);o=next((j for j,r in enumerate(R) if r[5]>w*.4),len(R)) if R[0][5]<1 else 0
                    ok(t+'the last scene opens before the page moves',all(abs(r[3])<1.5 for r in R[:o]),R[:o] and max(R[:o],key=lambda r:abs(r[3])));ok(t+'no errors',not er,er);await c.close()
        await b.close()
    print('checked',n,'FAILED',bad);sys.exit(bool(bad))
asyncio.run(main())
