"""Run after the production build with Beautiful Soup installed."""
from pathlib import Path
from urllib.parse import unquote
from collections import Counter
from bs4 import BeautifulSoup
import re, json
here=Path(__file__).resolve().parent
dist=here.parents[1]/'dist'
def read(f):return BeautifulSoup(f.read_bytes(),'html.parser')
home='/notes/complex/'
docs={home:read(dist/'notes/complex/index.html')}
for p in (dist/'posts').glob('math249-*/index.html'):
    docs[f'/posts/{p.parent.name}/']=read(p)
counts=Counter()
for url,s in docs.items():
    links=s.select('nav[aria-label="MATH 249"] a')
    assert len(links)==13,url
    if url!=home:
        assert s.select_one('nav[aria-label="Course navigation"] a')['href']==home
        assert s.select_one('a[href="/notes/MATH_249_Notes.pdf"]')
        mdx=(here.parents[1]/'content/posts/math249'/(url.split('/')[-2]+'.mdx')).read_text(encoding='utf8')
        expected=[json.loads(t) for t in re.findall(r'<Formula profile="math249" (?:display )?tex=\{(.*?)\} />',mdx)]
        assert expected==[t.text for t in s.select('#chapter .katex annotation')],url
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
source='\n'.join((here/(k+'.tex')).read_text(encoding='utf8') for k in 'section1 section2 section3'.split())
source=re.sub(r'\\begin{proof}\s*\\end{proof}','',source)
for kind,total in counts.items():
    if kind!='math':assert total==re.sub(r'%.*','',source).count(r'\begin{'+kind+'}'),(kind,total)
assert (dist/'notes/MATH_249_Notes.pdf').is_file()
assert sum(len(s.select('#chapter [id^="eq-"]')) for s in docs.values())==source.count(r'\eqtag{')
assert sum(len(s.select('#chapter a[href*="#eq-"],#chapter a[href*="#definition-"]')) for s in docs.values())==source.count(r'\ref{')+source.count(r'\eqref{')
assert len(docs)==11 and '/posts/math249-' not in (dist/'posts/index.html').read_text(encoding='utf8')
print(counts)
