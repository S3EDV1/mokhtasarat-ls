from pathlib import Path
import pymupdf as fitz, json
from PIL import Image, ImageDraw

here = Path('out')
cover = fitz.open(here/'cover_clone.pdf')
toc   = fitz.open(here/'toc.pdf')
body  = fitz.open(here/'whole_body.pdf')
out = fitz.open()
out.insert_pdf(cover); out.insert_pdf(toc); out.insert_pdf(body)
print('pages', out.page_count, 'cover', cover.page_count, 'toc', toc.page_count, 'body', body.page_count)

# bookmarks
LEC = ['محاضرة ١','محاضرة ٢','محاضرة ٣','محاضرة ٤','محاضرة ٥','محاضرة ٦','محاضرة ٧','محاضرة ٨','محاضرة ٩','محاضرة ١٠']
lecpages = [3,8,12,17,24,30,35,38,43,49]
SEC = ['سكشن ١','سكشن ٢','سكشن ٣','سكشن ٤','سكشن ٥','سكشن ٦','سكشن ٧','سكشن ٨','سكشن ٩']
secpages = [53,53,53,54,55,55,55,56,56]
toclist = [[1,'الغلاف',1],[1,'فهرس المحتويات',2]]
toclist += [[1,l,p] for l,p in zip(LEC,lecpages)]
toclist += [[1,l,p] for l,p in zip(SEC,secpages)]
out.set_toc(toclist)
out.set_metadata({'title':'LS213 | محاسبة الشركات','subject':'المراجعة النهائية الشاملة'})

metrics = json.loads((here/'measurements.json').read_text())
assert len(metrics) == body.page_count, (len(metrics), body.page_count)
bad = [x for x in metrics if x['w'] > 20 or x['over'] > 0 or x['unsafe'] or x['orphan']]
assert not bad, bad

dst = Path('/downloads/LS213 - ملخص محاسبة الشركات.pdf')
out.save(dst, garbage=4, deflate=True)
rows = ['الصفحة,الفراغ المتبقي من عمود المحتوى (%)','1,غلاف (خارج القياس)','2,فهرس (خارج القياس)']
rows += [f"{x['p']},{x['w']}" for x in metrics]
Path('/downloads/LS213 - نسب الفراغ.csv').write_text('\ufeff'+'\n'.join(rows), encoding='utf-8')

for n in [2,3,53,54,55,56]:
    out[n-1].get_pixmap(dpi=140, alpha=False).save(f'/downloads/build/final-p{n}.png')

# contact sheets
for start in range(0, out.page_count, 20):
    cols, hh, ww = 5, 285, 201
    canv = Image.new('RGB', (cols*(ww+8)+8, 4*(hh+23)+8), '#cbd4e0'); draw = ImageDraw.Draw(canv)
    for j in range(min(20, out.page_count-start)):
        p = out[start+j].get_pixmap(matrix=fitz.Matrix(.33,.33), alpha=False)
        m = Image.frombytes('RGB',[p.width,p.height],p.samples); m.thumbnail((ww,hh))
        x = 8+(j%cols)*(ww+8); y = 8+(j//cols)*(hh+23); canv.paste(m,(x,y))
        draw.text((x,y+hh+2), str(start+j+1), fill='#25446f')
    canv.save(f'/downloads/build/final_check_{start+1:02}.png')
print('saved', dst, dst.stat().st_size, 'bytes')
print(*toclist, sep='\n')
