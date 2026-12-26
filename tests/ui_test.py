# The real pages in a real Chrome (touch phones, tablet, computers). Requests go to tests/local-server.mjs, nothing leaves this computer.
import asyncio,sys,os,json,http.server,threading,functools,subprocess,urllib.request
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));CHROME=os.environ.get('CHROME','/usr/bin/google-chrome')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=ROOT));threading.Thread(target=srv.serve_forever,daemon=True).start();U=f'http://127.0.0.1:{srv.server_port}/'
NP=srv.server_port+1 if srv.server_port<65000 else 40123;node=subprocess.Popen(['node','--no-warnings',ROOT+'/tests/local-server.mjs','serve',str(NP)],stdout=subprocess.PIPE);node.stdout.readline()
def call(path,data=None,h={}):
    try:
        with urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{NP}/{path}',data=data,headers=h)) as r:return r.status,r.read().decode()
    except urllib.error.HTTPError as e:return e.code,e.read().decode()
rows=lambda:json.loads(call('rows')[1])
SZ={'phone-side':(667,375,1),'320':(320,568,1),'390':(390,844,1),'768':(768,1024,1),'land':(760,375,1),'360':(360,740,1),'430':(430,932,1),'1366':(1366,768,0),'1440':(1440,900,0),'1920':(1920,1080,0)}
LANGS=os.environ.get('LANGS','en ru de es fr it pt zh ja ko hi ar').split()
fails=[];count=0
def ok(name,cond,info=''):
    global count;count+=1
    if not cond:fails.append(name);print('FAIL',name,info,flush=True)
ST="()=>({y:Math.round(scrollY),max:document.documentElement.scrollHeight-innerHeight,h:[...document.querySelectorAll('.half')].map(e=>Math.round(new DOMMatrix(getComputedStyle(e).transform).m41)),lock:document.documentElement.classList.contains('scene-lock'),ov:document.documentElement.scrollWidth-innerWidth})"
async def page(b,path,size,wait=1500,js='',cookies=True):
    w,h,m=SZ[size];c=await b.new_context(viewport={'width':w,'height':h},is_mobile=bool(m),has_touch=bool(m))
    await c.route(lambda u:not u.startswith('http://127.0.0.1'),lambda r:r.abort())
    await c.add_init_script(("try{localStorage.setItem('ie_consent','necessary')}catch(e){};" if cookies else '')+js)
    pg=await c.new_page();pg.mob,pg.w,pg.h,pg.errs,pg.ext=bool(m),w,h,[],[]
    pg.on('pageerror',lambda e:pg.errs.append(str(e)[:200]));pg.on('request',lambda r:pg.ext.append(r.url) if not r.url.startswith(('http://127.0.0.1','data:','blob:')) else None)
    pg.on('response',lambda r:pg.errs.append(f'{r.status} {r.url}') if r.status>=400 and 'favicon' not in r.url else None)
    await pg.goto(U+path);await pg.wait_for_timeout(wait);iw=await pg.evaluate('innerWidth')
    # comparing the page with innerWidth proves nothing on a phone: a too wide page makes innerWidth bigger as well
    if m and iw!=w:ok(f'[{path} {size}] the page is as wide as the phone',False,iw)
    pg.cdp=await c.new_cdp_session(pg);return pg
async def move(pg,d,k=1,wait=120,dist=.5,steps=8):
    for _ in range(k):
        if pg.mob:
            a=pg.h*(.8 if d>0 else .25);z=a-d*pg.h*dist
            T=lambda t,y:pg.cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':pg.w/2,'y':y}]})
            await T('touchStart',a)
            for i in range(1,steps+1):await T('touchMove',a+(z-a)*i/steps);await pg.wait_for_timeout(12)
            await T('touchEnd',0)
        else:
            await pg.mouse.move(pg.w*.5,pg.h*.5)
            for v in (30,80,110,80,30):await pg.mouse.wheel(0,v*d);await pg.wait_for_timeout(14)
        await pg.wait_for_timeout(wait)
st=lambda pg:pg.evaluate(ST)
opened=lambda s:abs(s['h'][0])>40
async def until(pg,f,ms=5000):
    for _ in range(ms//50):
        s=await st(pg)
        if f(s):return s
        await pg.wait_for_timeout(50)
    return await st(pg)
async def scroll(b,size):
    pg=await page(b,'en/',size,js='window.__iw=new Set;(function f(){__iw.add(innerWidth);if(performance.now()<3000)requestAnimationFrame(f)})();');n=f'[{size}] ';iw=await pg.evaluate('[...__iw]');ok(n+'the page keeps its width while it loads',iw==[pg.w] or iw[-1:]==[pg.w] and len(iw)<=2 and 980 in iw,iw);s=await st(pg);ok(n+'starts closed at the top',s['y']==0 and not opened(s),s);ok(n+'no sideways scroll',s['ov']<=0,s)
    # first movement opens, the next one scrolls
    t0=await pg.evaluate('performance.now()');await move(pg,1);s=await until(pg,lambda s:opened(s) and not s['lock'],4000);ok(n+'first movement opens',opened(s) and not s['lock'],s);t1=await pg.evaluate('performance.now()')
    await move(pg,1);s=await until(pg,lambda s:s['y']>40,1500);t2=await pg.evaluate('performance.now()');ok(n+'second movement scrolls',s['y']>40,s);print(n,'first movement to real scrolling, ms',round(t2-t0),flush=True);ok(n+'under 2.2 s',t2-t0<2200,t2-t0)
    # keys straight after the wheel
    if not pg.mob:
        await move(pg,1,2,30);await pg.keyboard.press('End');s=await until(pg,lambda s:s['y']>=s['max']-2);ok(n+'End after the wheel',s['y']>=s['max']-2,s)
        await pg.wait_for_timeout(1500);await pg.keyboard.press('Home');s=await until(pg,lambda s:s['y']<=2);ok(n+'Home',s['y']<=2,s)
        await pg.wait_for_timeout(1500);await move(pg,1);await pg.wait_for_timeout(1500);y=(await st(pg))['y'];await pg.keyboard.press('PageDown');s=await until(pg,lambda s:s['y']>y+300);ok(n+'PageDown',s['y']>y+300,s)
    # keys on the closed first screen; Back and then Forward
    if not pg.mob:
        for k in('End','PageDown',' '):
            q=await page(b,'en/',size);await q.keyboard.press(k);s=await until(q,(lambda s:s['y']>=s['max']-2) if k=='End' else (lambda s:opened(s) and not s['lock']),5000);ok(n+f'{k!r} on the closed screen',s['y']>=s['max']-2 if k=='End' else opened(s) and not s['lock'],s);await q.context.close()
        q=await page(b,'en/',size);await q.keyboard.press('Tab');ok(n+'Tab does not go into the hidden menu',await q.evaluate("!document.activeElement.closest('#nav')"));await q.context.close()
    # five passes there and back: the same place always looks the same (WEB-04)
    ref={}
    for q in range(0,21):await pg.evaluate("q=>scrollTo(0,q/20*(document.documentElement.scrollHeight-innerHeight))",q);await pg.wait_for_timeout(250)   # everything has appeared once
    await pg.wait_for_timeout(1500)
    for i in range(5):
        for q in (0,.25,.5,.75,1,.75,.5,.25,0):
            await pg.evaluate("q=>{const m=document.documentElement.scrollHeight-innerHeight;scrollTo(0,Math.round(m*q))}",q);await pg.wait_for_timeout(1500 if q in(0,1) else 260)
            r=await pg.evaluate("()=>[scrollY,...[...document.querySelectorAll('main section,#flow,.bcard,.hb')].map(e=>e.getBoundingClientRect().top)].map(Math.round)")
            if q in ref:ok(n+f'pass {i} at {q}: same picture',max(abs(a-b) for a,b in zip(r,ref[q]))<=2,(r[:4],ref[q][:4]))
            else:ref[q]=r
    # bottom: curtains, up again
    await pg.evaluate("scrollTo(0,1e6)");await pg.wait_for_timeout(1600);await move(pg,1,2,900);s=await st(pg);ok(n+'bottom reached',s['y']>=s['max']-2,s)
    y=s['y'];await move(pg,-1);await pg.wait_for_timeout(700);await move(pg,-1);s=await until(pg,lambda s:s['y']<y-60,1500);ok(n+'up from the last screen',s['y']<y-60,s)
    await move(pg,-1,3);await move(pg,1,2);await move(pg,-1,2);s=await st(pg);ok(n+'zigzag leaves it free',not s['lock'],s)
    # menu jumps, both ways
    await pg.wait_for_timeout(900)   # a real finger on the menu stops the momentum of the last swipe; a click from a script does not
    if await pg.evaluate("getComputedStyle(document.getElementById('nav')).display!=='none'"):
        for h in await pg.evaluate("[...new Set([...document.querySelectorAll('a[data-scroll]')].map(a=>a.getAttribute('href')))].filter(h=>h.length>1&&document.querySelector(h)&&!['#reserve','#top'].includes(h))"):
            await pg.evaluate("h=>document.querySelector(`a[data-scroll][href=\"${h}\"]`).click()",h);await pg.wait_for_timeout(2100);r=await pg.evaluate("h=>{const r=document.querySelector(h).getBoundingClientRect();return[r.top,r.bottom,innerHeight,scrollY,document.documentElement.scrollHeight-innerHeight]}",h);ok(n+'menu '+h,-10<=r[0]<r[2]*.6 or r[3]>=r[4]-2,r)
    # reload keeps the place
    await pg.evaluate("scrollTo(0,2500)");await pg.wait_for_timeout(500);y=(await st(pg))['y'];await pg.reload();await pg.wait_for_timeout(1900);s=await st(pg);ok(n+'reload keeps the place',abs(s['y']-y)<=3 and opened(s) and not s['lock'],(y,s))
    await move(pg,1);s2=await st(pg);ok(n+'free after reload',s2['y']>s['y']+40,s2)
    # away and back
    await pg.goto(U+'legal/en/cookies.html');await pg.go_back();await pg.wait_for_timeout(1900);s3=await st(pg);ok(n+'browser Back keeps the place',abs(s3['y']-s2['y'])<250 and s3['y']>800,(s2,s3))
    # back to top closes everything
    a=pg.locator('a[href="#top"]').last
    if await a.count():await pg.wait_for_timeout(1000);await a.evaluate('e=>e.click()');await pg.wait_for_timeout(2600);s=await st(pg);ok(n+'back to top shows the first screen',s['y']==0 and not opened(s),s)
    # turned phone
    if pg.mob:
        await move(pg,1);await pg.wait_for_timeout(1500);await move(pg,1,3);await pg.set_viewport_size({'width':pg.h,'height':pg.w});await pg.wait_for_timeout(900);s=await st(pg);ok(n+'turned: no sideways scroll',s['ov']<=0 and not s['lock'],s)
    ok(n+'no page errors',not pg.errs,pg.errs[:3]);ok(n+'nothing loaded from other sites',not pg.ext,pg.ext[:3]);await pg.context.close()
async def recorder(b):
    # the seconds on the recorder and, on phones, the red dot that enters a different block every time
    for size in SZ:
        pg=await page(b,'en/',size,js="window.__L=[];");n=f'[{size}] ';await pg.evaluate("()=>{const h=__hit;window.__hit=k=>{__L.push(k);h(k)}}");await move(pg,1);await pg.wait_for_timeout(1300)
        T=lambda:pg.evaluate("(document.querySelector('.itime').textContent).split(':').reduce((a,x)=>a*60+ +x,0)")
        a=await T();ok(n+'clock starts at 4:19',a==259,a);await pg.wait_for_timeout(9000);z=await T();ok(n+'clock goes on',266<=z<=270,z)
        r=await pg.evaluate("()=>{const a=document.querySelector('.itime').getBoundingClientRect(),b=document.querySelector('#flowsvg .plate').getBoundingClientRect();return[(a.left-b.left)/b.width-.349,(a.top-b.top)/b.height-.038]}");ok(n+'clock sits on its place',max(map(abs,r))<.01,r)
        if await pg.evaluate('__ph()'):L=await pg.evaluate('__L');ok(n+'the dot enters different blocks',len(L)>=2 and all(x!=y for x,y in zip(L,L[1:])),L)
        await pg.evaluate('scrollTo(0,2500)');await pg.wait_for_timeout(600);a=await T();await pg.wait_for_timeout(1500);ok(n+'clock waits off screen',await T()==a);ok(n+'no errors (recorder)',not pg.errs,pg.errs);await pg.context.close()
async def rest(b):
    # nothing runs while the page rests; reduced motion works
    for size in('390','1440'):
        pg=await page(b,'en/',size,js="window.__n=0;{const r=requestAnimationFrame.bind(window);window.requestAnimationFrame=f=>r(t=>{__n++;f(t)})}")
        for name,q in(('closed',0),('middle',.45),('end',1)):
            await pg.evaluate("q=>scrollTo(0,q*(document.documentElement.scrollHeight-innerHeight))",q);await pg.wait_for_timeout(5000);a=await pg.evaluate('__n');await pg.wait_for_timeout(1500);z=await pg.evaluate('__n');ok(f'[{size}] at rest: {name}',z-a<=3,z-a);
            if q:ok(f'[{size}] {name}: the first scene stands still',await pg.evaluate("document.getAnimations().filter(a=>a.playState==='running'&&a.effect.target.closest('#intro')).length")==0)
        await pg.context.close()
    # flying phrases never lie on each other
    for l in('en','de'):
        pg=await page(b,l+'/','390');await move(pg,1);await pg.wait_for_timeout(2000);h=0
        for _ in range(30):await pg.wait_for_timeout(300);h+=await pg.evaluate("()=>{const R=[...document.querySelectorAll('.fwl span')].filter(e=>+getComputedStyle(e).opacity>.25).map(e=>e.getBoundingClientRect());let n=R.length?0:.001;for(let i=0;i<R.length;i++)for(let j=i+1;j<R.length;j++)if(Math.min(R[i].right,R[j].right)-Math.max(R[i].left,R[j].left)>4&&Math.min(R[i].bottom,R[j].bottom)-Math.max(R[i].top,R[j].top)>4)n=1;return n}")
        ok(l+': phrases do not overlap',h<.02,h);await pg.context.close()
    pg=await page(b,'en/','390');await pg.emulate_media(reduced_motion='reduce');await pg.reload();await pg.wait_for_timeout(1500);await move(pg,1);await pg.wait_for_timeout(1600);await move(pg,1,2);s=await st(pg);ok('reduced motion scrolls',s['y']>100 and not pg.errs,(s,pg.errs));await pg.context.close()
async def checkout(b,size,path='en/'):
    n=f'[{size} {path}] co: ';call('reset');mode={'m':'ok'};seen=[];pg=await page(b,path,size)
    async def gas(r):
        d=r.request.post_data;seen.append(d);m=mode['m']
        H={'access-control-allow-origin':'*'}
        if m=='slow':await asyncio.sleep(.6)
        if m=='offline':return await r.abort()
        if m=='html':return await r.fulfill(status=200,headers=H,content_type='text/html',body='<html>ok</html>')
        if m=='ok-text':return await r.fulfill(status=200,headers=H,content_type='text/plain',body='ok')
        if m=='alien':return await r.fulfill(status=200,headers=H,content_type='application/json',body='{"saved":true,"id":"11111111-1111-4111-8111-111111111111"}')
        if m=='500':return await r.fulfill(status=500,headers=H,body='{"saved":true}')
        c,t=call('gas',d.encode())
        if m=='lost':return await r.abort()
        await r.fulfill(status=c,headers=H,content_type='application/json',body=t)
    await pg.context.route('https://script.google.com/**',gas)
    await move(pg,1);await pg.wait_for_timeout(1500);await pg.evaluate("scrollTo(0,1800)");await pg.wait_for_timeout(500);y=(await st(pg))['y']
    vis="()=>!document.getElementById('co').hidden"
    async def open_():
        await pg.evaluate("[...document.querySelectorAll('a[href=\"#reserve\"]')].find(a=>!a.closest('#co')).click()");await pg.wait_for_timeout(350)
    await open_();ok(n+'opens',await pg.evaluate(vis))
    r=await pg.evaluate("()=>{const q=s=>document.querySelector(s).getBoundingClientRect(),c=q('#coCt'),g=q('#coGo');return{c:[c.top,c.bottom],g:[g.top,g.bottom],h:innerHeight,ov:document.querySelector('.co-card').scrollWidth-document.querySelector('.co-card').clientWidth}}");ok(n+'contact and button in view',r['c'][0]>=0 and r['c'][1]<=r['g'][0]+1 and r['g'][1]<=r['h']+1 and r['ov']<=0,r)
    await pg.go_back();await pg.wait_for_timeout(300);s=await st(pg);ok(n+'Back closes, page stays',not await pg.evaluate(vis) and abs(s['y']-y)<=2 and path in pg.url,(s,y,pg.url))
    await pg.go_forward();await pg.wait_for_timeout(400);ok(n+'Forward brings the window back',await pg.evaluate(vis));await pg.wait_for_timeout(300);await pg.click('.co-x');await pg.wait_for_timeout(400);ok(n+'and the cross closes it',not await pg.evaluate(vis))
    await open_();await pg.keyboard.press('Escape');await pg.wait_for_timeout(300);ok(n+'Escape closes',not await pg.evaluate(vis));ok(n+'focus returns',await pg.evaluate("document.activeElement.getAttribute('href')==='#reserve'"))
    await open_();await pg.wait_for_timeout(300);await pg.mouse.click(4,4);await pg.wait_for_timeout(300);ok(n+'tap outside closes',not await pg.evaluate(vis));await open_()
    for i in range(24):await pg.keyboard.press('Tab')
    ok(n+'Tab stays inside',await pg.evaluate("document.getElementById('co').contains(document.activeElement)"))
    # every combination of plan, quantity and payment against the server's own count
    num=lambda t:int(''.join(x for x in t if x.isdigit()) or 0);ru=path=='ru/'
    M=dict(full=12990,dep=6450,list=21490,s=10) if ru else dict(full=139,dep=69,list=229,s=1);rd=lambda v:int(v/M['s']+.5)*M['s']
    calc=lambda u,m,q:rd(rd(u*.92 if m=='crypto' else u)*q*[1,.9,.8][q-1])
    for plan in('full','dep'):
        if await pg.get_attribute(f'[data-plan="{plan}"]','aria-checked')!='true':await pg.evaluate("p=>document.querySelector(`#co [data-plan=\"${p}\"]`).click()",plan)
        for q in(1,2,3):
            for m in('card',):
                await pg.evaluate("([q,m])=>{document.querySelector(`#co [data-qs=\"${q}\"]`).click()}",[q,m]);t=await pg.evaluate("[document.getElementById('coGo').textContent,document.getElementById('coSum').hidden,[...document.querySelectorAll('#coSum b')].map(b=>b.textContent)]")
                now=calc(M[plan],m,q);tot=calc(M['list'],m,q);ok(n+f'{plan} {q} {m}',num(t[0])==now and (t[1] if plan=='full' else [num(x) for x in t[2]]==[tot,now,tot-now]),(t,now,tot))
    r=await pg.evaluate("()=>new Promise(ok=>{const q=()=>[...document.querySelectorAll('#co [data-qs]')].findIndex(b=>b.getAttribute('aria-checked')==='true'),was=q(),b=document.querySelector('#co [data-qs=\"1\"]').getBoundingClientRect(),x=b.left+b.width/2,y=b.top+b.height/2;document.querySelector('.co-x').click();const under=document.elementFromPoint(x,y);document.querySelector('a[href=\"#reserve\"]').click();setTimeout(()=>ok([!document.getElementById('co').contains(under),!document.getElementById('co').hidden,q()===was]),600)})");ok(n+'Buy pressed while the window is closing: opens again, the choice is kept',r==[True,True,True],r)
    ok(n+'no crypto anywhere',await pg.evaluate("!document.querySelector('[data-cm],[data-pm],#pay,#payp')&&!/bitcoin|usdt|\\bcrypto\\b|крипт/i.test(document.body.innerText)"))
    # wrong contacts
    for v in('','abc','a@b','123','++++++++'):
        await pg.fill('#coCt',v);await pg.click('#coGo');await pg.wait_for_timeout(60);ok(n+f'refuses "{v}"',await pg.inner_text('#coErr')!='' and not seen,(v,len(seen)))
    # failures: no false "received", the text stays, a repeat keeps the number
    await pg.fill('#coCt','test@example.org')
    for m in('offline','html','ok-text','alien','500'):
        mode['m']=m;await pg.click('#coGo');await pg.wait_for_timeout(350);ok(n+f'{m}: honest failure',await pg.is_hidden('#coDone') and await pg.inner_text('#coErr')!='' and await pg.input_value('#coCt')=='test@example.org' and await pg.is_enabled('#coGo'))
    ok(n+'no rows after failures',len(rows()['Preorders'])==0)
    mode['m']='lost';await pg.click('#coGo');await pg.wait_for_timeout(350);ok(n+'answer lost: failure',await pg.is_hidden('#coDone'))
    mode['m']='slow';k=len(seen);await pg.evaluate("()=>{const g=document.getElementById('coGo');g.click();g.click();g.click()}");await pg.wait_for_timeout(1100)
    ok(n+'triple click, one request',len(seen)==k+1,len(seen)-k);ok(n+'success after the receipt',await pg.is_visible('#coDone') and 'test@example.org' in await pg.inner_text('#coDoneP'))
    ids={dict(p.split('=',1) for p in d.split('&'))['id'] for d in seen};R=rows()['Preorders'];ok(n+'one number, one row',len(ids)==1 and len(R)==2,(ids,R))
    row=dict(zip(R[0],R[1])) if len(R)>1 else {};ok(n+'the row is right',row.get('plan')=='dep' and row.get('qty')==3 and row.get('pay')=='card' and row.get('now')==calc(M['dep'],'card',3) and row.get('total')==calc(M['list'],'card',3),row)
    ev=await pg.evaluate("(window.dataLayer||[]).map(e=>e.event)");ok(n+'events',ev.count('lead_saved')==1 and 'checkout_start' in ev and 'page_view' in ev and not any('urchase' in str(e) for e in ev),ev)
    await pg.click('#coDone .btn');await pg.wait_for_timeout(300);ok(n+'closes after success',not await pg.evaluate(vis))
    # the same order again, at once and after a reload, by another page and in another letter case: still one row; a changed order is a new row
    async def order(p,mail='test@example.org',extra=''):
        await p.evaluate('openCheckout()');await p.wait_for_timeout(550);await p.evaluate(extra or '1');await p.fill('#coCt',mail);await p.click('#coGo');await p.wait_for_timeout(700);r=await p.is_visible('#coDone');await p.click('#coDone .btn') if r else None;await p.wait_for_timeout(300);return r
    keep=await pg.evaluate("(window.dataLayer||[]).filter(e=>e.event==='lead_saved').length")
    ok(n+'same order again: answered, one row',await order(pg) and len(rows()['Preorders'])==2,len(rows()['Preorders']));ok(n+'same order again: event not counted twice',await pg.evaluate("dataLayer.filter(e=>e.event==='lead_saved').length")==keep)
    same="document.querySelector('#co [data-plan=dep]').click();document.querySelector('#co [data-qs=\"3\"]').click()"
    await pg.reload();await pg.wait_for_timeout(1500);ok(n+'after a reload: one row',await order(pg,extra=same) and len(rows()['Preorders'])==2)
    ok(n+'after a reload: no new event',await pg.evaluate("dataLayer.filter(e=>e.event==='lead_saved').length")==0)
    other=await pg.context.new_page();await other.goto(U+('fr/' if path!='ru/' else 'ru/')+'?utm_source=x');await other.wait_for_timeout(1500);ok(n+'other tab, other page: one row',await order(other,'TEST@Example.org',same) and len(rows()['Preorders'])==2);await other.close()
    ok(n+'changed order: new row',await order(pg,extra="document.querySelector('#co [data-qs=\"2\"]').click()") and len(rows()['Preorders'])==3,len(rows()['Preorders']))
    await pg.evaluate('openCheckout()');await pg.wait_for_timeout(550);await pg.fill('#coCt','number@example.org');await pg.click('#coGo');await pg.wait_for_timeout(700);num=(await pg.inner_text('#coNum')).split(':')[-1].strip();last=rows()['Preorders'][-1][1];ok(n+'order number on the screen is the number in the sheet',len(num)==8 and last.upper().startswith(num),(num,last));await pg.click('#coDone .btn');await pg.wait_for_timeout(300)
    # contact form
    mode['m']='offline';await pg.fill('#cEm','test@example.org');await pg.fill('#cMsg','hello');await pg.click('#cform button');await pg.wait_for_timeout(300);ok(n+'message: failure keeps the text',await pg.input_value('#cMsg')=='hello' and 'bad' in await pg.get_attribute('#cOk','class'))
    mode['m']='ok';await pg.click('#cform button');await pg.wait_for_timeout(400);ok(n+'message saved',len(rows()['Messages'])==2 and 'ok' in (await pg.get_attribute('#cOk','class')).split())
    ok(n+'no page errors',not [e for e in pg.errs if '500' not in e],pg.errs[:3]);await pg.context.close()
async def buy(b):
    # every Buy button with a real tap or click: a new visitor with the cookie note, a quick reopening, a double press, a press before the scripts are ready
    B={'nav':'.nbuy','strip':'.buybar .btn,.bx .btn','card':'#sbtn','final':'.fbuy'}
    for size in SZ:
        for note in(True,False):
            pg=await page(b,'en/',size,cookies=not note);await move(pg,1);await pg.wait_for_timeout(1900);n=f'[{size}{" cookie note" if note else ""}] '
            press=lambda x,y:pg.touchscreen.tap(x,y) if pg.mob else pg.mouse.click(x,y);isopen=lambda:pg.evaluate("!document.getElementById('co').hidden")
            for k,q in B.items():
                await pg.evaluate("([k,q])=>scrollTo(0,k==='nav'?2000:k==='final'?1e6:scrollY+document.querySelector(q).getBoundingClientRect().top-innerHeight*.6)",[k,q]);await pg.wait_for_timeout(2600 if k=='final' else 900)
                x,y,top=await pg.evaluate("q=>{const e=document.querySelector(q),r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,pts=[[x,y],[r.left+6,y],[r.right-6,y],[x,r.top+5],[x,r.bottom-5]];return[x,y,pts.filter(p=>!e.contains(document.elementFromPoint(...p))).length]}",q)
                ok(n+k+': nothing lies on Buy',top==0,top);await press(x,y);await pg.wait_for_timeout(400);ok(n+k+': opens',await isopen())
                if note:await pg.keyboard.press('Escape');await pg.wait_for_timeout(300);continue
                await pg.wait_for_timeout(300)
                for gap in(0,60,200):
                    await pg.evaluate("document.querySelector('.co-x').click()");await pg.wait_for_timeout(gap) if gap else None;await press(x,y);await pg.wait_for_timeout(450);ok(n+k+f': opens again {gap} ms after closing',await isopen())
                await pg.wait_for_timeout(500);await pg.keyboard.press('Escape');await pg.wait_for_timeout(600)
                for gap in(0,40,120):   # a double press on the cross closes the window and stays on the site
                    await press(x,y);await pg.wait_for_timeout(700);cx,cy=await pg.evaluate("()=>{const r=document.querySelector('.co-x').getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]}")
                    if gap:await press(cx,cy);await pg.wait_for_timeout(gap);await press(cx,cy) if not await isopen() is False else None
                    else:await pg.evaluate("()=>{const x=document.querySelector('.co-x');x.click();x.click()}")
                    await pg.wait_for_timeout(700);ok(n+k+f': double press on the cross {gap} ms stays on the site','/en/' in pg.url,pg.url)
                    if await isopen():await pg.keyboard.press('Escape')
                    await pg.wait_for_timeout(400)
                for gap in(60,130,300):
                    await press(x,y);await pg.wait_for_timeout(gap);await press(x,y);await pg.wait_for_timeout(500)
                    r=await pg.evaluate("[!document.getElementById('co').hidden,document.getElementById('coErr').textContent,...['[data-qs=\"1\"]','[data-plan=full]'].map(q=>document.querySelector('#co '+q).getAttribute('aria-checked'))]");ok(n+k+f': double press {gap} ms changes nothing',r==[True,'','true','true'],r)
                    await pg.wait_for_timeout(500);await pg.keyboard.press('Escape');await pg.wait_for_timeout(500)
            ok(n+'buy: no page errors',not pg.errs,pg.errs[:2])
            if note:
                await pg.evaluate("scrollTo(0,1500)");await pg.wait_for_timeout(900);ok(n+'the cookie note comes back',await pg.is_visible('#ckb'));await pg.click('#ckb [data-ck=necessary]');await pg.wait_for_timeout(100);ok(n+'the cookie note can be answered',await pg.is_hidden('#ckb'))
            await pg.context.close()
    # the page is still loading: the scripts at its end have not come yet
    async def slow(reader,writer):   # sends the page up to the checkout script, waits 3 s, sends the rest
        req=(await reader.readuntil(b'\r\n\r\n')).decode();path=req.split(' ')[1].split('?')[0];f=ROOT+path+('index.html' if path.endswith('/') else '')
        if not os.path.isfile(f):writer.write(b'HTTP/1.1 404 x\r\nConnection: close\r\n\r\n')
        else:
            d=open(f,'rb').read();k='text/html; charset=utf-8' if f.endswith('html') else 'font/woff2' if f.endswith('woff2') else 'image/webp'
            writer.write(f'HTTP/1.1 200 OK\r\nContent-Type: {k}\r\nConnection: close\r\n\r\n'.encode())
            if f.endswith('html'):
                cut=d.rindex(b'<script>',0,d.index(b'/* checkout window: plan'));writer.write(d[:cut]);await writer.drain();await asyncio.sleep(3);d=d[cut:]
            writer.write(d)
        try:await writer.drain();writer.close()
        except Exception:pass
    sv=await asyncio.start_server(slow,'127.0.0.1',0);port=sv.sockets[0].getsockname()[1]
    for q in('.buybar .btn,.bx .btn','#sbtn'):
        c=await b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);pg=await c.new_page()
        await pg.goto(f'http://127.0.0.1:{port}/en/',wait_until='commit');await pg.wait_for_selector(q,state='attached');await pg.wait_for_timeout(500)
        early=await pg.evaluate("q=>{const r=typeof openCheckout;document.querySelector(q).click();return[r,window.__buyEarly]}",q);await pg.wait_for_timeout(4500)
        ok(f'slow page, early press on {q}',early==['undefined',1] and await pg.is_visible('#coCt') and '?' not in pg.url,(early,pg.url));await c.close()
    sv.close()
async def unseen(b):
    # the window is closed while the order is on its way: the answer waits for the visitor
    for size,path in(('390','en/'),('1440','en/'),('390','ar/'),('320','ru/')):
        for way in('cross','outside','Escape','Back'):
            call('reset');gate=asyncio.Event();mode={'m':'hold'};n=f'[{size} {path} {way}] unseen: ';pg=await page(b,path,size)
            async def gas(r):
                H={'access-control-allow-origin':'*'};c=call('gas',r.request.post_data.encode())
                if mode['m'] in('hold','holdfail'):await gate.wait()
                if mode['m'] in('holdfail','fail'):return await r.abort()
                await r.fulfill(status=c[0],headers=H,content_type='application/json',body=c[1])
            await pg.context.route('https://script.google.com/**',gas);await move(pg,1);await pg.wait_for_timeout(1700);await pg.evaluate("scrollTo(0,1800)");await pg.wait_for_timeout(900)
            async def press():
                x,y=await pg.evaluate("()=>{const r=document.querySelector('.nbuy').getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]}");await (pg.touchscreen.tap(x,y) if pg.mob else pg.mouse.click(x,y));await pg.wait_for_timeout(650)
            async def shut():
                if way=='cross':await pg.click('.co-x')
                elif way=='outside':await pg.mouse.click(4,pg.h-4 if not pg.mob else 6)
                elif way=='Escape':await pg.keyboard.press('Escape')
                else:await pg.go_back()
                await pg.wait_for_timeout(250)
            H=lambda:pg.evaluate("document.getElementById('co').hidden")
            await press();await pg.fill('#coCt','one@example.org');await pg.click('#coGo');await pg.wait_for_timeout(200);await shut();ok(n+'closes',await H())
            await press();ok(n+'still on its way: says so, cannot be sent twice',await pg.is_disabled('#coGo') and await pg.is_hidden('#coDone'));await shut();gate.set();await pg.wait_for_timeout(400)
            ok(n+'hidden button is not focused',await pg.evaluate("!document.activeElement.closest('#co')"))
            await press();ok(n+'the answer is shown at the next opening',await pg.is_visible('#coDone') and 'one@example.org' in await pg.inner_text('#coDoneP') and await pg.is_visible('#coNew'))
            w=await pg.evaluate("()=>{const c=document.querySelector('.co-card'),a=document.querySelector('#coDone .btn').getBoundingClientRect(),z=document.getElementById('coNew').getBoundingClientRect();return[c.scrollWidth-c.clientWidth,Math.abs(a.left-z.left),Math.abs(a.right-z.right),z.bottom-innerHeight]}");ok(n+'both buttons share their edges and fit',w[0]<=0 and w[1]<=1 and w[2]<=1 and w[3]<=0,w)
            ok(n+'one row, one event',len(rows()['Preorders'])==2 and await pg.evaluate("dataLayer.filter(e=>e.event==='lead_saved').length")==1)
            await pg.click('#coNew');await pg.wait_for_timeout(150);mode['m']='ok';ok(n+'a new order can be started',await pg.is_visible('#coCt') and await pg.is_enabled('#coGo') and await pg.inner_text('#coErr')=='')
            await pg.fill('#coCt','two@example.org');await pg.click('#coGo');await pg.wait_for_timeout(700);ok(n+'and saved as a second row',len(rows()['Preorders'])==3 and 'two@example.org' in await pg.inner_text('#coDoneP') and await pg.is_hidden('#coNew'));await shut()
            await press();ok(n+'an answer already read is not shown again',await pg.is_visible('#coCt') and await pg.is_hidden('#coDone'))
            gate.clear();mode['m']='holdfail';await pg.fill('#coCt','three@example.org');await pg.click('#coGo');await pg.wait_for_timeout(150);await shut();gate.set();await pg.wait_for_timeout(300);await press()
            ok(n+'an error waits too, the contact stays',await pg.inner_text('#coErr')!='' and await pg.input_value('#coCt')=='three@example.org' and await pg.is_enabled('#coGo'))
            mode['m']='ok';await pg.click('#coGo');await pg.wait_for_timeout(700);ok(n+'the repeat gives the same row',len(rows()['Preorders'])==4 and await pg.is_visible('#coDone'),len(rows()['Preorders']));ok(n+'contacts are not kept in the storage',await pg.evaluate("!JSON.stringify([{...localStorage},{...sessionStorage}]).includes('example.org')"));ok(n+'no page errors',not pg.errs,pg.errs[:2]);await pg.context.close()
async def others(b):
    # offers A and B lead into the same checkout and mark the row
    for x in 'ab':
        call('reset');pg=await page(b,f'offer-{x}.html','390')
        await pg.context.route('https://script.google.com/**',lambda r:(lambda c:r.fulfill(status=c[0],headers={'access-control-allow-origin':'*'},content_type='application/json',body=c[1]))(call('gas',r.request.post_data.encode())))
        ok(f'offer {x}: no mail link',await pg.locator('a[href^="mailto"]').count()==0);ok(f'offer {x}: fits',await pg.evaluate('document.documentElement.scrollWidth<=innerWidth'))
        await pg.click('#order a.btn');await pg.wait_for_timeout(1500);ok(f'offer {x}: checkout opens',await pg.is_visible('#coCt'),pg.url);await pg.fill('#coCt','test@example.org');await pg.click('#coGo');await pg.wait_for_timeout(500);R=rows()['Preorders'];ok(f'offer {x}: marked',len(R)==2 and dict(zip(*R))['variant']==x,R);ok(f'offer {x}: no errors',not pg.errs,pg.errs);await pg.context.close()
    # the letter of the ad page survives a change of language
    pg=await page(b,'en/?offer=b','390');await pg.goto(U+'de/');await pg.wait_for_timeout(1200);sent=[]
    await pg.context.route('https://script.google.com/**',lambda r:(sent.append(r.request.post_data),r.abort())[1]);await pg.evaluate('openCheckout()');await pg.fill('#coCt','test@example.org');await pg.click('#coGo');await pg.wait_for_timeout(400);ok('offer letter survives a change of language',sent and 'variant=b' in sent[0],sent);await pg.context.close()
    # partner page
    call('reset');pg=await page(b,'ref/?lang=en','390');st_={'on':False}
    async def g(r):
        if not st_['on']:return await r.abort()
        c=call('gas',r.request.post_data.encode())
        if st_['on']=='lost':return await r.abort()
        await r.fulfill(status=c[0],headers={'access-control-allow-origin':'*'},content_type='application/json',body=c[1])
    await pg.context.route('https://script.google.com/**',g);await pg.fill('#em','test@example.org');await pg.click('#f button');await pg.wait_for_timeout(300);ok('partner: failure shows no link',await pg.is_hidden('#mine') and await pg.inner_text('#err')!='');ok('partner page: nothing from other sites',not [u for u in pg.ext if 'script.google' not in u],pg.ext)
    st_['on']='lost';await pg.click('#f button');await pg.wait_for_timeout(300);await pg.reload();await pg.wait_for_timeout(400);await pg.fill('#em','test@example.org');st_['on']=True;await pg.click('#f button');await pg.wait_for_timeout(400);R=rows()['Partners'];ok('partner: saved, link shown',await pg.is_visible('#mine') and len(R)==2 and dict(zip(*R))['code'] in await pg.inner_text('#url'),R);await pg.context.close()
    # the same page against the Cloudflare variant of the server
    call('reset');pg=await page(b,'en/','1440',js="window.IE_LEADS='/api/requests';")
    async def api(r):c=call('api',r.request.post_data.encode(),{'content-type':r.request.headers.get('content-type',''),'idempotency-key':r.request.headers.get('idempotency-key','')});await r.fulfill(status=c[0],content_type='application/json',body=c[1])
    await pg.route('**/api/requests',api);await pg.evaluate('openCheckout()');await pg.fill('#coCt','+1 555 000 1234');await pg.click('#coGo');await pg.wait_for_timeout(500);R=rows()['d1'];ok('requests.js: saved from the page',await pg.is_visible('#coDone') and len(R)==1 and json.loads(R[0]['payload'])['now']==139,R);await pg.context.close()
async def langs(b,l):
    for size in('320','360','390','430','phone-side','768','1366','1440'):
        pg=await page(b,l+'/',size);n=f'[{l} {size}] '
        nm=await pg.evaluate("()=>{const c=[...document.querySelectorAll('#intro .half .word')][0].querySelectorAll('.ch');return[...c].map(e=>[e.getBoundingClientRect().left,e.textContent]).sort((a,b)=>a[0]-b[0]).map(x=>x[1]).join('').replace(/\\s/g,'')}");ok(n+'the name reads INNER EAR',nm=='INNEREAR',nm)
        wd=await pg.evaluate("()=>{const b=q=>document.querySelector(q).getBoundingClientRect(),m=b('#mail'),c=b('#copy'),s=b('.soc>div');return Math.abs(m.top-c.top)<m.height?[Math.min(m.left,c.left)-s.left,Math.max(m.right,c.right)-s.right].map(Math.abs):[0,0]}");ok(n+'links are as wide as the email line',max(wd)<=1.5,wd)
        ft=await pg.evaluate("[parseInt(document.querySelector('[data-i=h2]').textContent),document.querySelectorAll('#hears>li').length]");ok(n+'as many features as promised',ft[0]==ft[1],ft)
        fp=await pg.evaluate("()=>{const c=[...document.querySelectorAll('#fphr .pb .c')].filter(e=>/[a-z]/i.test(e.textContent));return[...c].map(e=>[Math.round(e.getBoundingClientRect().top/20),e.getBoundingClientRect().left,e.textContent]).sort((a,b)=>a[0]-b[0]||a[1]-b[1]).map(x=>x[2]).join('').toLowerCase()}");ok(n+'the last line is not reversed','raerenni' not in fp,fp)
        await move(pg,1);await pg.wait_for_timeout(1700)
        T=await pg.evaluate("document.body.innerText");ok(n+'no draft words',not any(w in T for w in('Prototype','prototype','On the live site','undefined','NaN','[object')))
        ok(n+'placeholders hidden',await pg.evaluate("!document.getElementById('reviews').offsetHeight"));sl=await pg.evaluate("[...document.querySelectorAll('.soc a')].filter(e=>e.offsetHeight).map(e=>e.href)");ok(n+'our pages in the networks',sl[:2]==['https://x.com/whytfnotinc','https://www.reddit.com/user/whytfnotinc/'],sl)
        if await pg.evaluate('__ph()'):
            cut=set()
            for _ in range(10):
                await pg.evaluate('()=>{for(let k=0;k<5;k++)__hit(k)}');await pg.wait_for_timeout(60);cut|=set(await pg.evaluate("()=>[...document.querySelectorAll('#intro .fc-a')].filter(e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect().width>e.getBoundingClientRect().width+.3}).map(e=>e.textContent)"))
            ok(n+'every phrase fits its block',not cut,cut)
            pairs=await pg.evaluate("()=>[0,1,2,3,4].map(k=>[document.querySelector('#mcd'+k+' .fc-n').textContent,document.querySelector('#mgd'+k+' .fc-n').textContent])")
            ok(n+'a pair has the same kind of number',all(('%' in x)==('%' in y) and ('.' in x)==('.' in y) for x,y in pairs) and int(pairs[3][0][:-1])+int(pairs[3][1][:-1])==100 and '%' not in pairs[0][0],pairs)
        await pg.wait_for_timeout(1300);r=await pg.evaluate("()=>[...document.querySelectorAll('#intro .phrase,#intro .fcard,#intro .fch,#intro .plate')].filter(e=>e.getBoundingClientRect().width).map(e=>[e,e.getBoundingClientRect()]).filter(([e,r])=>r.bottom>innerHeight+1||r.top<0||r.left<-1||r.right>innerWidth+1).map(([e])=>(e.className.baseVal||e.className)+e.textContent.trim().slice(0,20))");ok(n+'first scene fits the screen',not r,r)
        bad=[]
        # every button on the page, twice; the window and the text must stay whole
        for _ in range(2):
            N=await pg.evaluate("()=>{window.__B=[...document.querySelectorAll('main button,main summary,#intro button')].filter(e=>e.offsetWidth&&!e.closest('form'));return __B.length}")
            for i in range(N):
                r=await pg.evaluate("""i=>{const e=__B[i];e.scrollIntoView({block:'center'});e.click();const r=e.getBoundingClientRect(),o=[];if(document.documentElement.scrollWidth>innerWidth)o.push('sideways');if(r.left<-1||r.right>innerWidth+1)o.push('outside');if(e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).overflow==='hidden')o.push('cut');return o.length?[e.className,e.textContent.trim().slice(0,30),...o]:0}""",i)
                if r:bad.append(r)
                await pg.wait_for_timeout(25)
        ok(n+f'{N} buttons',N>8 and not bad,bad[:4])
        await pg.evaluate('openCheckout()');await pg.wait_for_timeout(250);await pg.evaluate("document.querySelector('#co [data-plan=dep]').click()")
        r=await pg.evaluate("()=>{const c=document.querySelector('.co-card'),cr=c.getBoundingClientRect();return[c.scrollWidth-c.clientWidth,[...c.querySelectorAll('button:not(.why),.co-sum span,b')].filter(e=>e.offsetWidth&&(e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).display!=='inline'||e.getBoundingClientRect().right>cr.right+1||e.getBoundingClientRect().left<cr.left-1)).map(e=>e.className+' '+e.textContent.trim().slice(0,25))]}");ok(n+'delivery time under the button',await pg.evaluate("/\\d/.test(document.querySelector('.co-proto br').nextSibling.data)&&!/__/.test(document.body.innerText)"));ok(n+'checkout fits',r[0]<=1 and not r[1],r)
        ok(n+'no page errors',not pg.errs and not pg.ext,(pg.errs+pg.ext)[:3]);await pg.context.close()
async def main():
    want=sys.argv[1:] or ['scroll','rest','buy','checkout','others','langs']
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
        jobs=[]
        if 'scroll' in want:jobs+=[lambda s=s:scroll(b,s) for s in SZ]
        if 'checkout' in want:jobs+=[lambda:unseen(b)]
        if 'buy' in want:jobs+=[lambda:buy(b)]
        if 'rest' in want:jobs+=[lambda:rest(b),lambda:recorder(b)]
        for j in jobs:
            try:await j()
            except Exception as e:ok('crash',False,repr(e)[:400])
        for name,fs in(('checkout',[lambda s=s,q=q:checkout(b,s,q) for s,q in(('320','en/'),('390','en/'),('390','ru/'),('390','ar/'),('768','en/'),('1366','en/'),('1920','de/'))]),('others',[lambda:others(b)]),('langs',[lambda l=l:langs(b,l) for l in LANGS])):
            if name in want:
                for f in fs:
                    try:await f()
                    except Exception as e:ok('crash '+name,False,repr(e)[:400])
        await b.close()
    node.kill();print('PASS' if not fails else 'FAILED',count-len(fails),'of',count,*want);os._exit(bool(fails))
asyncio.run(main())
