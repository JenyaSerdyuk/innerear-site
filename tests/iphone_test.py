# Safari in the iPhone simulator (needs a Mac with Xcode; run by .github/workflows/iphone.yml). It is Apple's own Safari, but not a real phone: no real speed, no finger pressure, no notch glare.
import json,os,subprocess,sys,time,traceback
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.safari.options import Options
from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.actions.pointer_input import PointerInput
OUT=os.environ.get('OUT','/tmp/iphone');SITE=os.environ.get('SITE','https://innerear.ai/');os.makedirs(OUT,exist_ok=True);log=open(OUT+'/log.txt','w');bad=0
def say(*a):print(*a,flush=True);print(*a,file=log,flush=True)
def ok(n,c,i=''):
    global bad
    if not c:bad+=1
    say('ok  ' if c else 'FAIL',n,'' if c else i)
def sh(*a,t=300):
    r=subprocess.run(a,capture_output=True,text=True,timeout=t);return (r.stdout+r.stderr).strip()
def pick():
    d=json.loads(subprocess.run(['xcrun','simctl','list','devices','available','-j'],capture_output=True,text=True).stdout)['devices'];al=[(k,x) for k,v in d.items() if 'iOS' in k for x in v if x['name'].startswith('iPhone')]
    say('phones:',', '.join(sorted({x['name']+' '+k.split('iOS-')[1] for k,x in al})));al.sort(key=lambda p:[int(z) for z in p[0].split('iOS-')[1].split('-')]);last=al[-1][0];L=[x for k,x in al if k==last]
    small=[x for x in L if 'SE' in x['name'] or '16e' in x['name'] or 'mini' in x['name']];big=[x for x in L if 'Max' in x['name']];mid=[x for x in L if x not in small+big];return last,[z[0] for z in (mid,big,small) if z]
osv,phones=pick();ver=osv.split('iOS-')[1].replace('-','.')
def run(dev):
    name=dev['name'].replace(' ','_');U=dev['udid'];n=f'[{dev["name"]}] ';say('=====',dev['name'],ver);sh('xcrun','simctl','boot',U);say(sh('xcrun','simctl','bootstatus',U,'-b')[-120:])
    k=[0]
    def pic(t):k[0]+=1;sh('xcrun','simctl','io',U,'screenshot','--type=jpeg',f'{OUT}/{name}_{k[0]:02d}_{t}.jpg')
    o=Options();o.set_capability('platformName','iOS');o.set_capability('browserVersion',ver);o.set_capability('safari:useSimulator',True);o.set_capability('safari:deviceUDID',U)
    for i in range(3):
        try:d=webdriver.Safari(options=o);break
        except Exception as e:say('start again:',str(e)[:200]);time.sleep(8)
    else:return ok(n+'Safari starts',False)
    d.set_script_timeout(40);js=d.execute_script
    def swipe(up=True,part=.5,times=1):
        for _ in range(times):
            h=js('return innerHeight');w=js('return innerWidth');a=int(h*(.78 if up else .28));b=int(a-h*part if up else a+h*part);f=PointerInput('touch','finger');A=ActionBuilder(d,mouse=f);p=A.pointer_action
            p.move_to_location(w//2,a);p.pointer_down();p.pause(.02);p.move_to_location(w//2,b);p.pointer_up();A.perform();time.sleep(1.3)
    def tap(sel):
        e=d.find_element(By.CSS_SELECTOR,sel);r=js('const r=arguments[0].getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]',e);f=PointerInput('touch','finger');A=ActionBuilder(d,mouse=f);p=A.pointer_action;p.move_to_location(int(r[0]),int(r[1]));p.pointer_down();p.pause(.05);p.pointer_up();A.perform();time.sleep(1.1)
    def see(sel,b='center'):js(f'document.querySelector(arguments[0]).scrollIntoView({{block:"{b}"}})',sel);time.sleep(1.6)
    try:
        d.get(SITE+'en/?iphone=1');time.sleep(3);pic('open')
        js("window.__e=[];addEventListener('error',e=>__e.push(e.message));addEventListener('unhandledrejection',e=>__e.push(String(e.reason)))")
        say('screen',js('return [innerWidth,innerHeight,devicePixelRatio,navigator.userAgent]'))
        if js("return [...document.querySelectorAll('.ckb')].some(e=>e.offsetHeight)"):
            b=[e for e in d.find_elements(By.CSS_SELECTOR,'.ckb button') if 'ecessary' in e.text];js("arguments[0].id='tNec'",b[0]);tap('#tNec');ok(n+'cookie strip closes',not js("return [...document.querySelectorAll('.ckb')].some(e=>e.offsetHeight)"))
        H="return Math.round(new DOMMatrix(getComputedStyle(document.querySelector('.half')).transform).m41)"
        ok(n+'first screen is shut',js(H)==0,js(H));swipe();time.sleep(1.2);pic('opened');ok(n+'one swipe opens it',abs(js(H))>40,js(H));y=js('return scrollY');swipe();ok(n+'the next swipe scrolls',js('return scrollY')>y+40,js('return scrollY'))
        ok(n+'no sideways scroll',js('return document.documentElement.scrollWidth-innerWidth')<=0,js('return document.documentElement.scrollWidth-innerWidth'))
        for s in('#flow','#therapy','#hears','#offer','#life','#onlyme','#letter','#reserve','#faq','#contact','#month'):
            see(s,'start');js('scrollBy(0,-70)');time.sleep(1.4);pic(s[1:])
        see('.im-a');time.sleep(1.5);pic('month_end');ok(n+'year example counts',js("return [...document.querySelectorAll('.im-c.g b')].map(e=>e.textContent).join()")=='3,5,31%,2,52',js("return [...document.querySelectorAll('.im-c.g b')].map(e=>e.textContent).join()"))
        r=js("const q=s=>document.querySelector(s).getBoundingClientRect();return ['#offer','#letter','.imp','.bcard'].map(s=>[Math.round(q(s).left),Math.round(innerWidth-q(s).right)])");ok(n+'blocks have the same edges',len({tuple(x) for x in r})==1,r)
        img=js("return [...document.querySelectorAll('main img')].filter(e=>e.offsetHeight&&!e.naturalWidth).map(e=>e.src)");ok(n+'all pictures are loaded',not img,img)
        # order window with the keyboard
        see('.bx .btn');tap('.bx .btn');ok(n+'Buy opens the order',js("return !document.getElementById('co').hidden"));pic('order');tap('#coCt');time.sleep(1);d.find_element(By.ID,'coCt').send_keys('abc');time.sleep(1);pic('order_keyboard')
        ok(n+'page does not zoom into the field',js('return visualViewport.scale')<1.02,js('return visualViewport.scale'));js("document.activeElement.blur()");time.sleep(1);tap('#coGo');pic('order_wrong');ok(n+'wrong contact is refused',bool(js("return document.getElementById('coErr').textContent"))and js("return document.getElementById('coDone').hidden"))
        js("document.querySelector('#co [data-qs=\"3\"]').scrollIntoView({block:'center'})");tap('#co [data-qs="3"]');pic('order_three');ok(n+'three pieces',js("return document.querySelector('#co [data-qs=\"3\"]').getAttribute('aria-checked')")=='true')
        tap('.co-x');time.sleep(.6);ok(n+'cross closes it',js("return document.getElementById('co').hidden"));tap('.bx .btn');d.back();time.sleep(1.2);ok(n+'Back closes the order and stays on the page',js("return document.getElementById('co').hidden&&location.pathname==='/en/'"));pic('after_back')
        # last screen
        js('scrollTo(0,document.documentElement.scrollHeight)');time.sleep(1.6);pic('black');swipe(times=3);time.sleep(1);pic('last');ok(n+'last screen shuts',js("return document.getElementById('foot').classList.contains('show')"))
        tap('#fmB');pic('menu');ok(n+'menu opens',js("return !document.getElementById('fmL').hidden"));tap('#fmB');ok(n+'menu closes',js("return document.getElementById('fmL').hidden"));tap('#foot > a');time.sleep(3);pic('top');ok(n+'back to top',js('return scrollY')<20,js('return scrollY'))
        ok(n+'no script errors',not js('return __e'),js('return __e'))
        for l in('ru','ar','ja'):
            d.get(SITE+l+'/?iphone=1');time.sleep(2.5);swipe();time.sleep(1.3);pic(l+'_open');ok(n+l+' no sideways scroll',js('return document.documentElement.scrollWidth-innerWidth')<=0);see('#reserve','start');pic(l+'_reserve')
    except Exception:
        global bad;bad+=1;say('FAIL',n,traceback.format_exc()[-1500:]);pic('stopped')
    try:d.quit()
    except Exception:pass
    sh('xcrun','simctl','shutdown',U)
for p in phones:run(p)
say('FAILED',bad);sys.exit(bad>0)
