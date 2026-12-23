# Safari in the iPhone simulator with real presses and swipes (Mac with Xcode + Appium; run by .github/workflows/iphone.yml).
# It is Apple's own Safari and touch system, but not a real phone: no real speed and no real network.
import json,os,subprocess,sys,time,traceback
from appium import webdriver
from appium.options.ios import XCUITestOptions
OUT=os.environ.get('OUT','/tmp/iphone');SITE=os.environ.get('SITE','https://innerear.ai/');WANT=os.environ.get('PHONES','iPhone 17 Pro,iPhone SE (3rd generation)').split(',');os.makedirs(OUT,exist_ok=True);log=open(OUT+'/log.txt','w');bad=0
def say(*a):print(*a,flush=True);print(*a,file=log,flush=True)
def ok(n,c,i=''):
    global bad
    if not c:bad+=1
    say('ok  ' if c else 'FAIL',n,'' if c else i)
D=json.loads(subprocess.run(['xcrun','simctl','list','devices','available','-j'],capture_output=True,text=True).stdout)['devices']
AL=sorted([([int(z) for z in k.split('iOS-')[1].split('-')],x) for k,v in D.items() if 'iOS' in k for x in v],key=lambda p:p[0])
def run(want):
    global bad
    v,dev=([p for p in AL if p[1]['name']==want] or [p for p in AL if p[1]['name'].startswith('iPhone')])[-1];want=dev['name'];ver='.'.join(map(str,v));n=f'[{want}] ';f=want.replace(' ','_').replace('(','').replace(')','');say('=====',want,'iOS',ver)
    o=XCUITestOptions();o.load_capabilities({'platformName':'iOS','appium:automationName':'XCUITest','appium:udid':dev['udid'],'appium:deviceName':want,'appium:platformVersion':ver,'browserName':'Safari','appium:wdaLaunchTimeout':600000,'appium:wdaConnectionTimeout':600000,'appium:simulatorStartupTimeout':400000,'appium:newCommandTimeout':600,'appium:webviewConnectTimeout':60000,'appium:safariInitialUrl':SITE+'en/?iphone=1'})
    for i in range(2):
        try:d=webdriver.Remote('http://127.0.0.1:4723',options=o);break
        except Exception as e:say('start again:',str(e)[:400]);time.sleep(5)
    else:return ok(n+'starts',False)
    k=[0]
    def pic(t):
        k[0]+=1;p=f'{OUT}/{f}_{k[0]:02d}_{t}.jpg';subprocess.run(['xcrun','simctl','io',dev['udid'],'screenshot','--type=jpeg',p],capture_output=True)
    WEB=[c for c in d.contexts if 'WEBVIEW' in c][-1]
    def js(s,*a):
        if d.current_context!=WEB:d.switch_to.context(WEB)
        r=d.execute_script('const r=(function(){'+s+'\n}).apply(null,arguments);return r===undefined?"null":JSON.stringify(r)',*a);
        if not isinstance(r,str):return r
        try:return json.loads(r)
        except ValueError:return r
    def nat(cmd,**a):d.switch_to.context('NATIVE_APP');return d.execute_script('mobile: '+cmd,a)
    off=[0,0]
    def tapxy(x,y):nat('tap',x=x+off[0],y=y+off[1]);time.sleep(1)
    def tap(sel):r=js('const r=document.querySelector(arguments[0]).getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]',sel);tapxy(*r)
    def swipe(up=True,times=1,part=.5):
        for _ in range(times):
            h=js('return innerHeight');w=js('return innerWidth');a=h*(.72 if up else .25);b=a-h*part if up else a+h*part
            nat('dragFromToWithVelocity',fromX=w/2+off[0],fromY=a+off[1],toX=w/2+off[0],toY=b+off[1],pressDuration=0.02,holdDuration=0.02,velocity=1400);time.sleep(1.4)
    def see(sel,b='center'):js(f'document.querySelector(arguments[0]).scrollIntoView({{block:"{b}"}})',sel);time.sleep(1.5)
    try:
        d.switch_to.context(WEB)
        for _ in range(3):
            d.get(SITE+'en/?iphone=1');time.sleep(3);ready=js("return [location.href,!!document.getElementById('final'),innerWidth]");say('page',ready)
            if isinstance(ready,list) and ready[1]:break
            WEB=[c for c in d.contexts if 'WEBVIEW' in c][-1]
        time.sleep(3);js("window.__e=[];window.__t=null;addEventListener('error',e=>__e.push(e.message));addEventListener('unhandledrejection',e=>__e.push(String(e.reason)));addEventListener('touchstart',e=>{__t=[e.touches[0].clientX,e.touches[0].clientY]},{passive:true,capture:true})");pic('open')
        # Safari's own hint may cover the page: close it, then learn where the page starts on the screen
        for _ in range(4):
            js('window.__t=null');nat('tap',x=30,y=330);time.sleep(.8);t=js('return window.__t')
            if t:off[0],off[1]=30-t[0],330-t[1];break
        say('page starts at',off,'screen',js('return [innerWidth,innerHeight,devicePixelRatio]'));ok(n+'the page feels a finger',bool(t));pic('ready')
        CK="return [...document.querySelectorAll('.ckb')].some(e=>e.offsetHeight)"
        if js(CK):js("[...document.querySelectorAll('.ckb button')].find(b=>/necessary/i.test(b.textContent)).id='tNec'");tap('#tNec');ok(n+'cookie strip closes',not js(CK))
        H="return Math.round(new DOMMatrix(getComputedStyle(document.querySelector('.half')).transform).m41)"
        ok(n+'first screen is shut',js(H)==0,js(H));swipe();time.sleep(1.2);pic('opened');ok(n+'one swipe opens it',abs(js(H))>40,js(H));y=js('return scrollY');swipe();ok(n+'the next swipe scrolls',js('return scrollY')>y+40,js('return scrollY'))
        Y=[];
        for _ in range(4):swipe();Y.append(js('return Math.round(scrollY)'))
        ok(n+'swipes keep going down',Y==sorted(Y) and len(set(Y))==4,Y);swipe(False,2);ok(n+'and up',js('return scrollY')<Y[-1]-100)
        ok(n+'no sideways scroll',js('return document.documentElement.scrollWidth-innerWidth')<=0)
        for s in('#hears','#offer','#life','#letter','#month'):see(s,'start');js('scrollBy(0,-70)');time.sleep(1.4);pic(s[1:])
        see('.bx .btn');tap('.bx .btn');ok(n+'Buy opens the order',js("return !document.getElementById('co').hidden"));pic('order');tap('#coCt');time.sleep(1.5);pic('order_keyboard')
        d.switch_to.context('NATIVE_APP');kb=d.is_keyboard_shown();ok(n+'keyboard opens',kb);ok(n+'page does not zoom into the field',js('return visualViewport.scale')<1.02,js('return visualViewport.scale'))
        r=js("const v=visualViewport,q=document.getElementById('coCt').getBoundingClientRect();return[q.top-v.offsetTop,q.bottom-v.offsetTop,v.height]");ok(n+'the field is above the keyboard',r[0]>=0 and r[1]<=r[2],r)
        d.switch_to.context('NATIVE_APP')
        try:d.switch_to.active_element.send_keys('abc\n')
        except Exception as e:say('typing:',str(e)[:120]);js("const c=document.getElementById('coCt');c.value='abc';c.dispatchEvent(new Event('input',{bubbles:true}));c.blur()");tap('#coGo')
        time.sleep(1);pic('order_wrong');ok(n+'wrong contact is refused',bool(js("return document.getElementById('coErr').textContent"))and js("return document.getElementById('coDone').hidden"));js('document.activeElement.blur()');time.sleep(1)
        js("document.querySelector('#co [data-qs=\"3\"]').scrollIntoView({block:'center'})");time.sleep(.5);tap('#co [data-qs="3"]');pic('order_three');ok(n+'three pieces',js("return document.querySelector('#co [data-qs=\"3\"]').getAttribute('aria-checked')")=='true')
        y=js('return scrollY');swipe();ok(n+'the page under the order stays',abs(js('return scrollY')-y)<3);js("document.querySelector('.co-x').scrollIntoView({block:'center'})");tap('.co-x');ok(n+'cross closes it',js("return document.getElementById('co').hidden"))
        # the phone is turned in the middle of the page and at the end
        for q in('#month','#life'):
            js("const e=document.querySelector(arguments[0]);scrollTo(0,e.getBoundingClientRect().top+scrollY+e.offsetHeight*.45-innerHeight*.4)",q);time.sleep(1)
            for o2 in('LANDSCAPE','PORTRAIT'):d.switch_to.context('NATIVE_APP');d.orientation=o2;time.sleep(3);r=js("const r=document.querySelector(arguments[0]).getBoundingClientRect();return[r.top,r.bottom,innerHeight]",q);ok(n+q+' stays after the turn '+o2,r[0]<r[2]*.6 and r[1]>r[2]*.2,r);pic('turn_'+q[1:]+'_'+o2[:4])
        js('scrollTo(0,document.documentElement.scrollHeight)');time.sleep(1.6);pic('black');swipe(times=3);time.sleep(.8);pic('last');r=js("const f=document.querySelector('#final'),s=f.querySelector('.stage').getBoundingClientRect();return[f.getBoundingClientRect().top,s.top,s.bottom,innerHeight]");ok(n+'the last scene fills the screen',r[0]<=0.6 and r[2]>=r[3]-1,r);ok(n+'last screen shuts',js("return document.getElementById('foot').classList.contains('show')"))
        tap('#fmB');pic('menu');ok(n+'menu opens',js("return !document.getElementById('fmL').hidden"));tap('#fmB');ok(n+'menu closes',js("return document.getElementById('fmL').hidden"));tap('#foot > a');time.sleep(3);pic('top');ok(n+'back to top',js('return scrollY')<20,js('return scrollY'));ok(n+'no script errors',not js('return __e'),js('return __e'))
        for l in('ru','ar'):
            d.switch_to.context(WEB);d.get(SITE+l+'/?iphone=1');time.sleep(3);swipe();time.sleep(1.2);pic(l);ok(n+l+' opens with a swipe',abs(js(H))>40,js(H));ok(n+l+' no sideways scroll',js('return document.documentElement.scrollWidth-innerWidth')<=0)
    except Exception:bad+=1;say('FAIL',n,traceback.format_exc()[-1300:]);pic('stopped')
    try:d.quit()
    except Exception:pass
    subprocess.run(['xcrun','simctl','shutdown',dev['udid']],capture_output=True)
for p in WANT:run(p)
say('FAILED',bad);sys.exit(bad>0)
