# The engine of Safari (WebKitGTK), on Linux only:  apt install webkit2gtk-driver xvfb && pip install selenium
# xvfb-run -a -s "-screen 0 1600x1000x24" python3 tests/webkit_test.py      It is not an iPhone: no touch, no Safari bars.
import functools,http.server,os,signal,subprocess,sys,threading,time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.webkitgtk.options import Options
from selenium.webdriver.webkitgtk.service import Service
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=ROOT));threading.Thread(target=srv.serve_forever,daemon=True).start();U=f'http://127.0.0.1:{srv.server_port}/'
import glob
o=Options();o.binary_location=(glob.glob('/usr/lib/*/webkit2gtk-4.1/MiniBrowser')+['MiniBrowser'])[0];o.add_argument('--automation')
bad=[];n=0
def bell(*a):raise TimeoutError('the browser is stuck')
signal.signal(signal.SIGALRM,bell)
def start():   # the driver sometimes hangs while starting: one more try
    for k in range(3):
        try:signal.alarm(40);d=webdriver.WebKitGTK(options=o,service=Service('/usr/bin/WebKitWebDriver'));signal.alarm(100);return d
        except Exception:signal.alarm(0);subprocess.run(['pkill','WebKitWebDriver']);subprocess.run(['pkill','MiniBrowser']);time.sleep(1)
    raise SystemExit('WebKit does not start')
def until(f,sec=8):   # without a video card this engine draws 4-10 frames a second, so wait for the result, not for the clock
    e=time.time()+sec
    while time.time()<e:
        if f():return True
        time.sleep(.15)
    return bool(f())
def ok(name,c,info=''):
    global n;n+=1
    if not c:bad.append(name);print('FAIL',name,info,flush=True)
for size in((390,844),(820,1100),(1440,900)):
    for lang in('en','ru','ar'):
        d=start();t=f'[{size[0]} {lang}] '
        try:
            J=d.execute_script;d.set_window_rect(0,0,*size);d.get(U+'404.html');J("localStorage.setItem('ie_consent','necessary')");d.get(U+lang+'/');time.sleep(1.8)
            S=lambda:J("return {y:scrollY,max:document.documentElement.scrollHeight-innerHeight,o:Math.abs(new DOMMatrix(getComputedStyle(document.querySelector('.half')).transform).m41)>40,ov:document.documentElement.scrollWidth-innerWidth}")
            J("window.__er=[];addEventListener('error',e=>__er.push(e.message))");s=S();ok(t+'closed at the top',s['y']==0 and not s['o'] and s['ov']<=0,s)
            J("scrollBy(0,40)");ok(t+'opens',until(lambda:S()['o'] and not J("return document.documentElement.classList.contains('scene-lock')")));time.sleep(1.2)
            far=J("""const P=[...document.querySelectorAll('#flowsvg path.ol,#flowsvg path.gol,.mlinks path')].map(p=>p.getBoundingClientRect()).filter(r=>r.width||r.height);
              return [...document.querySelectorAll('.dotl i')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.width<20&&+getComputedStyle(e).opacity>.1}).filter(e=>{const r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2;return !P.some(p=>x>p.left-7&&x<p.right+7&&y>p.top-7&&y<p.bottom+7)}).length""");ok(t+'every dot is on its line',far==0,far)
            w=J("const h=document.querySelector('#flowsvg .moaiph').getBoundingClientRect(),q=document.querySelector('#flowsvg .plate').getBoundingClientRect();return [...document.querySelectorAll('.fwl span')].filter(e=>+getComputedStyle(e).opacity>.5).filter(e=>{const r=e.getBoundingClientRect();return r.left<h.left||r.left>q.right||r.top<h.top-10||r.bottom>h.bottom+40}).map(e=>e.textContent)");ok(t+'words fly between the head and the recorder',not w,w)
            until(lambda:J("return document.querySelector('.itime').textContent")>'04:19')
            c=J("const a=document.querySelector('.itime').getBoundingClientRect(),b=document.querySelector('#flowsvg .plate').getBoundingClientRect();return [(a.left-b.left)/b.width-.349,(a.top-b.top)/b.height-.038,document.querySelector('.itime').textContent]");ok(t+'clock',abs(c[0])<.01 and abs(c[1])<.01 and c[2]>'04:19',c)
            J("scrollBy(0,700)");ok(t+'scrolls',until(lambda:S()['y']>600,3))
            d.find_element(By.TAG_NAME,'body').send_keys(Keys.END);until(lambda:S()['y']>=S()['max']-2);time.sleep(2);s=S();ok(t+'End',s['y']>=s['max']-2,s)
            top="return document.querySelector('#final .stage').getBoundingClientRect().top";a=J(top);ActionChains(d).move_to_element(d.find_element(By.CSS_SELECTOR,'.fbuy')).click().perform();time.sleep(.8)
            ok(t+'Buy opens',J("return !document.getElementById('co').hidden"));ok(t+'the page behind does not jump',abs(J(top)-a)<=1,(a,J(top)))
            d.find_element(By.ID,'coCt').send_keys('abc');d.find_element(By.ID,'coGo').click();time.sleep(.2);ok(t+'wrong contact',J("return document.getElementById('coErr').textContent")!='')
            d.back();time.sleep(.5);ok(t+'Back closes',J("return document.getElementById('co').hidden"));d.forward();time.sleep(.5);ok(t+'Forward opens',not J("return document.getElementById('co').hidden"));d.back();time.sleep(.5)
            J("scrollTo(0,2500)");time.sleep(.5);d.refresh();time.sleep(2);s=S();ok(t+'reload keeps the place',abs(s['y']-2500)<=3 and s['o'],s);ok(t+'no errors',not J("return window.__er||[]"))
        except Exception as e:ok(t+'crash',False,repr(e)[:300])
        finally:signal.alarm(0);d.quit()
print('PASS' if not bad else 'FAILED',n-len(bad),'of',n,'webkit');os._exit(bool(bad))
