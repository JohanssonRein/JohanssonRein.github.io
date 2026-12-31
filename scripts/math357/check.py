"""Run after pnpm run build. Requires beautifulsoup4."""
from pathlib import Path
from bs4 import BeautifulSoup
import json,re
root=Path(__file__).resolve().parents[2]
index=(root/'dist/notes/stats/index.html').read_text(encoding='utf8')
docs={}
for part in ['concepts','exercises']:
    name='math357-'+part
    path='/posts/'+name+'/'
    assert path in index
    mdx=(root/'content/posts'/f'{name}.mdx').read_text(encoding='utf8')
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
assert len(body.select('section.exercise'))==51
assert len(body.select('details.solution'))==35
assert not body.select('details[open]')
for d in body.select('details'):
    assert d.find_previous_sibling().get('id','').startswith('exercise-')
    assert d.select_one('summary .show-proof')
print('Links, questions and collapsed answers verified')
