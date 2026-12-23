import asyncio
import os,http.server,threading,functools
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
def serve(d):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=d));threading.Thread(target=s.serve_forever,daemon=True).start();return s.server_port
bad=0
def ok(n,c,i=''):
    global bad
    if not c:bad+=1
    print('ok  ' if c else 'FAIL',n,i if not c else '')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);port=serve(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        for w,h,m in((320,568,1),(360,740,1),(390,844,1),(430,932,1),(667,375,1),(768,1024,1),(1024,768,0),(1366,768,0),(1440,900,0),(1920,1080,0)):
            c=await b.new_context(viewport={'width':w,'height':h},is_mobile=bool(m),has_touch=bool(m));await c.route(lambda u:not u.startswith('http://127.0.0.1'),lambda r:r.abort());await c.add_init_script("try{localStorage.setItem('ie_consent','necessary')}catch(e){}")
            pg=await c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)));await pg.goto(f'http://127.0.0.1:{port}/en/index.html');await pg.wait_for_timeout(1300);n=f'[{w}] '
            r=await pg.evaluate("""()=>{const q=s=>document.querySelector(s).getBoundingClientRect(),W=q('.wrap'),st=getComputedStyle(document.querySelector('.wrap')),L=W.left+parseFloat(st.paddingLeft),R=W.right-parseFloat(st.paddingRight);const o=[];document.querySelectorAll('.bx,.bx *,#letter,#letter *,.imp,.imp *,.b3,.b3 *,.soc *').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&(r.right>R+1.5||r.left<L-1.5))o.push(e.className+' '+e.tagName+' '+Math.round(r.left)+'-'+Math.round(r.right))});return{L,R,frames:['.bx','#letter','.imp'].map(s=>[q(s).left-L,q(s).right-R]),o:o.slice(0,5),ov:document.documentElement.scrollWidth-innerWidth,num:[...document.querySelectorAll('.im-c b')].filter(e=>e.scrollWidth>e.clientWidth+1).length}}""")
            ok(n+'same width as the rest',all(abs(x)<1.5 for f in r['frames'] for x in f),r['frames']);ok(n+'nothing sticks out',not r['o'] and r['ov']<=0 and not r['num'],r)
            ok(n+'counts not started above',await pg.evaluate("!document.querySelector('.imp').classList.contains('on')"))
            ok(n+'framed blocks are never empty',await pg.evaluate("[...document.querySelectorAll('.bx,.bx *,#letter .txt *,.imp *')].every(e=>getComputedStyle(e).opacity==='1'||e.closest('#letter.rv')===document.getElementById('letter'))"))
            ok(n+'the example agrees with the demo (one year: 52-70% better)',await pg.evaluate("[...document.querySelectorAll('.im-c.g b')].every(e=>{const k=100*(1-e.dataset.b/e.dataset.a);return k>=52&&k<=71})"))
            await pg.evaluate("document.querySelector('.im-g').scrollIntoView({block:'center'})");await pg.wait_for_timeout(2300)
            ok(n+'counts end right',await pg.evaluate("[...document.querySelectorAll('.im-c.g b')].map(e=>e.textContent).join()==='3,5,31%,2,52'"))
            if w in(390,1440):await pg.evaluate("document.querySelector('.im-a').scrollIntoView({block:'end'})");await pg.wait_for_timeout(500);await pg.screenshot(path=f'/tmp/r_{w}_m.png')
            for s in('.bx .btn','.im-a .btn'):
                await pg.evaluate("s=>document.querySelector(s).scrollIntoView({block:'center'})",s);await pg.wait_for_timeout(500);await pg.click(s);await pg.wait_for_timeout(400);ok(n+s+' opens the order',await pg.evaluate("!document.getElementById('co').hidden"));await pg.keyboard.press('Escape');await pg.wait_for_timeout(700);ok(n+s+' closes',await pg.evaluate("document.getElementById('co').hidden"))
            # last screen
            await pg.evaluate("document.documentElement.scrollTop=1e7");await pg.wait_for_timeout(1500)
            if m:
                cd=await c.new_cdp_session(pg)
                for _ in range(3):
                    T=lambda t,y:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':w/2,'y':y}]})
                    await T('touchStart',h*.8)
                    for i in range(8):await T('touchMove',h*(.8-.06*i));await pg.wait_for_timeout(12)
                    await T('touchEnd',0);await pg.wait_for_timeout(1300)
            else:
                await pg.mouse.move(w/2,h/2)
                for _ in range(3):
                    for v in(60,90,60):await pg.mouse.wheel(0,v);await pg.wait_for_timeout(20)
                    await pg.wait_for_timeout(1300)
            ok(n+'last screen shut',await pg.evaluate("document.getElementById('foot').classList.contains('show')"))
            hid=await pg.evaluate("document.getElementById('fmL').hidden");await pg.click('#fmB');await pg.wait_for_timeout(250)
            r=await pg.evaluate("()=>{const l=document.getElementById('fmL'),a=[...l.querySelectorAll('a')];return[!l.hidden,a.map(e=>e.textContent).join(),a.every(e=>{const r=e.getBoundingClientRect(),t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return r.left>=0&&r.right<=innerWidth&&r.bottom<=innerHeight&&e.contains(t)})]}")
            ok(n+'menu',hid and r==[True,'Partner program,Legal,Cookies',True],r)
            if w in(390,1440):await pg.screenshot(path=f'/tmp/r_{w}_f.png')
            await pg.keyboard.press('Escape');ok(n+'Escape closes it',await pg.evaluate("document.getElementById('fmL').hidden"));await pg.click('#fmB');await pg.mouse.click(8,h-8);ok(n+'press outside closes it',await pg.evaluate("document.getElementById('fmL').hidden"))
            await pg.click('#fmB');await pg.click('#fmL .ckl');await pg.wait_for_timeout(500);ok(n+'cookie settings open',await pg.evaluate("[...document.querySelectorAll('.ckb')].some(e=>e.offsetHeight)"))
            await pg.evaluate("document.querySelector('.ckb button:last-of-type').click()");await pg.wait_for_timeout(300)
            await pg.click('#foot > a');await pg.wait_for_timeout(3200);ok(n+'back to top',await pg.evaluate("scrollY<20"),await pg.evaluate('scrollY'));ok(n+'no script errors',not er,er);await c.close()
        await b.close();print('FAILED',bad)
asyncio.run(main())
