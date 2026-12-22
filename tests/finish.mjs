import {chromium} from 'playwright'
import fs from 'node:fs'
import {d1} from './local-server.mjs'
import {onRequestPost} from '../functions/api/requests.js'
const b=await chromium.launch({executablePath:process.env.CHROME||undefined,args:['--disable-gpu']})
let fails=0
async function run(width){
const mobile=width<600,p=await b.newPage({viewport:{width,height:mobile?844:900},hasTouch:mobile,isMobile:mobile})
const db=d1(),wait=n=>p.waitForTimeout(n),tap=s=>p.locator(s).first()[mobile?'tap':'click']()
const check=(v,...a)=>{console.log(v?'PASS':'FAIL',width,...a);if(!v)fails++}
p.setDefaultTimeout(4000)
let mode='hold',release,seen;const gate=new Promise(r=>release=r),started=new Promise(r=>seen=r)
await p.addInitScript(()=>{window.IE_LEADS='/api/requests';localStorage.setItem('ie_consent','necessary')})
await p.route('**/*',async r=>{
 const req=r.request(),u=new URL(req.url())
 if(u.hostname!=='local.test')return r.abort()
 if(u.pathname==='/api/requests'){
 const out=await onRequestPost({request:new Request(req.url(),{method:'POST',headers:{...req.headers(),origin:u.origin},body:req.postData()}),env:db})
 const body=await out.text();seen(out.status)
 if(mode==='hold')await gate
 if(mode==='lost')return r.abort()
 return r.fulfill({status:out.status,body,contentType:'application/json'})
 }
 const file='.'+u.pathname+(u.pathname.endsWith('/')?'index.html':'')
 return fs.existsSync(file)?r.fulfill({path:file}):r.abort()
})
try{
await p.goto('https://local.test/en/?offer=a#reserve')
await p.fill('#coCt','qa@example.org');await tap('#coGo')
const status=await Promise.race([started,wait(2000)]);check(status===200||status===201,'server',status,db.count())
await tap('.co-x');await wait(350);release();await wait(500)
const hidden=await p.isHidden('#coDone');await p.evaluate(()=>window.openCheckout());await wait(600)
check(await p.isVisible('#coDone')||await p.isDisabled('#coGo'),'receipt preserved after close',hidden)
if(await p.isVisible('#coGo')){mode='ok';await tap('#coGo');await wait(400)}
check(db.count()===1,'rows after immediate retry',db.count())
check(await p.isVisible('#coDone'),'receipt after retry')
check(await p.evaluate(()=>window.dataLayer.filter(e=>e.event==='lead_saved').length===1),'one lead event')
await p.goto('https://local.test/en/');await wait(1550)
for(let i=0;i<2;i++){if(mobile){let c=await p.context().newCDPSession(p);for(const y of [650,570,470,350,220])await c.send('Input.dispatchTouchEvent',{type:y===650?'touchStart':'touchMove',touchPoints:[{x:180,y}]});await c.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})}else await p.mouse.wheel(0,650)
await wait(1500)};console.log(width,'scroll',await p.evaluate(()=>scrollY))
for(let i=0;i<16;i++){const y=await p.evaluate(()=>scrollY);await wait(340);if(y===await p.evaluate(()=>scrollY))break}
const sel=await p.evaluate(()=>['.nbuy','.fbuy'].find(s=>{const e=document.querySelector(s),r=e.getBoundingClientRect();return document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.closest(s)}));check(!!sel,'visible CTA',sel);if(sel){
 await p.evaluate(()=>{window.events=[];for(const k of ['touchstart','touchend','click'])addEventListener(k,e=>events.push([k,e.target.className]),true)})
 await tap(sel);await wait(500);console.log(width,await p.evaluate(()=>[events,scrollY,document.getElementById('co').hidden]))
 check(await p.isVisible('#coCt'),'CTA opens on first action')
 }
 if(!await p.isVisible('#coCt'))throw Error('CTA not opened');await p.fill('#coCt','qa2@example.org');mode='lost';const n=db.count();await tap('#coGo');await wait(550)
check(await p.isHidden('#coDone')&&db.count()===n+1,'lost response')
mode='ok';await tap('#coGo');await wait(500)
check(await p.isVisible('#coDone')&&db.count()===n+1,'normal retry')
}catch(e){console.log(width,e.message.slice(-230));fails++}finally{release();await p.close()}
}
await Promise.all([run(390),run(1440)]);await b.close();process.exitCode=fails?1:0
