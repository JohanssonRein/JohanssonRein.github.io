"""Regenerate Chapters 1–6 with Python 3.10+ from any directory."""
from pathlib import Path
from collections import Counter
import json, re, html, sys

here = Path(__file__).resolve().parent
root = here.parents[1]
stat560='--stat560' in sys.argv
series='stat560' if stat560 else 'probability'
out=root/'content/posts'/('stat560' if stat560 else 'stat547')
out.mkdir(exist_ok=True)
if stat560:
    here=root/'scripts/stat560'

def number(kind):
    counts[kind]+=1
    return f'{chapter}.{counts[kind]}'

def roman(m):
    return ['','i','ii','iii','iv'][int(m[1])]

def insert_solutions(body, chapter):
    path=here/f'solutions{chapter}.tex'
    text=re.sub(r'(?<!\\)%.*','',path.read_text(encoding='utf8')) if path.exists() else ''
    pattern=r'\\begin\{solution\}\[(\d+)\](.*?)\\end\{solution\}'
    if re.sub(pattern,'',text,flags=re.S).strip():
        raise ValueError(f'Incomplete solution block in {path}')
    answers={}
    for key,value in re.findall(pattern,text,re.S):
        if int(key) in answers or not value.strip() or 'Write your solution here.' in value:
            raise ValueError(f'Check solution {key} in {path}')
        answers[int(key)]=value.strip()
    depth=number=0
    ends=[]
    for m in re.finditer(r'\\(?:begin|end)\{(?:enumerate|itemize)\}|\\item\b',body):
        if m[0].startswith(r'\begin'):
            depth+=1
            continue
        if depth==1:
            if number: ends.append((number,m.start()))
            if m[0]==r'\item': number+=1
        if m[0].startswith(r'\end'): depth-=1
    if answers.keys()-set(range(1,number+1)):
        raise ValueError(f'Unknown exercise in {path}')
    for j,pos in reversed(ends):
        if j in answers:
            body=body[:pos]+'\n\\begin{solution}\n'+answers[j]+'\n\\end{solution}\n'+body[pos:]
    return body

def convert(i,body):
    unfinished = bool(re.search(r'&\\leq\s*\\end\{align\*\}\s*\\end\{proof\}\s*$',body))
    notes, tokens, blocks, stack = [], [], [], []
    def token(value):
        tokens.append(value)
        return f'§{len(tokens)-1}§'
    def math(m):
        tex = next(x for x in m.groups() if x is not None).strip()
        tex=tex.replace(r'=\footnote{by Markov property}',r'\overset{\text{by Markov property}}{=}')
        if r'\ref{lem:5.4}' in tex:
            anchor,num='§lemmaAnchor§','§lemmaNumber§'
            tex=tex.replace(r'\text{By Lemma~\ref{lem:5.4}}',rf'\text{{By }}\href{{#{anchor}}}{{\text{{Lemma {num}}}}}')
        if m[2] is not None:
            tex = r'\begin{aligned}'+tex+r'\end{aligned}'
        tag = re.search(r'\\eqtag\{([^}]+)\}',tex)
        if tag:
            n=number('equation')
            labels[tag[1]]=(pages[i-1]['href'],'eq-'+n,n)
            tex=tex.replace(tag[0],r'\tag{'+n+'}')
        def eqref(ref):
            href,anchor,num=labels[ref[1]]
            assert href==pages[i-1]['href']
            return rf'\href{{#{anchor}}}{{({num})}}'
        tex=re.sub(r'\\eqref\{([^}]+)\}',eqref,tex)
        display = ' display' if m[3] is None else ''
        value = '<Formula'+display+' tex={'+json.dumps(tex,ensure_ascii=False)+'} />'
        if tag:
            value=f'<span id="eq-{n}">{value}</span>'
        return token(value) if not display else '\n\n'+token(value)+'\n\n'
    if stat560:
        body=body.replace('``', '“').replace("''", '”')
        body=body.replace(r'\begin{center}','').replace(r'\end{center}','')
        body=body.replace(r'\textsc{',r'\textbf{').replace(r'\subsubsection*',r'\minor')
        # Place display-equation footnotes immediately after the equation.
        def move_note(m):
            text=m[0]
            foot=re.search(r'\\footnote{((?:[^{}]|{[^{}]*})*)}',text)
            if not foot:return text
            return text.replace(foot[0],'')+'\n\n'+foot[0]
        body=re.sub(r'\\\[.*?\\\]|\\begin{align\*}.*?\\end{align\*}',move_note,body,flags=re.S)
        body=re.sub(r'\\(?:super)?cite{([^}]+)}',lambda m:token(citation(m[1])),body)
    body=re.sub(r'\\item\[([^\]]+)\]',lambda m:m[0].replace(r'\implies','⇒').replace(r'\Longleftrightarrow','⇔').replace('$',''),body)
    body=body.replace(r'\textsc{Hint}',r'\textbf{Hint}')
    body=re.sub(r'\\\((.*?)\\\)',r'$\1$',body)
    body=re.sub(r'\\romannumeral\s*(\d)',roman,body)
    body=re.sub(r'\\\[(.*?)\\\]|\\begin\{align\*\}(.*?)\\end\{align\*\}|\$((?:\\text\{(?:[^{}]|\{[^{}]*\})*\}|[^$])*?)\$',math,body,flags=re.S)
    def note(m):
        notes.append(m[1])
        return f'§note{len(notes)}§'
    body=re.sub(r'\\footnote\{((?:[^{}]|\{[^{}]*\})*)\}',note,body)
    def inline(s):
        s=re.sub(r'\\text\{([^{}]*)\}',r'\1',s)
        s=html.escape(s.replace(r"\&","&"),quote=False).replace('~',' ').replace("''",'"').replace('\\\\','<br/>')
        s=re.sub(r'\\text(bf|it)\{([^{}]*)\}',lambda m: '<strong>'+m[2]+'</strong>' if m[1]=='bf' else '<em>'+m[2]+'</em>',s)
        s=re.sub(r'\\eqref\{([^}]+)\}',r'(§ref:\1§)',s)
        s=re.sub(r'\\ref\{([^}]+)\}',r'§ref:\1§',s)
        s=re.sub(r'§note(\d+)§',r'<sup><a id="fnref-\1" href="#fn-\1">\1</a></sup>',s)
        if stat560:s=re.sub(r'{(§\d+§)}',r'\1',s)
        s=s.replace('{conditional probability}','conditional probability')
        if re.search(r'[\\{}$]',s): raise ValueError(s[:400])
        return re.sub(r'§(\d+)§',lambda m:tokens[int(m[1])],s)
    def emit(s):
        for p in re.split(r'\n\s*\n',s.strip()):
            if p.strip():
                p=inline(' '.join(p.split()))
                blocks.append(p if p.startswith(('<Formula display','<span id="eq-')) else '<p>'+p+'</p>')
    body=re.sub(r'\\begin\{center\}.*?\\end\{center\}',rf'\\subsubsection{{Exercises for Chapter {chapter}}}',body,flags=re.S)
    body=re.sub(r'\\paragraph.*?purple\}\{([^}]+)\}\}\}',r'\\minor{\1}',body)
    body=body.replace(r'\newpage','')
    pattern=r'\\begin\{figure\}.*?\\end\{figure\}|\\(?:begin|end|label|subsubsection|minor)\{[^}]*\}(?:\[[^\]]*\])?|\\item(?:\[[^\]]*\])?'
    pos=sub=0
    anchor,num="chapter",f'{chapter}.{i}'
    for m in re.finditer(pattern,body,re.S):
        emit(body[pos:m.start()])
        pos=m.end()
        cmd=m[0]
        if cmd.startswith(r'\begin{figure}'):
            caption_match=re.search(r'\\caption\{(.*?)\}',cmd)
            if caption_match: counts['figure']+=1
            f=counts['figure']
            image,alt=('dn','Dyadic step functions d₁ and d₂') if 'simple function' in cmd else ('mon','Diagonal maxima of increasing simple functions')
            file=image+'.jpg'
            if 'markov.png' in cmd:
                file,alt='markov.png','Threshold t and the lower bound for X on the event X ≥ t'
            if stat560:
                file=re.search(r'figure/([^}]+)',cmd)[1].replace(' ','%20')
                alt={'convergence.png':'Relations between modes of convergence','KDE.png':'Kernel density estimates at different bandwidths','stateplot%20(1).png':'Transitions between health states'}[file]
            elif chapter>=4:
                file=re.search(r'figures/([^}]+)',cmd)[1]
                alt={'conditioning.png':'Conditional expectation on a partition','stopping_time_ex.png':'Stopping time example','upcrossing.png':'Upcrossings of an interval','2StateMC.png':'Transition diagram of a two-state Markov chain','com_classes.png':'Communicating classes of a Markov chain'}[file]
            anchor=f'figure-{f}' if caption_match else 'figure-'+Path(file).stem
            label=re.search(r'\\label\{([^}]+)\}',cmd)
            if label and label[1]!='fig:placeholder':
                labels[label[1]]=(pages[i-1]['href'],anchor,str(f))
            caption=f'<figcaption>Figure {f}. {inline(caption_match[1])}</figcaption>' if caption_match else ''
            blocks.append(f'<figure id="{anchor}"><img src="/{series}/{file}" alt="{alt}"/>{caption}</figure>')
            continue
        op,arg,opt=re.fullmatch(r'\\(\w+)(?:\{(.*?)\})?(?:\[(.*)\])?',cmd,re.S).groups()
        if op=='label':
            if arg in labels: raise ValueError(arg)
            labels[arg]=(pages[i-1]['href'],anchor,num)
        elif op=='subsubsection':
            sub+=1
            num=f'{chapter}.{i}.{sub}'
            anchor='sec-'+num
            prefix='' if arg.startswith('Exercises') else num+' '
            blocks.append(f'<h2 id="{anchor}">{prefix}{inline(arg)}</h2>')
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
                start=('<details class="proof solution">\n<summary class="proof-title">'
                       '<span class="show-proof">See the solution</span>'
                       '<span class="hide-proof">Hide the solution</span></summary>')
                close='</details>'
            elif arg=='proof':
                suffix=' · '+inline(opt) if opt else ''
                if chapter==3 and opt=='Proof of 1' and unfinished:
                    suffix+=' <span class="unfinished">(incomplete)</span>'
                start=('<details class="proof">\n<summary class="proof-title">'
                       '<span class="show-proof">See the proof</span>'
                       '<span class="hide-proof">Hide the proof</span>'+suffix+'</summary>')
                close='</details>'
            else:
                assert arg in 'definition theorem proposition lemma corollary example'.split()
                num=number(arg)
                if opt and 'Vitali convergence theorem' in opt:
                    labels['thm:VC']=(pages[i-1]['href'],arg+'-'+num,num)
                if opt and "Kolmogorov's inequality" in opt:
                    labels['lem:3.3']=(pages[i-1]['href'],arg+'-'+num,num)
                anchor=arg+'-'+num
                title=arg.title()+' '+num+(' | '+inline(opt) if opt else '')
                start=f'<Statement kind="{arg}" id="{anchor}">\n<span slot="title">{title}</span>'
                close='</Statement>'
            stack.append([arg,False,close])
            blocks.append(start)
    emit(body[pos:])
    assert not stack
    for j,n in enumerate(notes,1):
        blocks.append(f'<aside id="fn-{j}"><a href="#fnref-{j}">{j} ↩</a> {" ".join(inline(n).splitlines())}</aside>')
    return '\n\n'.join(blocks)

def link(m):
    href,anchor,n=labels[m[1]]
    return '<a href="'+href+'#'+anchor+'">'+n+'</a>'

chapters=[]
labels,files,figures={},{},0
catalogue=[(1,'Basics of Measure Theory','measure-theory'),(2,'Probability Spaces','probability-spaces'),(3,'Law of Large Numbers','law-of-large-numbers'),
                           (4,'Weak Convergence','weak-convergence'),
                           (5,'Conditioning and Martingales','martingales'),
                           (6,'Markov Chains','markov-chains')]
if stat560:
    catalogue=[]
    for path in sorted(here.glob('section*.tex')):
        source=path.read_text(encoding='utf8')
        if not source.strip():continue
        heading=re.search(r'\\section{([^}]+)}',source)[1]
        catalogue.append((len(catalogue)+1,heading,path.stem))
    refs={}
    for key,entry in re.findall(r'@book{([^,]+),(.*?)\n}',(here/'references.bib').read_text(encoding='utf8'),re.S):
        fields=dict(re.findall(r'(\w+)\s*=\s*{([^}]*)}',entry))
        refs[key]='. '.join(fields[k] for k in ('author','title','institution','press','year') if fields.get(k))+'.'
    def citation(key):
        label=str(list(refs).index(key)+1) if key in refs else key
        return f'<a href="/posts/stat560-references/#{key}">[{label}]</a>'
for chapter,title,slug in catalogue:
    path=here/(slug+'.tex') if stat560 else here/f'section{chapter}.tex'
    source = path.read_text(encoding='utf8')
    parts = re.split(r'\\subsection\{([^}]+)\}', re.sub(r'(?<!\\)%.*','',source))
    # Keep the chapter introduction with the first subsection.
    parts[2]=parts[0].split(r'\colorlet{boldcolor}')[-1].split('\n',1)[-1]+parts[2]
    parts[2]=re.sub(r'\\section{\\textsc{[^}]+}}','',parts[2])
    if not stat560 and chapter==3:
        source_label='prop:4.6'
        # The reference to almost sure convergence for monotone sequences is stale.
        labels.setdefault(source_label,labels['prop:2.21'])
    titles = [t.replace(r'$\sigma$', 'σ').replace('$L^p$', 'Lᵖ').replace('$L^2$', 'L²') for t in parts[1::2]]
    pages = [dict(title=f'{chapter}.{i} {t}',href=f'/posts/{series}-{chapter}-{i:02}/') for i,t in enumerate(titles,1)]
    split=re.split(r'\\begin\{center\}\s*\{\\Large\{\\textbf\{\\textsc\{Exercises for Chapter \d+\}\}\}\}\s*\\end\{center\}',parts[-1],maxsplit=1)
    if len(split)==2:
        parts[-1]=split[0]
        parts.extend(['Exercises',insert_solutions(split[1],chapter)])
        pages.append(dict(title=f'Exercises for Chapter {chapter}',href=f'/posts/{series}-{chapter}-exercises/'))
    counts, outputs = Counter(figure=figures), []
    pending=[]
    if not parts[-1].strip():
        pending.append(dict(title=pages.pop()['title'],href=''))
        parts=parts[:-2]
    for i,body in enumerate(parts[2::2],1):
        result=convert(i,body)
        # Newer desktop notes include two results absent from the published chapters.
        # Lettered additions keep all existing theorem numbers stable.
        extra={(1,5):'absLeb',(2,3):'DDlemma'}.get((chapter,i))
        if extra and not stat560:
            supplement=(here/(extra+'.tex')).read_text(encoding='utf8')
            before=counts.copy()
            next_number=f'{chapter}.{counts["theorem"]+1}'
            addition=convert(i,supplement)
            counts=before
            num=f'{chapter}.{i}A'
            labels['thm:'+extra]=(pages[i-1]['href'],'theorem-'+num,num)
            result+='\n\n'+addition.replace('theorem-'+next_number,'theorem-'+num).replace('Theorem '+next_number,'Theorem '+num)
        outputs.append(result)
    for i,(page,body) in enumerate(zip(pages,outputs)):
        if '§lemmaAnchor§' in body:
            href,anchor,num=labels['lem:5.4']
            assert href==page['href']
            body=body.replace('§lemmaAnchor§',anchor).replace('§lemmaNumber§',num)
        body=re.sub(r'§ref:([^§]+)§',link,body)
        assert '§' not in body,(page,body[body.index('§')-60:body.index('§')+60])
        nav=' '.join(name+'={'+json.dumps(pages[j],ensure_ascii=False)+'}' for name,j in [('previous',i-1),('next',i+1)] if 0<=j<len(pages))
        home=f'home="/notes/statstheory/#{slug}" ' if stat560 else ''
        files[out/(page['href'].split('/')[-2]+'.mdx')]=f"""---
title: "{page['title']}"
description: "{'STAT 560' if stat560 else 'Probability Theory I'} · {title} · {page['title']}"
publishDate: "{'2026-11-28T10:00:00-08:00' if stat560 else '2026-12-27T12:00:00-08:00'}"
lectureNote: true
slug: {page["href"].split("/")[-2]}
---

import Chapter from "../../../src/components/probability/Chapter.astro";
import Statement from "../../../src/components/probability/Statement.astro";
import Formula from "../../../src/components/probability/Formula.astro";

<Chapter {home}title="{title}" slug="{slug}" total="{len(titles)}" index="{i+1 if i<len(titles) else 'Exercises'}" {nav}>
{body}
</Chapter>
"""
    chapters.append(dict(slug=slug, title=f"Chapter {chapter} · {title}", sections=pages+pending))
    figures=counts["figure"]
    print(chapter,counts)
if stat560:
    bibliography='/posts/stat560-references/'
    chapters.append(dict(slug='bibliography',title='References',sections=[dict(title='Bibliography',href=bibliography)]))
    entries='\n'.join(f'<p id="{key}">[{j}] {html.escape(text)}</p>' for j,(key,text) in enumerate(refs.items(),1))
    missing=sorted(set(re.findall(r'/posts/stat560-references/#([\w-]+)', '\n'.join(files.values())))-refs.keys())
    entries+='\n'+'\n'.join(f'<p id="{key}">[{key}] Citation details missing from the source bibliography.</p>' for key in missing)
    files[out/'stat560-references.mdx']=f"""---
title: "STAT 560 Bibliography"
description: "References for Statistical Inference"
publishDate: "2026-11-28T10:00:00-08:00"
lectureNote: true
slug: stat560-references
---

[Back to Statistical Inference](/notes/statstheory/)

{entries}
"""
files[here/'chapters.json' if stat560 else root/"src/components/probability/chapters.json"]=json.dumps(chapters,ensure_ascii=False,indent=2)+"\n"
for path,value in files.items():
    path.write_text(value,encoding='utf8',newline='\n')
