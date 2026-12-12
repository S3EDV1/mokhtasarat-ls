import pymupdf as f, io
from PIL import Image
import numpy as np
R=f.Rect
DPI=216; k=DPI/72

# The background contains the approved cover design and logo without text.
# Each entry gives the target ink rectangle, then text, font, size, color and direction.
COVER_TEXT = [((199.66666666666663, 53.666666666666664, 558.6666666666666, 74.0), 'المعهد العالي للحاسبات وإدارة الأعمال بالزرقا - دمياط', 'NotoKufiArabic-Bold.ttf', 14, 'ffffff', 'rtl'), ((327.6666666666667, 86.0, 392.3333333333333, 96.0), '(2026 / 2027)', 'NotoSansArabic-Regular.ttf', 10, 'dce6ff', 'ltr'), ((396.0, 84.33333333333333, 559.3333333333334, 98.33333333333333), 'الفرقة الثانية | الفصل الدراسي الأول', 'NotoSansArabic-Regular.ttf', 10, 'dce6ff', 'rtl'), ((411.3333333333333, 327.0, 559.3333333333334, 342.6666666666667), 'المراجعة النهائية الشاملة في:', 'NotoSansArabic-Medium.ttf', 12, 'dce6ff', 'rtl'), ((510.6666666666667, 360.3333333333333, 557.3333333333334, 372.6666666666667), 'LS211', 'NotoSansArabic-Bold.ttf', 16, 'ffffff', 'ltr'), ((173.33333333333334, 395.3333333333333, 555.6666666666666, 450.3333333333333), 'قواعد البيانات', 'NotoKufiArabic-Black.ttf', 50, 'ffffff', 'rtl'), ((453.0, 671.6666666666666, 559.6666666666666, 684.0), 'تشمل هذه المذكرة:', 'NotoSansArabic-Black.ttf', 12, '1b2535', 'rtl'), ((320.6666666666667, 698.0, 559.3333333333334, 714.0), 'شرح مبسط للمنهج بالكامل • أمثلة وتطبيقات عملية', 'NotoSansArabic-Regular.ttf', 11, '263144', 'rtl'), ((251.66666666666666, 769.6666666666666, 559.3333333333334, 782.6666666666666), 'شعبة / قسم: نظم المعلومات الإدارية | الفرقة: الثانية (الفصل الدراسي الأول)', 'NotoSansArabic-SemiBold.ttf', 10, '303945', 'rtl'), ((267.3333333333333, 793.3333333333334, 559.0, 809.6666666666666), 'إعداد وتنسيق: الطالب / ياسين عماد محمد رأفت', 'NotoKufiArabic-Bold.ttf', 12, '192434', 'rtl'), ((22.333333333333332, 751.3333333333334, 109.66666666666667, 773.6666666666666), 'LS211', 'NotoSansArabic-Black.ttf', 24, '204aca', 'ltr')]

def build(O,background,archive):
 pp=O.new_page(width=595,height=842)
 pp.insert_image(pp.rect,filename=str(background))
 for bounds,t,font,size,color,direction in COVER_TEXT:
  target=R(bounds)
  layer=f.open(); lp=layer.new_page(width=700,height=180)
  a,sc=lp.insert_htmlbox((10,40,690,150),f'<div dir="{direction}">{t}</div>',css=f'@font-face{{font-family:C;src:url({font})}} div{{font-family:C;color:#{color};font-size:{size}pt;text-align:center;margin:0;padding:0;line-height:1.15}}',archive=archive,scale_low=1)
  assert a>=0
  img=np.array(Image.open(io.BytesIO(lp.get_pixmap(dpi=DPI,alpha=True).tobytes('png'))))
  yy,xx=np.nonzero(img[:,:,3]>112); src=R(min(xx)/k,min(yy)/k,(max(xx)+1)/k,(max(yy)+1)/k)
  # A padded crop prevents clipping antialiased edges without changing the calibrated ink rect.
  ratx=target.width/src.width; raty=target.height/src.height; e=2
  dst=R(target.x0-e*ratx,target.y0-e*raty,target.x1+e*ratx,target.y1+e*raty)
  pp.show_pdf_page(dst,layer,0,clip=R(src.x0-e,src.y0-e,src.x1+e,src.y1+e),keep_proportion=False)
 return pp
