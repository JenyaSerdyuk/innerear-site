set -e
cd /home/claude/fix && python3 patch.py | tail -1 && python3 r3.py && python3 syn.py /home/claude/ie && cd .. && python3 golive.py innerear-site && cp ie/ref/index.html innerear-site/ref/index.html
cd /home/claude && python3 seo.py innerear-site
# noinsta: the Instagram page does not exist yet, so its button stays only in the prototype
cd /home/claude && sed -i -E 's#<a [^>]*data-soc="instagram">Instagram</a>##' innerear-site/index.html innerear-site/??/index.html
