import argparse, json, os, re, html
from pathlib import Path
import pymupdf as f
ROOT=Path(__file__).resolve().parent
S=json.loads((ROOT/'spec/all.json').read_text(encoding='utf-8')); O=f.open(); R=f.Rect
A=f.Archive(os.environ.get('NOTO_FONT_DIR','/usr/share/fonts/truetype/noto')); ARB='NotoSansArabic-Regular.ttf'; BOLD='NotoSansArabic-Bold.ttf'; BLACK='NotoSansArabic-Black.ttf'; KUF='NotoKufiArabic-Black.ttf';
P=(1.0,1.0,1.0); N=(.060,.180,.420); Sand=(.95,.89,.83); foot=(.8667,.9098,.9882); blue=(.78,.83,.96); tan=(.947,.93,.89); ink='152842'; TABLE_HEAD=(.060,.180,.420); TABLE_BODY=(.961,.945,.918); TABLE_BORDER=(.863,.827,.753); CELL_PAD=5; GAP_MAIN_BEFORE=2; GAP_BODY=8; num=str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')
def rect(p,box,fill,stroke=None,width=.5):p.draw_rect(R(box),fill=fill,color=stroke,width=width)
def txt(p,box,t,size=8,align='right',font=ARB,c=ink,rtl=True,markup=False):
    if rtl: align={'left':'right','right':'left'}.get(align,align)
    rr=R(box); direction='rtl' if rtl else 'ltr'; t=t if markup else html.escape(t.translate(num));
    css=f'@font-face{{font-family:F;src:url({font})}} body,div{{font-family:F;direction:{direction};text-align:{align};font-size:{size}pt;color:#{c};margin:0;padding:0;line-height:1.24}}'
    if size < 7: raise ValueError(size)
    a,sc=p.insert_htmlbox(rr,f'<div dir="{direction}">{t}</div>',css=css,archive=A,scale_low=1)
    if a<0 or sc<.999: raise ValueError((box,t,size,a,sc))
    return rr.height-a

def frame(label,n,cold=False):
    n += 1  # page 2 is reserved for the shared TOC-C page
    p=O.new_page(width=595,height=842); rect(p,p.rect,P); rect(p,(589,52,595,816),(.235,.545,.839)); rect(p,(585,64,589,210),(.235,.545,.839)); rect(p,(0,0,595,52),(0.949,0.890,0.827)); rect(p,(0,816,595,842),(0.867,0.910,0.988))
    rect(p,(20,9,100,45),(0.059,0.180,0.420));txt(p,(20,12,100,29),'الملخص',9,'center',KUF,'ffffff');txt(p,(20,29,100,42),label,7,'center',KUF,'ffffff');txt(p,(330,13,575,34),'LS211 | قواعد البيانات (1)',8,'right',KUF,'0F2E6B')
    txt(p,(20,819,45,839),str(n).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩')),9,'center',KUF,'0F2E6B');txt(p,(52,819,245,839),label,7,'left',KUF,'0F2E6B')
    txt(p,(330,819,575,839),'LS211 | قواعد البيانات (1)',7.5,'right',KUF,'0F2E6B')
    return p

def head(p,y,t,main=False,cold=False):
    if main: y += GAP_MAIN_BEFORE
    x=37 if main else 49; edge=553; h=29 if main else 21
    if main:rect(p,(x,y,edge,y+h),blue if cold else Sand); rect(p,(x+8,y+2,edge,y+h-2),N)
    else:rect(p,(x,y,edge,y+h),N)
    txt(p,(x+14,y+2,edge-10,y+h-1),t,12 if main else 8,'right',KUF,'ffffff'); return y+h+GAP_BODY

def para(p,y,t,size=8,gap=GAP_BODY):
    used=txt(p,(46,y,551,y+66),re.sub(r'<br\s*/?>',' ',html.unescape(t)).strip(),size);return y+used+gap

def paras(p,y,texts,size=8,gap=GAP_BODY):
    for t in texts:y=para(p,y,t,size,gap)
    return y

def _callout(p,y,title,t,size,fill,accent):
    rect(p,(48,y,552,y+51),fill,accent,1.0)
    rect(p,(48,y,51,y+51),accent)
    txt(p,(57,y+2,545,y+18),title,7,'right',KUF,'0F2E6B')
    txt(p,(57,y+18,545,y+50),t,size)
    return y+60

def definition(p,y,t,size=7):
    return _callout(p,y,'تعريف',t,size,(.925,.953,.988),(.235,.545,.839))

def example(p,y,t,size=7):
    return _callout(p,y,'مثال',t,size,(.957,.965,.980),(.235,.545,.839))

def note(p,y,t,size=7):
    return _callout(p,y,'زي ما هي في السلايد',t,size,tan,(.235,.545,.839))

def formula(p,y,t,size=9):
    rect(p,(48,y,552,y+34),(.949,.965,.988),(.235,.545,.839),.8)
    txt(p,(58,y+4,542,y+30),t,size,'center',ARB,'0F2E6B',rtl=False)
    return y+42

def table(p,y,headings,rows,widths,heights=None,size=8):
    assert sum(widths)==504; height=[19]+([22]*len(rows) if heights is None else heights)
    for i,row in enumerate([headings]+rows):
        h=height[i];x=552
        for v,w in zip(row,widths):
            l=x-w; c='ffffff' if i==0 else ink; rect(p,(l+1,y,x-1,y+h-2),TABLE_HEAD if i==0 else (TABLE_BODY if i%2 else (.985,.978,.961)),TABLE_BORDER,.5)
            rtl=bool(re.search('[\u0600-\u06ff]',v));txt(p,(l+CELL_PAD,y+2,x-CELL_PAD,y+h-1),v,size,'center',BOLD if i==0 else ARB,c,rtl=rtl);x=l
        y+=h
    return y+8

def keys(n,k):return [S[str(n)][i] for i in k.split()]


def toc_page(page_map):
    """Insert the shared TOC-C card design as physical page 2."""
    p = O.new_page(pno=1, width=595, height=842)
    white = (1, 1, 1); navy = (0.106, 0.227, 0.420)
    pale = (0.969, 0.980, 1.0); border = (0.882, 0.914, 0.957)
    blue = (0.361, 0.478, 0.659); peach = (0.914, 0.725, 0.541)
    footc = (0.910, 0.937, 0.984)
    rect(p, (0, 0, 595, 842), white)
    txt(p, (30, 30, 320, 78), 'فهرس المحتويات', 25, 'right', KUF, '1B3A6B')
    p.draw_rect(R((365, 35, 565, 70)), radius=min(0.5, 8/min(R((365, 35, 565, 70)).width,R((365, 35, 565, 70)).height)), color=navy, fill=navy)
    txt(p, (375, 40, 555, 65), 'LS211 | قواعد البيانات', 9, 'center', KUF, 'ffffff')
    rows = [
        ('المحاضرات', [
            ('1', 'مقدمة عن قواعد البيانات', page_map['محاضرة 1']),
            ('3', 'أنواع المستخدمين ولغات تعريف المنظور', page_map['محاضرة 3']),
            ('4', 'هيكل نظام قاعدة البيانات والمنظور الثلاثي', page_map['محاضرة 4']),
            ('6', 'نظم البيانات العلائقية وأنواع العلاقات', page_map['محاضرة 6']),
            ('7', 'التطبيع', page_map['محاضرة 7']),
            ('8', 'الروابط والعلاقات', page_map['محاضرة 8']),
        ]),
        ('السكاشن', [
            ('1', 'التعريفات والكائنات', page_map['سكشن 1']),
            ('2', 'الاستعلامات', page_map['سكشن 2']),
            ('3', 'النماذج في Access', page_map['سكشن 3']),
            ('4', 'التقارير في Access', page_map['سكشن 4']),
            ('5', 'العلاقات بين الجداول', page_map['سكشن 5']),
        ]),
    ]
    y = 94
    for group_name, items in rows:
        p.draw_rect(R((34, y, 561, y + 26)), radius=min(0.5, 6/min(R((34, y, 561, y + 26)).width,R((34, y, 561, y + 26)).height)), color=navy, fill=navy)
        txt(p, (48, y + 3, 548, y + 23), group_name, 10, 'right', KUF, 'ffffff')
        y += 32
        for idx, (number, title, page_no) in enumerate(items):
            bottom = y + 51
            p.draw_rect(R((34, y, 561, bottom)), radius=min(0.5, 7/min(R((34, y, 561, bottom)).width,R((34, y, 561, bottom)).height)), color=border, fill=pale)
            strip_color = navy if idx % 2 == 0 else peach
            p.draw_rect(R((43, y + 5, 50, bottom - 5)), radius=min(0.5, 3/min(R((43, y + 5, 50, bottom - 5)).width,R((43, y + 5, 50, bottom - 5)).height)), color=strip_color, fill=strip_color)
            txt(p, (59, y + 14, 103, bottom - 6), number, 11, 'center', KUF, '5C7AA8', markup=True)
            txt(p, (112, y + 13, 475, bottom - 6), title, 10.5, 'right', KUF, '1B3A6B')
            p.draw_rect(R((487, y + 10, 548, bottom - 10)), radius=min(0.5, 12/min(R((487, y + 10, 548, bottom - 10)).width,R((487, y + 10, 548, bottom - 10)).height)), color=navy, fill=navy)
            txt(p, (490, y + 14, 545, bottom - 7), str(page_no), 10, 'center', KUF, 'ffffff', markup=True)
            p.insert_link({'kind': f.LINK_GOTO, 'from': R(34,y,561,bottom), 'page':page_no-1, 'to': f.Point(0,0)})
            y = bottom + 4
        y += 9
    rect(p, (0, 812, 595, 842), footc)
    txt(p, (34, 817, 300, 837), 'قواعد البيانات (1) | LS211', 7.5, 'right', KUF, '1B3A6B')
    txt(p, (520, 817, 560, 837), '2', 8, 'center', KUF, '1B3A6B', markup=True)

def cover():
    import livecover
    p=livecover.build(O,ROOT/'assets/cover-background.png',A);txt(p,(21.5,797,140,817),'قواعد البيانات',8,'left',BOLD,'1f44a8')

def p2():
    p=frame('محاضرة 1',2); y=head(p,70,'المحاضرة 1: المصطلحات والنقط',True); y=head(p,y,'جدول المصطلحات');
    ar=['البيانات','عنصر البيانات','قاعدة البيانات','نظام إدارة قواعد البيانات','مدير النظام','مدير قاعدة البيانات','مصمم قاعدة البيانات','المبرمج ومحلل النظم','المستخدم النهائي','الإجراءات والعمليات']; en=['Data','Data Element','Database','DBMS','System Administrator','DBA','Database Designer','Programmer / Analyst','End User','Procedures'];
    y=table(p,y,['المصطلح','English','التعريف'],list(zip(ar,en,keys(2,'14 18 22 27 32 37 43 46 51 55'))),[111,104,289],[32,32,32,48,37,36,28,29,38,35]);y=head(p,y+11,'المحاضرة 1 (تكملة): أهم النقط والوظائف',True);y=head(p,y,'أهم النقط'); y=paras(p,y,keys(2,'63 65 68 71 73 76'),8,11)

def p13():
    p=frame('محاضرة 7',13); y=head(p,66,'مصطلحات التطبيع');y=table(p,y,['المصطلح','English','المعنى'],[
    ('التطبيع','Normalization',S['13']['9']),('التطبيع المتقدم','The Process of Further Normalization','استكمال التطبيع بالانتقال لنماذج أعلى.'),('العلاقة المطبَّعة','Normalized Relation','مصطلح عام للعلاقة اللي حققت شروط مستوى من مستويات التطبيع.'),('نموذج التطبيع الأول','First Normal Form','رمزه 1NF، وله شروط واجبة.'),('المستوى الثالث','Third Normal Form','رمزه 3NF.'),('تكرار البيانات','Redundancy',S['13']['34']),('الاعتمادية الوظيفية','Functional Dependencies',S['13']['37'])],[115,162,227],[29]*7,7.5)
    y=head(p,y+6,'المحاضرة 7 (تكملة): عالم العلاقات وتكرار البيانات',True); y=head(p,y,'عالم العلاقات (Universe of Relations)'); y=paras(p,y,['من الأكبر للأصغر في شكل السلايد: علاقات 1NF ومكتوب جنبها (Normalized Relations)، ثم 2NF، وبعدها 3NF، ثم BCNF، ثم 4NF، وأصغر مربع هو 5NF.'],8,10);
    y=head(p,y,'تكرار البيانات (Redundancy)');y=paras(p,y,keys(13,'61 63 65 66'),8,9);y=head(p,y,'إعادة التكوين دون فقد');y=paras(p,y,['عملية التطبيع بتحاول تكسر العلاقة المعطاة أو تعيد تكوينها في صورة علاقات تانية.']+keys(13,'72 73+74'),8,9);y=head(p,y,'النظريات التلاتة للتطبيع');y=paras(p,y,keys(13,'76 77+78+79 80+81+82')+['التصميم التالت (Third Normal Form)، ورمزه 3NF.'],8,7)

def p14():
    p=frame('محاضرة 7',14);y=head(p,69,'المحاضرة 7 (تكملة): نموذج 1NF والحكم وخطوات التحويل',True)
    y=head(p,y,'نموذج التطبيع الأول (1NF)');y=paras(p,y,keys(14,'9 11'),8,10);y=head(p,y,'المفتاح الرئيسي والحكم على التصميم');y=paras(p,y,keys(14,'15 16 18+19+20'),8,9);y=head(p,y,'خطوات التحويل لنموذج التطبيع الأول (First Normal Form)');y=paras(p,y,keys(14,'26 28'),8,10)
    y=head(p,y+5,'القاعدة الأولى: الأقسام');y=table(p,y,['D_Name','D_Number','D_MGRSSN'],[('Research','5','33344555'),('Administration','4','987654321'),('Headquarters','1','888666555')],[181,110,213],[25]*3,8.5)
    y=head(p,y+2,'قاعدة مكان القسم (Dept.Location)');y=table(p,y,['D_Number','D_Location'],[('5','Cairo'),('5','Alexandria'),('5','Mansoura'),('4','Cairo'),('1','Cairo')],[170,334],[22]*5,8.5)
    y=para(p,y+1,'الجدولين دول بيوضحوا شكل القاعدة بعد تطبيق نموذج التطبيع الأول (1NF)، زي ما هو موضح في السلايد 12.',8,8); y=note(p,y+3,'السلايد 12 من محاضرة 7 مكرر صف Research (5 / 33344555) ثلاث مرات في القاعدة الأولى. شلنا التكرار من جدول الأقسام لأن D_Number هو المفتاح، وسبنا أماكن كل قسم في جدول الأماكن. رقم المدير هنا من السلايد نفسه.')
    print('p14 end',y)

def p15():
    p=frame('محاضرة 8',15);y=head(p,68,'المحاضرة 8: الروابط والعلاقات',True);y=head(p,y,'الروابط أو العلاقات (Relationships)');y=paras(p,y,keys(15,'11 14 16 19'),8,12)
    y=head(p,y,'الكيانات الضعيفة');y=paras(p,y,keys(15,'24 27 28 29'),8,12)
    y=head(p,y,'المحاضرة 8 (تكملة): الأنواع الفرعية والتكرار',True); y=head(p,y,'الأنواع الرئيسية والفرعية (Supertype and Subtype)'); y=paras(p,y,keys(15,'36+37+38')+['بنعمل كيان للحساب البنكي (Account) فيه كل الصفات المشتركة. بعد كده بنعمل كيانات فرعية للحسابات، وكل كيان فرعي فيه الصفات الخاصة بالنوع ده بس.']+keys(15,'43 45+46+47+48 51+52')+['بنمثّل العلاقة بين النوع الرئيسي والأنواع الفرعية بمثلث مكتوب جواه (ISA). يعني مثلاً حساب التوفير هو نوع من الحساب البنكي، والحساب الجاري كمان نوع منه.'],8,10)
    y=head(p,y,'مثال: أنواع الحسابات'); y=table(p,y,['نوع الكيان','مثال','العلاقة'],[('النوع الرئيسي','الحساب البنكي (Account)','الصفات المشتركة لكل الحسابات'),('نوع فرعي','حساب التوفير','حساب التوفير نوع من الحساب البنكي'),('نوع فرعي','الحساب الجاري','الحساب الجاري نوع من الحساب البنكي')],[118,145,241],[23]*3,8); note(p,y+4,'«وتمثل العلاقة بين الأنواع الرئيسة العليا والأنواع الفرعية بمثلث مقلوب يحتوي على (ISA) بمعنى يكون». السلايد 3 من محاضرة 8. المقصود بـ«مقلوب» اتجاه المثلث، وISA معناها «هو نوع من».')

def p12():
    p=frame('محاضرة 6 / 7',12); y=head(p,71,'أنواع العلاقات (تكملة)'); y=table(p,y,['النوع','English','المثال'],[('علاقة واحد لواحد','One-to-One','الفرد والرقم القومي'),('علاقة واحد لكثير','One-to-Many','المدير والموظفين اللي بيشتغلوا تحت رئاسته'),('علاقة كتير بكتير','Many-to-Many','المدرسين والطلاب')],[128,116,260],[23]*3,8)
    y=head(p,y,S['12']['18']); y=paras(p,y,keys(12,'21'),8.5,6); y=head(p,y,S['12']['23']); y=paras(p,y,keys(12,'24 25'),8.5,6); y=table(p,y,['الفئة','الأسماء'],[('المدرسين','محمد، سناء، مصطفى'),('الطلبة','مروان، شيماء، عمرو، خالد')],[126,378],[23,23],8)
    y=head(p,y+6,'المحاضرة 7: التطبيع، التعريف والغرض',True);y=head(p,y,'تعريف التطبيع (Normalization)');y=definition(p,y,keys(12,'37')[0],8)
    y=head(p,y,'الغرض من التطبيع');y=paras(p,y,keys(12,'40'),8,6);y=head(p,y,'عملية التطبيع المتقدم');y=paras(p,y,['التطبيع المتقدم (The Process of Further Normalization) هو استكمال التطبيع باستخدام نماذج لها شروط محددة.','عشان نقول إن علاقة في نموذج تطبيع معين، لازم تحقق الشروط المحددة للنموذج. نموذج التطبيع الأول (First Normal Form) رمزه 1NF.'],8,6)
    y=head(p,y,'العلاقة المطبَّعة (Normalized Relation) و 1NF');y=paras(p,y,['العلاقة المطبَّعة بتحقق على الأقل شروط 1NF. كلمة (Normalized) أعمّ، وممكن تتقال على مستويات أعلى زي 3NF (Third Normal Form).'],8,6)
    note(p,y+3,'السلايد 4: «والتي يتم اختصارها إلى Normalization». المقصود استكمال التطبيع، مش اختصار. السلايد 5: «Normalized و1NF لهما نفس المعنى بالضبط»؛ هو بيستخدم الكلمة للمستوى الأول، وبيذكر كمان إنها بتتقال على المستويات الأعلى.')

def p7():
    p=frame('محاضرة 4',7); y=head(p,69,'المحاضرة 4: هيكل نظام قاعدة البيانات والمنظور الثلاثي',True)
    y=head(p,y,'الباب الرابع');y=paras(p,y,keys(7,'16+17+18+19+20 21'),9,21)
    y=head(p,y,'أهداف هيكل قاعدة البيانات');y=paras(p,y,keys(7,'25 27 29'),9,19)
    y=head(p,y,'مستويات التجريد التلاتة');y=paras(p,y,keys(7,'33+34+35 37+38+39+40+41'),9,19)
    y=head(p,y,'تعريف كل مستوى'); a=['الخارجي','المنطقي','الداخلي']; e=['External Schema','Conceptual Schema','Internal or Physical Schema']; table(p,y,['المستوى','English','التعريف'],list(zip(a,e,keys(7,'48+49+50 54+55+56+57+58+59+60 62+63+64+65+66+67'))),[75,99,330],[106,106,106],9.5)

def p17():
    p=frame('سكشن 1',17);y=head(p,74,'السكشن 1: التعريفات والكائنات',True,True);y=head(p,y,'جدول المصطلحات');
    ar=['البيانات','قاعدة البيانات','نظام إدارة قواعد البيانات','الجدول','الكائن','الحقل','السجل'];en=['Data','Database','DBMS','Table','Object','Field / Attribute','Record']; defs=keys(17,'38 43 47')+['قاعدة البيانات (Database) فيها جداول، وكل جدول بيخزّن نوع معيّن من البيانات.']+keys(17,'56')+['عمود (Column) بيوصف خاصية معينة من خواص الكائن.','صف كامل (Row) بيمثّل مجموعة خصائص (Attributes) للكيان (Entity) بالكامل.'];y=table(p,y,['المصطلح','English','التعريف'],list(zip(ar,en,defs)),[105,102,297],[71,66,96,62,57,57,57],8.5);y=head(p,y+8,'مثال السلايد: قاعدة بيانات جامعة');example(p,y,'لو عندنا جامعة، قاعدة البيانات ممكن تضم بيانات أعضاء هيئة التدريس، والطلاب، والمواد، والأقسام.',8.5)

def p26():
    p=frame('سكشن 4',26,True);y=head(p,70,'السكشن 4: التقارير في Access',True,True); y=head(p,y,'التعريف والاستخدامات'); y=paras(p,y,keys(26,'23 25 27 29'),8.5,14); y=head(p,y,'طرق إنشاء الـ Report الأربع');y=paras(p,y,keys(26,'33'),8.5,13); y=head(p,y,'الطرق الأربع');
    y=table(p,y,['الطريقة','English','بيعمل إيه','مناسبة لمين'],[('تقرير فوري','Report','بيعمل تقرير فوري بكل حقول الجدول اللي اخترته.','الأسرع'),('معالج التقرير','Report Wizard','معالج بيسألك عن الحقول والتجميع والترتيب والشكل.','الأنسب للمبتدئ'),('تقرير فارغ','Blank Report','تقرير فاضي بتضيف له الحقول بنفسك.','بعد التعوّد'),('تصميم التقرير','Report Design','تصميم يدوي كامل في Design View.','للمتقدم')],[108,108,195,93],[43]*4,8.5)
    y=head(p,y+7,'جدول Students اللي اتبنى عليه التقرير');table(p,y,['ID','StudName','Department','Grade'],[('1','Ahmed','Computer','85'),('2','Mona','Computer','92'),('3','Sara','Business','78'),('4','Ali','Computer','65'),('5','Youssef','Math','88')],[70,140,166,128],[24]*5,8.5)

def p28():
    p=frame('سكشن 4',28,True); y=head(p,70,'السكشن 4 (تكملة): الشكل والمعاينة والطريقتان الثالثة والرابعة',True,True);y=head(p,y,'اختيار اتجاه الصفحة (Orientation)');y=paras(p,y,keys(28,'5 6+8+9+10+11+12+13+14+15+16+17'),8.3,12)
    y=head(p,y,'عنوان التقرير والمعاينة');y=paras(p,y,keys(28,'20+21 23+24+25 26+27'),8.3,10);y=head(p,y,'المعاينة والطباعة والحفظ');y=paras(p,y,keys(28,'31+32 33+34 36+37+38 40+41+42'),8.3,10);y=head(p,y,'الطريقتان الثالثة والرابعة');y=table(p,y,['الطريقة','الخطوات'],[('Blank Report',S['28']['48+49+50+51+52+53+56']),('Report Design',S['28']['58+59+60+61+62+63+64+67'])],[106,398],[73,73],8.3)
    y=head(p,y,'مراجعة خطوات إنشاء التقرير');ar=['فتح قاعدة البيانات','اختيار طريقة الإنشاء','مصدر البيانات','تحديد الحقول','التجميع والترتيب','الشكل والاتجاه','المعاينة والطباعة والحفظ']; en=['Open > Enable Content','Report / Report Wizard / Blank Report / Report Design','Table أو Query','Available Fields > Selected Fields','Grouping / Sort','Layout / Orientation','Print Preview > Print > Ctrl + S'];y=table(p,y,['#','الاسم','الإجراء'],[(str(i),a,b) for i,(a,b) in enumerate(zip(ar,en),1)],[42,164,298],[20]*7,7.5);print('p28 end',y)

def p30():
    p=frame('سكشن 5',30);y=head(p,67,'السكشن 5 (تكملة): أنواع العلاقات والمفاتيح',True);y=head(p,y,'أنواع العلاقات التلاتة');y=table(p,y,['النوع','المعنى','مثال'],[('One-to-One','كل سجل في أول جدول قدامه سجل واحد بس في الجدول التاني.','موظف مع بياناته الشخصية'),('One-to-Many','سجل واحد في جدول الأب بيرتبط بكذا سجل في الابن، وكل سجل في الابن تابع لسجل واحد بس في الأب.','قسم واحد فيه كذا طالب.'),('Many-to-Many',S['30']['6+7'],S['30']['3+5'])],[94,273,137],[30,33,34],7.5)
    y=paras(p,y,keys(30,'9+10 12'),7.5,3);y=head(p,y,'الجدول الوسيط (Junction Table)');y=paras(p,y,keys(30,'16+17 19+20 22'),7.5,3);y=head(p,y,'المفتاح الأساسي (Primary Key)');y=paras(p,y,keys(30,'27 29 31+32 33 35+36+37 38'),7.5,3);y=head(p,y,'المفتاح الأجنبي (Foreign Key)');y=paras(p,y,keys(30,'42+43 44 45 46+47+48+49+50 51+52'),7.5,3)
    y=head(p,y,'الفرق بين المفتاح الأساسي والمفتاح الأجنبي'); y=table(p,y,['وجه المقارنة','المفتاح الأساسي (Primary Key)','المفتاح الأجنبي (Foreign Key)'],[('مكانه في المثال','في جدول الأب (Departments)','في جدول الابن (Students)'),('التكرار','مستحيل يتكرر','ممكن يتكرر'),('القيمة الفاضية','مينفعش يفضل فاضي','ممكن يفضل فاضي لو الحقل مش مطلوب'),('العدد','واحد لكل جدول','ممكن يبقى أكتر من واحد'),('وظيفته','بيميّز السجل عن باقي السجلات','بيربط السجل بسجل في جدول تاني'),('في علاقة واحد لكتير','ناحية الواحد (One)','ناحية الكتير (Many)')],[110,197,197],[16]*6,7.25)
    y=head(p,y,'خطوات إنشاء العلاقة في Access وسلامة البيانات'); y=para(p,y,'جهّز الجدولين:',7.5,1)
    for line in ['Departments: DepartmentID (AutoNumber, Primary Key), DepartmentName (Short Text)','Students: StudentID (AutoNumber, Primary Key), StudentName (Short Text), DepartmentID (Number, Field Size: Long Integer)']:
        y+=txt(p,(46,y,551,y+18),line,7.5,'left',rtl=False)+3
    y=para(p,y,keys(30,'71')[0],7.5,2);print('p30 end',y)

for source in ('core.py','legacy.py'):
    path=ROOT/source
    exec(compile(path.read_text(encoding='utf-8'),str(path),'exec'))

changed={3:p3,5:p5,8:p8,9:p9,10:p10,11:p11,18:p18,19:p19,20:p20,23:p23,24:p24,31:p31,2:p2,4:p4,6:p6,7:p7,12:p12,13:p13,14:p14,15:p15,16:p16,17:p17,21:p21,22:p22,25:p25,26:p26,27:p27,28:p28,29:p29,30:p30}

if __name__=='__main__':
    cli=argparse.ArgumentParser(description='Build the LS211 database summary')
    cli.add_argument('--output',type=Path,default=Path('LS211.pdf'))
    cli.add_argument('--preview-dir',type=Path,help='Optional directory for page PNGs')
    args=cli.parse_args()
    cover()
    from compact import reflow
    page_map = reflow(globals(),changed)
    toc_page(page_map)
    print("TOC",page_map)
    O.subset_fonts(); O.save(args.output,garbage=4,deflate=True,use_objstms=1)
    if args.preview_dir:
        args.preview_dir.mkdir(parents=True,exist_ok=True)
        for n,p in enumerate(O,1):
            p.get_pixmap(dpi=116).save(args.preview_dir/f'page-{n:02}.png')
