"""Check the generated MDX against Astro's rendered HTML."""
import re, json, html
from pathlib import Path
root=Path(__file__).resolve().parents[2]
def read(path):
    return path.read_text(encoding='utf8')
index='/notes/probability2/'
docs={index:read(root/'dist/notes/probability2/index.html')}
total=refs=0
for path in sorted((root/'content/posts/stat547').glob('probability-[1-6]-*.mdx')):
    url='/posts/'+path.stem+'/'
    assert url in docs[index]
    doc=read(root/'dist'/url.strip('/')/'index.html')
    docs[url]=doc
    tex=[json.loads(t) for t in re.findall(r'<Formula(?: display)? tex=\{(.*?)\} />',read(path))]
    rendered=[html.unescape(t) for t in re.findall(r'<annotation encoding="application/x-tex">(.*?)</annotation>',doc,re.S)]
    assert tex==rendered,(url,len(tex),len(rendered))
    if '-exercises/' in url:
        assert doc.count('class="proof solution"')==read(path).count('class="proof solution"')
        assert '<ol>' in doc and 'id="exercise-1"' in doc
    if 'probability-3-' in url:
        print(path.stem,len(tex),doc.count('class="proof"'))
    total+=len(tex)
    assert 'katex-error' not in doc
    assert doc.count('class="statement-title"')==read(path).count('<Statement ')
    assert doc.count('<details class="proof"><summary class="proof-title">')==read(path).count('<details class="proof">')
for url,doc in docs.items():
    for target,anchor in re.findall(r'href="(/posts/probability-[1-6]-(?:\d+|exercises)/|/notes/probability2/|)#([^"]+)"',doc):
        if not target and not anchor.startswith(('fn-','fnref-','eq-','lemma-')): continue
        assert docs[target or url].count(f'id="{anchor}"')==1,(url,target,anchor)
        if target.startswith('/posts') or anchor.startswith('lemma-'): refs+=1
    for src in re.findall(r'src="(/probability/[^"]+)"',doc):
        assert (root/'dist'/src[1:]).is_file()
posts=''.join(docs.values())
source=''.join(read(Path(__file__).with_name(f'section{c}.tex')) for c in range(1,7))
for name in ("absLeb","DDlemma"):
    source+=read(Path(__file__).with_name(name+".tex"))
for path in Path(__file__).parent.glob('solutions*.tex'):
    source+='\n'+re.sub(r'(?<!\\)%.*','',read(path)).strip()
assert refs==source.count(r'\ref{')+len(re.findall(r'\\eqref\{',source))-source.count(r'\eqref{eq:2.7.1}')
home=read(root/'dist/index.html')
assert '/posts/probability-' not in home.split('>Posts</a></h2>')[1].split('>Notes</a></h2>')[0]
for listing in [root/'dist/rss.xml',root/'dist/posts/index.html',*(root/'dist/posts').glob('[0-9]*/index.html')]:
    assert '/posts/probability-' not in read(listing),listing
assert ('class="unfinished"' in posts) == bool(re.search(r'&\\leq\s*\\end\{align\*\}\s*\\end\{proof\}\s*$',read(Path(__file__).with_name('section3.tex'))))
for kind,marker in [('proof','class="proof"'),('figure','<figure id="figure-'),('tcolorbox','<aside>')]:
    assert posts.count(marker)==source.count('\\begin{'+kind+'}'),kind
print(len(docs)-1,'posts,',total,'formulas,',refs,'references checked.')
