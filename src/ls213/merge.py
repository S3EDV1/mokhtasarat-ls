from pathlib import Path
import pymupdf as fitz,json
from PIL import Image,ImageOps,ImageDraw
import manifest
here=Path('out')
cover=fitz.open(here/'cover_clone.pdf'); d=fitz.open(here/'whole_body.pdf'); out=fitz.open();out.insert_pdf(cover);out.insert_pdf(d)
idx=2; toc=[[1,'الغلاف',1]]
for file,label in manifest.CHAPTERS:
 n=len((Path('paginated')/(file+'.html')).read_text().split('<!--PAGE-->')); toc.append([1,label,idx]); idx+=n
assert idx==out.page_count+1
out.set_toc(toc);out.set_metadata({'title':'LS213 | محاسبة الشركات','subject':'المراجعة النهائية الشاملة'});out.save('/downloads/LS213 - ملخص محاسبة الشركات.pdf',garbage=4,deflate=True)
metrics=json.loads((here/'measurements.json').read_text()); assert len(metrics)==out.page_count-1 and all(x['w']<=20 and x['over']<=0 and not x['unsafe'] and not x['orphan'] for x in metrics)
rows=['الصفحة,الفراغ المتبقي من عمود المحتوى (%)','1,غلاف (خارج القياس)']+[f"{x['p']},{x['w']}" for x in metrics]; Path('/downloads/LS213 - نسب الفراغ.csv').write_text('\ufeff'+'\n'.join(rows),encoding='utf-8')
for n in [1,4,49,80]:
 pn=out[n-1].get_pixmap(dpi=150,alpha=False);pn.save(f'/downloads/LS213-preview-{n}.png')
for start in range(0,out.page_count,20):
 cols, hh,ww=5,285,201; canv=Image.new('RGB',(cols*(ww+8)+8,4*(hh+23)+8),'#cbd4e0');draw=ImageDraw.Draw(canv)
 for j in range(min(20,out.page_count-start)):
  p=out[start+j].get_pixmap(matrix=fitz.Matrix(.33,.33),alpha=False); m=Image.frombytes('RGB',[p.width,p.height],p.samples); m.thumbnail((ww,hh)); x=8+(j%cols)*(ww+8); y=8+(j//cols)*(hh+23);canv.paste(m,(x,y)); draw.text((x,y+hh+2),str(start+j+1),fill='#25446f')
 canv.save(f'/downloads/build/check_{start+1:02}.png')
print('pages',out.page_count);print(*toc,sep='\n');print('pdf size',(Path('/downloads/LS213 - ملخص محاسبة الشركات.pdf')).stat().st_size)
