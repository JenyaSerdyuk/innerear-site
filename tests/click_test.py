# The page for the click test (built by tools/clickpage.py, served as /test/): Buy -> Pay -> honest second screen -> the queue. ROOT must hold /test/index.html
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ui_test.py')).read().split('async def main')[0])
from playwright.async_api import async_playwright
import re
VIS="co=>document.getElementById(co).offsetHeight>0"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
        for s in('320','390','768','1440'):
            pg=await page(b,'test/',s);n=f'[{s}] ';sent=[];mode={'fail':False}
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
            ok(n+'one letter, right words',len(sent)==2 and sent[1]['type']=='contact' and sent[1]['message']=='QUEUE, click test, 2 pc' and sent[1]['page'].startswith('/test'),sent)
            if s in('390','1440'):await pg.screenshot(path=f'/tmp/k_{s}_3.png')
            ev=await pg.evaluate("(window.dataLayer||[]).map(e=>e.event)");ok(n+'events',ev.count('pay_click')==1 and ev.count('queue_join')==1 and ev.count('buy_click')==4 and 'lead_saved' not in ev,ev)
            await pg.click('#coDone .btn');await pg.wait_for_timeout(1000);ok(n+'closes',await pg.evaluate("co.hidden"));ok(n+'no errors',not [e for e in pg.errs if 'ERR_FAILED' not in e],pg.errs);await pg.context.close()
        await b.close()
    node.kill();print('PASS' if not fails else 'FAILED',count-len(fails),'of',count);os._exit(bool(fails))
asyncio.run(main())
