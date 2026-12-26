import re
# prototype pages = site pages + the device frames without a flash: the choice is made before anything is drawn
A='/home/claude/art/';old=open(A+'index.html').read();meta=re.search(r'\n<meta name="claude:search"[^>]*>',old)[0]
BOOT='''<script>/* prototype: when the page opens inside device frames, the plain page is never shown first */(function(){try{if(new URL(location.href).searchParams.get("ieemu")==="1"||Math.min(screen.width,screen.height)<760&&matchMedia("(pointer:coarse)").matches)return;var m="both";try{m=localStorage.getItem("ie_emu2")||"both"}catch(e){}if(m!=="off")document.documentElement.classList.add("emu-boot")}catch(e){}})()</script><style>html.emu-boot,html.emu-boot body{background:#2a2a2a!important}html.emu-boot body>*:not(.emu-wrap):not(.emu-bar){opacity:0!important}</style>'''
def one(s,a,b):
    assert s.count(a)==1,(a[:80],s.count(a));return s.replace(a,b)
for l in ['']+'en/ ru/ de/ es/ fr/ it/ pt/ zh/ ja/ ko/ hi/ ar/'.split():
    s=open(f'/home/claude/ie/{l}index.html').read()
    s=one(s,"html.emu-on .cur{display:none!important}'+","html.emu-on .cur,html.emu-on body>.ckb{display:none!important}'+")
    s=one(s,"height:calc(100% + 4px);background:#111}","height:calc(100% + 4px);background:#fff}")
    s=one(s,".emu-dev{position:relative;flex:none;background:#111;",".emu-dev{position:relative;flex:none;background:#fff;")
    s=one(s,"if(m==='off')return;","document.documentElement.classList.toggle('emu-boot',m!=='off');if(m==='off')return;")
    # the frames are switched off only on a real phone; a narrow window no longer turns them off for good
    s=one(s,"if(innerWidth<760)s='off';set(s)}","if(Math.min(screen.width,screen.height)<760&&matchMedia('(pointer:coarse)').matches)s='off';set(s)}")
    assert s.count("'ie_emu'")==2;s=s.replace("'ie_emu'","'ie_emu2'")
    i=re.search(r'<meta name="?viewport"?[^>]*>',s).end();s=s[:i]+BOOT+s[i:]
    if not l:i=s.index('</title>')+8;s=s[:i]+meta+s[i:]
    open(f'{A}{l}index.html','w').write(s)
# the second variant is put aside (innerear-site/variants/v2.html); its address shows the usual site
open(A+'v2/index.html','w').write(open(A+'en/index.html').read())
