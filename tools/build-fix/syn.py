import re,glob,subprocess,sys
bad=0
for p in sorted(glob.glob(sys.argv[1]+'/index.html')+glob.glob(sys.argv[1]+'/??/index.html')):
    s=open(p).read()
    for n,m in enumerate(re.finditer(r'<script(?![^>]*src=)([^>]*)>(.*?)</script>',s,re.S)):
        if 'json' in m.group(1): continue
        open('/tmp/x.js','w').write(m.group(2));r=subprocess.run(['node','--check','/tmp/x.js'],capture_output=True,text=True)
        if r.returncode: bad+=1;print(p,n,r.stderr[:400])
print('syntax errors',bad);sys.exit(bad>0)
