# Search engines: full hreflang addresses, product data, robots.txt, sitemap.xml. Runs after golive.py on the ready pages.
import re,sys,json,html,datetime
R=sys.argv[1];D='https://innerear.ai';L=['en','ru','de','es','fr','it','pt','zh','ja','ko','hi','ar']
ALT=''.join(f'<link rel="alternate" hreflang="{l}" href="{D}/{l}/">\n' for l in L)+f'<link rel="alternate" hreflang="x-default" href="{D}/en/">\n'
def page(f,l):
    s=re.sub(r'<link rel="alternate" hreflang[^>]*>\n?','',open(f).read());h,b=s.split('</head>',1)
    h=re.sub(r'<link rel="alternate" hreflang[^>]*>\n?','',h);h=re.sub(r'<script type="application/ld\+json" id="ld">.*?</script>\n?','',h,flags=re.S)
    g=lambda p:html.unescape(re.search(p,h).group(1));rub=l=='ru'
    d=[{"@context":"https://schema.org","@type":"Product","name":"Inner Ear","description":g(r'<meta name="description" content="([^"]*)"'),"category":"AI voice recorder","image":[f'{D}/img/{x}' for x in('64ef8d19f307.jpg','cee3da2a537c.jpg','og.jpg')],"brand":{"@type":"Brand","name":"Inner Ear"},"offers":{"@type":"Offer","url":f'{D}/{l}/',"price":"12990" if rub else "139","priceCurrency":"RUB" if rub else "USD","availability":"https://schema.org/PreOrder","itemCondition":"https://schema.org/NewCondition","seller":{"@type":"Organization","name":"WHYTFNOT LLC"}}},
       {"@context":"https://schema.org","@type":"Organization","name":"WHYTFNOT LLC","alternateName":"WHY TF NOT STUDIO","url":D,"logo":f'{D}/img/apple-touch-icon.png',"email":"hello@innerear.ai","address":{"@type":"PostalAddress","streetAddress":"525 Randall Ave","addressLocality":"Cheyenne","addressRegion":"WY","postalCode":"82001","addressCountry":"US"}}]
    c=re.search(r'<link rel="canonical"[^>]*>\n?',h);assert c and f'{D}/{l}/' in c.group(0),f
    h=h[:c.end()]+('' if c.group(0).endswith('\n') else '\n')+ALT+'<script type="application/ld+json" id="ld">'+json.dumps(d,ensure_ascii=False).replace('<','\\u003c')+'</script>\n'+h[c.end():]
    open(f,'w').write(h+'</head>'+b)
for l in L:page(f'{R}/{l}/index.html',l)
page(f'{R}/index.html','en')
open(f'{R}/robots.txt','w').write(f'User-agent: *\nAllow: /\n\nSitemap: {D}/sitemap.xml\n')
T=datetime.date.today().isoformat();x='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
A=''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{D}/{l}/"/>' for l in L)+f'<xhtml:link rel="alternate" hreflang="x-default" href="{D}/en/"/>'
x+=''.join(f'<url><loc>{D}/{l}/</loc><lastmod>{T}</lastmod>{A}</url>\n' for l in L)
x+=''.join(f'<url><loc>{D}/legal/{l}/{p}.html</loc><lastmod>{T}</lastmod></url>\n' for l in('en','ru') for p in('terms','privacy','cookies','recording'))+'</urlset>\n'
open(f'{R}/sitemap.xml','w').write(x);print('seo ok')
