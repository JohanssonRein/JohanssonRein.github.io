"""Optional prose audit. Requires beautifulsoup4."""
from bs4 import BeautifulSoup
from pathlib import Path
import re,difflib
base=Path(__file__).resolve().parent
def words(s):
    return re.findall(r'[^\W\d_]+',s)
for chapter in range(1,7):
    src=(base/f'section{chapter}.tex').read_text(encoding='utf8')
    sections=re.split(r'\\subsection\{[^}]+\}',src)[1:]
    sections[0]=src.split(r'\subsection{')[0].split(r'\colorlet{boldcolor}')[-1].split('\n',1)[-1]+sections[0]
    sections[0]=re.sub(r'\\section{\\textsc{[^}]+}}','',sections[0])
    if not sections[-1].strip():sections.pop()
    split=re.split(r'\\begin\{center\}.*?Exercises for Chapter \d+.*?\\end\{center\}',sections[-1],flags=re.S)
    sections[-1]=split[0]
    sections=list(enumerate(sections,1))
    if len(split)==2: sections.append(('exercises',split[1]))
    for i,s in sections:
        supplement={(1,5):'absLeb',(2,3):'DDlemma'}.get((chapter,i))
        if supplement:s+='\n'+(base/(supplement+'.tex')).read_text(encoding='utf8')
        s=re.sub(r'\\\(.*?\\\)',' ',s)
        slug=str(i).zfill(2)
        path=base.parents[1]/f'dist/posts/probability-{chapter}-{slug}/index.html'
        body=BeautifulSoup(path.read_text(encoding='utf8'),'html.parser').select_one('#chapter')
        for solution in body.select('.solution'): solution.decompose()
        for el in body.select('.series,nav,.inline-formula,.display-formula,.show-proof,.hide-proof,.unfinished'):
            el.decompose()
        for a in body.select('sup a[id^=fnref]'):
            a.replace_with(body.select_one(a['href']).extract())
        for ref in body.select('a[href*="#theorem-"]'):
            if re.fullmatch(r'\d+\.\d+A',ref.get_text()): ref.decompose()
        for title in body.select('.statement-title'):
            title.replace_with(title.get_text(' ').partition('|')[2])
        for cap in body.select('figcaption'):
            cap.replace_with(cap.get_text(' ').removeprefix('Figure'))
        s=re.sub(r'(?<!\\)%.*','',s)
        s=re.sub(r'\\\[.*?\\\]|\\begin\{align\*\}.*?\\end\{align\*\}|\$(?:\\text\{(?:[^{}]|\{[^{}]*\})*\}|[^$])*?\$',' ',s,flags=re.S)
        s=re.sub(r'\\romannumeral (\d)',lambda m: ('','i','ii','iii','iv')[int(m[1])],s)
        s=re.sub(r'\\(?:begin|end)\{[^}]+\}(?:\[breakable\]|\[H\])?|\\(?:label|eqref|ref|textcolor)\{[^}]+\}|\\includegraphics[^\n]+|\\item\[[^]]*\]|\\romannumeral \d',' ',s)
        left=words(re.sub(r'\\[a-zA-Z]+',' ',s))
        right=words(body.get_text(' '))
        if left!=right:
            for op,a,b,c,d in difflib.SequenceMatcher(None,left,right,autojunk=False).get_opcodes():
                if op!='equal': print(chapter,i,left[a:b][:10],right[c:d][:10])
            raise AssertionError(path)
        else: print(chapter,i,'matched',len(left))
