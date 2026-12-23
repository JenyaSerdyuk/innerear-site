import sys,re,os
repo=sys.argv[1]
live=open(f'{repo}/en/index.html').read()
i=live.index('<!-- self-fonts');j=live.index('</style>',i)+8
FONTS=live[i:j]
langs=['en','ru','de','es','fr','it','pt','zh','ja','ko','hi','ar']
for l in langs:
    s=open(f'ie/{l}/index.html').read()
    k=s.find('/* review emulator: only in the prototype');a=s.rfind('<script',0,k);b=s.find('</script>',k)+9;s=s[:a]+s[b:]
    links=re.findall(r'<link[^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>\s*',s)
    assert len(links)==3,(l,len(links))
    s=s.replace(links[0],FONTS,1)
    for x in links[1:]: s=s.replace(x,'',1)
    assert 'emu-bar' not in s and 'fonts.g' not in s and 'nofollow' not in s
    open(f'{repo}/{l}/index.html','w').write(s)
    if l=='en':
        r=s.replace('../','').replace('root=false','root=true')
        open(f'{repo}/index.html','w').write(r)
print('ok',repo)
