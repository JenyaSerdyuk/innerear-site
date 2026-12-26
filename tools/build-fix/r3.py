# Structure of 23.12 evening: three opening blocks with short names, the offer block with the recorder, the founder letter in a frame,
# "what can change in a month" before the last screen, a menu on the last screen. Languages are added to L one by one
import re,sys
O='/home/claude/ie/'
def one(s,a,b):
    assert s.count(a)==1,(a[:90],s.count(a));return s.replace(a,b)
L={'en':dict(
 how='How it works',why='Why you need it',who='Who it’s for',
 l1='AI recorder that understands you',l2='Chaos goes in, order comes out',l3='AI helper for your psychologist',
 bold=['sees when a talk turns into a fight','why it happened, what keeps repeating and what to do differently next time','a mess of words','the exact phrases behind it','The value is not in the recordings. It is in the conclusions','thinking about seeing a psychologist','the most valuable information you can bring to your sessions','your progress shows up in the stats'],
 talk='Any questions?',menu='Menu',
 # a temporary letter, the founder will write his own
 lt=['Hi, I’m Eugene, founder of <a href="https://whytfnot.studio" target="_blank" rel="noopener">WHY TF NOT</a>','We chose this and <a id="ltTime" href="https://time.whytfnot.studio/?utm_source=innerear&amp;utm_medium=site&amp;utm_campaign=letter" target="_blank" rel="noopener">one more project</a> for the first launch of our studio, because <b>we sincerely believe that people need it</b>','We wanted Inner Ear ourselves: <b>a small thing that hears what we miss and helps us talk better with the people we love</b>','The main work is done. As usual, nothing went to plan during development. We spent the whole budget, so we had to turn to pre-orders. <b>Now the future of the project depends on you</b>','If we don’t collect the minimum number of pre-orders, <b>we return all the money</b>','Join at the start and you become <b>a golden member of our team</b>, with a lower price, bonuses and our events. Change your mind before we ship, and we refund you in full'],
 sg='Eugene, founder',sp='Open the photo',sc='Close',sup='For supporting and helping us at the start, you get a discount and a bonus:',
 risk=(', and our studio is ready to take the risk and make it happen',''),
 faq='Quick answers',ih='What can change in a year',ib='Before',ia='After 1 year',
 # everything in percent, as he asked on 25.12: red is high, green is low; stress 80 and 20 are his own numbers
 rows=[('Conflicts',75,20,'%','you always do this','This upset me today'),('Psychological patterns',70,25,'%','it’s my fault','That wasn’t on me'),('Stress',80,20,'%','I’m so tired','I need a short break'),('Gaslighting',60,15,'%','I never said that','Let’s check the record'),('Filler words',85,30,'%','basically, you know…','My point is simple')],
 # the size is the size of Pocket (86 x 56 x 5 mm, 52 g), the weight is a little more, as he said
 # the second button, his idea of 26.12: what a person says and what it really means, the weak side is highlighted; the phrases are the ones from the first scene
 just='just',
 mt='What I say, what it means',ms='What I say',mm='What it means',me='An example. Your phrases will be your own',
 mean=[('Conflicts','you always do this','I’m hurt, and I attack first'),('Psychological patterns','it’s my fault','I take the blame so nobody gets angry'),('Stress','I’m fine','I’m exhausted, and I don’t ask for help'),('Gaslighting','it was just a joke','I hurt you and don’t want to admit it'),('Filler words','I don’t know, maybe…','I know, but I’m afraid to say it')],
 sq='What are the size and weight?',sa='About 86 × 56 × 5 mm (3.4 × 2.2 × 0.2 in), like a bank card but thicker. Weight about 55 g (1.9 oz)',
 ie='An example of a yearly report. Your numbers will be your own',ic='Now see your own weak spots')}
CSS='''<style>/* r3 */
/* Safari must not break words with a hyphen */html body,html body *{-webkit-hyphens:manual!important;hyphens:manual!important}
.b3 .txt .ld{font-size:1.5em;line-height:1.25;font-weight:600;color:var(--ink);text-align:start;text-align-last:auto;text-wrap:balance}
.bx{display:grid;grid-template-columns:1fr 1fr;border:2px solid var(--ink);margin-block:var(--pad)}
.bx-i{display:flex;align-items:center;justify-content:center;padding:clamp(28px,4vw,56px);background:linear-gradient(160deg,#f6f3ef,#e4ded6);min-width:0;overflow:hidden}
.bx-i img{display:block;height:clamp(300px,32vw,440px);width:auto;filter:drop-shadow(0 26px 34px rgba(40,30,20,.34))}
.bx-t{display:flex;flex-direction:column;justify-content:center;gap:clamp(20px,2.4vw,34px);padding:clamp(28px,4.4vw,64px);min-width:0}
.bx-p{display:flex;align-items:baseline;gap:clamp(14px,1.6vw,24px);font-family:var(--f-logo);line-height:.9}
.jst{font-size:.74em;font-weight:inherit;letter-spacing:inherit}.bx-p .jst{font-size:clamp(20px,2.1vw,32px);line-height:1;color:var(--ink);margin-inline-end:-.35em}#form .bc-p .jst{font-size:18px;line-height:1;color:var(--ink);margin-inline-end:-6px}
.bx-p b{font-weight:400;font-size:clamp(76px,8.6vw,128px);letter-spacing:-.02em;color:var(--ink)}
.bx-p s{font-size:clamp(34px,3.4vw,52px);color:var(--mute)}
.bx-t p{margin:0;font-size:clamp(16px,1.25vw,19px);line-height:1.5;color:var(--text)}.bx .heart{color:#e0281b}
.bx .btn{width:100%;justify-content:center;background:#1f9d55!important;color:#fff!important;border-color:#1f9d55!important;font-weight:600;min-height:64px;font-size:18px;box-shadow:0 8px 22px rgba(31,157,85,.28)}
.bx .btn:hover{background:#17844a!important}
.bx.rv,.bx .rv,.imp.rv,.imp .rv,.lt.rv,.lt .rv{opacity:1!important;transform:none!important;transition:none!important}
.lt{border:2px solid var(--ink);margin-block:var(--pad)}
#letter+.block{border-top:0;padding-top:0}
.lt h2{margin:0;font-size:inherit;font-weight:inherit;line-height:inherit}
.lt h2 button{all:unset;box-sizing:border-box;display:flex;align-items:center;justify-content:space-between;gap:20px;width:100%;padding:clamp(24px,3vw,44px) clamp(28px,4.4vw,64px);cursor:pointer;font-size:clamp(26px,3.1vw,46px);line-height:1.1;color:var(--ink);-webkit-tap-highlight-color:transparent}
.lt h2 button:focus-visible,.lt-s button:focus-visible{outline:2px solid #1f9d55;outline-offset:3px}
.lt h2 svg{flex:none;width:clamp(22px,2vw,30px);height:clamp(22px,2vw,30px);fill:none;stroke:currentColor;stroke-width:1.6;transition:transform .4s cubic-bezier(.2,.7,.1,1)}
.lt.on h2 svg{transform:rotate(45deg)}
.lt-w{display:grid;grid-template-rows:0fr;visibility:hidden;transition:grid-template-rows .5s cubic-bezier(.2,.7,.1,1),visibility 0s .5s}
.lt.on .lt-w{grid-template-rows:1fr;visibility:visible;transition:grid-template-rows .5s cubic-bezier(.2,.7,.1,1),visibility 0s}
.lt-i{min-height:0;overflow:hidden}
.lt-t{display:grid;gap:1.1em;padding:0 clamp(28px,4.4vw,64px) clamp(28px,4.4vw,64px);font-size:clamp(16px,1.25vw,19px);line-height:1.55;color:var(--text)}
.lt-t p{margin:0}.lt-t p a{color:inherit}.lt-t b{color:var(--ink)}
.lt-s{display:flex;align-items:flex-end;gap:14px;margin-top:.5em}.lt-s b{font-weight:500;line-height:1;margin-bottom:-.13em}
.lt-s button{all:unset;display:block;width:96px;height:64px;flex:none;cursor:zoom-in}.lt-s img{display:block;width:100%;height:100%}
.lt-b{position:fixed;inset:0;z-index:9000;background:rgba(10,10,10,.92);display:grid;place-items:center;padding:20px;cursor:zoom-out;opacity:0;transition:opacity .2s}.lt-b[hidden]{display:none}.lt-b.on{opacity:1}
.lt-b img{display:block;max-width:min(1290px,calc(100vw - 40px));max-height:calc(100dvh - 120px);width:auto;height:auto}
.lt-b button{all:unset;position:absolute;top:max(16px,env(safe-area-inset-top,0px));inset-inline-end:16px;width:44px;height:44px;box-sizing:border-box;border:1px solid rgba(255,255,255,.5);border-radius:50%;color:#fff;display:grid;place-items:center;cursor:pointer}.lt-b svg{width:14px;height:14px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round}.lt-b button:focus-visible{outline:2px solid #fff;outline-offset:3px}
.bcard .bc-t{margin:0 0 1em}#form .bcard .whyus{margin:0 0 26px}
.imp{border-top:1px solid var(--line);padding-block:clamp(48px,5.4vw,88px)}
.im-t{display:grid;grid-template-columns:1fr 1fr;gap:clamp(8px,1vw,16px);margin:0 0 clamp(28px,3.4vw,48px)}
.im-t button{all:unset;box-sizing:border-box;display:flex;align-items:center;justify-content:center;text-align:center;text-wrap:balance;min-width:0;min-height:clamp(68px,6.6vw,104px);padding:12px clamp(10px,1.6vw,28px);border:2px solid var(--ink);color:var(--ink);font-size:clamp(17px,2.25vw,34px);line-height:1.2;cursor:pointer;transition:background .25s,color .25s}
.im-t button[aria-selected=true]{background:var(--ink);color:var(--paper)}.im-t button:focus-visible{outline:2px solid #1f9d55;outline-offset:3px}
@media (hover:hover){.im-t button[aria-selected=false]:hover{background:#f4f4f2}}
/* both pictures lie in the same place, so a press on a button moves nothing on the page */
.im-ps{display:grid}.im-p{grid-area:1/1;min-width:0;display:flex;flex-direction:column}.im-p[aria-hidden=true]{visibility:hidden}.im-p .im-g{flex:1 1 auto}
.im-ps .im-g{grid-template-rows:auto;grid-auto-rows:1fr;align-items:stretch}.im-m .im-c{font-size:clamp(17px,1.75vw,27px);line-height:1.3;color:var(--ink)}.im-m .im-c span{font-size:inherit;line-height:inherit;color:inherit}
.im-m .im-c span{text-wrap:balance}
/* the weak side is marked as with a marker pen; the marker starts exactly at the edge of the column */.im-m mark{padding:0;color:inherit;-webkit-box-decoration-break:clone;box-decoration-break:clone;background:linear-gradient(#fbc4c0,#fbc4c0) 0 88%/100% 46% no-repeat}
.im-m.go mark{animation:imw .7s cubic-bezier(.2,.7,.1,1) both;animation-delay:calc(var(--n)*.16s + .1s)}@keyframes imw{from{background-size:0 46%}to{background-size:100% 46%}}[dir=rtl] .im-m mark{background-position:100% 88%}
.im-g{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1fr) minmax(0,1fr);column-gap:clamp(16px,3vw,48px);align-items:center}
.im-r{display:grid;grid-template-columns:subgrid;grid-column:1/-1;align-items:center;position:relative;padding:clamp(14px,1.35vw,22px) 0}
.im-h{padding-top:0;font-size:12px}.im-h .r{color:#e0281b}.im-h .g{color:#1f9d55}
.im-n{font-size:clamp(17px,1.5vw,22px);font-weight:600;color:var(--ink);line-height:1.25}
.im-c{display:flex;align-items:center;gap:clamp(12px,1.6vw,24px);min-width:0}
.im-c b{font-weight:400;font-family:var(--f-logo);font-size:clamp(40px,5.4vw,84px);line-height:1;letter-spacing:-.02em;font-variant-numeric:tabular-nums;color:#e0281b;min-width:2.05em;transition:color .5s}
.im-c span{font-size:clamp(14px,1.15vw,17px);line-height:1.35;color:var(--text)}
.imp.on .im-c.g b,.im-c.g.ok b{color:#1f9d55}
.im-l{position:absolute;left:0;right:0;bottom:0;height:3px;background:#eeecea;overflow:hidden}.im-l i{display:block;height:100%;width:100%;background:#e0281b;transform:scaleX(var(--a));transform-origin:0 50%;transition:transform 1.6s cubic-bezier(.2,.7,.1,1),background-color 1.6s}
[dir=rtl] .im-l i{transform-origin:100% 50%}
.imp.on .im-l i{transform:scaleX(var(--k));background:#1f9d55}
.im-e{margin:16px 0 0;font-size:14px;color:var(--mute)}
.im-a{display:flex;align-items:center;justify-content:space-between;gap:24px;margin-top:clamp(32px,4vw,56px)}
.im-a p{margin:0;font-size:clamp(24px,2.7vw,40px);line-height:1.15;color:var(--ink);font-weight:500}
.im-a .btn{flex:none;background:#1f9d55!important;border-color:#1f9d55!important;color:#fff!important;font-weight:600;min-height:64px;padding-inline:44px;font-size:18px;justify-content:center;box-shadow:0 8px 22px rgba(31,157,85,.28)}.im-a .btn:hover{background:#17844a!important}
.soc>div{grid-template-columns:none!important;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:8px!important}
.soc a.copy{height:24px!important;min-height:0!important;padding:0 4px!important;font-size:11px!important;position:relative}.soc a.copy::after{content:"";position:absolute;inset:-9px 0}
.foot{align-items:center}.fm{position:relative;display:inline-flex}
.fm>button{all:unset;box-sizing:border-box;cursor:pointer;width:44px;height:44px;margin:-14px 0 -14px -11px;display:grid;place-items:center;color:var(--ink)}.fm>button:focus-visible{outline:2px solid currentColor;outline-offset:-6px}
.fm svg{display:block;width:22px;height:16px}
.fm-l{position:absolute;top:26px;left:0;display:grid;min-width:190px;background:var(--paper);border:1px solid var(--ink);z-index:5}.fm-l[hidden]{display:none}
#foot .fm-l a{margin:0!important;padding:14px 16px;color:var(--ink);white-space:nowrap}#foot .fm-l a+a{border-top:1px solid var(--line)}#foot .fm-l a::after{content:none}#foot .fm-l a:hover{background:#f4f4f2}
@media (max-width:820px){
.bx{grid-template-columns:1fr}.bx-i{padding:28px}.bx-i img{height:clamp(260px,74vw,340px)}.bx-t{padding:26px 20px 22px}
.lt h2 button{padding:22px 20px;font-size:26px}.lt-t{padding:0 20px 24px}
.im-g{grid-template-columns:1fr 1fr;column-gap:14px}.im-h span:first-child{display:none}.im-n{grid-column:1/-1;margin-bottom:10px}
.im-c{flex-direction:column;align-items:flex-start;gap:4px}.im-m .im-r{align-content:start;align-items:start}.im-c b{font-size:52px}.im-c span{font-size:15px}
.im-a{flex-direction:column;align-items:stretch;text-align:center}.im-a .btn{width:100%}
}
@media (max-width:440px){.im-m .im-e{min-height:2lh}}@media (max-width:374px){.bx-p{gap:11px}.bx-p b{font-size:64px}.bx-p s{font-size:28px}}
@media (prefers-reduced-motion:reduce){.im-m.go mark{animation:none}.im-l i,.im-c b,.lt-w,.lt.on .lt-w,.lt h2 svg,.lt-b{transition:none}}
</style>'''
JS='''<script>/* r3: the monthly example counts down once when it comes into view; the menu of the last screen */(function(){
var im=document.querySelector(".imp");if(im){var nums=[].slice.call(im.querySelectorAll(".im-c.g b")),still=matchMedia("(prefers-reduced-motion:reduce)").matches,run=function(){im.classList.add("on");if(still)return;var t0=performance.now();(function f(t){var k=Math.min(1,Math.max(0,(t-t0)/1500)),e=1-Math.pow(1-k,3);nums.forEach(function(n){n.textContent=Math.round(+n.dataset.a+(n.dataset.b-n.dataset.a)*e)+n.dataset.u});if(k<1)requestAnimationFrame(f)})(t0)};
if(!("IntersectionObserver" in window)||still)run();else{nums.forEach(function(n){n.textContent=n.dataset.a+n.dataset.u});var io=new IntersectionObserver(function(e){if(e.some(function(x){return x.isIntersecting})){io.disconnect();run()}},{rootMargin:"0px 0px -30% 0px"});io.observe(im.querySelector(".im-g"))}
/* two buttons: what can change in a year / what I say, what it means */var tb=[].slice.call(im.querySelectorAll(".im-t button")),pn=[].slice.call(im.querySelectorAll(".im-p")),pick=function(k,fo){if(tb[k].getAttribute("aria-selected")==="true")return;tb.forEach(function(b,i){var o=i===k;b.setAttribute("aria-selected",o);b.tabIndex=o?0:-1;pn[i].setAttribute("aria-hidden",!o);pn[i].classList.toggle("go",o)});if(fo)tb[k].focus({preventScroll:true});if(k&&window.ieTrack)ieTrack("what_it_means")};
tb.forEach(function(b,i){b.addEventListener("click",function(){pick(i)});b.addEventListener("keydown",function(e){if(/^(Arrow(Left|Right)|Home|End)$/.test(e.key)){e.preventDefault();e.stopPropagation();pick(e.key==="Home"?0:e.key==="End"?1:1-i,true)}})})}
var tk=document.getElementById("ltTime");if(tk)tk.addEventListener("click",function(){if(window.ieTrack)ieTrack("letter_time_keeper")});
/* the founder letter opens downwards; the photo opens in full size */var lt=document.getElementById("letter"),lb=document.getElementById("ltB"),lp=document.getElementById("ltP");if(lt&&lb&&lp){lb.addEventListener("click",function(){var o=lt.classList.toggle("on");lb.setAttribute("aria-expanded",o);if(o&&window.ieTrack)ieTrack("letter_open")});
var H=document.documentElement,bx=null,tm=0,shut=function(){if(!bx||bx.hidden||!bx.classList.contains("on"))return;bx.classList.remove("on");bx.style.pointerEvents="none";clearTimeout(tm);tm=setTimeout(function(){bx.hidden=true;H.style.overflow=""},200);lp.focus({preventScroll:true})};
lp.addEventListener("click",function(){clearTimeout(tm);if(!bx){bx=document.createElement("div");bx.className="lt-b";bx.setAttribute("role","dialog");bx.setAttribute("aria-modal","true");var im0=lp.querySelector("img");bx.setAttribute("aria-label",im0.alt);var im1=new Image(1290,859);im1.alt=im0.alt;im1.src=im0.getAttribute("src").replace("founder.webp","founder-big.webp");var x=document.createElement("button");x.type="button";x.setAttribute("aria-label","__CLOSE__");x.innerHTML='<svg viewBox="0 0 14 14" aria-hidden="true"><path d="M2 2l10 10M12 2 2 12"/></svg>';bx.append(im1,x);document.body.appendChild(bx);bx.addEventListener("click",shut);addEventListener("keydown",function(e){if(bx.hidden)return;if(e.key==="Escape")shut();else if(e.key==="Tab")e.preventDefault()})}bx.hidden=false;bx.style.pointerEvents="";void bx.offsetWidth;bx.classList.add("on");H.style.overflow="hidden";bx.querySelector("button").focus({preventScroll:true})})}
var b=document.getElementById("fmB"),l=document.getElementById("fmL"),ft=document.getElementById("foot");if(!b)return;var set=function(on){l.hidden=!on;b.setAttribute("aria-expanded",on)};
b.addEventListener("click",function(e){e.stopPropagation();set(l.hidden)});document.addEventListener("click",function(e){if(!l.hidden)set(false)});
document.addEventListener("keydown",function(e){if(e.key==="Escape"&&!l.hidden){set(false);b.focus()}});new MutationObserver(function(){if(!ft.classList.contains("show"))set(false)}).observe(ft,{attributes:true,attributeFilter:["class"]})})();</script>'''
def cut(s,a,b,new,after=0):
    i=s.index(a,after);j=s.index(b,i)+len(b);return s[:i]+new+s[j:]
for l,T in L.items():
    for p in ([l+'/index.html']+(['index.html'] if l=='en' else [])):
        s=open(O+p).read()
        # 1. three opening blocks
        s=one(s,'<section class="block" id="flow">','<section class="block b3" id="flow">');s=one(s,'<section class="block" id="how">','<section class="block b3" id="how">');s=one(s,'<section class="block" id="therapy">','<section class="block b3" id="therapy">')
        m=re.search(r'(\bh1:)"((?:[^"\\]|\\.)*)"',s);s=s[:m.start()]+f'h1:"{T["how"]}"'+s[m.end():]
        m=re.search(r'(\bp1:)"<p>',s);s=s[:m.start()]+f'p1:"<p class=\'ld\'>{T["l1"]}</p><p>'+s[m.end():]
        i=s.index('id="how">');s=cut(s,'<h2>','</h2>',f'<h2>{T["why"]}</h2>',i);s=one(s,'<p data-i="pc">',f'<p class="ld">{T["l2"]}</p><p data-i="pc">')
        i=s.index('id="therapy">');s=cut(s,'<span class="mono">','</h2>',f'<h2>{T["who"]}</h2>',i);i=s.index('id="therapy">');s=cut(s,'<div class="txt">','<p>',f'<div class="txt"><p class="ld">{T["l3"]}</p><p>',i)
        for b in T['bold']:
            assert b in s,b;a=s.index('<main>');s=s[:a]+s[a:].replace(b,f'<b>{b}</b>')
        # 2. the offer
        i=s.index('<section class="buybar">');j=s.index('</p>',s.index('<p class="bb-note">',i))+4;note=re.search(r'<p class="bb-note">(.*?)</p>',s[i:j],re.S).group(1);price=re.search(r'<span class="bb-p"><s>(.*?)</s><b>(.*?)</b>',s[i:j]);btn=re.search(r'<a class="btn" href="#reserve".*?</a>',s[i:j],re.S).group(0)
        im=re.search(r'<img class="bc-dev" src="([^"]*)" alt="([^"]*)"',s)
        s=s[:i]+f'<section class="bx" id="offer"><div class="bx-i"><img src="{im[1]}" alt="{im[2]}" width="524" height="786" loading="lazy" decoding="async"></div><div class="bx-t"><div class="bx-p"><small class="jst">{T["just"]}</small><b>{price[2]}</b><s>{price[1]}</s></div><p>{note}</p>{btn}</div></section>'+s[j:]
        up='' if p=='index.html' else '../'
        # 3. the founder letter stands before the order block; the short message lower down is replaced by it
        i=s.index('<section class="block" id="about">');j=s.index('</section>',i)+10;h=re.search(r'<h2>(.*?)</h2>',s[i:j])[1];tx=''.join(f'<p>{x}</p>' for x in T['lt'])
        s=s[:i]+s[j:]
        s=one(s,'<section class="block" id="reserve">','<section class="lt" id="letter"><h2><button type="button" id="ltB" aria-expanded="false" aria-controls="ltW"><span>'+h+'</span><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M2 10h16M10 2v16"/></svg></button></h2><div class="lt-w" id="ltW"><div class="lt-i"><div class="lt-t">'+tx+f'<div class="lt-s"><button type="button" id="ltP" aria-label="{T["sp"]}" aria-haspopup="dialog"><img src="{up}img/founder.webp" alt="{T["sg"]}" width="96" height="64" loading="lazy" decoding="async"></button><b>{T["sg"]}</b></div></div></div></div></section>\n\n    <section class="block" id="reserve">')
        # the two lines above the order stand inside the frame with the recorder
        s=one(s,'<p data-i="p9"></p>','');i=s.index('<div class="whyus" id="whyus">');j=s.index('<div class="plans"',i);w=s[i:j];s=s[:i]+s[j:]
        w=one(w,*T['risk']) # he asked on 26.12 to take away the second half: the letter says the budget is spent
        s=one(s,'<div class="bcard">','<div class="bcard"><p class="bc-t" data-i="p9"></p>'+w)
        s=one(s,f'<span class="pl-d">{T["sup"]}</span>','')
        # the first screen: stress 80%, calm 20%, conflicts 8-10 and peaceful talks 15-20 a day
        s=one(s,'{b:1,st:1,max:4,f:v=>v,every:3},{b:38,st:1,min:20,max:60,seq:[42,35,47,31,44],','{b:8,st:1,max:10,f:v=>v,every:3},{b:80,st:1,min:80,max:80,seq:[80],')
        s=one(s,'[5,6,7,8,6],[56,58,65,53,69]','[15,17,18,20,16],[20]')
        s=re.sub(r'(Peaceful talks · today</(?:text|span)>.{0,160}?class="(?:gn|fc-n)">)5<',r'\g<1>15<',s,flags=re.S);assert s.count('>15</text>')==1 and s.count('>15</span>')==1
        s=re.sub(r'(Calm · day</(?:text|span)>.{0,160}?class="(?:gn|fc-n)">)62%<',r'\g<1>20%<',s,flags=re.S);assert '62%' not in s[s.index('id="flowsvg"'):s.index('<main>')]
        # 4. questions and networks
        i=s.index('id="contact">');s=cut(s,'<h2>','</h2>',f'<h2>{T["talk"]}</h2>',i)
        INSTA=''   # the address goes here once the page exists
        if INSTA:s=one(s,'data-soc="reddit">Reddit</a>','data-soc="reddit">Reddit</a><a class="copy mono" href="'+INSTA+'" target="_blank" rel="noopener" data-soc="instagram">Instagram</a>')
        i=s.index('id="faq">');s=cut(s,'<h2>','</h2>',f'<h2>{T["faq"]}</h2>',i)
        i=s.index('id="faq">');s=s[:i]+re.sub(r'(Fits the back of most phones), weight about 55[ \u00a0]g\. ',r'\1. ',one(one(s[i:],'Show all 9 questions','Show all 10 questions'),'<details><summary>What are the specs?',f'<details><summary>{T["sq"]}</summary><p>{T["sa"]}</p></details><details><summary>What are the specs?'))
        # 5. a year: before and after
        M=''.join(f'<div class="im-r" style="--n:{k}"><div class="im-n">{n}</div><div class="im-c"><span>{x}</span></div><div class="im-c im-w"><span><mark>{y}</mark></span></div><div class="im-l" aria-hidden="true"></div></div>' for k,(n,x,y) in enumerate(T['mean']))
        R=''.join(f'<div class="im-r" style="--a:{a/100};--k:{b/100}"><div class="im-n">{n}</div><div class="im-c r"><b>{a}{u}</b><span>{x}</span></div><div class="im-c g"><b data-a="{a}" data-b="{b}" data-u="{u}">{b}{u}</b><span>{y}</span></div><div class="im-l" aria-hidden="true"><i></i></div></div>' for n,a,b,u,x,y in T['rows'])
        # it stands above "Any questions?", as he asked on 26.12
        j=s.index('<section class="block contact" id="contact">')
        s=s[:j]+f'<section class="imp" id="month"><div class="im-t" role="tablist"><button type="button" role="tab" id="imA" aria-selected="true" aria-controls="imP">{T["ih"]}</button><button type="button" role="tab" id="imB" aria-selected="false" aria-controls="imM" tabindex="-1">{T["mt"]}</button></div><div class="im-ps"><div class="im-p" id="imP" role="tabpanel" aria-labelledby="imA" aria-hidden="false"><div class="im-g"><div class="im-r im-h mono"><span></span><span class="r">{T["ib"]}</span><span class="g">{T["ia"]}</span></div>{R}</div><p class="im-e">{T["ie"]}</p></div><div class="im-p im-m" id="imM" role="tabpanel" aria-labelledby="imB" aria-hidden="true"><div class="im-g"><div class="im-r im-h mono"><span></span><span>{T["ms"]}</span><span class="r">{T["mm"]}</span></div>{M}</div><p class="im-e">{T["me"]}</p></div></div><div class="im-a"><p>{T["ic"]}</p>{btn}</div></section>\n\n    '+s[j:]
        # the word "just" in small letters before the price, wherever the price stands
        J=f'<small class="jst">{T["just"]}</small>'
        assert s.count('Buy · $139</a>')==2;s=s.replace('Buy · $139</a>',f'Buy · {J} $139</a>');s=one(s,'<div class="bc-p"><b>$139</b>',f'<div class="bc-p">{J}<b>$139</b>')
        # 6. the menu of the last screen
        i=s.index('id="foot">')+10;j=s.index('</div>',i);a=re.findall(r'<a .*?</a>',s[i:j],re.S);assert len(a)==4,a
        s=s[:i]+f'<span class="fm"><button type="button" id="fmB" aria-expanded="false" aria-controls="fmL" aria-label="{T["menu"]}"><svg viewBox="0 0 22 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M0 1h22M0 8h22M0 15h22"/></svg></button><span class="fm-l" id="fmL" hidden>{"".join(a[1:])}</span></span>{a[0]}'+s[j:]
        i=s.index('</main>');s=s[:i]+s[i:].replace('<div class="langfix',JS.replace('__CLOSE__',T['sc'])+'\n<div class="langfix',1) if '<div class="langfix' in s[i:] else 1/0
        i=s.rindex('</style>',0,s.index('<main>'))+8;s=s[:i]+CSS+s[i:]
        open(O+p,'w').write(s)
print('r3 ok',*L)
