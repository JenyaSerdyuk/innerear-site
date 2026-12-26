import os,sys,asyncio,functools,http.server,threading
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
J="""()=>{const v=r=>r.width>0,q=s=>[...document.querySelectorAll(s)].map(e=>e.getBoundingClientRect()).filter(v),W=innerWidth,H=innerHeight,ph=__ph(),b=[];
const c=ph?q('#intro .fcard'):q('#flowsvg .card rect'),f=q('.moaiph')[0],p=q('.plate')[0],hd=ph?q('#intro .fch'):q('.colh'),t=document.querySelector('#phr .pa').getBoundingClientRect(),k=q('.itime')[0];
if(c.length!==10)b.push('cards '+c.length);if(hd.length!==2)b.push('heads '+hd.length);const R=Math.max(...c.map(r=>r.right)),L=Math.min(...c.map(r=>r.left));if(R>W-7||L<0||f.left<-1)b.push('cut '+[W-R,L,f.left].map(Math.round));
if(Math.max(...c.map(r=>r.bottom))>H+1)b.push('low');if(!ph){if(p.right>L-10)b.push('recorder on cards');if(Math.min(...hd.map(r=>r.top))<t.bottom)b.push('head on phrase');if(c[0].width<150)b.push('small '+c[0].width);
hd.forEach((h,i)=>{if(h.bottom>Math.min(...c.map(r=>r.top))+1)b.push('caption on card')});if(Math.abs((hd[0].left+hd[0].right)/2-(c[0].left+c[0].right)/2)>2)b.push('caption off');
document.querySelectorAll('#flowsvg .card').forEach(g=>{const r=g.querySelector('rect').getBoundingClientRect();const x=[...g.querySelectorAll('text')].filter(t=>getComputedStyle(t).opacity!=='0').map(t=>t.getBoundingClientRect()).filter(r=>r.width);if(x.some(t=>t.right>r.right-1||t.left<r.left+1))b.push('text out '+g.id)})}
if(!(k.left>p.left&&k.right<p.right&&k.top>p.top&&k.bottom<p.top+p.height*.2))b.push('clock off');if(document.documentElement.scrollWidth>W)b.push('wide');return [ph?'phone':'computer',b]}"""
async def main():
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))));threading.Thread(target=s.serve_forever,daemon=True).start();bad=n=0
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        async def ctx(l,w,h,m):
            c=await b.new_context(viewport={'width':w,'height':h},has_touch=m,is_mobile=m);await c.route(lambda u:not u.startswith('http://127.0.0.1'),lambda r:r.abort())
            g=await c.new_page();g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)));await g.goto(f'http://127.0.0.1:{s.server_port}/{l}/index.html?own');await g.wait_for_timeout(1000);await g.evaluate("document.querySelectorAll('.ckb').forEach(e=>e.remove())")
            if m:await g.evaluate("scrollBy(0,20)")
            else:await g.mouse.move(w/2,h-4);await g.mouse.wheel(0,120)
            await g.wait_for_timeout(2600);return c,g
        for l in 'en ru de es fr it pt zh ja ko hi ar'.split():
            c,g=await ctx(l,1440,900,False)
            for w,h,want in((1440,900,'computer'),(1280,720,'computer'),(1100,700,'computer'),(900,700,'computer'),(820,1180,'computer'),(711,527,'computer'),(641,700,'computer'),(560,800,'phone'),(400,800,'phone'),(711,900,'computer'),(1920,1080,'computer')):
                await g.set_viewport_size({'width':w,'height':h});await g.wait_for_timeout(900);r=await g.evaluate(J);n+=1
                if r[0]!=want or r[1] or g.er:bad+=1;print('FAIL',l,w,h,r,g.er)
            if l in('de','ar','ru'):await g.set_viewport_size({'width':711,'height':620});await g.wait_for_timeout(1200);await g.screenshot(path=f'/tmp/form_{l}.png')
            await c.close()
            for w,h,want in((390,844,'phone'),(320,568,'phone'),(667,375,'phone'),(844,390,'computer'),(768,1024,'computer')):
                c,g=await ctx(l,w,h,True);r=await g.evaluate(J);n+=1
                if r[0]!=want or [x for x in r[1] if w!=667] or g.er:bad+=1;print('FAIL touch',l,w,h,r,g.er)
                if l=='en' and w in(667,844,768):await g.screenshot(path=f'/tmp/form_t{w}.png')
                await c.close()
    print('checked',n,'FAILED',bad);sys.exit(bool(bad))
asyncio.run(main())
