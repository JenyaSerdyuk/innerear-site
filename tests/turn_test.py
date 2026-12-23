# Turning the phone keeps the place; the last scene when Safari's bars hide and show; colours for Safari's bars. ROOT=folder of the site, LANGS=en ru
import asyncio,os,sys,http.server,threading,functools,re
from playwright.async_api import async_playwright
ROOT=os.environ.get('ROOT',os.path.dirname(os.path.dirname(os.path.abspath(__file__))));LANGS=os.environ.get('LANGS','en ru ar ja').split();bad=n=0
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=ROOT));threading.Thread(target=S.serve_forever,daemon=True).start();U=f'http://127.0.0.1:{S.server_port}/'
def ok(t,c,i=''):
    global bad,n
    n+=1
    if not c:bad+=1;print('FAIL',t,i,flush=True)
async def page(b,l,w,h,bars=None):
    c=await b.new_context(viewport={'width':w,'height':h},is_mobile=True,has_touch=True)
    async def r(route):
        u=route.request.url
        if not u.startswith(U):return await route.abort()
        if bars is not None and u.endswith('index.html'):
            s=open(ROOT+'/'+l+'/index.html').read();sv,lv,dv=bars;s=s.replace('100svh',f'calc(100vh + {sv}px)').replace('100lvh',f'(100vh + {lv}px)').replace('100dvh',f'calc(100vh + {dv}px)');return await route.fulfill(body=s,content_type='text/html; charset=utf-8')
        await route.continue_()
    await c.route('**/*',r);await c.add_init_script("try{localStorage.setItem('ie_consent','necessary')}catch(e){}");p=await c.new_page();p.er=[];p.on('pageerror',lambda e:p.er.append(str(e)));await p.goto(U+l+'/index.html');await p.wait_for_timeout(1300);p.cd=await c.new_cdp_session(p);p.w=w;p.h=h;return p
async def swipe(p,up=True):
    T=lambda t,y:p.cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':p.w/2,'y':y}]})
    a=p.h*(.8 if up else .3);await T('touchStart',a)
    for i in range(1,9):await T('touchMove',a+(-1 if up else 1)*p.h*.05*i);await p.wait_for_timeout(14)
    await T('touchEnd',0);await p.wait_for_timeout(1400)
MARK="""()=>{const m=innerHeight*.4;let b=null,h=1e9;document.querySelectorAll('main section,main section>*,main .txt>*,main .im-r').forEach(e=>{const r=e.getBoundingClientRect();if(r.top<=m&&r.bottom>m&&r.height>0&&r.height<h){b=e;h=r.height}});window.__mk=b;return b?(b.className||b.tagName)+' '+b.textContent.trim().slice(0,30):null}"""
SEEN="()=>{const r=window.__mk.getBoundingClientRect(),F=document.querySelector('#final').getBoundingClientRect();return{seen:r.top<innerHeight*.75&&r.bottom>innerHeight*.1,top:Math.round(r.top),h:innerHeight,end:F.top<innerHeight*.5}}"
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for l in LANGS:
            for w,h in((390,844),(320,568)):
                p=await page(b,l,w,h);ok(f'[{l} {w}] the page is as wide as the phone',await p.evaluate('innerWidth')==w,await p.evaluate('innerWidth'));await swipe(p);await swipe(p)
                for q in('#flow','#hears','#life','#reserve','#faq','#contact')+(('#offer','#letter','#month') if l=='en' else ()):
                    await p.evaluate("q=>{const e=document.querySelector(q);scrollTo(0,e.getBoundingClientRect().top+scrollY+e.offsetHeight*.45-innerHeight*.4)}",q);await p.wait_for_timeout(420);mk=await p.evaluate(MARK)
                    for a,z in((h,w),(w,h)):
                        await p.set_viewport_size({'width':a,'height':z});await p.wait_for_timeout(1350);r=await p.evaluate(SEEN);ok(f'[{l} {w}] {q} stays after the turn to {a}x{z}',r['seen'] and not r['end'],[mk,r])
                # a finger right after the turn wins
                await p.evaluate("document.querySelector('#faq').scrollIntoView()");await p.wait_for_timeout(420);await p.set_viewport_size({'width':h,'height':w});await p.wait_for_timeout(100);y0=await p.evaluate('scrollY');p.w,p.h=h,w;await swipe(p,False);y=await p.evaluate('scrollY');await p.wait_for_timeout(1200);ok(f'[{l} {w}] a swipe after the turn is not undone',abs(await p.evaluate('scrollY')-y)<40 and y<y0,[y0,y,await p.evaluate('scrollY')])
                # top stays top, last scene stays last
                p.w,p.h=w,h;await p.set_viewport_size({'width':w,'height':h});await p.wait_for_timeout(1300);await p.evaluate("scrollTo(0,1e7)");await p.wait_for_timeout(900)
                for a,z in((h,w),(w,h)):await p.set_viewport_size({'width':a,'height':z});await p.wait_for_timeout(1350);r=await p.evaluate("[Math.round(document.querySelector('#final').getBoundingClientRect().top),document.getElementById('foot').classList.contains('show')]");ok(f'[{l} {w}] the black screen stays after the turn',r[0]<=1 and not r[1],r)
                ok(f'[{l} {w}] no script errors',not p.er,p.er);await p.context.close()
            # Safari's bars: hidden (the screen is 82 px taller than 100svh) and shown (82 px shorter than 100lvh)
            for name,bars in(('bars hidden',(-82,0,0)),('bars shown',(0,82,0))):
                p=await page(b,l,390,844,bars);t=f'[{l} {name}] ';await p.evaluate("scrollTo(0,1e7)");await p.wait_for_timeout(1500)
                R="()=>{const f=document.querySelector('#final'),s=f.querySelector('.stage').getBoundingClientRect(),q=e=>getComputedStyle(e).backgroundColor;return{top:Math.round(f.getBoundingClientRect().top),stage:[Math.round(s.top),Math.round(s.bottom)],h:innerHeight,html:q(document.documentElement),body:q(document.body),tc:document.querySelector('meta[name=theme-color]').content,buy:Math.round(document.querySelector('#final .fbuy').getBoundingClientRect().bottom)}}"
                r=await p.evaluate(R);ok(t+'the last scene fills the screen',r['top']<=0 and r['stage'][0]<=0 and r['stage'][1]>=r['h'],r);ok(t+'Buy is on the screen',r['buy']<=r['h'],r);ok(t+'dark behind the bars',r['html']==r['body']=='rgb(10, 10, 10)' and r['tc']=='#0a0a0a',r)
                for _ in range(2):await swipe(p)
                r=await p.evaluate(R);ok(t+'a swipe closes it',await p.evaluate("document.getElementById('foot').classList.contains('show')"),r);ok(t+'white behind the bars when it is shut','10, 10, 10' not in r['html']+r['body'] and r['tc']=='#ffffff',r)
                await swipe(p,False);r=await p.evaluate(R);ok(t+'a swipe up opens it again',not await p.evaluate("document.getElementById('foot').classList.contains('show')"),r)
                for _ in range(3):await swipe(p,False)
                r=await p.evaluate(R);ok(t+'white in the middle of the page','10, 10, 10' not in r['html']+r['body'] and r['tc']=='#ffffff',r);await p.context.close()
        await b.close();print('PASS' if not bad else 'FAILED',n-bad,'of',n)
asyncio.run(main())
