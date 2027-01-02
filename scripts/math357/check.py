"""Run after pnpm run build. Requires beautifulsoup4."""
from pathlib import Path
from bs4 import BeautifulSoup
import json,re
root=Path(__file__).resolve().parents[2]
index=(root/'dist/notes/stats/index.html').read_text(encoding='utf8')
docs={}
routes=json.loads(Path(__file__).with_name('routes.json').read_text())
parts=list(dict.fromkeys(url.split('/')[2].removeprefix('math357-') for url in routes.values()))
for part in ['concepts',*parts]:
    name='math357-'+part
    path='/posts/'+name+'/'
    assert path in index
    mdx=(root/'content/posts/math357'/f'{name}.mdx').read_text(encoding='utf8')
    doc=BeautifulSoup((root/'dist'/path.strip('/')/'index.html').read_text(encoding='utf8'),'html.parser')
    docs[path]=doc.select_one('#chapter')
    assert not doc.select('.katex-error')
    tex=[json.loads(t) for t in re.findall(r'<Formula [^>]*?tex=\{(.*?)\} />',mdx)]
    assert tex==[a.text for a in doc.select('annotation[encoding="application/x-tex"]')]
    print(part,len(tex),'expressions')
for path,body in docs.items():
    for a in body.select('a[href*="#"]'):
        url,anchor=a['href'].split('#')
        assert docs[url or path].find(id=anchor),a
    assert body.select_one('a.series')['href']=='/notes/stats/'
answers=0
numbers=[]
for path,body in docs.items():
    for ex in body.select('section.exercise'):
        n=ex['id'].split('-')[1]
        assert routes[n]==path+'#'+ex['id']
        numbers.append(int(n))
    for d in body.select('details'):
        assert not d.has_attr('open')
        assert d.find_previous_sibling().get('id','').startswith('exercise-')
        assert d.select_one('summary .show-proof')
        answers+=1
    for link in body.select('nav a'):
        assert link['href'] in docs
assert numbers==list(range(1,52)) and answers==35
print('Links, questions and collapsed answers verified')

# Lecture chapters share the sidebar with the existing final review.
counts = dict(proofs=0,solutions=0,statements=0,formulas=0)
for file in sorted((root/'content/posts/math357').glob('math357-[1-5]-*.mdx')):
    page=BeautifulSoup((root/'dist/posts'/file.stem/'index.html').read_bytes(),'html.parser')
    expected=[json.loads(t) for t in re.findall(r'<Formula profile="honors" (?:display )?tex=\{(.*?)\} />',file.read_text(encoding='utf8'))]
    assert expected==[t.text for t in page.select('#chapter .katex annotation')],file
    assert not page.select('details.proof[open],.katex-error')
    assert page.select_one('nav[aria-label="MATH 357"] a[aria-current="page"]')['href']=='/posts/'+file.stem+'/'
    counts['formulas']+=len(expected)
    counts['statements']+=len(page.select('section.statement'))
    counts['proofs']+=len(page.select('details.proof:not(.solution)'))
    counts['solutions']+=len(page.select('details.solution'))
    for d in page.select('details.solution'):
        assert not d.select('section.statement,details.proof'),file
print(counts)
overview=BeautifulSoup(index,'html.parser')
for a in overview.select('nav[aria-label="MATH 357"] a'):
    href,_,anchor=a['href'].partition('#')
    assert (root/'dist'/href.strip('/')/'index.html').exists()
    if anchor:assert overview.find(id=anchor)
for path in (root/'dist/posts').glob('*/index.html'):
    text=path.read_text(encoding='utf8')
    if 'aria-label="Course navigation"' not in text: continue
    nav=text.split('aria-label="Course navigation"')[1].split('</nav>')[0]
    assert 'Return to course home' in nav
    for link in re.findall('href="([^"]+)"',nav):
        assert (root/'dist'/link.strip('/')).exists(),link
