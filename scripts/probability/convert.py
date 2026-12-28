"""Regenerate Chapter 1 with Python 3.10+ from any directory."""
from pathlib import Path
from collections import Counter
import json, re, html

here = Path(__file__).resolve().parent
root = here.parents[1]
source = (here/'section1.tex').read_text(encoding='utf8')
parts = re.split(r'\\subsection\{([^}]+)\}', re.sub(r'(?<!\\)%.*','',source))
titles = [t.replace(r'$\sigma$', 'σ') for t in parts[1::2]]
pages = [dict(title=f'1.{i} {t}',href=f'/posts/probability-1-{i:02}/') for i,t in enumerate(titles,1)]
counts, labels, outputs = Counter(), {}, []
def number(kind):
    counts[kind]+=1
    return f'1.{counts[kind]}'

def roman(m):
    return ['','i','ii','iii','iv'][int(m[1])]

def convert(i,body):
    notes, tokens, blocks, stack = [], [], [], []
    def token(value):
        tokens.append(value)
        return f'§{len(tokens)-1}§'
    def math(m):
        tex = next(x for x in m.groups() if x is not None).strip()
        if m[2] is not None:
            tex = r'\begin{aligned}'+tex+r'\end{aligned}'
        tag = re.search(r'\\eqtag\{([^}]+)\}',tex)
        if tag:
            n=number('equation')
            labels[tag[1]]=(i,'eq-'+n,n)
            tex=tex.replace(tag[0],r'\tag{'+n+'}')
        display = ' display' if m[3] is None else ''
        value = '<Formula'+display+' tex={'+json.dumps(tex,ensure_ascii=False)+'} />'
        if tag:
            value=f'<span id="eq-{n}">{value}</span>'
        return token(value) if not display else '\n\n'+token(value)+'\n\n'
    body=re.sub(r'\\romannumeral\s*(\d)',roman,body)
    body=re.sub(r'\\\[(.*?)\\\]|\\begin\{align\*\}(.*?)\\end\{align\*\}|\$((?:\\text\{(?:[^{}]|\{[^{}]*\})*\}|[^$])*?)\$',math,body,flags=re.S)
    def note(m):
        notes.append(m[1])
        return f'§note{len(notes)}§'
    body=re.sub(r'\\footnote\{([^{}]*)\}',note,body)
    def inline(s):
        s=html.escape(s,quote=False).replace('~',' ').replace("''",'"').replace('\\\\','<br/>')
        s=re.sub(r'\\text(bf|it)\{([^{}]*)\}',lambda m: '<strong>'+m[2]+'</strong>' if m[1]=='bf' else '<em>'+m[2]+'</em>',s)
        s=re.sub(r'\\ref\{([^}]+)\}',r'§ref:\1§',s)
        s=re.sub(r'§note(\d+)§',r'<sup><a id="fnref-\1" href="#fn-\1">\1</a></sup>',s)
        if re.search(r'[\\{}$]',s): raise ValueError(s[:400])
        return re.sub(r'§(\d+)§',lambda m:tokens[int(m[1])],s)
    def emit(s):
        for p in re.split(r'\n\s*\n',s.strip()):
            if p.strip():
                p=inline(' '.join(p.split()))
                blocks.append(p if p.startswith(('<Formula display','<span id="eq-')) else '<p>'+p+'</p>')
    body=re.sub(r'\\begin\{center\}.*?\\end\{center\}',r'\\subsubsection{Exercises for Chapter 1}',body,flags=re.S)
    body=re.sub(r'\\paragraph.*?purple\}\{([^}]+)\}\}\}',r'\\minor{\1}',body)
    body=body.replace(r'\newpage','')
    pattern=r'\\begin\{figure\}.*?\\end\{figure\}|\\(?:begin|end|label|subsubsection|minor)\{[^}]*\}(?:\[[^\]]*\])?|\\item(?:\[[^\]]*\])?'
    pos=sub=0
    anchor,num="chapter",f'1.{i}'
    for m in re.finditer(pattern,body,re.S):
        emit(body[pos:m.start()])
        pos=m.end()
        cmd=m[0]
        if cmd.startswith(r'\begin{figure}'):
            counts['figure']+=1
            f=counts['figure']
            image,alt=('dn','Dyadic step functions d₁ and d₂') if 'simple function' in cmd else ('mon','Diagonal maxima of increasing simple functions')
            caption=inline(re.search(r'\\caption\{(.*?)\}',cmd)[1])
            blocks.append(f'<figure id="figure-{f}"><img src="/probability/{image}.jpg" alt="{alt}"/><figcaption>Figure {f}. {caption}</figcaption></figure>')
            continue
        op,arg,opt=re.fullmatch(r'\\(\w+)(?:\{(.*?)\})?(?:\[(.*)\])?',cmd).groups()
        if op=='label':
            if arg in labels: raise ValueError(arg)
            labels[arg]=(i,anchor,num)
        elif op=='subsubsection':
            sub+=1
            num=f'1.{i}.{sub}'
            anchor='sec-'+num
            prefix='' if arg.startswith('Exercises') else num+' '
            blocks.append(f'<h2 id="{anchor}">{prefix}{inline(arg)}</h2>')
        elif op=='minor':
            blocks.append('<h3>'+inline(arg)+'</h3>')
        elif op=='item':
            if stack[-1][1]: blocks.append('</li>')
            stack[-1][1]=True
            blocks.append(f'<li class="marked" data-mark="{opt}">' if opt else '<li>')
        elif op=='end':
            kind,item,close=stack.pop()
            assert kind==arg
            blocks.append(('</li>\n' if item else '')+close)
        else:
            if arg in ('itemize','enumerate','tcolorbox'):
                element=dict(itemize='ul',enumerate='ol',tcolorbox='aside')[arg]
                start,close=f'<{element}>',f'</{element}>'
            elif arg=='proof':
                suffix=' · '+inline(opt) if opt else ''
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
    for j,n in enumerate(notes,1):
        blocks.append(f'<aside id="fn-{j}"><a href="#fnref-{j}">{j} ↩</a> {inline(n)}</aside>')
    return '\n\n'.join(blocks)

for i,body in enumerate(parts[2::2],1):
    outputs.append(convert(i,body))
def link(m):
    i,anchor,n=labels[m[1]]
    return '<a href="'+pages[i-1]['href']+'#'+anchor+'">'+n+'</a>'

files={}
for i,(page,body) in enumerate(zip(pages,outputs)):
    body=re.sub(r'§ref:([^§]+)§',link,body)
    assert '§' not in body
    nav=' '.join(name+'={'+json.dumps(pages[j],ensure_ascii=False)+'}' for name,j in [('previous',i-1),('next',i+1)] if 0<=j<len(pages))
    files[root/'content/posts'/(page['href'].split('/')[-2]+'.mdx')]=f"""---
title: "{page['title']}"
description: "Probability Theory I · Basics of Measure Theory · {page['title']}"
publishDate: "2026-12-27T12:00:00-08:00"
tags: ["Probability Theory"]
---

import Chapter from "../../src/components/probability/Chapter.astro";
import Statement from "../../src/components/probability/Statement.astro";
import Formula from "../../src/components/probability/Formula.astro";

<Chapter index="{i+1}" {nav}>
{body}
</Chapter>
"""
index=root/'content/notes/probability2.md'
intro=index.read_text(encoding='utf8')
marker='<!-- probability-1 -->'
toc='\n'.join("- [{title}]({href})".format(**p) for p in pages)
section=marker+'\n<a id="measure-theory"></a>\n## Chapter 1 · Basics of Measure Theory\n\n'+toc+'\n'+marker
files[index]=re.sub(marker+'.*?'+marker,section,intro,flags=re.S) if marker in intro else intro.rstrip()+'\n\n'+section+'\n'
for path,value in files.items():
    path.write_text(value,encoding='utf8',newline='\n')
print(counts)



