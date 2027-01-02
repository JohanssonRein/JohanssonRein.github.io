"""Run after the production build with Beautiful Soup installed."""
from pathlib import Path
from urllib.parse import unquote
from collections import Counter
from bs4 import BeautifulSoup
import re
here=Path(__file__).resolve().parent
dist=here.parents[1]/'dist'
def read(f):return BeautifulSoup(f.read_bytes(),'html.parser')
home='/notes/pde/'
docs={home:read(dist/'notes/pde/index.html')}
for p in (dist/'posts').glob('pde-*/index.html'):
    docs[f'/posts/{p.parent.name}/']=read(p)
counts=Counter()
for url,s in docs.items():
    links=s.select('nav[aria-label="MATH 475"] a')
    assert len(links)==25,url
    if url!=home:
        assert any(a.get('aria-current')=='page' and a['href']==url for a in links)
    assert not s.select('.katex-error,details.proof[open]')
    for a in links+s.select('#chapter a'):
        path,_,anchor=a['href'].partition('#')
        target=docs[path or url]
        assert not anchor or target.find(id=anchor),a
    for img in s.select('#chapter img'):
        assert (dist/unquote(img['src']).lstrip('/')).exists()
    for cls in 'definition theorem proposition corollary lemma example solution proof figure'.split():
        selector={'proof':'details.proof:not(.solution)','solution':'details.solution','figure':'figure'}.get(cls,'section.'+cls)
        counts[cls]+=len(s.select('#chapter '+selector))
    counts['math']+=len(s.select('#chapter .katex'))
source='\n'.join((here/(k+'.tex')).read_text(encoding='utf8') for k in 'c1 c2 c3 heat laplace boundary fourier'.split())
for kind,total in counts.items():
    if kind!='math':assert total==re.sub(r'%.*','',source).count(r'\begin{'+kind+'}'),(kind,total)
assert len(docs)==19 and '/posts/pde-' not in (dist/'posts/index.html').read_text(encoding='utf8')
print(counts)
