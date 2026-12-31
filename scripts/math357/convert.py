"""Convert the MATH 357 final review. Keep original exercise numbers."""
from pathlib import Path
from collections import Counter
import html, json, re

base = Path(__file__).resolve().parent
out = base.parents[1]/'content/posts'
source = (base/'summary.tex').read_text(encoding='utf8')
source = source.split(r'\section{Basic Results}',1)[1].split(r'\end{document}')[0]
source = source.replace(r'\newpage','').replace(r'\hrulefill\\','')
source = re.sub(r'\\romannumeral (\d+)',lambda m:'_ i ii iii iv v vi vii viii ix'.split()[int(m[1])],source)
source = re.sub(r'\\textcircled\{(\d+)\}',lambda m:chr(9311+int(m[1])),source)
source = re.sub(r'\\(?:begin|end)\{center\}','',source)
formulas = []

def math(m):
    tex = next(v for v in m.groups() if v is not None).strip()
    if m[2] is not None:
        tex = r'\begin{aligned}'+tex+r'\end{aligned}'
    display = m[3] is None
    formulas.append('<Formula profile="math357" '+('display ' if display else '')+'tex={'+json.dumps(tex,ensure_ascii=False)+'} />')
    key = f'§{len(formulas)-1}§'
    return '\n\n'+key+'\n\n' if display else key

source = re.sub(r'\\\[(.*?)\\\]|\\begin\{align\*\}(.*?)\\end\{align\*\}|\$((?:\\text\{(?:[^{}]|\{[^{}]*\})*\}|[^$])*?)\$',math,source,flags=re.S)
counts = Counter()

def prose(text):
    text = html.escape(text.strip(),quote=False).replace('~',' ').replace(r'\%','%')
    text = re.sub(r'\\\\\s*(?:\n|$)', '\n\n', text)
    text = text.replace('\\\\','<br/>')
    for _ in range(3):
        for name,tag in [('bf','strong'),('it','em')]:
            text = re.sub(r'\\text'+name+r'\{([^{}]*)\}',lambda m:f'<{tag}>{m[1]}</{tag}>',text)
    if re.search(r'[\\{}$]',text):
        raise ValueError(re.search(r'.{0,70}[\\{}$].{0,70}',text)[0])
    for para in re.split(r'\n\s*\n',text):
        if not para.strip(): continue
        value = re.sub('§([0-9]+)§',lambda m:formulas[int(m[1])],' '.join(para.split()))
        yield value if value.startswith('<Formula profile="math357" display') else '<p>'+value+'</p>'

def render(text):
    result=[]
    pos=0
    for m in re.finditer(r'\\(begin|end)\{(theorem|definition|lemma|tcolorbox)\}',text):
        result.extend(prose(text[pos:m.start()]))
        kind=m[2]
        if kind=='tcolorbox':
            result.append('<aside>' if m[1]=='begin' else '</aside>')
        elif m[1]=='begin':
            counts[kind]+=1
            result.append(f'<Statement kind="{kind}" id="{kind}-{counts[kind]}">\n<span slot="title">{kind.title()} {counts[kind]}</span>')
        else:
            result.append('</Statement>')
        pos=m.end()
    result.extend(prose(text[pos:]))
    return '\n\n'.join(result)

def sections(text):
    parts=re.split(r'\\subsection\{([^{}]+)\}',text)
    assert not parts[0].strip(), parts[0][:120]
    return zip(parts[1::2],parts[2::2])

concepts=[]
exercises=[]
def exercise(question,answer,title=''):
    counts['exercise']+=1
    n=counts['exercise']
    label=f'Exercise {n}' + (' | '+html.escape(title) if title else '')
    result=f'<Statement kind="exercise" id="exercise-{n}">\n<span slot="title">{label}</span>\n\n'+render(question)+'\n\n</Statement>'
    if answer.strip():
        counts['solution']+=1
        # The source ends at the pooled variance for 19 and refers to 26 for 31.
        label={19:'partial solution',31:'hint'}.get(n,'solution')
        result+='\n\n<details class="proof solution">\n<summary class="proof-title"><span class="show-proof">See the '+label+'</span><span class="hide-proof">Hide the '+label+'</span></summary>\n\n'+render(answer)+'\n\n</details>'
    else:
        result+='\n\n<p><em>Practice question · No solution supplied.</em></p>'
    exercises.append(result)
    return n

parts=re.split(r'\\section\{Solved Extra Exercises in ([^}]+)\}',source)
for i,(name,body) in enumerate(sections(parts[0]),1):
    concepts.append(f'<h2 id="concept-{i}">{name}</h2>')
    chunks=re.split(r'\\begin\{tcolorbox\}(.*?)\\end\{tcolorbox\}',body,flags=re.S)
    concepts.append(render(chunks[0]))
    for box,following in zip(chunks[1::2],chunks[2::2]):
        questions=re.findall(r'\\begin\{exercise\}(.*?)\\end\{exercise\}',box,re.S)
        assert questions and not re.sub(r'\\begin\{exercise\}.*?\\end\{exercise\}','',box,flags=re.S).strip()
        first=counts['exercise']+1
        # The review places worked answers directly after a box, before
        # the next numbered method, theorem, exercise or subsection.
        answer=''
        if following.strip() and not following.strip().startswith((r'\begin{','Finally, here are')):
            stop=re.search(r'(?m)^(?:\([ivx]+\) \\textbf|\\begin\{theorem\})',following)
            cut=stop.start() if stop else len(following)
            answer,following=following[:cut],following[cut:]
            assert len(questions)==1
        for q in questions:
            last=exercise(q,answer)
        text=f'Exercise {first}' if first==last else f'Exercises {first}–{last}'
        concepts.append(f'<a href="/posts/math357-exercises/#exercise-{first}">{text} →</a>')
        concepts.append(render(following))
for k,(topic,body) in enumerate(zip(parts[1::2],parts[2::2]),1):
    if not body.strip(): continue
    for name,text in sections(body):
        q,_,answer=text.partition(r'\textbf{Solution')
        answer=re.sub(r'^\s*:\s*\}(?:\\\\)?','',answer)
        exercise(q,answer,name)

# Keep each range contiguous so exercise references survive the split.
topics = [
    (8, 'sufficiency', 'Consistency, Efficiency and Sufficiency'),
    (15, 'estimators', 'Unbiased and Bayesian Estimation'),
    (23, 'intervals', 'Confidence Intervals'),
    (33, 'testing', 'Hypothesis Testing'),
    (40, 'estimation-methods', 'Point Estimation · Likelihood and Moments'),
    (47, 'estimation-applications', 'Point Estimation · Further Applications'),
    (51, 'likelihood-tests', 'Likelihood Ratio Tests'),
]
pages=[('concepts','Summary of Concepts',concepts)]
routes={}
first=1
for last,slug,title in topics:
    assert first<=last<=len(exercises)
    pages.append((slug,title,exercises[first-1:last]))
    for n in range(first,last+1):
        routes[n]=f'/posts/math357-{slug}/#exercise-{n}'
    first=last+1
assert len(routes)==len(exercises), 'Update topic ranges for new exercises'

def destination(m):
    return routes[int(m[1])]

for i,(slug,title,blocks) in enumerate(pages,1):
    links=[]
    for block in blocks:
        m=re.fullmatch('<h2 id="([^"]+)">(.+)</h2>',block)
        if m: links.append(f'<li><a href="#{m[1]}">{m[2]}</a></li>')
    if i==1:
        contents='<ul class="contents">\n'+'\n'.join(links)+'\n</ul>'
    else:
        nums=[int(re.search('id="exercise-([0-9]+)"',block)[1]) for block in blocks]
        jumps=' '.join(f'<a href="#exercise-{n}">{n}</a>' for n in nums)
        contents=f'<div class="exercise-jumps" role="navigation" aria-label="Jump to exercise">Exercises {jumps}</div>'
    nav=''
    for attr,j in [('previous',i-2),('next',i)]:
        if 0<=j<len(pages):
            other,caption,_=pages[j]
            props=json.dumps(dict(title=caption,href='/posts/math357-'+other+'/'))
            nav+=f' {attr}={{{props}}}'
    page_title='Part 1 · '+title if i==1 else f'{title} ({nums[0]}–{nums[-1]})'
    page_title='MATH 357 · '+page_title
    assert len(page_title)<=60, page_title
    page=f'''---
title: "{page_title}"
description: "Honors Statistics at McGill University · {title}"
publishDate: "2026-12-31T12:00:00Z"
lectureNote: true
---

import Chapter from "../../src/components/probability/Chapter.astro";
import Statement from "../../src/components/probability/Statement.astro";
import Formula from "../../src/components/probability/Formula.astro";

<Chapter title="MATH 357 · Honors Statistics" slug="math357" home="/notes/stats/" index="{i}" total="{len(pages)}"{nav}>
<p><em>Final review by Johnson Zhang. Please report any typos or mistakes to the author.</em></p>

{contents}

'''+'\n\n'.join(filter(None,blocks))+'\n\n</Chapter>\n'
    page=re.sub(r'/posts/math357-exercises/#exercise-(\d+)',destination,page)
    page=page.replace('exercise <Formula profile="math357" tex={"26"} />','<a href="#exercise-26">exercise <Formula profile="math357" tex={"26"} /></a>')
    (out/f'math357-{slug}.mdx').write_text(page,encoding='utf8',newline='\n')
print(counts,len(formulas))

# Keep the old address usable, including saved links to individual questions.
index=out.parent/'notes/stats.md'
text=index.read_text(encoding='utf8')
start=text.index('## Final review')
end=text.index('A PDF copy',start)
menu=['## Final review','','[Part 1 · Summary of Concepts](/posts/math357-concepts/)','','### Part 2 · Exercises by topic','']
first=1
for last,slug,title in topics:
    menu.append(f'- [{title}](/posts/math357-{slug}/) · Exercises {first}–{last}')
    first=last+1
index.write_text(text[:start]+'\n'.join(menu)+'\n\n'+text[end:],encoding='utf8',newline='\n')
(base/'routes.json').write_text(json.dumps(routes,indent=2)+'\n',encoding='utf8')
