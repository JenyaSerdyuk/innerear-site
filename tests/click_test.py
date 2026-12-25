# The page for the click test (built by tools/clickpage.py, served as /get/): Buy -> Pay -> honest second screen -> the queue. ROOT must hold /get/index.html
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ui_test.py')).read().split('async def main')[0])
from playwright.async_api import async_playwright
import re
PG=os.environ.get('PG','get/')
VIS="co=>document.getElementById(co).offsetHeight>0"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
        for s in('320','390','768','1440'):
            pg=await page(b,PG,s);n=f'[{s}] ';sent=[];mode={'fail':False}
            async def gas(r):
                import urllib.parse as u
                d=dict(u.parse_qsl(r.request.post_data));sent.append(d)
                if mode['fail']:return await r.abort()
                c=call('gas',r.request.post_data.encode());await r.fulfill(status=c[0],headers={'access-control-allow-origin':'*'},content_type='application/json',body=c[1])
            await pg.context.route('https://script.google.com/**',gas);call('reset');await move(pg,1);await pg.wait_for_timeout(1700)
            await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)");t=await pg.evaluate("document.querySelector('main').textContent.replace(/\\s+/g,' ')")+await pg.title()
            t=re.sub(r'<style.*?</style>','',t);t=await pg.evaluate("(()=>{const c=document.body.cloneNode(true);c.querySelectorAll('script,style').forEach(e=>e.remove());return c.textContent+document.title+[...document.querySelectorAll('meta')].map(m=>m.content).join(' ')})()")
            bad=re.findall(r'(?i).{0,30}(?:pre-?order|batch|deposit|\$229|2,000|funded|golden|in stock|sold out|undefined).{0,30}',t);ok(n+'no word about a pre-order, no false stock',not bad,bad)
            ok(n+'width',await pg.evaluate('document.documentElement.scrollWidth')<=pg.w);ok(n+'hidden from search',await pg.evaluate("document.querySelector('meta[name=robots]').content")=='noindex,nofollow')
            for q in('.bx .btn','#sbtn','.im-a .btn'):
                await pg.evaluate("q=>document.querySelector(q).scrollIntoView({block:'center'})",q);await pg.wait_for_timeout(400);await pg.click(q);await pg.wait_for_timeout(700);ok(n+q+' opens the order',await pg.evaluate(VIS,'coF1') and not await pg.evaluate(VIS,'coF2'));await pg.keyboard.press('Escape');await pg.wait_for_timeout(900)
            await pg.click('.bx .btn') if False else None
            await pg.evaluate("document.querySelector('#sbtn').scrollIntoView({block:'center'})");await pg.wait_for_timeout(400);await pg.click('#sbtn');await pg.wait_for_timeout(1000);await pg.click('#co [data-qs="2"]');ok(n+'price',await pg.evaluate("coGo.textContent.trim().startsWith('Pay · $250')"),await pg.evaluate("coGo.textContent"))
            if s in('390','1440'):await pg.screenshot(path=f'/tmp/k_{s}_1.png')
            await pg.click('#coGo');await pg.wait_for_timeout(500);ok(n+'second screen',await pg.evaluate(VIS,'coF2') and not await pg.evaluate(VIS,'coF1'));ok(n+'says the truth',await pg.evaluate("/not on sale yet/.test(coF2.textContent)&&/Nothing was charged/.test(coF2.textContent)"));ok(n+'nothing sent yet',not sent)
            if s in('390','1440'):await pg.screenshot(path=f'/tmp/k_{s}_2.png')
            for v in('','abc','a@b'):await pg.fill('#coCt',v);await pg.click('#coGo2');ok(n+'refuses '+repr(v),not sent and await pg.evaluate("!!coErr.textContent"))
            mode['fail']=True;await pg.fill('#coCt','test@example.org');await pg.click('#coGo2');await pg.wait_for_timeout(700);ok(n+'no success without the receipt',await pg.evaluate("coDone.hidden&&/not saved/.test(coErr.textContent)"));mode['fail']=False
            await pg.evaluate("coGo2.click();coGo2.click()");await pg.wait_for_timeout(1200);ok(n+'in the queue',await pg.evaluate("!coDone.hidden&&/You are in the queue/.test(coDone.textContent)&&/test@example.org/.test(coDone.textContent)"),await pg.evaluate("coDone.textContent"))
            ok(n+'one letter, right words',len(sent)==2 and sent[1]['type']=='contact' and sent[1]['message']=='QUEUE, click test, 2 pc' and sent[1]['page'].startswith('/'+PG),sent)
            if s in('390','1440'):await pg.screenshot(path=f'/tmp/k_{s}_3.png')
            ev=await pg.evaluate("(window.dataLayer||[]).map(e=>e.event)");ok(n+'events',ev.count('pay_click')==1 and ev.count('queue_join')==1 and ev.count('buy_click')==4 and 'lead_saved' not in ev,ev)
            await pg.click('#coDone .btn');await pg.wait_for_timeout(1000);ok(n+'closes',await pg.evaluate("co.hidden"));ok(n+'no errors',not [e for e in pg.errs if 'ERR_FAILED' not in e],pg.errs);await pg.context.close()
        # what an independent tester found on 25.12
        async def fresh(s,delay=0,**k):
            pg=await page(b,PG,s,**k);pg.sent=[]
            async def gas(r):
                import urllib.parse as u
                pg.sent.append(dict(u.parse_qsl(r.request.post_data)));c=call('gas',r.request.post_data.encode());await asyncio.sleep(delay);await r.fulfill(status=c[0],headers={'access-control-allow-origin':'*'},content_type='application/json',body=c[1])
            await pg.context.route('https://script.google.com/**',gas);call('reset');await move(pg,1);await pg.wait_for_timeout(1600);return pg
        async def buy(pg):await pg.evaluate("document.querySelector('#sbtn').click()");await pg.wait_for_timeout(1000)
        async def dbl(pg,q,gap):
            r=await pg.evaluate("q=>{const r=document.querySelector(q).getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]}",q)
            for _ in range(2):await (pg.touchscreen.tap(*r) if pg.mob else pg.mouse.click(*r));await pg.wait_for_timeout(gap)
            await pg.wait_for_timeout(700)
        for s in('320','390','1440'):
            for gap in(60,250,420):
                pg=await fresh(s);n=f'[{s} gap {gap}] ';await buy(pg);await pg.fill('#coCt','test@example.org') if False else None;await dbl(pg,'#coGo',gap);ok(n+'a double press on Pay does not press Join',await pg.evaluate(VIS,'coF2') and not await pg.evaluate("coErr.textContent") and not pg.sent)
                ok(n+'the screen has a name and the focus',await pg.evaluate("document.getElementById(co.getAttribute('aria-labelledby')).textContent.length>5&&co.contains(document.activeElement)"),await pg.evaluate("document.activeElement.outerHTML.slice(0,90)"))
                await pg.fill('#coCt','test@example.org');await dbl(pg,'#coGo2',gap);ok(n+'a double press on Join keeps the answer',await pg.evaluate("co.hidden===false&&coDone.hidden===false") and len(pg.sent)==1,len(pg.sent))
                await pg.click('#coDone .btn');await pg.wait_for_timeout(900);await buy(pg);await pg.click('#coGo');await pg.wait_for_timeout(300);ok(n+'who is in the queue is not asked again',await pg.evaluate("coDone.hidden===false") and len(pg.sent)==1);await pg.context.close()
        pg=await fresh('390',1.2);await buy(pg);await pg.click('#coGo');await pg.wait_for_timeout(600);await pg.fill('#coCt','a.'+'b'*60+'@example.org');await pg.click('#coGo2');await pg.wait_for_timeout(200);await pg.keyboard.press('Escape');await pg.wait_for_timeout(2200);await buy(pg)
        ok('closed while saving: the answer waits, no "New order"',await pg.evaluate("coDone.hidden===false&&!coNew.offsetHeight"));ok('a long email stays inside',await pg.evaluate("coDone.scrollWidth<=coDone.clientWidth+1"),await pg.evaluate("[coDone.scrollWidth,coDone.clientWidth]"));await pg.context.close()
        pg=await fresh('390');await buy(pg);await pg.click('#coGo');await pg.wait_for_timeout(600)
        for v in('test@gmail.com,','test@gmail..com','<a@b.com>','.@..com','a b@c.com','test@gmail.','@gmail.com','x@'+'a'*250+'.com'):await pg.fill('#coCt',v);await pg.click('#coGo2');await pg.wait_for_timeout(80);ok('refuses '+v[:20],not pg.sent and await pg.evaluate("!!coErr.textContent"))
        for v in(' anna.o\'neil+ear@mail.co.uk ',):await pg.fill('#coCt',v);await pg.click('#coGo2');await pg.wait_for_timeout(700);ok('accepts '+v,len(pg.sent)==1,pg.sent)
        await pg.context.close()
        # Buy pressed before the scripts were ready is counted too
        pg=await page(b,PG,'390',js="window.__buyEarly=1");await pg.wait_for_timeout(500);ok('early Buy opens and is counted',await pg.evaluate("!co.hidden&&dataLayer.some(e=>e.event==='buy_click')"));await pg.context.close()
        # the documents lead back here
        for d in('cookies','privacy','recording'):
            pg=await page(b,PG+d+'.html','390');L=await pg.evaluate("[...document.querySelectorAll('a[href]')].map(a=>[a.textContent.trim(),a.href])")
            ok(f'{d}: every link stays inside or is a letter',all('/'+PG in h or h.startswith('mailto:') for _,h in L),L)
            for _,h in L:
                if h.startswith('http'):ok(f'{d}: {h[-18:]} opens',(await pg.request.get(h)).status==200)
            t=await pg.evaluate("document.body.innerText");w=re.findall(r'(?i).{0,40}(?:pre-?order|batch|deposit|terms of).{0,40}',t);ok(f'{d}: nothing about the pre-order',not w,w);await pg.context.close()
        c=await b.new_context(java_script_enabled=False,viewport={'width':390,'height':844});pg=await c.new_page();await pg.goto(U+PG);await pg.screenshot(path='/tmp/k_nojs.png');await c.close()
        # the counter: every step once, no cookies, nothing stored, silent for the owner, the frames of the prototype and unknown addresses
        HTML=open(os.path.join(ROOT,PG,'index.html')).read();import urllib.parse as u
        assert 'var U="' in HTML;HTML=re.sub(r'(step counter of the click test.*?var U=")[^"]*"',lambda m:m[1]+'https://count.test/c"',HTML,count=1,flags=re.S)
        for q,on in(('?utm_source=meta&utm_campaign=us1&utm_content=ad%207',True),('?own=1',False),('?ieemu=1',False),('',None)):
            c=await b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);hits=[]
            if on is not None:await c.add_init_script('window.__ownTest=1')
            async def other(r):
                if r.request.url.startswith('https://count.test'):hits.append(dict(u.parse_qsl(r.request.post_data or '')));return await r.fulfill(status=200,body='ok')
                if 'script.google' in r.request.url:
                    x=call('gas',r.request.post_data.encode());return await r.fulfill(status=x[0],headers={'access-control-allow-origin':'*'},content_type='application/json',body=x[1])
                await r.abort()
            await c.route(lambda x:not x.startswith('http://127.0.0.1'),other)
            async def html(r):await r.fulfill(status=200,content_type='text/html',body=HTML)
            await c.route(lambda x:'/'+PG in x and x.startswith('http://127.0.0.1'),html)
            call('reset');pg=await c.new_page();pg.mob,pg.w,pg.h=True,390,844;pg.cdp=await c.new_cdp_session(pg);await pg.goto(U+PG+q);await pg.wait_for_timeout(1500);n=f'[counter {q}] '
            if on:ok(n+'opening is one step',[h['s'] for h in hits]==['view'],hits)
            await move(pg,1);await pg.wait_for_timeout(1600)
            for sel in('#offer .bx-p','#offer .bx-p','#sbtn'):await pg.evaluate("q=>document.querySelector(q).scrollIntoView({block:'center'})",sel);await pg.wait_for_timeout(700)
            if on:ok(n+'no click is counted before a click',{h['s'] for h in hits}=={'view','scroll','price'},hits)
            for _ in range(2):await pg.evaluate("document.querySelector('#sbtn').click()");await pg.wait_for_timeout(1000);await pg.evaluate("document.querySelector('#coGo').click()");await pg.wait_for_timeout(300);await pg.keyboard.press('Escape');await pg.wait_for_timeout(900)
            await pg.evaluate("document.querySelector('#sbtn').click()");await pg.wait_for_timeout(1000);await pg.evaluate("document.querySelector('#coGo').click()");await pg.wait_for_timeout(600);await pg.fill('#coCt','test@example.org');await pg.evaluate("document.querySelector('#coGo2').click()");await pg.wait_for_timeout(1000)
            if on:
                ok(n+'every step once, in order',[h['s'] for h in hits]==['view','scroll','price','buy','pay','queue'],[h['s'] for h in hits]);ok(n+'one visit, right labels',len({h['v'] for h in hits})==1 and re.fullmatch('[a-z0-9]{16}',hits[0]['v']) and all(h['source']=='meta' and h['campaign']=='us1' and h['content']=='ad 7' and h['d']=='phone' for h in hits),hits[:1])
                ok(n+'no contact is sent','example' not in str(hits));ok(n+'no cookies, the number is not stored',not await c.cookies() and hits[0]['v'] not in await pg.evaluate('JSON.stringify([{...localStorage},{...sessionStorage}])'))
            else:ok(n+'silent',not hits,hits)
            await c.close()
        await b.close()
    node.kill();print('PASS' if not fails else 'FAILED',count-len(fails),'of',count);os._exit(bool(fails))
asyncio.run(main())
