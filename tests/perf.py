import asyncio,sys,http.server,threading,functools,json
from playwright.async_api import async_playwright
ROOT=sys.argv[1]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=ROOT));P=srv.server_port
threading.Thread(target=srv.serve_forever,daemon=True).start()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=__import__('os').environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    for mob in (True,False):
      c=await b.new_context(viewport={'width':390,'height':760} if mob else {'width':1440,'height':800},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1)
      await c.route('**/cdn.jsdelivr.net/**',lambda r:r.fulfill(status=204,content_type='text/javascript'))
      await c.route('**/accounts.google.com/**',lambda r:r.abort())
      await c.add_init_script("window.__n=0;{const r=requestAnimationFrame.bind(window);window.requestAnimationFrame=f=>r(t=>{__n++;f(t)})}")
      pg=await c.new_page();cdp=await c.new_cdp_session(pg)
      await cdp.send('Emulation.setCPUThrottlingRate',{'rate':4 if mob else 1})
      await cdp.send('Performance.enable')
      await pg.goto(f'http://127.0.0.1:{P}/en/');await pg.wait_for_timeout(5000)
      async def met():
          m={x['name']:x['value'] for x in (await cdp.send('Performance.getMetrics'))['metrics']};return m
      async def seg(name,act,ms):
          a=await met();n0=await pg.evaluate('__n')
          await pg.evaluate("()=>{window.__g=[];let l=performance.now();window.__on=1;(function k(t){const n=performance.now();__g.push(n-l);l=n;__on&&requestAnimationFrame(k)})()}")
          await act();await pg.wait_for_timeout(ms)
          g=await pg.evaluate("()=>{window.__on=0;return __g.slice(1)}");z=await met();T=z['Timestamp']-a['Timestamp']
          g.sort();n1=await pg.evaluate('__n')
          print(('phone ' if mob else 'desk  ')+name.ljust(16),f"cpu {100*(z['TaskDuration']-a['TaskDuration'])/T:.0f}% script {100*(z['ScriptDuration']-a['ScriptDuration'])/T:.0f}% style+layout {100*(z['RecalcStyleDuration']+z['LayoutDuration']-a['RecalcStyleDuration']-a['LayoutDuration'])/T:.0f}% | median {g[len(g)//2]:.0f}ms p95 {g[int(len(g)*.95)]:.0f}ms worst {g[-1]:.0f}ms >50ms:{sum(x>50 for x in g)}  rAF/s {(n1-n0-len(g))/T:.0f}",flush=True)
      async def sw(d):
          if mob:
              a,e=(600,220) if d>0 else (220,600)
              for t,y in [('touchStart',a)]+[('touchMove',a+(e-a)*i/10) for i in range(1,11)]+[('touchEnd',0)]:
                  await cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':190,'y':y}]});await pg.wait_for_timeout(12)
          else:
              await pg.mouse.move(700,400)
              for v in (40,90,100,70,30): await pg.mouse.wheel(0,v*d);await pg.wait_for_timeout(16)
      async def none():pass
      async def many(d,n):
          for _ in range(n): await sw(d);await pg.wait_for_timeout(90)
      await seg('idle closed',none,2500)
      await seg('opening',lambda:sw(1),1800)
      await seg('scene playing',none,3000)
      await seg('scroll down',lambda:many(1,12),300)
      await seg('idle mid page',none,2500)
      await seg('scroll up',lambda:many(-1,12),300)
      await pg.evaluate("scrollTo(0,1e6)");await pg.wait_for_timeout(1500)
      await seg('idle end',none,2500)
      print('  heap MB',round((await met())['JSHeapUsedSize']/1e6,1),'nodes',(await met())['Nodes'])
      await c.close()
    await b.close()
asyncio.run(main())
