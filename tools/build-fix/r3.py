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
 lt=['Hi, I’m Eugene, founder of <a href="https://whytfnot.studio" target="_blank" rel="noopener">WHY TF NOT</a>','We chose this and <a id="ltTime" href="https://time.whytfnot.studio/?utm_source=innerear&amp;utm_medium=site&amp;utm_campaign=letter" target="_blank" rel="noopener">one more project</a> for the first launch of our studio, because <b>we sincerely believe that people need it</b>','We wanted Inner Ear ourselves: <b>a small thing that hears what we miss and helps us talk better with the people we love</b>','The main work is done. Now it’s your turn: <b>your pre-order decides whether it goes into production</b>','Join at the start and you become <b>a golden member of our team</b>, with a lower price, bonuses and our events. Change your mind before we ship, and we refund you in full'],
 faq='Quick answers',ih='What can change in a year',ib='Before',ia='After 1 year',
 # one year of the demo above says 52-70% better: the numbers here stay inside that range
 rows=[('Conflicts',9,3,'','you always do this','This upset me today'),('Psychological patterns',11,5,'','it’s my fault','That wasn’t on me'),('Stress',68,31,'%','I’m so tired','I need a short break'),('Gaslighting',5,2,'','I never said that','Let’s check the record'),('Filler words',128,52,'','basically, you know…','My point is simple')],
 ie='An example of a yearly report. Your numbers will be your own',ic='Now see your own weak spots')}
CSS='''<style>/* r3 */
/* Safari must not break words with a hyphen */html body,html body *{-webkit-hyphens:manual!important;hyphens:manual!important}
.b3 .txt .ld{font-size:1.5em;line-height:1.25;font-weight:600;color:var(--ink);text-align:start;text-align-last:auto;text-wrap:balance}
.bx{display:grid;grid-template-columns:1fr 1fr;border:2px solid var(--ink);margin-block:var(--pad)}
.bx-i{display:flex;align-items:center;justify-content:center;padding:clamp(28px,4vw,56px);background:linear-gradient(160deg,#f6f3ef,#e4ded6);min-width:0;overflow:hidden}
.bx-i img{display:block;height:clamp(300px,32vw,440px);width:auto;filter:drop-shadow(0 26px 34px rgba(40,30,20,.34))}
.bx-t{display:flex;flex-direction:column;justify-content:center;gap:clamp(20px,2.4vw,34px);padding:clamp(28px,4.4vw,64px);min-width:0}
.bx-p{display:flex;align-items:baseline;gap:clamp(14px,1.6vw,24px);font-family:var(--f-logo);line-height:.9}
.bx-p b{font-weight:400;font-size:clamp(76px,8.6vw,128px);letter-spacing:-.02em;color:var(--ink)}
.bx-p s{font-size:clamp(34px,3.4vw,52px);color:var(--mute)}
.bx-t p{margin:0;font-size:clamp(16px,1.25vw,19px);line-height:1.5;color:var(--text)}.bx .heart{color:#e0281b}
.bx .btn{width:100%;justify-content:center;background:#1f9d55!important;color:#fff!important;border-color:#1f9d55!important;font-weight:600;min-height:64px;font-size:18px;box-shadow:0 8px 22px rgba(31,157,85,.28)}
.bx .btn:hover{background:#17844a!important}
.bx.rv,.bx .rv,.imp.rv,.imp .rv,#letter .rv{opacity:1!important;transform:none!important;transition:none!important}
#letter.block{border:2px solid var(--ink);padding:clamp(28px,4.4vw,64px);margin-block:var(--pad)}
#letter+.block{border-top:0;padding-top:0}
#letter .txt a{color:inherit}#letter .sg{font-weight:600;color:var(--ink)}
.imp{border-top:1px solid var(--line);padding-block:clamp(48px,5.4vw,88px)}
.imp h2{text-align:center;margin:0 0 clamp(28px,4vw,56px);font-size:clamp(34px,4.6vw,68px);line-height:1.05;text-wrap:balance}
.im-g{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1fr) minmax(0,1fr);column-gap:clamp(16px,3vw,48px);align-items:center}
.im-r{display:grid;grid-template-columns:subgrid;grid-column:1/-1;align-items:center;position:relative;padding:clamp(14px,1.35vw,22px) 0}
.im-h{padding-top:0;font-size:12px}.im-h .r{color:#e0281b}.im-h .g{color:#1f9d55}
.im-n{font-size:clamp(17px,1.5vw,22px);font-weight:600;color:var(--ink);line-height:1.25}
.im-c{display:flex;align-items:center;gap:clamp(12px,1.6vw,24px);min-width:0}
.im-c b{font-weight:400;font-family:var(--f-logo);font-size:clamp(40px,5.4vw,84px);line-height:1;letter-spacing:-.02em;font-variant-numeric:tabular-nums;color:#e0281b;min-width:2.05em;transition:color .5s}
.im-c span{font-size:clamp(14px,1.15vw,17px);line-height:1.35;color:var(--text)}
.imp.on .im-c.g b,.im-c.g.ok b{color:#1f9d55}
.im-l{position:absolute;left:0;right:0;bottom:0;height:3px;background:#eeecea;overflow:hidden}.im-l i{display:block;height:100%;width:100%;background:#e0281b;transform-origin:0 50%;transition:transform 1.6s cubic-bezier(.2,.7,.1,1),background-color 1.6s}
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
#letter.block{padding:26px 20px}
.im-g{grid-template-columns:1fr 1fr;column-gap:14px}.im-h span:first-child{display:none}.im-n{grid-column:1/-1;margin-bottom:10px}
.im-c{flex-direction:column;align-items:flex-start;gap:4px}.im-c b{font-size:52px}.im-c span{font-size:15px}
.im-a{flex-direction:column;align-items:stretch;text-align:center}.im-a .btn{width:100%}
}
@media (prefers-reduced-motion:reduce){.im-l i,.im-c b{transition:none}}
</style>'''
JS='''<script>/* r3: the monthly example counts down once when it comes into view; the menu of the last screen */(function(){
var im=document.querySelector(".imp");if(im){var nums=[].slice.call(im.querySelectorAll(".im-c.g b")),still=matchMedia("(prefers-reduced-motion:reduce)").matches,run=function(){im.classList.add("on");if(still)return;var t0=performance.now();(function f(t){var k=Math.min(1,Math.max(0,(t-t0)/1500)),e=1-Math.pow(1-k,3);nums.forEach(function(n){n.textContent=Math.round(+n.dataset.a+(n.dataset.b-n.dataset.a)*e)+n.dataset.u});if(k<1)requestAnimationFrame(f)})(t0)};
if(!("IntersectionObserver" in window)||still)run();else{nums.forEach(function(n){n.textContent=n.dataset.a+n.dataset.u});var io=new IntersectionObserver(function(e){if(e.some(function(x){return x.isIntersecting})){io.disconnect();run()}},{rootMargin:"0px 0px -30% 0px"});io.observe(im.querySelector(".im-g"))}}
var tk=document.getElementById("ltTime");if(tk)tk.addEventListener("click",function(){if(window.ieTrack)ieTrack("letter_time_keeper")});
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
        s=s[:i]+f'<section class="bx" id="offer"><div class="bx-i"><img src="{im[1]}" alt="{im[2]}" width="524" height="786" loading="lazy" decoding="async"></div><div class="bx-t"><div class="bx-p"><b>{price[2]}</b><s>{price[1]}</s></div><p>{note}</p>{btn}</div></section>'+s[j:]
        # 3. the founder letter stands before the order block; the short message lower down is replaced by it
        i=s.index('<section class="block" id="about">');j=s.index('</section>',i)+10;h=re.search(r'<h2>(.*?)</h2>',s[i:j])[1];tx=''.join(f'<p>{x}</p>' for x in T['lt'])
        s=s[:i]+s[j:]
        s=one(s,'<section class="block" id="reserve">','<section class="block" id="letter"><div class="head"><h2>'+h+'</h2></div><div class="txt">'+tx+'</div></section>\n\n    <section class="block" id="reserve">')
        # 4. questions and networks
        i=s.index('id="contact">');s=cut(s,'<h2>','</h2>',f'<h2>{T["talk"]}</h2>',i)
        INSTA=''   # the address goes here once the page exists
        if INSTA:s=one(s,'data-soc="reddit">Reddit</a>','data-soc="reddit">Reddit</a><a class="copy mono" href="'+INSTA+'" target="_blank" rel="noopener" data-soc="instagram">Instagram</a>')
        i=s.index('id="faq">');s=cut(s,'<h2>','</h2>',f'<h2>{T["faq"]}</h2>',i)
        # 5. a year: before and after
        R=''.join(f'<div class="im-r" style="--k:{b/a:.3f}"><div class="im-n">{n}</div><div class="im-c r"><b>{a}{u}</b><span>{x}</span></div><div class="im-c g"><b data-a="{a}" data-b="{b}" data-u="{u}">{b}{u}</b><span>{y}</span></div><div class="im-l" aria-hidden="true"><i></i></div></div>' for n,a,b,u,x,y in T['rows'])
        i=s.index('id="contact">');j=s.index('</section>',i)+10
        s=s[:j]+f'\n\n    <section class="imp" id="month"><h2>{T["ih"]}</h2><div class="im-g"><div class="im-r im-h mono"><span></span><span class="r">{T["ib"]}</span><span class="g">{T["ia"]}</span></div>{R}</div><p class="im-e">{T["ie"]}</p><div class="im-a"><p>{T["ic"]}</p>{btn}</div></section>'+s[j:]
        # 6. the menu of the last screen
        i=s.index('id="foot">')+10;j=s.index('</div>',i);a=re.findall(r'<a .*?</a>',s[i:j],re.S);assert len(a)==4,a
        s=s[:i]+f'<span class="fm"><button type="button" id="fmB" aria-expanded="false" aria-controls="fmL" aria-label="{T["menu"]}"><svg viewBox="0 0 22 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M0 1h22M0 8h22M0 15h22"/></svg></button><span class="fm-l" id="fmL" hidden>{"".join(a[1:])}</span></span>{a[0]}'+s[j:]
        i=s.index('</main>');s=s[:i]+s[i:].replace('<div class="langfix',JS+'\n<div class="langfix',1) if '<div class="langfix' in s[i:] else 1/0
        i=s.rindex('</style>',0,s.index('<main>'))+8;s=s[:i]+CSS+s[i:]
        open(O+p,'w').write(s)
print('r3 ok',*L)
