"""Regenerate MATH 454 (--math454), MATH 249 (--math249), MATH 325 (--math325), MATH 475, MATH 533 (--math533) or MATH 565 (--math565) with Python 3.10+ from any directory."""
from pathlib import Path
from collections import Counter
import json, re, html, sys

here = Path(__file__).resolve().parent
root = here.parents[1]
functional = "--math565" in sys.argv
series = "math565" if functional else "pde"
home = "functional" if functional else "pde"
course = "MATH 565" if functional else "MATH 475"
date = "2026-11-28T10:55:00-08:00" if functional else "2026-11-27T22:30:00-08:00"
regression = "--math533" in sys.argv
ode = "--math325" in sys.argv
honors = "--math357" in sys.argv
complex_analysis = "--math249" in sys.argv
real_analysis = "--math454" in sys.argv
if real_analysis:
    series,home,course,date="math454","realanalysis","MATH 454","2026-11-28T10:50:00-08:00"
    here=root/"scripts/math454"
if complex_analysis:
    series,home,course,date="math249","complex","MATH 249","2026-11-28T11:00:00-08:00"
    here=root/"scripts/math249"
if honors:
    series,home,course,date="math357","stats","MATH 357","2026-12-31T12:00:00Z"
    here=root/"scripts/math357"
if ode:
    series,home,course,date="math325","ode","MATH 325","2026-11-28T10:30:00-08:00"
    here=root/"scripts/math325"
if regression:
    series,home,course,date="math533","regression","MATH 533","2026-11-27T23:00:00-08:00"
    here=root/"scripts/math533"
if functional:
    here = root/"scripts/math565"

out=root/'content/posts'/('math475' if series=='pde' else series)
out.mkdir(exist_ok=True)

def number(kind):
    counts[kind]+=1
    if functional: return str(counts[kind])
    return f'{chapter}.{counts[kind]}'

def roman(m):
    return ['','i','ii','iii','iv','v','vi','vii','viii','ix'][int(m[1])]

def convert(i,body):
    tokens, blocks, stack = [], [], []
    if complex_analysis:
        body=re.sub(r'\\textcircled{([1-4])}',lambda m:chr(9311+int(m[1])),body)
        # Section 2 ends with a lone backslash on its own line.
        body=re.sub(r'\n\\\s*\Z','',body)
    if honors:
        body=body.replace(r'\begin{center}','').replace(r'\end{center}','')
        body=body.replace(r'\begin{tcolorbox}','').replace(r'\end{tcolorbox}','')
        body=re.sub(r'\\textcircled{([12])}',lambda m:chr(9311+int(m[1])),body)
        body=re.sub(r'\\begin{proof}\s*\\end{proof}','',body)
        body=re.sub(r'(\\begin{(?:definition|theorem|corollary)})\s+\[',r'\1[',body)
        body=re.sub(r'\\textbf{Solution\s*:\s*}(.*?)(?=\\textbf{(?:Example|Exercise|Remark)|\\begin{(?:definition|theorem|corollary)}|\Z)',
                    r'\\begin{solution}\1\\end{solution}',body,flags=re.S)
        body=re.sub(r'\\end{exercise}(.*?)(?=\\begin{(?:exercise|theorem)}|\Z)',
                    r'\\end{exercise}\\begin{solution}\1\\end{solution}',body,flags=re.S)
        body=body.replace(r'\begin{exercise}',r'\begin{example}').replace(r'\end{exercise}',r'\end{example}')
        body=body.replace("``",'“')
    if ode:
        # The source marks worked solutions with bold prose, not environments.
        body=re.sub(r'\\textbf{Solution\s*:\s*}(.*?)(?=\\textbf{Example|\\vspace|\\begin{theorem}|\Z)',
                    r'\\begin{solution}\1\\end{solution}',body,flags=re.S)
        body=re.sub(r'\\textcircled{([1-4])}',lambda m:chr(9311+int(m[1])),body)
        body=re.sub(r'\\vspace{[^}]*}','',body)
        body=re.sub(r'\\begin{center}\s*\\begin{circuitikz}.*?\\end{circuitikz}\s*\\end{center}',r'\\minor{RC circuit}',body,flags=re.S)
        body=body.replace("``",'“')
    def token(value):
        tokens.append(value)
        return f'§{len(tokens)-1}§'
    def formula(tex,display,anchor=''):
        value=f'<Formula profile="{series}" '+('display ' if display else '')+'tex={'+json.dumps(tex.strip(),ensure_ascii=False)+'} />'
        if anchor:value=f'<span id="eq-{anchor}">{value}</span>'
        return '\n\n'+token(value)+'\n\n' if display else token(value)
    def math(m):
        tex=next(g for g in m.groups() if g is not None).strip()
        tex=re.sub(r'\\textit{ for all \$([^$]+)\$}',lambda x:r'\textit{ for all }'+x[1],tex)
        # MATH 565 section 1.2 has an accidental line break before lim.
        if ode:
            tex=tex.replace(r'\vline',r'\vert')
            # The complex eigenvector display ends with a stray equals and backslash.
            if tex.startswith(r'\vec u_1 = \ker'): tex=tex.removesuffix('= \\').rstrip()
        if real_analysis:
            tex=re.sub('[①-⑳]',lambda m:'('+str(ord(m[0])-9311)+r')\;',tex)
            tex=tex.replace(r'\vline',r'\vert').replace(r'\card',r'\text{Card}')
        if functional: tex=tex.replace(r'= \\lim_',r'= \lim_')
        if m[1]: tex=tex.removesuffix(r'\\')
        if m[2]:
            # Number only the rows that LaTeX numbers.
            rows=[]
            # Keep line breaks inside cases separate from top-level align rows.
            row=''
            for part in re.findall(r'\\begin{(?:cases|[pb]matrix)}.*?\\end{(?:cases|[pb]matrix)}|\\\\|[^\\]+|\\.',tex,re.S)+[r'\\']:
                if part!=r'\\':
                    row+=part
                    continue
                if row.strip():
                    if r'\notag' not in row:
                        row+=r'\tag{'+number('equation')+'}'
                    rows.append(row)
                row=''
            return formula(r'\begin{align}'+r'\\'.join(rows)+r'\end{align}',True)
        if m[3]:tex=r'\begin{aligned}'+tex+r'\end{aligned}'
        tag=re.search(r'\\eqtag{([^}]+)}',tex)
        n=''
        if tag:
            n=number('equation')
            labels[tag[1]]=(pages[i-1]['href'],'eq-'+n,n)
            tex=tex.replace(tag[0],r'\tag{'+n+'}')
        def local_reference(ref):
            url,anchor,num=labels[ref[1]]
            assert url==pages[i-1]['href']
            return rf'\href{{#{anchor}}}{{({num})}}'
        tex=re.sub(r'\\eqref{([^}]+)}',local_reference,tex)
        return formula(tex,m[4] is None,n)
    body=re.sub(r'\\romannumeral\s*(\d)',roman,body)
    body=re.sub(r'\\\[(.*?)\\\]|\\begin{align}(.*?)\\end{align}|\\begin{align\*}(.*?)\\end{align\*}|\$((?:\\text\{(?:[^{}]|\{[^{}]*\})*\}|[^$])*?)\$',math,body,flags=re.S)
    def inline(s):
        if honors:s=s.replace(r'\%','%')
        if regression:
            s=re.sub(r'\\text{\\textcolor{(\w+)}{(\w+)}}',lambda m:token(f'<Formula profile="math533" tex={{'+json.dumps(r'\textcolor{'+m[1]+r'}{\text{'+m[2]+'}}')+'} />'),s)
        s=re.sub(r'\\text\{([^{}]*)\}',r'\1',s)
        s=html.escape(s.replace(r"\&","&"),quote=False).replace('~',' ').replace("''",'"').replace('\\\\','<br/>')
        s=re.sub(r'\\text(bf|it)\{([^{}]*)\}',lambda m: '<strong>'+m[2]+'</strong>' if m[1]=='bf' else '<em>'+m[2]+'</em>',s)
        s=re.sub(r'\\eqref\{([^}]+)\}',r'(§ref:\1§)',s)
        s=re.sub(r'\\ref\{([^}]+)\}',r'§ref:\1§',s)
        if re.search(r'[\\{}$]',s): raise ValueError(s[:400])
        return re.sub(r'§(\d+)§',lambda m:tokens[int(m[1])],s)
    def emit(s):
        for p in re.split(r'\n\s*\n',s.strip()):
            if p.strip():
                p=inline(' '.join(p.split()))
                blocks.append(p if p.startswith((f'<Formula profile="{series}" display','<span id="eq-')) else '<p>'+p+'</p>')
    body=body.replace(r'\newpage','')
    pattern=r'\\begin\{figure\}.*?\\end\{figure\}|\\(?:begin|end|label|subsubsection|minor)\{[^}]*\}(?:\[[^\]]*\])?|\\item(?:\[[^\]]*\])?'
    pos=sub=0
    anchor,num="chapter",f'{chapter}.{i}'
    for m in re.finditer(pattern,body,re.S):
        emit(body[pos:m.start()])
        pos=m.end()
        cmd=m[0]
        if cmd.startswith(r'\begin{figure}'):
            global figure
            figure+=1
            file=re.search(r'\\includegraphics.*?{(?:figures/)?([^}]+)}',cmd)[1].replace(' ','%20')
            if complex_analysis:
                caption={
                    'Goursat.jpeg': 'Successive subdivisions of a triangle in the proof of Goursat’s theorem.',
                    'contour.jpeg': 'The rectangular contour used in the Fourier transform calculation.',
                    'cauchyintegral.jpeg': 'Two circular paths joined by a narrow cut in the proof of Cauchy’s integral formula.',
                }[file]
            else: caption=inline(re.search(r'\\caption{(.*?)}\s*\\(?:label|end{figure})',cmd,re.S)[1])
            figure_num=f"{chapter}.{figure}" if functional else str(figure)
            blocks.append(f'<figure id="figure-{figure}"><img src="/{series}/{file}" alt="Figure {figure_num}"/><figcaption>Figure {figure_num}. {caption}</figcaption></figure>')
            continue
        op,arg,opt=re.fullmatch(r'\\(\w+)(?:\{(.*?)\})?(?:\[(.*)\])?',cmd).groups()
        if op=='label':
            labels[arg]=(pages[i-1]['href'],anchor,num)
        elif op=='subsubsection':
            sub+=1
            num=f'{chapter}.{i}.{sub}'
            anchor='sec-'+num
            prefix='' if arg.startswith('Exercises') else num+' '
            blocks.append(f'<h2 id="{anchor}">{prefix}{inline(arg)}</h2>')
        elif op=='minor' and ode and arg=='RC circuit':
            blocks.append('<figure><img src="/math325/circuit.svg" alt="A battery, resistor R and capacitor C connected in series." width="340"/></figure>')
        elif op=='minor':
            blocks.append('<h3>'+inline(arg)+'</h3>')
        elif op=='item':
            if stack[-1][1]: blocks.append('</li>')
            if stack[-1][0]=='enumerate': counts['exercise']+=1
            stack[-1][1]=True
            blocks.append(f'<li class="marked" data-mark="{opt}">' if opt else (f'<li id="exercise-{counts["exercise"]}">' if stack[-1][0]=='enumerate' else '<li>'))
        elif op=='end':
            kind,item,close=stack.pop()
            assert kind==arg
            blocks.append(('</li>\n' if item else '')+close)
        else:
            if arg in ('itemize','enumerate','tcolorbox'):
                element=dict(itemize='ul',enumerate='ol',tcolorbox='aside')[arg]
                start,close=f'<{element}>',f'</{element}>'
            elif arg=='solution':
                solution=number('solution')
                start=('<details class="proof solution">\n<summary class="proof-title">'
                       '<span class="show-proof">See the solution</span>'
                       f'<span class="hide-proof">Hide the solution</span> · {solution}</summary>')
                close='</details>'
            elif arg=='proof':
                suffix=' · '+inline(opt) if opt else ''
                if body[pos:].split(r'\end{proof}',1)[0].rstrip().endswith('and this implies'):
                    suffix+=' <span class="unfinished">(incomplete)</span>'
                start=('<details class="proof">\n<summary class="proof-title">'
                       '<span class="show-proof">See the proof</span>'
                       '<span class="hide-proof">Hide the proof</span>'+suffix+'</summary>')
                close='</details>'
            else:
                assert arg in 'definition theorem proposition lemma corollary example'.split()
                num=number(arg)
                anchor=arg+'-'+num
                title=arg.title()+' '+num+(' | '+inline(opt) if opt else '')
                start=f'<Statement kind="{arg}" id="{anchor}">\n<span slot="title">{title}</span>'
                close='</Statement>'
            stack.append([arg,False,close])
            blocks.append(start)
    emit(body[pos:])
    assert not stack
    return '\n\n'.join(blocks)


def link(m):
    url,anchor,num=labels[m[1]]
    return f'<a href="{url}#{anchor}">{num}</a>'

figure=0
chapters=[]
labels={}
posts=[]
def sources():
    if real_analysis:
        source=(here/'main.tex').read_text(encoding='utf8').split(r'\end{document}')[0]
        source=re.sub(r'(?<!\\)%.*','',source)
        source=re.sub(r'\\hrulefill(?:\\\\)?|\\(?:begin|end){center}|\\vspace{[^}]*}','',source)
        source=re.sub(r'\\textcircled{(\d+)}',lambda m:chr(9311+int(m[1])),source)
        source=re.sub(r'\\scshape{([^{}]+)}',r'\1',source)
        for n,block in enumerate(source.split(r'\section{')[1:],1):
            heading,body=block.split('}',1)
            parts=re.split(r'\\subsection{(.*?)}\s*$',body,flags=re.M)
            if len(parts)==1:
                # The fourth bibliography item in the source has no text.
                parts=['',heading,re.sub(r'\\textbf{4\.}\s*$','',body)]
            for k in range(1,len(parts),2):
                for tex,label in [(r'$\sigma$','σ'),(r'$\mathbb{R}$','ℝ'),(r'$\mathcal{L}^p$','ℒᵖ'),
                                  (r'$\mathfrak{B}_{\mathbb{R}}$','𝔅ℝ'),(r'$\mathcal{M}$','ℳ'),('$0$','0'),(r'\&','&')]:
                    parts[k]=parts[k].replace(tex,label)
            yield ('closing' if n>4 else f'chapter-{n}'),heading,parts
    elif complex_analysis:
        for path in sorted(here.glob('section*.tex')):
            source=re.sub(r'(?<!\\)%.*','',path.read_text(encoding='utf8'))
            heading=re.search(r'\\section{([^}]+)}',source)
            source=source[heading.end():]
            source=source.replace(r'Topological structures of $\mathbb{C}$','Topological structures of ℂ')
            yield path.stem,heading[1],re.split(r'\\subsection{([^}]+)}',source)
    elif honors:
        for n in range(1,6):
            source=re.sub(r'(?<!\\)%.*','',(here/f'C{n}.tex').read_text(encoding='utf8'))
            title=re.search(r'\\section{([^}]+)}',source)
            parts=re.split(r'\\subsection{([^}]+)}',source[title.end():])
            if len(parts)==1:parts=['',title[1],parts[0]]
            parts[1::2]=[t.replace('$','') for t in parts[1::2]]
            yield f'chapter-{n}',title[1],parts
    elif ode:
        source=re.sub(r'(?<!\\)%.*','',(here/'main.tex').read_text(encoding='utf8'))
        source=source.split(r'\begin{document}')[1].split(r'\end{document}')[0]
        source=source.replace(r'\hrulefill\\','').replace(r'\newpage','')
        source=re.sub(r'\\begin{proof}\s*\\end{proof}','',source)
        for n,block in enumerate(source.split(r'\section{')[1:],1):
            heading,body=block.split('}',1)
            heading=heading.strip().replace(r'\&','and')
            yield f'chapter-{n}',heading,re.split(r'\\subsection{([^}]+)}',body)
    elif regression:
        for key in ('c1','c2','c3','c4','c5'):
            source=re.sub(r'(?<!\\)%.*','',(here/(key+'.tex')).read_text(encoding='utf8'))
            title=re.search(r'\\section{([^}]+)}',source)
            heading=title[1].replace(r'\&','and')
            source=source[title.end():].replace(r'\begin{center}','').replace(r'\end{center}','')
            source=re.sub(r'\\begin{proof}\s*\\end{proof}','',source)
            source=re.sub(r'\\text{\\textcolor{(\w+)}{\$1\$}}',r'\\textcolor{\1}{1}',source)
            source=source.replace(r'\textsc{',r'\textbf{').replace(r'\textcolor{Cyan}{',r'\textit{')
            source=source.replace("``","“")
            parts=re.split(r'\\subsection{([^}]+)}',source)
            if len(parts)==1:parts=['',heading,source]
            parts[1::2]=[t.replace('$','') for t in parts[1::2]]
            yield key,heading,parts
    elif functional:
        source=re.sub(r'(?<!\\)%.*','',(here/'main.tex').read_text(encoding='utf8'))
        source=source.split(r'\end{document}')[0]
        source=re.sub(r'\\begin{proof}\s*\\end{proof}','',source)
        source=source.replace(r'\hrulefill\\','').replace(r'\newpage','')
        source=source.replace(r'\begin{center}','').replace(r'\end{center}','')
        for n,block in enumerate(source.split(r'\chapter{')[1:],1):
            heading,body=block.split('}',1)
            yield f'chapter-{n}',heading,re.split(r'\\section{([^}]+)}',body)
    else:
        for key in 'c1 c2 c3 heat laplace boundary fourier'.split():
            source=re.sub(r'(?<!\\)%.*','',(here/(key+'.tex')).read_text(encoding='utf8'))
            heading=re.search(r'\\section{([^}]+)}',source)[1]
            yield key,heading,re.split(r'\\subsection{([^}]+)}',re.sub(r'\\section{[^}]+}','',source))

counts=Counter()
for chapter,(key,heading,parts) in enumerate(sources(),1):
    intro,*parts=parts
    if not parts and not intro.strip():
        chapters.append(dict(slug=key,title=f'Chapter {chapter} · {heading}',sections=[]))
        continue
    parts[1]=intro+'\n'+parts[1]
    pages=[dict(title=f'{chapter}.{i} {t}',href=f'/posts/{series}-{chapter}-{i:02}/') for i,t in enumerate(parts[::2],1)]
    if real_analysis and chapter>4:
        pages[0]['title']=heading
    chapters.append(dict(slug=key,title="Further reading" if real_analysis and chapter>4 else f'Chapter {chapter} · {heading}',sections=pages))
    if honors and chapter==1:
        # The combined t/F heading has no text. Preserve the two original section numbers.
        chapters[-1]['sections']=[p for p in pages if p['title']!='1.2 t Distribution and F distribution' or parts[3].strip()]
    if not functional:counts=Counter()
    for i,body in enumerate(parts[1::2],1):
        if not body.strip():
            pages[i-1]['href']=''
            continue
        posts.append((pages[i-1],heading,key,i,len(pages),convert(i,body)))

for j,(page,heading,key,i,total,body) in enumerate(posts):
    nav=' '.join(k+'={'+json.dumps(posts[n][0],ensure_ascii=False)+'}' for k,n in [('previous',j-1),('next',j+1)] if 0<=n<len(posts))
    title=json.dumps(page['title'].replace('Corresponding to Different','for Different'),ensure_ascii=False)
    if complex_analysis:
        title=title.replace("An application to Cauchy's theorem: The Fourier transform", "Cauchy's theorem and the Fourier transform")
    if honors:
        title=title.replace('Two More Methods for UMVUE: ', 'UMVUE: ')
    text=f"""---
title: {title}
description: "{course} · {heading}"
publishDate: "{date}"
lectureNote: true
slug: {page["href"].split("/")[-2]}
---

import Chapter from "../../../src/components/probability/Chapter.astro";
import Statement from "../../../src/components/probability/Statement.astro";
import Formula from "../../../src/components/probability/Formula.astro";

<Chapter home="/notes/{home}/#{key}" title="{heading}" slug="{series}" index="{i}" total="{total}" {nav}>
{body}
</Chapter>
"""
    if honors:
        text=text.replace('profile="math357"', 'profile="honors"')
    text=re.sub(r'§ref:([^§]+)§',link,text)
    assert '§' not in text
    (out/(page['href'].split('/')[-2]+'.mdx')).write_text(text,encoding='utf8',newline='\n')
if real_analysis:
    references=chapters.pop()
    chapters[-1]['sections'].extend(references['sections'])
(here/'chapters.json').write_text(json.dumps(chapters,indent=2,ensure_ascii=False),encoding='utf8')
print(len(posts),'posts',figure,'figures')
