# Does the first screen open in the real Safari? 1) what the driver's wheel does 2) keys 3) a real scroll sent by macOS itself
import os,sys,time,subprocess
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.actions.wheel_input import ScrollOrigin
OUT=os.environ.get('OUT','/tmp/mac');os.makedirs(OUT,exist_ok=True);log=open(OUT+'/probe.txt','w')
def say(*a):print(*a,flush=True);print(*a,file=log,flush=True)
d=webdriver.Safari();js=d.execute_script;d.set_window_rect(0,40,1300,800)
S="return {half:Math.round(new DOMMatrix(getComputedStyle(document.querySelector('.half')).transform).m41),y:Math.round(scrollY),wheel:window.__w,sum:window.__s,key:window.__k,focus:document.hasFocus()}"
def load():
    d.get('https://innerear.ai/en/?probe='+str(time.time()));time.sleep(3);js("localStorage.setItem('ie_consent','necessary');window.__w=0;window.__s=0;window.__k='';addEventListener('wheel',e=>{__w++;__s+=e.deltaY},{passive:true,capture:true});addEventListener('keydown',e=>{__k+=e.key+' '},true)");d.refresh();time.sleep(3);js("window.__w=0;window.__s=0;window.__k='';addEventListener('wheel',e=>{__w++;__s+=e.deltaY},{passive:true,capture:true});addEventListener('keydown',e=>{__k+=e.key+' '},true)")
load()
try:
    ActionChains(d).scroll_from_origin(ScrollOrigin.from_viewport(600,400),0,300).perform();time.sleep(2);say('driver wheel',js(S))
except Exception as e:say('driver wheel refused',str(e)[:200])
for k in('PAGE_DOWN','SPACE','ARROW_DOWN','END'):
    load();ActionChains(d).send_keys(getattr(Keys,k)).perform();time.sleep(2.2);say('key',k,js(S))
load()
subprocess.run(['osascript','-e','tell application "Safari" to activate']);time.sleep(1)
import Quartz as Q
def scroll(dy,steps=6):
    Q.CGWarpMouseCursorPosition((620,450));Q.CGEventPost(Q.kCGHIDEventTap,Q.CGEventCreateMouseEvent(None,Q.kCGEventMouseMoved,(620,450),0));time.sleep(.2)
    for _ in range(steps):Q.CGEventPost(Q.kCGHIDEventTap,Q.CGEventCreateScrollWheelEvent(None,Q.kCGScrollEventUnitPixel,1,-dy));time.sleep(.016)
scroll(25);time.sleep(2.2);say('real scroll 1',js(S));d.save_screenshot(OUT+'/probe_open.png');scroll(60,10);time.sleep(1.5);say('real scroll 2',js(S));scroll(60,20);time.sleep(1.5);say('real scroll 3',js(S));scroll(-90,60);time.sleep(2.5);say('real scroll back up',js(S));subprocess.run(['screencapture','-x',OUT+'/probe_screen.png'])
d.quit()
