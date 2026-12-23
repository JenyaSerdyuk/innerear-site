import re
A='/home/claude/art/';s=open('/home/claude/ie/en/index.html').read()
s=s.replace("html.emu-on .cur{display:none!important}'+","html.emu-on .cur,html.emu-on body>.ckb{display:none!important}'+")
def one(a,b):
    global s
    assert s.count(a)==1,(a[:70],s.count(a));s=s.replace(a,b)
def take(start,end):
    global s
    i=s.index(start);j=s.index(end,i);x=s[i:j];s=s[:i]+s[j:];return x
flow=take('<section class="block" id="flow">','<section class="block" id="how">')
how=take('<section class="block" id="how">','<section class="block" id="therapy">')
ther=take('<section class="block" id="therapy">','<section class="block hb">')
hears=take('<section class="block hb">','<section class="buybar">')
bar=take('<section class="buybar">','<section class="full" id="life">')
life=take('<section class="full" id="life">','<section class="omstrip" id="onlyme">')
om=take('<section class="omstrip" id="onlyme">','<section class="block" id="reviews" hidden>')
need=lambda t:f'<span class="need">{t}</span>'
buy='<a class="btn" href="#reserve" data-scroll>Buy now <span aria-hidden="true">→</span></a>'
hero=f'''<section class="nb" id="pnow"><div class="pn">
 <div class="pn-pic"><img src="../img/64ef8d19f307.jpg" alt="Inner Ear on the back of a phone, screen shows recording time" width="560" height="560"></div>
 <div class="pn-t"><h2>AI recorder that understands you</h2>
  <p>It records your talks, finds what keeps hurting them and shows what to say next time</p>
  <ul class="pn-l"><li>See where a normal talk turned into a fight</li><li>Know which words you repeat and why</li><li>Get 1–3 ready phrases for the next time</li></ul>
  <div class="pn-b"><span class="bb-p"><s>$229</s><b>$139</b></span>{buy}</div>
  <p class="pn-s">No charge now<i></i>Free shipping<i></i>Refund before shipping</p></div></div></section>
'''
steps='''<section class="nb" id="steps"><h2 class="nb-h">How it works</h2><ol class="st">
 <li><div class="st-p"><img loading="lazy" src="../img/a853bd35f52e.jpg" alt="Record button on the side of the device" width="560" height="560"></div><b>Turn it on</b><p>It holds on your phone with a magnet. Press record and go. There is no hidden mode</p></li>
 <li><div class="st-p"><img loading="lazy" src="../img/e320abf2c5d4.jpg" alt="Screen with recording time and a red light" width="560" height="560"></div><b>Talk as usual</b><p>It hears stress, conflicts and words on repeat. In Only Me mode it studies only your voice</p></li>
 <li><div class="st-p st-c"><span class="r"><i class="mono">You said</i>Sure, I’ll do it myself</span><span class="g"><i class="mono">Next time</i>I’m at capacity this week. Can we split it?</span></div><b>See what to change</b><p>The app shows what was said, what it means and how to say it better</p></li></ol></section>
'''
comp='''<section class="nb" id="cmp"><h2 class="nb-h">Chaos goes in<br>Order comes out</h2>
 <div class="cm"><div><span class="mono">A usual AI recorder answers</span><p>What was said?</p><p>What did we agree on?</p><p>What are the next tasks?</p></div>
 <div class="on"><span class="mono">Inner Ear also answers</span><p>Why did this talk turn into a fight?</p><p>What do I keep repeating?</p><p>What could I say instead?</p></div></div>
 <p class="cm-n">It also does everything a good AI recorder should. The value is not in the recordings. It is in the conclusions</p></section>
'''
trust='''<section class="nb" id="trust"><h2 class="nb-h">Your voice stays yours</h2><ul class="tr">
 <li><b>Only when you press record</b><p>No hidden or remote mode</p></li><li><b>Only your voice</b><p>One switch, and other people are not analysed</p></li>
 <li><b>Delete anything</b><p>One recording, all of them or the whole account</p></li><li><b>No AI training</b><p>We do not train AI on your recordings</p></li></ul></section>
'''
dev=f'''<section class="nb" id="dev"><h2 class="nb-h">The device</h2><div class="dv">
 <img class="dv-w" loading="lazy" src="../img/cee3da2a537c.jpg" alt="Inner Ear from the back, front and side" width="1280" height="683">
 <dl><div><dt>20 hours</dt><dd>of recording on one charge</dd></div><div><dt>64 GB</dt><dd>about 400 hours of audio</dd></div><div><dt>USB-C</dt><dd>full in about 1.5 hours</dd></div><div><dt>iPhone, Android</dt><dd>iOS 16+ and Android 10+</dd></div><div><dt>2 microphones</dt><dd>with noise reduction</dd></div><div><dt>55 g</dt><dd>fits the back of most phones</dd></div></dl></div></section>
'''
video=f'''<section class="nb" id="vid"><div class="vd">{need("Место для видео, 20–30 секунд")}<p>{need("Диктофон в руке, как включить, что видно в приложении")}</p></div></section>
'''
letter='''<section class="nb" id="letter"><div class="lt"><div class="lt-h"><h2>We ran out of money<br>Now you decide</h2><p class="lt-s"><b>Eugene</b><span>Founder of WHY TF NOT</span></p></div>
 <div class="lt-t"><p>I’ll be honest with you: our studio has no money left. You decide whether we launch this product or not. Its goal is to make people’s lives better, so people should decide if it is worth making</p>
 <p>If you support us and pre-order, we guarantee that you can get your money back. It stays on Stripe, and you can take it back at any moment before we ship</p>
 <p>And if you stay with us, we will give you bonuses, make you a golden member of our team and be endlessly grateful</p></div>
 <div class="lt-g"><b>Golden member of our team</b><span>2 months of the maximum subscription</span><span>Private community</span><span>Offline and online events with us</span></div>
 <div class="lt-o"><div><b>If enough people pre-order</b><p>We make the first batch and ship it about 2 months later</p></div><div><b>If not</b><p>We don’t launch it, and everyone gets all their money back</p></div></div>
 <a class="lt-a" id="ltTime" href="https://time.whytfnot.studio/?utm_source=innerear&amp;utm_medium=site&amp;utm_campaign=letter" target="_blank" rel="noopener"><span>Want to see our style? Look at our other project</span><b>Time Keeper →</b></a></div></section>
<script>/* the letter test: how many people saw it and how many went to Time Keeper */addEventListener("load",function(){var l=document.getElementById("letter"),a=document.getElementById("ltTime"),k=window.ieTrack||function(){};a.addEventListener("click",function(){k("letter_time_keeper")});if(window.IntersectionObserver){var o=new IntersectionObserver(function(x){if(x.some(function(y){return y.isIntersecting})){o.disconnect();k("letter_seen")}});o.observe(l.querySelector(".lt-t"))}})</script>
'''
after=f'''<section class="nb" id="after"><h2 class="nb-h">What happens after you order</h2><ol class="tm">
 <li><b>Today</b><p>You leave an email or WhatsApp. No charge</p></li><li><b>Payment link</b><p>We send it to you. Pay in full or a 30% deposit</p></li>
 <li><b>Production</b><p>It starts when Batch 001 is funded. You get the exact date by email</p></li><li><b>About 2 months later</b><p>We ship it free. Until then you can cancel for a full refund</p></li></ol>
</section>
<section class="nb" id="subs"><h2 class="nb-h">Everything is free at first</h2><ul class="pl3">
 <li><span class="mono">First 2 months</span><b>$0</b><p>All features of the maximum subscription</p></li>
 <li class="on"><span class="mono">After that, no subscription</span><b>$0</b><p>Recording, basic psychology and filler words stay free</p></li>
 <li><span class="mono">Maximum subscription</span><b>$19.99 <small>a month, billed yearly</small></b><p>Conflicts, stress, who said what and ready phrases. There will be smaller plans too</p></li></ul></section>
'''
flow=flow.replace('class="block" id="flow"','class="block" id="flow" hidden')
main=hero+flow+steps+video+life+om+comp+hears+bar+trust+dev+ther
one('<main>\n  <div class="wrap">\n','<main>\n  <div class="wrap">\n'+main)
i=s.index('<section class="block" id="faq">');s=s[:i]+after+s[i:]
one('    <section class="block" id="reserve">',letter+'    <section class="block" id="reserve">')
one('<section class="block" id="about">','<section class="block" id="about" hidden>')
one('<details class="faqall">','<details class="faqall" open>')
s=s.replace('href="#flow" data-scroll','href="#steps" data-scroll')
assert 'Size about 45 × 25 × 9 mm, weight about 15 g' in s
s=s.replace('Size about 45 × 25 × 9 mm, weight about 15 g','Fits the back of most phones, weight about 55 g')
assert s.count('Wear it as a clip, on a magnet or on a cord')==1
s=s.replace('Wear it as a clip, on a magnet or on a cord','It holds on your phone with a magnet')
assert '15 g' not in s and '45 ×' not in s
css='''/* v2 */
#flow[hidden],#about[hidden]{display:none!important}.nb{padding:clamp(44px,7vw,84px) 0;border-top:1px solid var(--line)}#pnow{border-top:0}
.nb h2{font-family:var(--f-body);font-weight:400;font-size:clamp(28px,3.3vw,46px);line-height:1.12;margin:0;color:var(--ink);text-wrap:balance}.nb-h{text-align:center;margin-bottom:clamp(24px,3.4vw,44px)!important}
.nb p{margin:0}.nb img{display:block;width:100%;height:auto}
.pn{display:grid;grid-template-columns:1fr 1fr;gap:clamp(24px,5vw,72px);align-items:center}.pn-pic{overflow:hidden}.pn-t{display:flex;flex-direction:column;gap:20px}.pn-t>p:first-of-type{font-size:1.2em;color:var(--ink)}
.pn-l{list-style:none;margin:0;padding:0;display:grid;gap:8px}.pn-l li{padding-left:26px;position:relative;color:var(--ink)}.pn-l li::before{content:"✓";position:absolute;left:0;color:#1f9d55}
.pn-b .bb-p{order:0}.pn-b .btn{order:1}.pn-b{display:flex;align-items:center;justify-content:space-between;gap:20px}.pn-b .bb-p{display:flex;align-items:baseline;gap:12px;font-family:var(--f-logo);font-size:clamp(28px,2.8vw,40px);color:var(--ink);white-space:nowrap}.pn-b s{color:#9a9a9a;font-size:.8em}.pn-b b{font-weight:400}.pn-b .btn{flex:1 1 auto;max-width:340px;justify-content:center;background:#1f9d55!important;color:#fff!important;font-weight:600;min-height:56px;display:inline-flex;align-items:center;gap:10px}
.pn-s{display:flex;justify-content:space-between;gap:8px;font-size:14px;color:var(--mute)}.pn-s i{width:3px;height:3px;border-radius:50%;background:currentColor;align-self:center;flex:none}
.st{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(14px,2vw,28px);counter-reset:s}.st li{counter-increment:s;display:flex;flex-direction:column;gap:8px}.st-p{aspect-ratio:1/1;overflow:hidden;background:#f3f1ed;margin-bottom:8px}.st-p img{height:100%!important;object-fit:cover}.st b,.tr b,.tm b{font-weight:500;font-size:1.15em;color:var(--ink)}.st b::before{content:counter(s) " ";color:#9a9a9a}
.st-c{display:flex;flex-direction:column;justify-content:center;gap:10px;padding:8%}.st-c span{background:var(--paper);border:1px solid #e0281b;padding:14px 16px;color:var(--ink);line-height:1.35}.st-c .g{border-color:#1f9d55}.st-c i{display:block;font-style:normal;font-size:12px;letter-spacing:.08em;color:#e0281b;margin-bottom:4px}.st-c .g i{color:#1f9d55}
.vd{aspect-ratio:16/9;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;border:2px dashed #d9a400;text-align:center;padding:20px}
.need{background:#ffe27a;color:#3a2c00;padding:2px 8px;font:500 14px/1.6 var(--f-body);box-decoration-break:clone;-webkit-box-decoration-break:clone}
.cm{display:grid;grid-template-columns:1fr 1fr;border:1px solid var(--line)}.cm>div{padding:clamp(18px,2.6vw,36px);display:grid;gap:14px;align-content:start}.cm>div+div{border-left:1px solid var(--line)}.cm .mono{font-size:12px;letter-spacing:.06em;color:var(--mute)}.cm p{font-size:clamp(17px,1.6vw,22px);color:var(--mute);line-height:1.35}.cm .on{background:#edf6f0}.cm .on p{color:var(--ink)}.cm .on .mono{color:#17663a}.cm-n{margin-top:22px!important;text-align:center;text-wrap:balance}
.tr,.tm{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;border:1px solid var(--line)}.tr li,.tm li{padding:clamp(16px,1.8vw,26px);display:grid;gap:8px;align-content:start}.tr li+li,.tm li+li{border-left:1px solid var(--line)}
.lt{background:#0a0a0a;color:#fff;padding:clamp(28px,5vw,72px);display:grid;grid-template-columns:1fr 1fr;gap:clamp(26px,3.6vw,52px) clamp(24px,5vw,72px)}#letter{border-top:0}.lt h2{color:#fff;font-size:clamp(34px,3.3vw,50px);line-height:1.1}.lt-h{display:flex;flex-direction:column;justify-content:space-between;gap:24px}.lt p{color:#e9e6e0}.lt-t{display:grid;gap:18px}.lt-t p{font-size:clamp(17px,1.4vw,20px);line-height:1.5;text-wrap:pretty}.lt b{font-weight:500;color:#fff}.lt-s{display:grid;gap:2px}.lt-s span{color:#a9a59d;font-size:15px}
.lt-g{grid-column:1/-1;border:1.5px solid #d9b45f;padding:18px clamp(16px,2vw,28px);display:grid;grid-template-columns:repeat(3,auto);justify-content:space-between;gap:8px 24px}.lt-g b{grid-column:1/-1;color:#efcb78;font-size:1.15em}.lt-g span{color:#fff;padding-left:24px;position:relative}.lt-g span::before{content:"✓";position:absolute;left:0;color:#efcb78}
.lt-o{grid-column:1/-1;display:grid;grid-template-columns:1fr 1fr;border:1px solid #3a3a3a}.lt-o>div{padding:18px clamp(16px,2vw,28px);display:grid;gap:6px;align-content:start}.lt-o>div+div{border-left:1px solid #3a3a3a}
.lt-a{grid-column:1/-1;display:flex;justify-content:space-between;align-items:center;gap:16px;min-height:44px;color:#e9e6e0;text-decoration:none}.lt-a b{white-space:nowrap;text-decoration:underline;text-underline-offset:5px}.lt-a:hover b{color:#efcb78}
.pl3{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border:1px solid var(--line)}.pl3 li{padding:clamp(18px,2.2vw,32px);display:grid;gap:10px;align-content:start}.pl3 li+li{border-left:1px solid var(--line)}.pl3 .mono{font-size:12px;letter-spacing:.06em;color:var(--mute)}.pl3 b{font-weight:400;font-size:clamp(28px,2.8vw,40px);line-height:1.1;color:var(--ink)}.pl3 small{font-size:15px;color:var(--mute);white-space:nowrap}.pl3 .on{background:#edf6f0}.pl3 .on .mono{color:#17663a}.dv{display:grid;gap:0;border:1px solid var(--line)}.dv dl{margin:0;display:grid;grid-template-columns:repeat(3,1fr)}.dv dl>div{padding:18px clamp(14px,2vw,26px);border-top:1px solid var(--line)}.dv dl>div:not(:nth-child(3n+1)){border-left:1px solid var(--line)}.dv dt{font-size:clamp(18px,1.9vw,26px);color:var(--ink)}.dv dd{margin:2px 0 0;color:var(--mute);font-size:15px}
@media (max-width:820px){.lt{grid-template-columns:1fr;padding:32px 20px}.lt h2{font-size:34px}.lt-h{order:0}.lt-g{grid-template-columns:1fr}.lt-g span{padding-left:24px;position:relative}.lt-g span::before{content:"✓";position:absolute;left:0;color:#efcb78}.lt-o{grid-template-columns:1fr}.lt-o>div+div{border-left:0;border-top:1px solid #3a3a3a}.pl3{grid-template-columns:1fr}.pl3 li+li{border-left:0;border-top:1px solid var(--line)}.nb h2{font-size:27px}#pnow{padding-top:12px}.pn{grid-template-columns:1fr;gap:18px}.pn-pic{margin-inline:calc(-1*var(--gx,0px))}.pn-pic img{aspect-ratio:5/4;object-fit:cover;object-position:50% 60%}.pn-t{gap:14px}.pn-s{font-size:12px;white-space:nowrap}
.st{grid-template-columns:1fr;gap:26px}.st li{display:grid;grid-template-columns:38% 1fr;column-gap:16px;row-gap:4px;align-content:center}.st-p{grid-row:1/3;margin:0}.st li>b{align-self:end}.st li>p{align-self:start}.st li:last-child{grid-template-columns:1fr}.st li:last-child .st-p{grid-row:auto;aspect-ratio:auto;margin-bottom:8px}.st-c{padding:16px}.st-c span{font-size:16px}
.cm{grid-template-columns:1fr}.cm>div+div{border-left:0;border-top:1px solid var(--line)}.tr{grid-template-columns:1fr 1fr}.tr li:nth-child(3){border-left:0}.tr li:nth-child(n+3){border-top:1px solid var(--line)}.tm{grid-template-columns:1fr}.tm li+li{border-left:0;border-top:1px solid var(--line)}.dv dl{grid-template-columns:1fr 1fr}.dv dl>div:nth-child(n){border-left:0}.dv dl>div:nth-child(2n){border-left:1px solid var(--line)}}
'''.replace('\n','')
i=s.rindex('</style>',0,s.index('<main>'));j=s.index('/*nov11-batch*/');s=s[:j]+css+s[j:]
s=s.replace("claude:viewport","claude:viewport")
def bar_(t,new):
    a="bar.innerHTML=M.map(";assert t.count(a)==1
    b="  addEventListener('resize',fit);\n  function add(){";assert t.count(b)==1
    return t.replace(b,"  {const l=document.createElement('a');l.href='"+('../en/index.html' if new else 'REL')+"';l.textContent='"+('← Сейчас' if new else 'Новый вариант →')+"';l.style.cssText='display:inline-block;padding:10px 14px;border-radius:999px;color:#0a0a0a;background:#ffe27a;text-decoration:none;white-space:nowrap';bar.appendChild(l);if(innerWidth<700)bar.style.flexWrap='wrap'}\n"+b)
import os
os.makedirs(A+'v2',exist_ok=True);open(A+'v2/index.html','w').write(bar_(s,True).replace("[...bar.children].forEach(b=>b.setA","[...bar.querySelectorAll('button')].forEach(b=>b.setA"))
for f,rel in(('index.html','v2/index.html'),('en/index.html','../v2/index.html'),('ru/index.html','../v2/index.html')):
    t=open(A+f).read()
    if 'Новый вариант' not in t:open(A+f,'w').write(bar_(t,False).replace('REL',rel).replace("[...bar.children].forEach(b=>b.setA","[...bar.querySelectorAll('button')].forEach(b=>b.setA"))
print('ok',len(s))
