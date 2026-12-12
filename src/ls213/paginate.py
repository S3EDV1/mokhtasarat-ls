from pathlib import Path
import os, build, manifest, re, subprocess, math, json, shutil
from bs4 import BeautifulSoup
from functools import lru_cache
R=Path('out'); target=R/'paginate_probe.html'; source=R/'whole_body.html'
markup=source.read_text()
js=r'''<script>
let noFit=[...document.querySelectorAll('#fit')];
document.fonts.ready.then(()=>setTimeout(()=>{
  const data=noFit.map(f=>{f.style.rowGap='0';for(const e of f.querySelectorAll('*')){e.style.removeProperty('padding-block');e.style.removeProperty('row-gap')}})
  const hs=noFit.map(f=>[...f.children].map((x,i)=>{
    const b=x.getBoundingClientRect();const cs=getComputedStyle(x);return [+(b.height+parseFloat(cs.marginTop)+parseFloat(cs.marginBottom)).toFixed(2), x.className];
  }));let e=document.createElement('pre');e.id='data';e.textContent=JSON.stringify(hs);document.body.appendChild(e);
},500));
</script>'''
target.write_text(markup.replace('</body>',js+'</body>'))
cmd=['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--virtual-time-budget=12000','--dump-dom',target.resolve().as_uri()]
r=subprocess.run(cmd,capture_output=True,check=True); data=json.loads(re.search(r'<pre id="data">(.*?)</pre>',r.stdout.decode(),re.S).group(1))
shutil.rmtree('paginated',ignore_errors=True);Path('paginated').mkdir(); backup=build.BUILD
pagen=0;npg=0; C=1493
for filename,label in manifest.CHAPTERS:
 u=[]; total=0
 parts=(Path(os.environ.get('BODY_CH','ch'))/(filename+'.html')).read_text().strip().split('<!--PAGE-->')
 hold=[]
 for i,pg in enumerate(parts):
  soup=BeautifulSoup(pg,'html.parser'); blocks=soup.find_all(recursive=False)
  dd=data[pagen];pagen+=1
  if len(blocks)!=len(dd): raise ValueError((filename,i,len(blocks),len(dd)))
  for node,(hei,klass) in zip(blocks,dd):
   unit=(str(node),hei,klass, len(node.find_all(class_='r',recursive=False)) if 'rt' in klass.split() else 0)
   hold.append(unit)
   if not re.match(r'h[123](\s|$)',klass):
    u.append(hold);hold=[]
 if hold:
  print('last heading orphan',filename);u[-1]+=hold
 @lru_cache(None)
 def go(i):
  if i>=len(u):return (0,())
  b=[]; best=(1e30,())
  for j in range(i,len(u)):
   b+=u[j]; sh=sum(x[1] for x in b)+(len(b)-1)*10
   if sh>C-12:
    if j==i: print('too huge',filename,[(x[1],x[2]) for x in u[i]])
    break
   blank=(C-sh)/C; cost=1+2*(blank-.11)**2+20*max(0,blank-.24)**2
   if j<len(u)-1 and any(x[2].split()[0:1]==['h1'] for x in u[j+1]): cost-=.03
   if j<len(u)-1 and not any(re.match(r'h[123](\s|$)',x[2]) for x in u[j+1]): cost+=.06
   if j==len(u)-1 and blank>.34: cost+=.35
   future, cuts=go(j+1); cand=cost+future
   if cand<best[0]:best=(cand,(j+1,)+cuts)
  return best
 c,cuts=go(0)
 if not cuts:raise ValueError(filename)
 pgs=[];i=0
 for j in cuts:
  pgs.append('\n'.join(x[0] for a in u[i:j] for x in a));i=j
 npg+=len(pgs); print(filename,len(parts),'->',len(pgs))
 (Path('paginated')/(filename+'.html')).write_text('\n<!--PAGE-->\n'.join(pgs))
print('pages',npg)
