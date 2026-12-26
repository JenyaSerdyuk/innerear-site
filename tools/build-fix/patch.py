import re,json,glob,sys
B='/home/claude/ie_before_1222/';O='/home/claude/ie/'
TR=json.load(open('tr.json'));R=lambda f:open(f).read()
sh=R('shadow.txt');url=None
def one(s,a,b,n=1,tag=''):
    c=s.count(a);assert c==n,(tag or a[:70],c);return s.replace(a,b)
def cut(s,start,end,new,incl=False):
    i=s.index(start);j=s.index(end,i)+(len(end) if incl else 0);assert s.count(start)==1,(start[:50],s.count(start));return s[:i]+new+s[j:]
for p in ['index.html']+[f'{l}/index.html' for l in TR]:
    l='en' if p=='index.html' else p[:2];T=TR[l];s=R(B+p)
    url=re.search(r'LEADS_URL="([^"]+)"',s).group(1)
    # start position
    s=cut(s,'/* every visit starts at the very top','</script>',R('head.js'))
    # css
    s=one(s,'/*nov11-batch*/',R('extra.css').replace('\n','')+'/*nov11-batch*/')
    s=s.replace('html.lenis,html.lenis body{height:auto}','').replace('.lenis.lenis-smooth{scroll-behavior:auto!important}','')
    # Lenis out
    s=re.sub(r'<script src="https://cdn\.jsdelivr\.net/npm/lenis[^>]*></script>\n?','',s)
    # flying words + baked shadow
    s,n=re.subn(r'<text class="fw[^"]*"[^>]*>.*?</text>','',s,flags=re.S);assert n==8,n
    s=one(s,' filter="url(#plsh)"','');s=one(s,'<image class="plate"',f'<image class="platesh" href="{sh}" x="256" y="62" width="320" height="420"/><image class="plate"')
    s,n=re.subn(r'<filter id="plsh".*?</filter>','',s,flags=re.S);assert n==1
    s=one(s,'[".plate","translate(516 260) scale(.8) translate(-516 -260)"],','[".plate","translate(516 260) scale(.8) translate(-516 -260)"],[".platesh","translate(516 260) scale(.8) translate(-516 -260)"],')
    s=cut(s,"/* words-vary",'</script>',R('words.js'))
    s=cut(s,'  /* the flowing words stop while the picture is off screen','{rootMargin:"200px 0px"}).observe(sv)','  ',True).replace('  })();\n/* the signal names','})();\n/* the signal names')
    # scenes
    s=cut(s,'function lockScroll(on,align){','/* last real input','''function lockScroll(on,align){if(on===locked)return;locked=on;lockY=scrollY;if(on){if(align){lockY=Math.round(scrollY+align);scrollTo(0,lockY)}lastSY=lockY}document.documentElement.classList.toggle("scene-lock",on);if(!on&&pendKey){const k=pendKey;pendKey="";const m=document.documentElement.scrollHeight;scrollTo(0,k==="End"?m:k==="Home"?0:scrollY+(k==="PageDown"||k===" "?1:0)*innerHeight*.85)}}
/* while a scene plays the page is held; a movement the other way turns the curtains round at once, a key pressed meanwhile is carried out right after */
let pendKey="",lkLast=0,lkAbs=0;
const turnBack=dy=>{const I=splits&&splits[0];if(!I||!I.moving)return;if(dy<0&&lockY>8)lockY=0;else if(dy>0&&lockY<=8)lockY=12;else return;scrollTo(0,lockY)};
const stopEv=e=>{if(!locked)return;if(e.cancelable)e.preventDefault();if(e.type!=="wheel"||coarse)return;const now=performance.now(),a=Math.abs(e.deltaY),fresh=now-lkLast>250||a>lkAbs*1.3;lkLast=now;lkAbs=a;if(fresh)turnBack(e.deltaY)};
/* swipe-open (phones): at the very top with the curtains closed a swipe up of 30 px opens them, the page itself does not move */
let sw0=null,swHold=false;addEventListener("touchstart",e=>{sw0=e.touches&&e.touches[0]?e.touches[0].clientY:null;swHold=coarse&&scrollY<=8&&!window.__iO},{passive:true,capture:true});
const swMove=e=>{if(!swHold||sw0===null||!e.touches||!e.touches[0])return;if(e.cancelable)e.preventDefault();if(sw0-e.touches[0].clientY>=30){window.__iO=1;wake()}};
addEventListener("touchend",()=>{swHold=false;sw0=null},{passive:true,capture:true});
/* the listeners that may stop a scroll exist only near the two scenes; everywhere else the browser scrolls without asking the page */
let armed=false;const arm=on=>{if(on===armed)return;armed=on;const f=on?addEventListener:removeEventListener,o={passive:false};f("wheel",stopEv,o);f("touchmove",stopEv,o);f("touchmove",swMove,{passive:false,capture:true})};
addEventListener("keydown",e=>{if(locked&&["ArrowDown","ArrowUp","PageDown","PageUp"," ","Home","End"].includes(e.key)&&!/^(INPUT|TEXTAREA)$/.test(e.target.tagName)){e.preventDefault();if(["End","Home","PageDown"," "].includes(e.key))pendKey=e.key}});
addEventListener("scroll",()=>{if(locked&&Math.abs(scrollY-lockY)>1)scrollTo(0,lockY)},{passive:true});
/* one clock for all scenes: it runs while something moves and sleeps when the page is at rest */
let awake=0,rid=0;const wake=()=>{awake=performance.now()+1400;if(!rid)rid=requestAnimationFrame(frame)};window.__wake=wake;
function frame(now){rid=0;if(document.documentElement.classList.contains("emu-on"))return;update();if(window.__twinTick)window.__twinTick(now);if(window.__sceneBusy)awake=performance.now()+1400;if(performance.now()<awake)rid=requestAnimationFrame(frame)}
["scroll","wheel","touchstart","touchmove","touchend","keydown","pointerdown","click","resize","orientationchange","load","pageshow"].forEach(n=>addEventListener(n,wake,{passive:true}));document.addEventListener("visibilitychange",wake);
''')
    s=one(s,'const settled=!window.__lenis||Math.abs(window.__lenis.velocity||0)<.5;\n','\n')
    s=cut(s,'      /* stopped close to the top: the page glides','      /* the black screen holds on its own','')
    s=one(s,'const target=s.final?s.tgt:(coarse?','const target=s.final?s.tgt:window.__resume?(coarse&&(window.__iO=1),1):(coarse?')
    s=one(s,'if(s.anim===undefined)s.anim=0;','if(s.anim===undefined)s.anim=window.__resume&&!s.final?1:0;')
    s=one(s,'const moving=Math.abs(target-s.anim)>.001;','/* far jump (scrollbar, End): the first screen is already behind, nothing to play or hold */if(!s.final&&target&&scrollY>vh*.6)s.anim=1;\n    const moving=Math.abs(target-s.anim)>.001;')
    s=one(s,'dt/(s.final?SCENE:SCENE*1.15));','dt/(s.final?(s.tgt?SCENE:SCENE*.5):SCENE*1.15));')
    s=one(s,'<(coarse?1200:0)','<(coarse?250:0)')
    s=one(s,'lockScroll(!!(I.moving||F.moving||justOpen)','{const live=I.anim>.9&&RR[0].bottom>0;if(live!==window.__liveNow){window.__liveNow=live;window.__introLive&&window.__introLive(live)}}\n  arm(locked||scrollY<=vh*.5||fr0<vh*1.5);\n  lockScroll(!!(I.moving||(F.moving&&F.tgt)||justOpen)')
    s=one(s,'window.addEventListener("resize",()=>{splits.forEach(x=>x._t=undefined);measure();update()});','window.addEventListener("resize",()=>{splits.forEach(x=>x._t=undefined);measure();update()});if(window.ResizeObserver)new ResizeObserver(()=>{splits.forEach(x=>x._t=undefined);wake()}).observe(document.body);')
    # snapFirst / glide / Lenis setup
    i=s.index('const reduce=matchMedia("(prefers-reduced-motion: reduce)").matches;');j=s.index('/* that screen always fits the window',i)
    old=s[i:j];nav=re.search(r'const navH=.*?;|navH=\(\)=>[^;]*;',old);assert 'navH=()=>' in old
    s=s[:i]+'const reduce=matchMedia("(prefers-reduced-motion: reduce)").matches,navH=()=>(nav&&nav.offsetHeight)||56;\n'+s[j:]
    s=cut(s,'if(window.Lenis&&!reduce){','document.addEventListener("click",e=>{\n  const a=e.target.closest("a[data-scroll]")','wake();\n')
    s=one(s,'if(lenis)lenis.scrollTo(0,{immediate:true,force:true});window.scrollTo(0,0);lastSY=0;return}','window.__iO=0;window.__pull=0;window.scrollTo(0,0);lastSY=0;wake();return}')
    s=cut(s,'  if(lenis){window.__jump=true;lenis.scrollTo(el',':"smooth"});','''  /* a menu jump: the scenes do not hold the page on the way; any movement of the visitor takes over at once */
  if(!el)return;window.__jump=true;clearTimeout(window.__jt);let tries=0;const goal=()=>{let y=0;for(let n=el;n;n=n.offsetParent)y+=n.offsetTop;return Math.max(0,Math.min(document.documentElement.scrollHeight-innerHeight,Math.round(y+off)))};
  /* an older movement may end in the middle of the way: then the jump simply goes on */
  const end=e=>{if(e&&e.type==="scrollend"&&Math.abs(scrollY-goal())>4&&tries<3){tries++;window.scrollTo({top:goal(),behavior:reduce?"auto":"smooth"});return}if((!e||e.type==="scrollend")&&Math.abs(scrollY-goal())>4)window.scrollTo(0,goal());clearTimeout(window.__jt);window.__jump=false;lastSY=scrollY;["scrollend","wheel","touchstart","keydown"].forEach(n=>removeEventListener(n,end));wake()};
  window.scrollTo({top:goal(),behavior:reduce?"auto":"smooth"});window.__jt=setTimeout(()=>end(),2600);setTimeout(()=>["scrollend","wheel","touchstart","keydown"].forEach(n=>addEventListener(n,end,{passive:true})),60);''',True)
    # second loop → the same clock
    s=one(s,'(function twinLoop(now){','window.__twinTick=function(now){')
    s=one(s,'if(document.documentElement.classList.contains("emu-on")){requestAnimationFrame(twinLoop);return}','')
    s=one(s,'if(!w.on&&now-w.t0>500)twinSet(w,true)});\n  requestAnimationFrame(twinLoop)})(performance.now());','if(!w.on&&now-w.t0>500)twinSet(w,true)})};')
    # photo window that no page uses
    s=re.sub(r'<div class="lb" id="lb".*?</div>\n?','',s,flags=re.S)
    s=cut(s,'/* pictures */\nlet openT=-1','/* copy */\nconst copyB','') if '/* pictures */\nlet openT=-1' in s else s
    # spacing: letters are never squeezed
    s=one(s,'for(const d of [0,-.006,.006,-.012,.012,-.018,.018,-.024])for(const ws of [0,-.04,-.08])','for(const d of [0])for(const ws of [0,-.03,-.06])')
    # "?" never alone on a line
    a='<span class="gain">${g[i]}${T.whys&&T.whys[i]?`<button type="button" class="why" aria-expanded="false" aria-label="${T.whyL}">?</button>`:""}</span>'
    s=one(s,a,'<span class="gain">${T.whys&&T.whys[i]?gainQ(g[i]):g[i]}</span>')
    s=one(s,'li(T.hears,"hears",ICO,T.gains);','const gainQ=t=>{const k=t.lastIndexOf(" ")+1||Math.max(0,t.length-2);return t.slice(0,k)+`<span class="gk">${t.slice(k)}<button type="button" class="why" aria-expanded="false" aria-label="${T.whyL}">?</button></span>`};li(T.hears,"hears",ICO,T.gains);')
    # placeholders are not shown
    s=one(s,'id="reviews"','id="reviews" hidden');SOC='<div class="soc"><div><a class="copy mono" href="https://x.com/whytfnotinc" target="_blank" rel="noopener" data-soc="x">X</a><a class="copy mono" href="https://www.reddit.com/user/whytfnotinc/" target="_blank" rel="noopener" data-soc="reddit">Reddit</a></div></div>'
    s,n=re.subn(r'<div class="soc"><div>.*?</div></div>',SOC,s,flags=re.S)
    if not n:s=one(s,'<button class="copy mono" id="copy" data-i="copy">Copy</button></div>','<button class="copy mono" id="copy" data-i="copy">Copy</button>'+SOC+'</div>')
    s,n=re.subn(r'<div class="pay" id="pay".*?</div><div class="payp" id="payp">.*?</div>','',s,flags=re.S);assert n==1,n
    # old reserve form code
    i=s.index('/* reserve */\nlet db=null');j=s.index('})();\n</script>',i);s=s[:i]+s[j:]
    # price script no longer needed (checkout counts itself), keep the "?" toggle
    s=cut(s,'/* payment choice: crypto shows','</script>','')
    # the row of links is as wide as the email line in right-to-left languages too
    s=one(s,'s.style.width=(b.right-a.left)+"px"','s.style.width=(Math.max(a.right,b.right)-Math.min(a.left,b.left))+"px"')
    # checkout
    i=s.index('/* checkout window, card first');j=s.index('</script>',i);old=s[i:j]
    K=json.loads(re.search(r'const K=(\{"title".*?\});',old).group(1));dep,full=re.search(r'pl==="dep"\?(\d+):(\d+)',old).groups()
    ru=l=='ru';lst=21490 if ru else 229
    k={x:K[x] for x in ('ct','ctBad','doneT','close','req')};k.update(pay=T['pay'],note=T['note'],doneP=T['doneP'],send=T['send'],fail=T['fail'],tot=T['tot'],now=T['now'],rest=T['rest'],num=T['num'],fresh=T['fresh'],lang=l)
    P=dict(full=int(full),dep=int(dep),list=lst,cur='₽' if ru else '$')
    s=s[:i]+R('checkout.js').strip().replace('__K__',json.dumps(k,ensure_ascii=False)).replace('__P__',json.dumps(P,ensure_ascii=False))+s[j:]
    s,n=re.subn(r'(data-plan="dep">.*?<b>[^<]*</b>)<em>[^<]*</em>',lambda m:m.group(1)+'<em>'+T['now'].lower()+'</em>' if l not in('de',) else m.group(1)+'<em>'+T['now']+'</em>',s,flags=re.S);assert n==1,n
    # lead sender before the checkout script; contact form
    i=s.rindex('<script>',0,s.index('/* checkout window: plan'));s=s[:i]+'<script>'+R('lead.js').strip().replace('__URL__',url)+'</script><script>'+s[i+8:]
    i=s.index('/* contact form: sends to the Google Sheet');j=s.index('</script>',i);C=re.search(r'C=(\{"ok".*?\})',s[i:j]).group(1)
    s=s[:i]+R('cform.js').strip().replace('__C__',C).replace('__L__',l)+s[j:]
    # button note
    s=s.replace('fnote:"Payment today · fits most phones"',f'fnote:"{TR["en"]["fn"]}"');s=re.sub(r'"fnote": "[^"]*"',lambda m:f'"fnote": "{T["fn"]}"',s);s=s.replace('data-i="fnote">Payment today · fits most phones',f'data-i="fnote">{T["fn"]}')
    # timers that never stopped
    s=one(s,'setInterval(draw,700)','document.addEventListener("ie-live",go);[1000,2500].forEach(t=>setTimeout(go,t))')
    s=one(s,'setInterval(function(){if((window.scrollY||0)<innerHeight*2)all()},700);','document.addEventListener("ie-live",all);[900,2500].forEach(function(t){setTimeout(all,t)});')
    s=cut(s,'(function loop(now){var u=w.closest','(performance.now())','''/* the clock ticks once a second and only while it is on the screen */var u=w.closest('.under'),tm=0;function look(){var vis=u&&u.classList.contains('egg')&&parseFloat(getComputedStyle(w).opacity)>.5;t.style.transition=p.style.transition;if(vis&&!on){on=true;s=259;t.textContent=fmt(s);clearInterval(tm);tm=setInterval(function(){s++;t.textContent=fmt(s)},1000)}else if(!vis&&on){on=false;clearInterval(tm)}}look();if(u&&window.MutationObserver)new MutationObserver(look).observe(u,{attributes:true,attributeFilter:['class','style']})''',True)
    # swipe gesture moved into the scene code
    s=cut(s,'/* swipe-open gesture (phones)','</script>','/* swipe-open lives in the scene code */')
    # tablet cards: the card styles reached only 700 px while the cards themselves are shown up to 820
    s,n=re.subn(r'@media \(max-width:700px\)\{(\s*\.flowwrap\{overflow:visible\})',r'@media (max-width:820px){\1',s);assert n==1,n
    s=one(s,'svg.innerHTML=h};','svg.innerHTML=h;window.__dots&&window.__dots(svg)};')
    s=one(s,'last=k;H[k]();','last=k;/* on phones the red dot itself lights the block it enters; where the line is not shown (a phone on its side) the blocks light up on their own */if(window.__liveNow&&!document.hidden&&(innerWidth>820||!document.querySelector("#intro .mlinks").getBoundingClientRect().width))window.__hit(k);')
    s=one(s,'F.moving&&F.tgt&&fr0>0&&fr0<vh*.25?fr0:0)}','F.moving&&F.tgt&&fr0>0&&fr0<vh*.25?fr0:0)}'[:-1]+';/* closing: the page stands exactly at the top */if(locked&&I.moving&&!coarse&&lockY>0&&lockY<=8){lockY=0;scrollTo(0,0)}}')
    s=one(s,'const base=performance.now(),GAP=1800;','window.__hit=k=>H[k]&&H[k]();const base=performance.now(),GAP=1800;')
    s=one(s,'h+=`<circle r="3" class="rd"><animateMotion dur="3.2s" repeatCount="indefinite"><mpath href="#mlr"/></animateMotion></circle>`;','rr.forEach(r=>{h+=`<path class="mlt" fill="none" d="M${px.toFixed(1)} ${py.toFixed(1)} V${turn} H${rx.toFixed(1)} V${r.m.toFixed(1)} H${(rtl?r.r:r.l).toFixed(1)}"/>`});')
    # two-row: a phrase that is too long even when small goes in two tight rows inside the same height
    s=one(s,'function fit(e){e.style.fontSize="";','function wide(e){var r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect().width>e.getBoundingClientRect().width-1}function fit(e){["font-size","white-space","line-height","text-wrap"].forEach(function(k){e.style.removeProperty(k)});')
    s=one(s,'s>9&&i<40){s-=.5;e.style.fontSize=s+"px";i++}}','s>8.5&&i<40){s-=.5;e.style.fontSize=s+"px";i++}if(wide(e)){e.style.fontSize="9px";e.style.setProperty("white-space","normal","important");e.style.setProperty("line-height","8.5px","important");e.style.setProperty("text-wrap","balance","important")}}')
    s=one(s,'(e.scrollHeight>e.clientHeight+1||e.scrollWidth>e.clientWidth+1)&&s>8.5','(e.scrollHeight>e.clientHeight+1||wide(e))&&s>8.5')
    s=one(s,'  nav.classList.toggle("show",I.anim','  {const end=fr.top<vh*.5;if(end!==window.__atEnd){window.__atEnd=end;document.documentElement.classList.toggle("at-end",end)}}\n  nav.classList.toggle("show",I.anim')
    # Safari: with overflow:hidden on the body too, the pinned scenes come loose and jump while the window is open
    s=one(s,'html.co-open,html.co-open body{overflow:hidden!important}','html.co-open{overflow:hidden!important}html.co-open body{overflow:visible!important}')
    # End or PageDown pressed on the closed first screen: carried out right after the opening
    s=one(s,'addEventListener("keydown",e=>{if(locked&&[','addEventListener("keydown",e=>{const I=splits[0];if(!locked&&I&&scrollY<=8&&(I.anim||0)<.99&&["End","PageDown"," "].includes(e.key)&&!/^(INPUT|TEXTAREA|BUTTON|A)$/.test(e.target.tagName)){e.preventDefault();pendKey=e.key==="End"?"End":"";window.__iO=1;scrollTo(0,12);wake();return}if(locked&&[')
    # one-measure: both numbers of a red and green pair are of the same kind: a count next to a count, percents next to percents
    s=one(s,'G=[[-42,-45,-48,-51,-47]','/* one-measure: a pair always has one kind of number */G=[[142,146,151,158,149]')
    s=one(s,'gf=[function(v){return Math.abs(v)+"%"}','gf=[function(v){return ""+v}')
    # stress and calm are the pair in percents and always make 100% together
    s=one(s,'{b:69,st:1,min:50,max:91,seq:[72,81,64,55,68,86,90,77,59,66,84,71],f:v=>(v/10).toFixed(1)}','{b:38,st:1,min:20,max:60,seq:[42,35,47,31,44],f:v=>v+"%"}')
    s=one(s,'[24,27,31,29,33]','[56,58,65,53,69]')
    for a,b in(('42%','142'),('24%','62%')):
        for c in('gn','fc-n'):s=one(s,f'class="{c}">{a}<',f'class="{c}">{b}<')
    if l=='ar': # RTLPRICE
        s=re.sub(r'(?<=[\u0600-\u06ff][\s])\$(\d+)(?=[،.\s<])','\u2066$\\1\u2069',s) # 229،
        s,n=re.subn(r'("Buy · \$139": "[^"$]*)\$139"','\\1\u2066$139\u2069"',s);assert n==1,n
    # SIXFEAT: the heading promises as many features as the list has
    if l not in('en','ru'):
        s,n=re.subn(r'(data-i="h2">)5',r'\g<1>6',s);assert n==1,n
        s,n=re.subn(r'("h2": ")5',r'\g<1>6',s);assert n==1,n
    # images
    s=one(s,'<img class="bb-img" ','<img class="bb-img" loading="lazy" decoding="async" ');s=one(s,'<img class="fplate" ','<img class="fplate" loading="lazy" decoding="async" ')
    pre='' if p=='index.html' else '../'
    s=one(s,'<meta name="claude:viewport-fit-sides" content="cover">',f'<meta name="claude:viewport-fit-sides" content="cover">\n<link rel="preload" as="image" href="{pre}img/4ba12abe8f29.webp" fetchpriority="high"><link rel="preload" as="image" href="{pre}img/341656806985.webp">')
    s=s.replace('4ba12abe8f29.webp','head-88.webp')
    open(O+p,'w').write(s)
    print(p,len(s),'lenis' , len(re.findall(r'lenis',s)),'claude.use',s.count('claude.use'))


# REFPAGE: the partner page saves through the same receipt; the link appears only after it
s=open(B+'ref/index.html').read()
s=one(s,'<script>\n(function(){\nvar PCT','<script>'+R('lead.js').strip().replace('__URL__',url)+'</script>\n<script>\n(function(){\nvar PCT')
s=one(s,'var db=null,user=null,uid=null,code=null,unsub=null;','var code=null;')
s=cut(s,'  if(!db){$("note").textContent=T.off;return}','function newCode()','  $("note").textContent=T.off}\n')
s=one(s,'$("f").addEventListener("submit",async function(ev){','var made="";$("f").addEventListener("submit",async function(ev){')
s=cut(s,'  var c=newCode();','$("copy").addEventListener','  var b=$("f").querySelector("button");if(b.disabled)return;b.disabled=true;var kept=(g("ie-ref-try")||"").split("|");made=kept[0]===em&&kept[1]?kept[1]:newCode();p("ie-ref-try",em+"|"+made);   /* a repeat after a failure or a reload keeps the same code for the same email */\n  try{await ieSend({type:"partner",email:em,code:made,lang:L})}catch(e){$("err").textContent=T.fail;b.disabled=false;return}\n  p("ie-ref-mine",made);show(made)});\n')
s=cut(s,'if(window.claude&&claude.use){','})();\n</script>','if(mine)show(mine);\n')
live=open('/home/claude/innerear-ai/en/index.html').read();i=live.index('<!-- self-fonts');F=live[i:live.index('</style>',i)+8]
L=re.findall(r'<link[^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>\s*',s);assert len(L)==3
s=s.replace(L[0],F).replace(L[1],'').replace(L[2],'')
assert 'claude.use' not in s
open(O+'ref/index.html','w').write(s);print('ref ok')
# one real H1 with words for search engines and screen readers; the animated name stays a picture of letters
import html as _h
for l in 'en ru de es fr it pt zh ja ko hi ar'.split():
    s=open(O+l+'/index.html').read();t=re.search(r'<meta property="og:title" content="([^"]*)"',s).group(1).replace(' · ',': ')
    s=one(s,'<h1 class="word load" aria-label="Inner Ear"></h1>','<h1 style="position:absolute;width:1px;height:1px;margin:0;overflow:hidden;clip-path:inset(50%);white-space:nowrap">'+t+'</h1><div class="word load" aria-hidden="true"></div>')
    open(O+l+'/index.html','w').write(s)
print('h1 ok')

# the device as the owner describes it now: 55 g, on the back of a phone, held by a magnet
F={'en':('Size about 45 × 25 × 9 mm, weight about 15 g','Fits the back of most phones, weight about 55 g','Wear it as a clip, on a magnet or on a cord','It holds on your phone with a magnet'),
'ru':('Размер около 45 × 25 × 9 мм, вес около 15 г','Подходит на заднюю крышку большинства телефонов, вес около 55 г','Носится на клипсе, на магните или на шнурке','Держится на телефоне на магните'),
'de':('Größe etwa 45 × 25 × 9 mm, Gewicht etwa 15 g','Passt auf die Rückseite der meisten Handys, Gewicht etwa 55 g','Tragbar als Clip, mit Magnet oder an einer Schnur','Hält mit einem Magneten am Handy'),
'es':('Tamaño de unos 45 × 25 × 9 mm, peso de unos 15 g','Cabe en la parte trasera de la mayoría de los teléfonos, pesa unos 55 g','Se lleva con clip, con imán o colgado de un cordón','Se sujeta al teléfono con un imán'),
'fr':('Taille d’environ 45 × 25 × 9 mm, poids d’environ 15 g','Tient au dos de la plupart des téléphones, poids d’environ 55 g','Se porte avec un clip, un aimant ou un cordon','Il se fixe au téléphone avec un aimant'),
'it':('Dimensioni di circa 45 × 25 × 9 mm, peso di circa 15 g','Sta sul retro della maggior parte dei telefoni, peso di circa 55 g','Si indossa con clip, magnete o cordino','Si attacca al telefono con un magnete'),
'pt':('Tamanho de cerca de 45 × 25 × 9 mm, peso de cerca de 15 g','Cabe na parte de trás da maioria dos celulares, peso de cerca de 55 g','Use com clipe, ímã ou cordão','Fica preso ao celular com um ímã'),
'zh':('尺寸约 45 × 25 × 9 毫米，重量约 15 克','适合贴在大多数手机背面，重量约 55 克','可用夹子、磁吸或挂绳佩戴','用磁铁吸附在手机上'),
'ja':('サイズ約 45 × 25 × 9 mm、重さ約 15 g','ほとんどのスマホの背面に収まるサイズ、重さ約 55 g','クリップ、マグネット、ストラップで身につけられます','マグネットでスマホに取り付けます'),
'ko':('크기 약 45 × 25 × 9 mm, 무게 약 15 g','대부분의 휴대폰 뒷면에 맞는 크기, 무게 약 55 g','클립, 자석, 줄로 착용할 수 있습니다','자석으로 휴대폰에 붙입니다'),
'hi':('आकार लगभग 45 × 25 × 9 मिमी, वज़न लगभग 15 ग्राम','ज़्यादातर फ़ोन के पीछे फ़िट होता है, वज़न लगभग 55 ग्राम','क्लिप, मैग्नेट या डोरी के साथ पहनें','यह मैग्नेट से फ़ोन पर टिकता है'),
'ar':('المقاس نحو 45 × 25 × 9 مم، والوزن نحو 15 غ','يناسب ظهر معظم الهواتف، والوزن نحو 55 غ','يُثبَّت بمشبك أو مغناطيس أو حبل','يثبت على الهاتف بمغناطيس')}
for l,(a,b,c,d) in F.items():
    s=open(O+l+'/index.html').read();s=one(one(s,a,b),c,d);open(O+l+'/index.html','w').write(s)
print('device ok')

# no choice of payment any more, so the answer about several devices does not mention it; the delivery time stands right under the order button
SH={'en':'Ships about 2 months after Batch 001 is fully funded','ru':'Отправим примерно через 2 месяца после полного сбора партии 001','de':'Versand etwa 2 Monate, nachdem Batch 001 vollständig finanziert ist','es':'Se envía unos 2 meses después de que el lote 001 esté totalmente financiado','fr':'Expédition environ 2 mois après le financement complet du lot 001','it':'Spedizione circa 2 mesi dopo che il lotto 001 sarà interamente finanziato','pt':'Envio cerca de 2 meses depois que o lote 001 for totalmente financiado','zh':'第001批全部筹满后约 2 个月发货','ja':'バッチ001の資金が集まってから約2か月後に発送します','ko':'배치 001 펀딩이 모두 완료된 후 약 2개월 뒤에 발송합니다','hi':'बैच 001 की पूरी फ़ंडिंग के लगभग 2 महीने बाद भेजा जाएगा','ar':'يُشحن بعد نحو شهرين من اكتمال تمويل الدفعة 001'}
for p in ['index.html']+[f'{l}/index.html' for l in SH]:
    l='en' if p=='index.html' else p[:2];s=open(O+p).read()
    s,n=re.subn(r'(<p>[^<]*−20 ?%)[.。।][^<]*(</p></details>)',r'\1\2',s);assert n==1,(p,n)
    s=one(s,'__SHIP__',SH[l]);open(O+p,'w').write(s)
print('delivery line ok')

# money back in 7 business days; if the batch is not funded, everybody gets a full refund
NF={'en':('10 business days','7 business days','If the batch is not funded, we cancel your order and refund you in full'),'ru':('10 рабочих дней','7 рабочих дней','Если партия не соберётся, мы отменим заказ и вернём всю сумму'),'de':('10 Werktagen','7 Werktagen','Kommt die Finanzierung nicht zustande, stornieren wir deine Bestellung und erstatten dir alles zurück'),'es':('10 días hábiles','7 días hábiles','Si el lote no se financia, cancelamos tu pedido y te devolvemos todo el dinero'),'fr':('10 jours ouvrés','7 jours ouvrés','Si le lot n’est pas financé, nous annulons votre commande et vous remboursons en totalité'),'it':('10 giorni lavorativi','7 giorni lavorativi','Se il lotto non viene finanziato, annulliamo l’ordine e ti rimborsiamo tutto'),'pt':('10 dias úteis','7 dias úteis','Se o lote não for financiado, cancelamos o pedido e devolvemos todo o valor'),'zh':('10 个工作日','7 个工作日','如果这一批没有筹满，我们会取消订单并全额退款'),'ja':('10営業日','7営業日','資金が集まらなかった場合は、ご注文を取り消して全額返金します'),'ko':('10일 이내','7일 이내','펀딩이 완료되지 않으면 주문을 취소하고 전액 환불해 드립니다'),'hi':('10 कार्यदिवसों','7 कार्यदिवसों','अगर बैच की फ़ंडिंग पूरी नहीं हुई, तो हम ऑर्डर रद्द करके पूरा पैसा लौटा देंगे'),'ar':('10 أيام عمل','7 أيام عمل','إذا لم يكتمل تمويل الدفعة، نلغي طلبك ونعيد لك المبلغ كاملًا')}
for p in ['index.html']+[f'{l}/index.html' for l in NF]:
    l='en' if p=='index.html' else p[:2];s=open(O+p).read();a,b,c=NF[l];s=one(s,a,b)
    i=s.index('<details><summary>',s.index('faqall'));i=s.index('<details><summary>',i+5);j=s.index('</p></details>',i);t=s[i:j].rstrip()
    end='' if t[-1] in '.。।' else ('。' if l in('zh','ja') else '।' if l=='hi' else '.')
    s=s[:i]+t+end+('' if l in('zh','ja') else ' ')+c+s[j:];open(O+p,'w').write(s)
print('refund ok')

# real iPhone Safari: the last scene is as tall as the screen when the bars are hidden; the bars take the colour of the dark scene; a turn of the phone keeps the place
KEEP=open('/home/claude/fix/keep.js').read()
SCN='<style>/* tall-final: Safari hides its bars and the screen grows by up to 90 px, the last scene grows with it */@supports (height:100dvh){#final{height:calc(100lvh + 60px)!important}#final .stage{height:100dvh!important}}html.dk,html.dk body,html.dk body::before{background:#0a0a0a!important}/* the place for two digits is always kept, so a card never changes its height when 9 becomes 10 */.fcard .fc-n{min-width:1.17em;text-align:end}/* the smallest phones: long words of the titles fit too */@media (max-width:350px){main .head h2{font-size:23px!important}}</style>'
for p in ['index.html']+[f'{l}/index.html' for l in SH]:
    s=open(O+p).read()
    s=one(s,'dark=(fr.top<=1&&fr.bottom>=vh-1);if(dark!==window.__dk){window.__dk=dark;document.documentElement.style.background=dark?"#0a0a0a":""}','dark=(fr.top<=1&&fr.bottom>=vh-1&&F.e>.5);if(dark!==window.__dk){window.__dk=dark;document.documentElement.classList.toggle("dk",dark);const tc=document.querySelector("meta[name=theme-color]");if(tc)tc.content=dark?"#0a0a0a":"#ffffff"}')
    i=s.rindex('</style>',0,s.index('<main'))+8;s=s[:i]+SCN+s[i:]
    # the first scene: the rest of a trackpad movement is swallowed after the opening, a new stronger movement scrolls at once
    s=one(s,'let pendKey="",lkLast=0,lkAbs=0;','let pendKey="",lkLast=0,lkAbs=0,lkNew=false,lkSame=false;')
    s=one(s,'fresh=now-lkLast>250||a>lkAbs*1.3;','fresh=now-lkLast>250||a>lkAbs*1.3;if(a>15&&a>lkAbs*1.6&&now-(window.__openAt||0)>500)lkNew=true;lkSame=a>=80&&a===lkAbs;')
    s=one(s,'needQuiet=true;window.__openAt=performance.now()','needQuiet=true;lkNew=false;window.__openAt=performance.now()')
    s=one(s,'now-window.__openAt<(coarse?250:0)','now-window.__openAt<(coarse?250:!lkNew&&now-lkLast<200?(lkSame?500:lkAbs<15?3000:1800):0)')
    # the last scene opens first, the page moves after it
    s=one(s,'/* swipe-open (phones): at the very top',open('/home/claude/fix/finalup.js').read()+'/* swipe-open (phones): at the very top')
    s=one(s,'f("touchmove",swMove,{passive:false,capture:true})','f("touchmove",swMove,{passive:false,capture:true});f("touchmove",fuMove,{passive:false,capture:true});f("wheel",fuWheel,{passive:false,capture:true})')
    s=one(s,'{s.tgt=0;s.arr=0;s.ready=false;s.rev=1;window.__finalShow&&window.__finalShow()}','fuGo()')
    s=one(s,'lockScroll(!!(I.moving||(F.moving&&F.tgt)||justOpen),F.moving&&F.tgt&&fr0>0&&fr0<vh*.25?fr0:0)','fuTick(now);lockScroll(!!(I.moving||(F.moving&&F.tgt)||justOpen||FU.on),FU.on?(fr0<vh*.25?fr0+1:0):F.moving&&F.tgt&&fr0>0&&fr0<vh*.25?fr0:0)')
    # Japanese and Chinese have no spaces: the note is split into characters, so its lines fit the phone instead of stretching the page
    s=one(s,'var parts=t.textContent.split(/(\\s+)/);','var parts=/[\\u3040-\\u30ff\\u3400-\\u9fff]/.test(t.textContent)?t.textContent.match(/\\s+|(?:[A-Za-z0-9]+|[^\\s])[、。，！？：；）」』ーっゃゅょッャュョ]*/g):t.textContent.split(/(\\s+)/);')
    i=s.index('</main>');j=s.index('<script>',i);s=s[:j]+'<script>'+KEEP+'</script>'+s[j:];open(O+p,'w').write(s)
print('iphone ok')

# one standard form of the first scene: the phone form only on phones, the computer form in every other window
PH='(max-width:480px),(max-width:640px) and (orientation:portrait),(max-width:820px) and (max-height:480px) and (orientation:landscape) and (pointer:coarse)'
FORM=open('/home/claude/fix/form.js').read().replace('__PH__',PH)
SCENE=re.compile(r'#intro|#flowsvg|\.flow\b|\.flowwrap|\.fcards?\b|\.fch|\.mlinks|\.fc-')
def split_media(css):
    A='@media (max-width:820px){';out='';i=0;moved=0
    while 1:
        j=css.find(A,i)
        if j<0:return out+css[i:],moved
        out+=css[i:j];k=j+len(A);d=1;e=k
        while d:
            d+={'{':1,'}':-1}.get(css[e],0);e+=1
        body=css[k:e-1];keep='';sc=''
        for m in re.finditer(r'((?:\s*/\*.*?\*/)*\s*)([^{}]+)\{([^{}]*)\}',body,re.S):
            sel=[x.strip() for x in re.split(r',(?![^(]*\))',m[2])];a=[x for x in sel if SCENE.search(x)];b=[x for x in sel if not SCENE.search(x)]
            if b:keep+=m[1]+','.join(b)+'{'+m[3]+'}'
            if a:sc+=('' if b else m[1])+','.join(a)+'{'+m[3]+'}';moved+=1
        if not sc:out+=css[j:e]
        else:out+=(A+keep+'}' if keep else '')+'@media '+PH+'{'+sc+'}'
        i=e
for p in ['index.html']+[f'{l}/index.html' for l in SH]:
    s=open(O+p).read()
    n=0
    def st(m):
        global n;c,k=split_media(m[2]);n+=k;return m[1]+c+m[3]
    s=re.sub(r'(<style[^>]*>)(.*?)(</style>)',st,s,flags=re.S);assert n>15,(p,n)
    s=one(s,'@media (max-height:480px) and (orientation:landscape) and (max-width:820px){','@media (max-height:480px) and (orientation:landscape) and (max-width:480px),(max-height:480px) and (orientation:landscape) and (max-width:820px) and (pointer:coarse){')
    s=one(s,'const f=()=>{const m=innerWidth<=820;sv.setAttribute("viewBox",','const f=()=>{const m=__ph();sv.setAttribute("viewBox",')
    s=one(s,'join(";"):a.dataset.v))};\n  f();addEventListener("resize",f);','join(";"):a.dataset.v));__geo(sv)};\n  f();addEventListener("resize",f);if(window.ResizeObserver)new ResizeObserver(()=>__geo(sv)).observe(sv.closest(".flowwrap"));')
    s=one(s,'(innerWidth>820||!document.querySelector("#intro .mlinks")','(!__ph()||!document.querySelector("#intro .mlinks")')
    s=one(s,'const draw=()=>{if(innerWidth>820){svg.innerHTML=""','const draw=()=>{if(!__ph()){svg.innerHTML=""')
    s=one(s,'var ph=innerWidth<=820,k=[m.a,','var ph=__ph(),G=window.__fg,k=[+ph,G?G.b:0,m.a,')
    s=one(s,'X(ph?104:92)','X(ph?104:G.a)');s=one(s,'"--x1",X(205)','"--x1",X(ph?205:G.b)')
    s=one(s,'H(Y[i][0])','H(ph?Y[i][0]:G.y(Y[i][0]))');s=one(s,'H(Y[i][1])','H(ph?Y[i][1]:G.y(Y[i][1]))')
    s=one(s,'ph=S.main&&innerWidth<=820,k=[ph,innerWidth,','ph=S.main&&__ph(),k=[ph,innerWidth,innerHeight,sv.getAttribute("viewBox"),')
    i=s.rindex('</style>',0,s.index('<main'));s=s[:i]+'/* scene-form: the picture never gets wider than its place */#intro .under.lite .flow{min-width:0}'+s[i:]
    i=s.index('</main>');i=s.index('<script>',i);s=s[:i]+'<script>'+FORM+'</script>'+s[i:]
    open(O+p,'w').write(s)
print('scene form ok')

# first scene on computers: the very first movement of the wheel or trackpad is taken by the page itself. A browser that has once started its own scroll cannot be stopped,
# so the page used to slide 30-125 px under the opening curtains
IN="""/* first-in: opening from the closed first scene never scrolls the page */let inAcc=0,inAt=0;
const inWheel=e=>{const I=splits&&splits[0];if(coarse||locked||window.__jump||e.ctrlKey||e.deltaY<=0||!I||scrollY>8||(I.anim||0)>.99||document.querySelector("#co:not([hidden])"))return;if(e.cancelable)e.preventDefault();const now=performance.now(),d=e.deltaY*(e.deltaMode?16:1);inAcc=now-inAt>400?d:inAcc+d;inAt=now;if(inAcc>8){inAcc=0;scrollTo(0,12)}wake()};
"""
for p in ['index.html']+[f'{l}/index.html' for l in SH]:
    s=open(O+p).read()
    s=one(s,'/* final-up: a pull up on the closed',IN+'/* final-up: a pull up on the closed')
    s=one(s,'f("wheel",fuWheel,{passive:false,capture:true})','f("wheel",fuWheel,{passive:false,capture:true});f("wheel",inWheel,{passive:false,capture:true})')
    open(O+p,'w').write(s)
print('first scene ok')
