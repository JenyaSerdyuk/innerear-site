# The live site in the real Safari, Chrome and Firefox of a Mac (run by .github/workflows/mac.yml)
import os,sys,time,traceback
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.actions.wheel_input import ScrollOrigin
OUT=os.environ.get('OUT','/tmp/mac');SITE=os.environ.get('SITE','https://innerear.ai/');os.makedirs(OUT,exist_ok=True);log=open(OUT+'/log.txt','w');bad=0
def say(*a):print(*a,flush=True);print(*a,file=log,flush=True)
def ok(n,c,i=''):
    global bad
    if not c:bad+=1
    say('ok  ' if c else 'FAIL',n,'' if c else i)
def run(name,make):
    global bad
    try:d=make()
    except Exception as e:return ok(name+' starts',False,str(e)[:300])
    js=d.execute_script;n=f'[{name}] ';k=[0];d.set_script_timeout(30)
    def pic(t):k[0]+=1;d.save_screenshot(f'{OUT}/{name}_{k[0]:02d}_{t}.png')
    def wheel(dy,times=1):
        for _ in range(times):
            try:
                for v in(.15,.3,.3,.15,.1):ActionChains(d).scroll_from_origin(ScrollOrigin.from_viewport(js('return innerWidth>>1'),js('return innerHeight>>1')),0,int(dy*v)).perform()
            except Exception:   # Safari's driver has no wheel: the arrow keys do the same
                ActionChains(d).send_keys(Keys.PAGE_DOWN if dy>0 else Keys.PAGE_UP).perform()
            time.sleep(1.3)
    def see(s,b='center'):js(f'document.querySelector(arguments[0]).scrollIntoView({{block:"{b}"}})',s);time.sleep(1.5)
    def click(s):ActionChains(d).move_to_element(d.find_element(By.CSS_SELECTOR,s)).click().perform();time.sleep(.9)
    try:
        d.set_window_rect(0,0,1440,900);d.get(SITE+'en/?mac=1');time.sleep(3);js("window.__e=[];addEventListener('error',e=>__e.push(e.message));addEventListener('unhandledrejection',e=>__e.push(String(e.reason)))");pic('open');say(name,js('return [innerWidth,innerHeight,navigator.userAgent]'))
        if js("return [...document.querySelectorAll('.ckb')].some(e=>e.offsetHeight)"):
            b=[e for e in d.find_elements(By.CSS_SELECTOR,'.ckb button') if 'ecessary' in e.text.lower() or 'NECESSARY' in e.text];js("arguments[0].id='tNec'",b[0]);click('#tNec');ok(n+'cookie strip closes',not js("return [...document.querySelectorAll('.ckb')].some(e=>e.offsetHeight)"))
        H="return Math.round(new DOMMatrix(getComputedStyle(document.querySelector('.half')).transform).m41)"
        ok(n+'first screen is shut',js(H)==0);wheel(330);time.sleep(1.2);pic('opened');ok(n+'one movement opens it',abs(js(H))>40,js(H));y=js('return scrollY');wheel(500);ok(n+'then the page scrolls',js('return scrollY')>y+40,[y,js('return scrollY')])
        ok(n+'no sideways scroll',js('return document.documentElement.scrollWidth-innerWidth')<=0)
        for s in('#flow','#hears','#offer','#life','#letter','#reserve','#contact','#month'):see(s,'start');js('scrollBy(0,-80)');time.sleep(1.3);pic(s[1:])
        see('.im-a','end');time.sleep(1.5);pic('year_end');t="return [...document.querySelectorAll('.im-c.g b')].map(e=>e.textContent).join()";ok(n+'year example counts',js(t)=='3,5,31%,2,52',js(t))
        r=js("const q=s=>document.querySelector(s).getBoundingClientRect();return ['#offer','#letter','.imp'].map(s=>[Math.round(q(s).left),Math.round(q(s).right)])");ok(n+'blocks have the same edges',len({tuple(x) for x in r})==1,r)
        for tb in d.find_elements(By.CSS_SELECTOR,'#dtabs button'):js('arguments[0].scrollIntoView({block:"center"})',tb);ActionChains(d).move_to_element(tb).click().perform();time.sleep(.5);ok(n+'demo tab '+tb.text,tb.get_attribute('aria-selected')=='true' or 'on' in (tb.get_attribute('class') or ''),tb.get_attribute('outerHTML')[:150])
        ok(n+'all pictures are loaded',not js("return [...document.querySelectorAll('main img')].filter(e=>e.offsetHeight&&!e.naturalWidth).map(e=>e.src)"))
        see('.bx .btn');click('.bx .btn');ok(n+'Buy opens the order',js("return !document.getElementById('co').hidden"));pic('order');d.find_element(By.ID,'coCt').send_keys('abc'+Keys.ENTER);time.sleep(.9);pic('order_wrong');ok(n+'wrong contact is refused',bool(js("return document.getElementById('coErr').textContent"))and js("return document.getElementById('coDone').hidden"))
        see('#co [data-qs="3"]');click('#co [data-qs="3"]');ok(n+'three pieces',js("return document.querySelector('#co [data-qs=\"3\"]').getAttribute('aria-checked')")=='true');ActionChains(d).send_keys(Keys.ESCAPE).perform();time.sleep(.9);ok(n+'Escape closes it',js("return document.getElementById('co').hidden"));click('.bx .btn');d.back();time.sleep(1);ok(n+'Back closes the order and stays',js("return document.getElementById('co').hidden&&location.pathname==='/en/'"))
        js('scrollTo(0,document.documentElement.scrollHeight)');time.sleep(1.6);pic('black');wheel(330,3);time.sleep(.8);pic('last');ok(n+'last screen shuts',js("return document.getElementById('foot').classList.contains('show')"));click('#fmB');pic('menu');ok(n+'menu opens',js("return !document.getElementById('fmL').hidden"));ActionChains(d).send_keys(Keys.ESCAPE).perform();time.sleep(.3);ok(n+'Escape closes the menu',js("return document.getElementById('fmL').hidden"));click('#foot > a');time.sleep(3);ok(n+'back to top',js('return scrollY')<20,js('return scrollY'))
        ok(n+'no script errors',not js('return __e'),js('return __e'))
        for l in('ru','ar'):d.get(SITE+l+'/?mac=1');time.sleep(2.5);wheel(330);time.sleep(1.2);pic(l);ok(n+l+' no sideways scroll',js('return document.documentElement.scrollWidth-innerWidth')<=0)
    except Exception:bad+=1;say('FAIL',n,traceback.format_exc()[-1500:]);pic('stopped')
    try:d.quit()
    except Exception:pass
run('Safari',webdriver.Safari);run('Chrome',webdriver.Chrome);run('Firefox',webdriver.Firefox)
say('FAILED',bad);sys.exit(bad>0)
