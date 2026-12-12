from PIL import Image,ImageDraw,ImageFont
import fitz
from pathlib import Path
ref=Image.open(str(Path(__file__).resolve().parent/'cover_reference.png')).convert('RGB')
im=ref.copy()
BG=ref.getpixel((1100,1590)); WHITE=(255,255,255)
D=ImageDraw.Draw(im)
# Reuse the reference artwork and unchanged text directly, including its academic year ordering.
D.rectangle((693,1620,2341,1904),fill=BG)
D.rectangle((2294,1493,2330,1558),fill=BG)
D.rectangle((399,3123,466,3230),fill=WHITE)
fonts=Path(__file__).resolve().parent/'fonts'
def mask(text,font,size):
 m=Image.new('L',(2700,520)); f=ImageFont.truetype(str(fonts/font),size); ImageDraw.Draw(m).text((60,20),text,font=f,fill=255,direction='rtl' if any(ord(c)>800 for c in text) else 'ltr'); return m.crop(m.getbbox())
def place(m,box,color):
 x1,y1,x2,y2=box; m=m.resize((x2-x1,y2-y1),Image.Resampling.LANCZOS);im.paste(color,(x1,y1,x2,y2),m)
# Center the title ink box exactly inside the blue panel, preserving its
# existing typeface, scale, white color, and vertical baseline.
panel=(693,1620,2341,1904)
title_width,title_height=1592,228
panel_cx=(panel[0]+panel[2])/2
title_x1=round(panel_cx-title_width/2)
title_x2=title_x1+title_width
title_y1=1647
title_y2=title_y1+title_height
m=mask('محاسبة الشركات','NotoKufiArabic-Black.ttf',225)
place(m,(title_x1,title_y1,title_x2,title_y2),WHITE)
place(mask('3','NotoSans-Bold.ttf',80),(2297,1501,2330,1552),WHITE)
place(mask('3','NotoSans-ExtraBold.ttf',140),(401,3131,468,3224),(29,78,215))
place(mask('محاسبة الشركات','NotoSansArabic-SemiBold.ttf',49),(129,3250,425,3290),(44,51,66))
im.save('cover_ls213.png',optimize=True)
p=fitz.open(); page=p.new_page(width=595,height=842); page.insert_image(fitz.Rect(0,0.1814575,595,841.8185425),filename='cover_ls213.png');Path('out').mkdir(exist_ok=True); p.save('out/cover_clone.pdf', deflate=True);p.close()
w=950;h=round(3508*w/2480); out=Image.new('RGB',(w*2+20,h),'#ffffff');out.paste(ref.resize((w,h),Image.Resampling.LANCZOS),(0,0));out.paste(im.resize((w,h),Image.Resampling.LANCZOS),(w+20,0));out.save('cover_comparison_enlarged.png',optimize=True)
