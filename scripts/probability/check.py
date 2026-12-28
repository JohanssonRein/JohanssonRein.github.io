"""Check the generated MDX against Astro's rendered HTML."""
import re, json, html
from pathlib import Path
root=Path(__file__).resolve().parents[2]
def read(path):
    return path.read_text(encoding='utf8')
index='/notes/probability2/'
docs={index:read(root/'dist/notes/probability2/index.html')}
total=refs=0
for path in sorted((root/'content/posts').glob('probability-[12]-*.mdx')):
    url='/posts/'+path.stem+'/'
    assert url in docs[index]
    doc=read(root/'dist'/url.strip('/')/'index.html')
    docs[url]=doc
    tex=[json.loads(t) for t in re.findall(r'<Formula(?: display)? tex=\{(.*?)\} />',read(path))]
    rendered=[html.unescape(t) for t in re.findall(r'<annotation encoding="application/x-tex">(.*?)</annotation>',doc,re.S)]
    assert tex==rendered,(url,len(tex),len(rendered))
    if 'probability-2-' in url:
        print(path.stem,len(tex),doc.count('class="proof"'))
    total+=len(tex)
    assert 'katex-error' not in doc
    assert doc.count('class="statement-title"')==read(path).count('<Statement ')
    assert doc.count('<details class="proof"><summary class="proof-title">')==read(path).count('<details class="proof">')
for url,doc in docs.items():
    for target,anchor in re.findall(r'href="(/posts/probability-[12]-\d+/|/notes/probability2/|)#([^"]+)"',doc):
        if not target and not anchor.startswith(('fn-','fnref-','eq-')): continue
        assert docs[target or url].count(f'id="{anchor}"')==1,(url,target,anchor)
        if target.startswith('/posts'): refs+=1
    for src in re.findall(r'src="(/probability/[^"]+)"',doc):
        assert (root/'dist'/src[1:]).is_file()
posts=''.join(docs.values())
source=''.join(read(Path(__file__).with_name(f'section{c}.tex')) for c in (1,2))
assert refs==source.count(r'\ref{')
for kind,marker in [('proof','class="proof"'),('figure','<figure id="figure-'),('tcolorbox','<aside>')]:
    assert posts.count(marker)==source.count('\\begin{'+kind+'}'),kind
print(len(docs)-1,'posts,',total,'formulas,',refs,'references checked.')
