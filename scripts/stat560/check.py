"""Validate STAT 560 after building Astro. Requires Beautiful Soup."""
from pathlib import Path
from urllib.parse import unquote
from bs4 import BeautifulSoup
import re, json
here=Path(__file__).resolve().parent
root=here.parents[1]
dist=root/'dist'
source='\n'.join(re.sub(r'(?<!\\)%.*','',f.read_text(encoding='utf8')) for f in sorted(here.glob('section*.tex')))
docs={}
for p in [dist/'notes/statstheory',*sorted((dist/'posts').glob('stat560-*'))]:
    docs['/'+p.relative_to(dist).as_posix()+'/']=BeautifulSoup((p/'index.html').read_bytes(),'html.parser')
assert len(docs)==2+source.count(r'\subsection{')
for url,doc in docs.items():
    menu=doc.select_one('nav[aria-label="STAT 560"]')
    assert menu and len(menu.select('a'))==28,url
    if url.startswith('/posts/'):
        assert menu.select_one('a[aria-current="page"]')['href']==url
        mdx=(root/'content/posts/stat560'/(url.split('/')[-2]+'.mdx')).read_text(encoding='utf8')
        expected=[json.loads(t) for t in re.findall(r'<Formula(?: display)? tex=\{(.*?)\} />',mdx)]
        assert expected==[t.text for t in doc.select('.katex annotation')],url
    assert not doc.select('.katex-error,details.proof[open]')
    for a in doc.select('.reading-list a[href]'):
        path,_,anchor=a['href'].partition('#')
        if path.endswith('.pdf'):
            assert (dist/path.lstrip('/')).is_file()
            continue
        target=docs[path or url]
        if anchor:assert len(target.find_all(id=anchor))==1,(url,path,anchor)
    for img in doc.select('#chapter img'):
        assert (dist/unquote(img['src']).lstrip('/')).is_file()
def count(selector):return sum(len(d.select(selector)) for d in docs.values())
for kind in ['theorem','definition','example','proposition','lemma','proof','figure']:
    selector={'figure':'figure','proof':'details.proof'}.get(kind,'section.'+kind)
    assert count(selector)==source.count(r'\begin{'+kind+'}'),kind
assert count('sup a[id^="fnref-"]')==source.count(r'\footnote{')
assert '/posts/stat560-' not in (dist/'posts/index.html').read_text(encoding='utf8')
print(len(docs)-2,'sections',count('.statement'),'statements',count('details.proof'),'proofs',count('.katex'),'formulas',count('figure'),'figures')
