# two buttons over the year block: what can change in a year / what I say, what it means. A press moves nothing on the page
import asyncio,functools,http.server,os,sys,threading
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bad=n=0
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
def ok(t,c,i=''):
    global bad,n
    n+=1
    if not c:bad+=1;print('FAIL',t,i)
POS="()=>[...document.querySelectorAll('.im-t button,.im-a,.im-a .btn,#final,#faq,.im-p')].map(e=>{const r=e.getBoundingClientRect();return[r.left,r.top,r.width,r.height].map(Math.round)}).concat([[scrollY,document.documentElement.scrollHeight]])"
SEE="()=>[...document.querySelectorAll('.im-p')].map(e=>getComputedStyle(e).visibility==='visible')"
LAY="""()=>{const R=e=>e.getBoundingClientRect(),s=R(document.querySelector('.imp')),t=[...document.querySelectorAll('.im-t button')].map(R),L=[...document.querySelectorAll('.im-p')].map(p=>[...p.querySelectorAll('.im-l')].map(e=>Math.round(R(e).bottom))),o=[];
if(Math.abs(t[0].left-s.left)>1||Math.abs(t[1].right-s.right)>1)o.push('edges');if(Math.abs(t[0].width-t[1].width)>1||Math.abs(t[0].top-t[1].top)>1||Math.abs(t[0].height-t[1].height)>1)o.push('buttons differ');
if(L[0].some((y,i)=>Math.abs(y-L[1][i])>1))o.push('lines '+JSON.stringify(L));document.querySelectorAll('.im-m .im-r:not(.im-h)').forEach(r=>{const m=r.querySelector('mark'),h=document.querySelector('.im-m .im-h .r'),b=R(r);if(Math.abs(R(m).left-R(h).left)>1)o.push('meaning not under its caption');[...r.querySelectorAll('.im-n,.im-c span')].forEach(e=>{const q=document.createRange();q.selectNodeContents(e);const x=R(q);if(x.right>s.right+1||x.bottom>b.bottom-3||x.top<b.top-1)o.push('text out: '+e.textContent)});const c=[...r.querySelectorAll('.im-c span')].map(e=>{const q=document.createRange();q.selectNodeContents(e);return R(q)});if(c[0].right>c[1].left-4&&c[0].bottom>c[1].top)o.push('texts touch: '+r.textContent)});
document.querySelectorAll('.im-t button').forEach(e=>{if(e.scrollWidth>e.clientWidth+1)o.push('button text cut')});if(document.documentElement.scrollWidth>screen.width)o.push('wide');return o}"""
async def main():
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
        for pg_ in('en/','get/'):
          for w,h,calm in((320,568,0),(360,740,0),(390,844,0),(430,932,0),(667,375,0),(711,700,0),(820,1100,0),(821,1100,0),(1024,768,0),(1366,768,0),(1440,900,1),(1920,1080,0)):
            m=w<700;c=await b.new_context(viewport={'width':w,'height':h},is_mobile=m,has_touch=m,reduced_motion='reduce' if calm else 'no-preference');await c.route(lambda u:not u.startswith('http://127.0.0.1'),lambda r:r.abort())
            g=await c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));await g.goto(f'http://127.0.0.1:{s.server_port}/{pg_}index.html?own');await g.wait_for_timeout(1300);t=f'{pg_}[{w}] '
            await g.evaluate("document.querySelectorAll('.ckb').forEach(e=>e.remove());document.querySelector('.im-t').scrollIntoView({block:'start'});scrollBy(0,-90)");await g.wait_for_timeout(2600)
            press=g.tap if m else g.click
            ok(t+'first the year',await g.evaluate(SEE)==[True,False]);a=await g.evaluate(POS);r=await g.evaluate(LAY);ok(t+'layout',not r,r)
            await press('#imB');await g.wait_for_timeout(60);ok(t+'opens at once',await g.evaluate(SEE)==[False,True]);await g.wait_for_timeout(1800);z=await g.evaluate(POS);ok(t+'a press moves nothing',a==z,[a,z])
            ok(t+'marked to the end',await g.evaluate("[...document.querySelectorAll('.im-m mark')].every(e=>getComputedStyle(e).backgroundSize.startsWith('100%'))"))
            await press('#imA');await g.wait_for_timeout(300);ok(t+'and back',await g.evaluate(SEE)==[True,False] and await g.evaluate(POS)==a)
            for k in range(9):await press('#imB' if k%2==0 else '#imA')
            await g.wait_for_timeout(200);ok(t+'fast presses, the last one counts',await g.evaluate(SEE)==[False,True] and await g.evaluate("[...document.querySelectorAll('.im-t button')].map(e=>e.getAttribute('aria-selected')).join()")=='false,true')
            if not m:
                await g.keyboard.press('ArrowLeft');await g.wait_for_timeout(100);ok(t+'arrow keys',await g.evaluate(SEE)==[True,False] and await g.evaluate("document.activeElement.id")=='imA' and await g.evaluate(POS)==a)
                await g.keyboard.press('End');await g.wait_for_timeout(100);ok(t+'End stays in the buttons',await g.evaluate(SEE)==[False,True] and await g.evaluate(POS)==a)
            ok(t+'percent stay right',await g.evaluate("[...document.querySelectorAll('.im-c.g b')].map(e=>e.textContent).join()")=='20%,25%,20%,15%,30%');ok(t+'no errors',not er,er);await c.close()
    print('checked',n,'FAILED',bad);sys.exit(bool(bad))
asyncio.run(main())
