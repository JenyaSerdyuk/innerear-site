# Google Analytics: nothing before the consent, everything after it, nothing on other addresses. Google itself is replaced by a stub.
import asyncio,json,mimetypes,os
from urllib.parse import urlparse
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bad=[]
def ok(n,c,i=''):
    if not c:bad.append(n)
    print('PASS' if c else 'FAIL',n,'' if c else i)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=next((x for x in('/usr/bin/google-chrome',) if os.path.exists(x)),None))
    async def site(host,path='/en/'):
      c=await b.new_context(viewport={'width':390,'height':844});g=[]
      async def r(rt):
        u=urlparse(rt.request.url)
        if u.hostname==host:
          f=ROOT+u.path+('index.html' if u.path.endswith('/') else '')
          return await (rt.fulfill(body=open(f,'rb').read(),content_type=mimetypes.guess_type(f)[0] or 'text/plain') if os.path.isfile(f) else rt.fulfill(status=404,body=''))
        if 'google' in u.hostname and 'script' not in u.hostname and 'fonts' not in u.hostname:g.append(rt.request.url);return await rt.fulfill(body='',content_type='text/javascript')
        return await rt.abort()
      await c.route('**/*',r);q=await c.new_page();q.errs=[];q.on('pageerror',lambda e:q.errs.append(str(e)));await q.goto(f'https://{host}{path}');await q.wait_for_timeout(1800);return q,g
    ev="(window.gaLayer||[]).map(a=>[a[0],a[1]].join(':'))"
    for host in('innerear.ai','innerear.whytfnot.studio'):
      for path in('/en/','/ar/','/'):
        t=f'[{host}{path}]';q,g=await site(host,path);await q.evaluate("ieTrack('letter_seen')")
        ok(t+' silent before the consent',not g and not await q.evaluate('!!window.gaLayer'),g)
        await q.click('[data-ck=all]');await q.wait_for_timeout(400);e=await q.evaluate(ev)
        ok(t+' one tag, one config, the early event is sent once',len(g)==1 and 'id=G-RD84E417YL' in g[0] and sum(x.startswith('config') for x in e)==1 and e.count('event:letter_seen')==1 and 'event:page_view' not in e,[g,e])
        await q.evaluate("ieTrack('preorder_click')");ok(t+' later events go',(await q.evaluate(ev))[-1]=='event:preorder_click')
        await q.evaluate("document.cookie='_ga=1;path=/';ieCookieSettings()");await q.click('[data-ck=necessary]');n=len(await q.evaluate(ev));await q.evaluate("ieTrack('demo_interact')")
        ok(t+' consent taken back: silence, cookies removed',len(await q.evaluate(ev))==n and '_ga' not in await q.evaluate('document.cookie') and await q.evaluate("window['ga-disable-G-RD84E417YL']===true"),await q.evaluate('document.cookie'))
        ok(t+' no errors',not q.errs,q.errs)
        g.clear();await q.evaluate("localStorage.setItem('ie_consent','all')");await q.reload();await q.wait_for_timeout(1500);ok(t+' a returning visitor who agreed is counted once',len(g)==1,g);await q.context.close()
    q,g=await site('innerear.ai');await q.click('[data-ck=necessary]');await q.wait_for_timeout(300);ok('Necessary only: nothing is loaded',not g,g)
    q,g=await site('example.org');await q.click('[data-ck=all]');await q.wait_for_timeout(300);ok('another address (prototype, tests): nothing is loaded',not g,g)
    await b.close()
  print('PASS analytics' if not bad else 'FAILED %d'%len(bad));raise SystemExit(bool(bad))
asyncio.run(main())
