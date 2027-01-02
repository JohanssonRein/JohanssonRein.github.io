"""Build the four first-year calculus handouts from their LaTeX sources."""
import html
import json
import re
from collections import Counter
from pathlib import Path

base = Path(__file__).resolve().parent
out = base.parents[1] / 'content/posts/calculus'
out.mkdir(exist_ok=True)
pages = [
    ('trig', 'Trigonometric Integrals and Substitution'),
    ('fractions', 'Partial Fraction Decomposition'),
    ('series', 'Series Tests and Power Series'),
    ('final', 'MATH 141 Practice Final'),
]

# KaTeX lacks polynom's long division command. Preserve both division tableaux.
divisions = {
    r'\polylongdiv{x^3 + x}{x - 1}':
    r'''\begin{array}{r|rrrr}
    & & x^2 & +x & +2\\\hline
    x-1 & x^3 & +0x^2 & +x & +0\\
    & x^3 & -x^2 &&\\\hline
    && x^2 & +x &\\
    && x^2 & -x &\\\hline
    &&& 2x & +0\\
    &&& 2x & -2\\\hline
    &&&&2\end{array}''',
    r'\polylongdiv{x^3 -4x + 1}{x^2 - 3x + 2}':
    r'''\begin{array}{r|rrrr}
    &&&x&+3\\\hline
    x^2-3x+2 & x^3 & +0x^2 & -4x & +1\\
    &x^3&-3x^2&+2x&\\\hline
    &&3x^2&-6x&+1\\
    &&3x^2&-9x&+6\\\hline
    &&&3x&-5\end{array}'''
}

def convert(key):
    src = (base/(key+'.tex')).read_text(encoding='utf8').split(r'\begin{document}')[1].split(r'\end{document}')[0]
    src = re.sub(r'\\(?:newpage|doublespacing|vspace\*?\{[^}]+\}|(?:begin|end)\{center\})','\n\n',src)
    src = re.sub(r'\\romannumeral\s*(\d)',lambda m:['','i','ii','iii'][int(m[1])],src)
    src = re.sub(r'\\section\*\{[^}]+\}','',src)
    src = re.sub(r'\\begin\{figure\}.*?\\end\{figure\}',r'\n\n§figure§\n\n',src,flags=re.S)
    formulas=[]
    def math(m):
        tex=next(x for x in m.groups() if x is not None).strip()
        if m[2] is not None:
            tex=r'\begin{aligned}'+tex+r'\end{aligned}'
        if m[3] is not None:
            return '\n\n'.join(formula(row.replace('&','').strip()+rf'\tag{{{i}}}',True)
                                for i,row in enumerate(tex.split('\\\\'),1))
        tex=divisions.get(tex,tex)
        tex=tex.replace(r'\vline',r'\vert')
        if key=='final' and r'\hspace' in tex:
            return '\n\n'.join(formula(part.strip(),True) for part in re.split(r'\\hspace\{[^}]+\}',tex))
        return formula(tex, m[4] is None)
    def formula(tex,display):
        formulas.append('<Formula profile="calculus" '+('display ' if display else '')+'tex={'+json.dumps(tex,ensure_ascii=False)+'} />')
        tag=f'§{len(formulas)-1}§'
        return '\n\n'+tag+'\n\n' if display else tag

    src=re.sub(r'\\\[(.*?)\\\]|\\begin\{align\*\}(.*?)\\end\{align\*\}|\\begin\{align\}(.*?)\\end\{align\}|\$((?:\\text\{(?:[^{}]|\{[^{}]*\})*\}|[^$])*?)\$',math,src,flags=re.S)
    src=re.sub(r'\\hspace\*?\{[^}]+\}', '\n\n',src)
    src=src.replace(r'\\','\n\n')
    # Red blocks in these two handouts are worked answers or hints.
    def reveal(m):
        body=m[1].strip()
        kind='hint' if 'Hint' in body[:20] else 'solution'
        return '\n\n§'+kind+'§\n\n'+body+'\n\n§close§\n\n'
    src=re.sub(r'\\textcolor\{red\}\{((?:[^{}]|\{[^{}]*\})*)\}',reveal,src)
    src=re.sub(r'\(?\\textit\{(Hint\s*:[^{}]*)\}\)?',lambda m:m[0] if m[1].strip().startswith('Hint : Rewrite') or '§hint§' in src[max(0,m.start()-15):m.start()] else reveal(m),src)
    src=re.sub(r'(\\textit\{Evaluate the integral §\d+§)\s+(Hint : [^{}]+)\}',r'\1}\n\n§hint§\n\n\2\n\n§close§',src)
    src=re.sub(r'\\subsection\*\{([^{}]+)\}',r'\n\n§heading§\1\n\n',src)
    src=re.sub(r'\\begin\{theorem\}(?:\[\\text(?:it|bf)\{([^}]+)\}\])?',r'\n\n§theorem§\1\n\n',src)
    src=src.replace(r'\end{theorem}','\n\n§endtheorem§\n\n')
    # Keep exam stems, choices, and figures together.
    if key=='final':
        src=re.sub(r'\\textbf\{(\d+)\.\s*\}',r'\n\n§question§\1\n\n',src)
    def inline(s):
        s=html.escape(' '.join(s.split()),quote=False).replace('~',' ')
        for _ in range(4):
            for name,tag in [('bf','strong'),('it','em')]:
                s=re.sub(r'\\text'+name+r'\{([^{}]*)\}',lambda m:f'<{tag}>{m[1]}</{tag}>',s)
        if re.search(r'[\\{}$]',s):raise ValueError((key,s[:300]))
        return re.sub('§([0-9]+)§',lambda m:formulas[int(m[1])],s)
    blocks=[]
    heads=[]
    count=Counter()
    question=False
    def heading(name):
        anchor=f'topic-{len(heads)+1}'
        heads.append(f'<li><a href="#{anchor}">{name}</a></li>')
        blocks.append(f'<h2 id="{anchor}">{name}</h2>')
    def statement(kind,label):
        count[kind]+=1
        blocks.append(f'<Statement kind="{kind}" id="{kind}-{count[kind]}">\n<span slot="title">{label}</span>')
    for raw in re.split(r'\n\s*\n',src):
        s=raw.strip()
        if not s:continue
        if question and s.startswith(('§question§','§heading§')):
            blocks.append('</Statement>')
            question=False
        if s.startswith('§heading§'):
            name=s.split('§')[-1].strip()
            heading(inline(name.replace('PART (i) :  ','Part I · ').replace('PART (ii) :  ','Part II · ')))
        elif s.startswith('§question§'):
            statement('exercise','Question '+s.split('§')[-1])
            question=True
        elif s=='§figure§':
            blocks.append('<figure><img src="/calculus/semicircle.png" alt="Blue regions between a unit semicircle and a horizontal line above diameter PQ, bounded by the tangents at P and Q."/><figcaption>Figure 1. Figure for Question 10.</figcaption></figure>')
        elif s.startswith('§theorem§'):
            name=s.split('§')[-1].strip()
            statement('theorem',f'Theorem {count["theorem"]+1}'+(' | '+inline(name) if name else ''))
        elif s=='§endtheorem§':blocks.append('</Statement>')
        elif s in ('§solution§','§hint§'):
            kind=s.strip('§')
            count[kind]+=1
            blocks.append(f'<details class="proof {kind}">\n<summary class="proof-title"><span class="show-proof">See the {kind}</span><span class="hide-proof">Hide the {kind}</span></summary>')
        elif s=='§close§':blocks.append('</details>')
        elif s.startswith((r'\textbf{Trigonometric ',r'\textbf{Integration of rational',r'\textbf{MORE EXERCISES',r'\textbf{\textit{EXERCISES ON PFD',r'\textit{Two techniques')):
            heading(re.sub('<[^>]+>','',inline(s)).replace('MORE EXERCISES ON INTEGRATION','More exercises on integration').replace('EXERCISES ON PFD','Exercises on PFD'))
        else:
            value=inline(s)
            example=re.fullmatch(r'(?:<Formula .*?/> )?<em>Example (\d+)\s*:\s*(.*)</em>',value)
            if example:
                statement('example','Example '+example[1])
                blocks.extend(['<p>'+example[2]+'</p>','</Statement>'])
            elif value.startswith('<Formula profile="calculus" display'):blocks.append(value)
            elif key=='final' and re.match(r'^\([A-E]\)',value):blocks.append('<p class="exam-choice">'+value+'</p>')
            else:blocks.append('<p>'+value+'</p>')
    if question:blocks.append('</Statement>')
    if len(heads)>1:blocks.insert(0,'<ul class="contents">\n'+'\n'.join(heads)+'\n</ul>')
    text='\n\n'.join(blocks)
    assert '§' not in text and text.count('<details')==text.count('</details>')
    print(key,len(formulas),count)
    return text

for i,(key,title) in enumerate(pages):
    nav=''
    for prop,j in [('previous',i-1),('next',i+1)]:
        if 0<=j<len(pages):
            slug,label=pages[j]
            nav+=f' {prop}={{'+json.dumps(dict(title=label,href='/posts/calculus-'+slug+'/'))+'}'
    page=f'''---
title: "{title}"
description: "First-year calculus · {title}"
publishDate: "2026-12-31T12:00:00Z"
lectureNote: true
slug: calculus-{key}
---

import Chapter from "../../../src/components/probability/Chapter.astro";
import Statement from "../../../src/components/probability/Statement.astro";
import Formula from "../../../src/components/probability/Formula.astro";

<Chapter title="Calculus" home="/notes/calculus/" slug="calculus" index="{i+1}" total="{len(pages)}"{nav}>
{convert(key)}
</Chapter>
'''
    (out/f'calculus-{key}.mdx').write_text(page,encoding='utf8',newline='\n')
