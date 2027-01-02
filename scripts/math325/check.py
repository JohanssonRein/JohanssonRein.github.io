"""Run after the production build with Beautiful Soup installed."""
from pathlib import Path
from urllib.parse import unquote
from collections import Counter
from bs4 import BeautifulSoup
import re, json
here=Path(__file__).resolve().parent
dist=here.parents[1]/'dist'
def read(f):return BeautifulSoup(f.read_bytes(),'html.parser')
home='/notes/ode/'
docs={home:read(dist/'notes/ode/index.html')}
for p in (dist/'posts').glob('math325-*/index.html'):
    docs[f'/posts/{p.parent.name}/']=read(p)
counts=Counter()
for url,s in docs.items():
    links=s.select('nav[aria-label="MATH 325"] a')
    assert len(links)==18,url
    if url!=home:
        mdx=(here.parents[1]/'content/posts/math325'/(url.split('/')[-2]+'.mdx')).read_text(encoding='utf8')
        expected=[json.loads(t) for t in re.findall(r'<Formula profile="math325" (?:display )?tex=\{(.*?)\} />',mdx)]
        assert expected==[t.text for t in s.select('#chapter .katex annotation')],url
        assert any(a.get('aria-current')=='page' and a['href']==url for a in links)
    assert not s.select('.katex-error,details.proof[open]')
    for a in links+s.select('#chapter a'):
        path,_,anchor=a['href'].partition('#')
        target=docs[path or url]
        assert not anchor or target.find(id=anchor),a
    for img in s.select('.reading-list img'):
        assert (dist/unquote(img['src']).lstrip('/')).exists()
    for cls in 'definition theorem proposition corollary lemma example solution proof figure'.split():
        selector={'proof':'details.proof:not(.solution)','solution':'details.solution','figure':'figure'}.get(cls,'section.'+cls)
        counts[cls]+=len(s.select('#chapter '+selector))
    counts['math']+=len(s.select('#chapter .katex'))
source=(here/'main.tex').read_text(encoding='utf8').split(r'\section{Classification',1)[1]
source=re.sub(r'\\begin{proof}\s*\\end{proof}','',source)
source=re.sub(r'\\textbf{Solution\s*:\s*}',lambda m:r'\begin{solution}',source)
source=source.replace(r'\begin{circuitikz}',r'\begin{figure}')
for kind,total in counts.items():
    if kind!='math':assert total==re.sub(r'%.*','',source).count(r'\begin{'+kind+'}'),(kind,total)
assert len(docs)==15 and '/posts/math325-' not in (dist/'posts/index.html').read_text(encoding='utf8')
print(counts)
