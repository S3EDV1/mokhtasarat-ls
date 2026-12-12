import pymupdf as f
from pathlib import Path
from bs4 import BeautifulSoup
import re, manifest, build
p=f.open('/downloads/محاسبة الشركات (6)'); nav=p.get_toc()[1:]
assert len(nav)==len(manifest.CHAPTERS)
boxes=[]
for (file,label),(_,entry,n) in zip(manifest.CHAPTERS,nav):
 h=BeautifulSoup(Path(f'ch/{file}.html').read_text(),'html.parser').select_one('.h1 .bar span'); title=re.sub(r'^.*?:\s*','',h.get_text(' ',strip=True),count=1); title=re.sub(' *\\([^()]*[A-Za-z][^()]*\\)','',title)
 boxes.append((label,title,n+1))
def group(h,a):
 return f'<div class="h2"><div class="bar"><span>{h}</span></div><div class="l"></div></div><div class="rt c3"><div class="r head"><div class="k"><i></i>البند</div><div class="v" style="grid-template-columns:1fr 56px"><span>الموضوع</span><span>الصفحة</span></div></div>'+''.join(f'<div class="r"><div class="k"><i></i>{k}</div><div class="v" style="grid-template-columns:1fr 56px"><span>{t}</span><span>{n}</span></div></div>' for k,t,n in a)+'</div>'
Path('ch/toc_draft.html').write_text('<div class="h1"><div class="bar"><span>فهرس المحتويات</span></div></div>'+group('المحاضرات',boxes[:10])+group('السكاشن',boxes[10:]))
pdf,_=build.build([('toc_draft','الفهرس')],'toc_draft',2)
page=f.open(pdf)[0];page.get_pixmap(dpi=140).save('/downloads/LS213-toc-draft.png');print(pdf)
