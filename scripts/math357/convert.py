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
    if len(chunks)>1:
        exercises.append(f'<h2 id="practice-{i}">{name}</h2>')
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
    exercises.append(f'<h2 id="extra-{k}">Extra exercises in {topic.lower()}</h2>')
    for name,text in sections(body):
        q,_,answer=text.partition(r'\textbf{Solution')
        answer=re.sub(r'^\s*:\s*\}(?:\\\\)?','',answer)
        exercise(q,answer,name)

pages=[('concepts','Summary of Concepts',concepts),('exercises','Solved Exercises',exercises)]
for i,(slug,title,blocks) in enumerate(pages,1):
    links=[]
    for block in blocks:
        m=re.fullmatch('<h2 id="([^"]+)">(.+)</h2>',block)
        if m: links.append(f'<li><a href="#{m[1]}">{m[2]}</a></li>')
    other,caption,_=pages[2-i]
    nav='next' if i==1 else 'previous'
    props=json.dumps(dict(title=caption,href='/posts/math357-'+other+'/'))
    if i==2:
        blocks.insert(0,'<p>Each exercise with a worked answer has a toggle below it. Questions without an answer are marked as practice.</p>')
    page=f'''---
title: "MATH 357 · Part {i} · {title}"
description: "Honors Statistics at McGill University · {title}"
publishDate: "2026-12-31T12:00:00Z"
lectureNote: true
---

import Chapter from "../../src/components/probability/Chapter.astro";
import Statement from "../../src/components/probability/Statement.astro";
import Formula from "../../src/components/probability/Formula.astro";

<Chapter title="MATH 357 · Honors Statistics" slug="math357" home="/notes/stats/" index="{i}" total="2" {nav}={{{props}}}>
<p><em>Final review by Johnson Zhang. Please report any typos or mistakes to the author.</em></p>

<ul class="contents">
{chr(10).join(links)}
</ul>

'''+'\n\n'.join(filter(None,blocks))+'\n\n</Chapter>\n'
    page=page.replace('exercise <Formula profile="math357" tex={"26"} />','<a href="#exercise-26">exercise <Formula profile="math357" tex={"26"} /></a>')
    (out/f'math357-{slug}.mdx').write_text(page,encoding='utf8',newline='\n')
print(counts,len(formulas))
