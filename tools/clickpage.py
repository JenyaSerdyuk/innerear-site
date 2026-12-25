# The page for the click test: a copy of the English site without the pre-order story. Buy -> quantity and "Pay" -> the honest second screen: not on sale yet, join the queue.
# No money, no card fields. Use: python3 clickpage.py <ready English page> <where to put it>
import re,sys
SRC,OUT=sys.argv[1:3];s=open(SRC).read()
def one(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:90],s.count(a));s=s.replace(a,b)
def sub(p,b,n=1,f=re.S):
    global s
    s,k=re.subn(p,lambda m:b,s,flags=f);assert k==n,(p[:80],k)
# head: search engines do not see the copy, no product data about a pre-order
s=re.sub(r'<link rel="?alternate"? hreflang[^>]*>\n?','',s);s=re.sub(r'<link rel="?canonical"?[^>]*>\n?','',s);s=re.sub(r'<script type="application/ld\+json"[^>]*>.*?</script>\n?','',s,flags=re.S)
s=s.replace(' Batch 001 pre-order, $139.',' $139.')
s=re.sub(r'<meta name="?robots"?[^>]*>','',s);i=s.index('<meta name="viewport"');s=s[:i]+'<meta name="robots" content="noindex,nofollow">\n'+s[i:]
s=s.replace('AI voice recorder · Batch 001','AI voice recorder')
# offer, order block: one price, nothing about the first batch
sub(r'(?<=</b>)<s>\$229</s>(?=</div><p>By pre-ordering)','')
sub(r'<p>By pre-ordering, you support.*?</p>','<p>2 months of the maximum subscription</p>')
sub(r'<section class="lt" id="letter">.*?</section>','');sub(r'<section class="block" id="reviews" hidden>.*?</section>','')
sub(r'<h2 data-i="h9">.*?</h2>','<h2>Inner Ear</h2>');sub(r'<s data-i="retail">\$229</s>','')
sub(r'<p class="bc-t" data-i="p9"></p><div class="whyus" id="whyus">.*?</div></div>(?=<img class="bc-dev")','')
sub(r'<div class="plans" id="plans".*?</button></div>(?=\s*<div class="pay qsel")','')
sub(r'(?<=<div class="bc-p"><b>\$139</b>)<s>\$229</s>','')
sub(r'<span class="fnrow">.*?</span></span>','')
# questions
sub(r'<details><summary>When will it ship\?.*?</details>','');sub(r'<details><summary>Can I cancel my pre-order\?.*?</details>','')
sub(r' Final specs may change slightly before shipping','');one('Show all 10 questions','Show all 8 questions')
# words of the script that belong to the pre-order
for k,v in(('h8','From box to your pocket'),('k9','Inner Ear'),('h9','Inner Ear'),('retail',''),('meter',''),('p9',''),('off','We could not save it here. Email us at hello@innerear.ai')):
    s,n=re.subn(r'(\b'+k+r':)"(?:[^"\\]|\\.)*"',lambda m:m[1]+'"'+v+'"',s,count=1);assert n==1,k
s,n=re.subn(r'\n tl:\[\[.*?\]\],','\n tl:[],',s);assert n==1
# one language, no terms of a pre-order, no partner program
s=re.sub(r'<ul>(<li><a href="[^"]*" hreflang="en".*?)</ul>','<ul></ul>',s,flags=re.S)
sub(r'<a class="pp" href="[^"]*">Partner program</a>','');one('href="../legal/en/">Legal</a>','href="../legal/en/privacy.html">Privacy</a>')
i=s.index('</head>');s=s[:i]+'<style>/* click test */.lsw,#langfix{display:none!important}#coF2{display:grid;gap:18px}#coF2[hidden]{display:none}#coF2 .q-t{font-size:26px;line-height:1.2;font-weight:500;color:var(--ink)}#coF2 p{margin:0;color:var(--text);line-height:1.5}#co #coF2 .btn{width:100%;justify-content:center;background:#1f9d55!important;color:#fff!important;border-color:#1f9d55!important;font-weight:600;min-height:60px;font-size:17px}</style>'+s[i:]
# the order window
one('"ct": "Email or WhatsApp", "ctBad": "Enter an email or a WhatsApp number", "doneT": "Order received"','"ct": "Email", "ctBad": "Enter a valid email", "doneT": "You are in the queue"')
one('"pay": "Pre-order"','"pay": "Pay", "title": "Your order", "join": "Join the queue"');one('"doneP": "Thank you! We will send the payment link to {c}"','"doneP": "We will write to {c} as soon as it goes on sale"')
one('"fail": "The order was not saved. Check','"fail": "It was not saved. Check')
one('<b id="coT">${K.pay}</b>','<b id="coT">${K.title}</b>')
sub(r'<div class="co-g co-ct"><label.*?</label></div>\n','')
sub(r'<p class="co-proto">\$\{K\.note\}<br>[^<]*</p></form>','''</form>
   <form class="co-step" id="coF2" novalidate hidden><b class="q-t">Inner Ear is not on sale yet</b><p>Nothing was charged. Join the queue and you will be the first to know when you can buy it</p>
    <div class="co-g co-ct"><label class="co-f w"><span>${K.ct}</span><input id="coCt" name="contact" type="email" autocomplete="email" autocapitalize="off" spellcheck="false" maxlength="120" required aria-describedby="coErr"><em id="coErr" role="alert"></em></label></div>
    <button class="btn" type="submit" id="coGo2"></button></form>''')
one('const f1=$("#coF1"),','const f2=$("#coF2"),go2=$("#coGo2"),lab=()=>{go2.innerHTML=K.join+\' <span aria-hidden="true">→</span>\'},queue=()=>{f1.hidden=true;f2.hidden=false;$("#coT").textContent="";$(".co-card").scrollTop=0},f1=$("#coF1"),')
one('f1.hidden=on;$("#coDone").hidden=!on;$("#coT").textContent=on?"":K.pay;','f1.hidden=on;f2.hidden=true;$("#coDone").hidden=!on;$("#coT").textContent=on?"":K.title;')
one('else{done(false);if(!go.disabled&&seen!=="fail")err("")}upd();','else{done(false);if(go2.disabled||seen==="fail")queue();else err("")}upd();')
one('matchMedia("(pointer:coarse)").matches?$(".co-card"):ct;setTimeout(()=>t.focus','$(".co-card");setTimeout(()=>t.focus')
one('f1.addEventListener("submit",async e=>{e.preventDefault();if(go.disabled)return;const v=ct.value.trim();','lab();f1.addEventListener("submit",e=>{e.preventDefault();window.ieTrack("pay_click",{qty});err("");queue();if(!matchMedia("(pointer:coarse)").matches)setTimeout(()=>ct.focus({preventScroll:true}),30)});\n  f2.addEventListener("submit",async e=>{e.preventDefault();if(go2.disabled)return;const v=ct.value.trim();')
one('if(!isMail(v)&&!isTel(v)){','if(!isMail(v)){')
one('go.disabled=true;ct.readOnly=true;go.textContent=K.send;','go2.disabled=true;ct.readOnly=true;go2.textContent=K.send;')
one('window.ieSend({type:"reservation",contact:v,plan,qty,pay:"card",lang:K.lang,variant})','window.ieSend({type:"contact",email:v,message:"QUEUE, click test, "+qty+" pc",lang:K.lang})')
one('window.ieTrack("lead_saved",{id,plan,qty,variant})','window.ieTrack("queue_join",{qty})')
one('$("#coNum").textContent=known?K.num+": "+id.slice(0,8).toUpperCase():"";','')
one('finally{go.disabled=false;ct.readOnly=false;upd()}','finally{go2.disabled=false;ct.readOnly=false;lab()}')
one('window.ieTrack("preorder_click")','window.ieTrack("buy_click")',2)
# the step counter stands right after the script that defines ieTrack, before the order window uses it
COUNT=''   # address of the web app of server/counter.gs
c=open('/home/claude/fix/counter.js').read().replace('__COUNT__',COUNT);i=s.index('/* checkout window: plan');j=s.rindex('<script>',0,i);s=s[:j]+'<script>'+c+'</script>'+s[j:]
open(OUT,'w').write(s)
