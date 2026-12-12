from pathlib import Path
def edit(f, pairs):
    p = Path(f); s = p.read_text(); orig = s
    for old, new in pairs:
        n = s.count(old)
        assert n == 1, (f, n, old[:70])
        s = s.replace(old, new)
    assert s != orig
    p.write_text(s); print('edited', f)

FILES = ['ch', 'paginated']

# 1) inventory wording + correction note (lecture 5)
inv_old = '<span>سعر السوق أعلى من التكلفة (زي ما هي في السلايد)</span>'
inv_new = '<span>الفرق بين سعر السوق والتكلفة</span>'
anchor_q = '<div class="h2"><div class="bar"><span>قيود إعادة التقدير وتسوية الجاري</span></div>'
inv_note = ('<div class="note">تصحيح: السلايد كاتبة إن سعر السوق أعلى من التكلفة بـ 950، لكن القيد والميزانية '
            'بيعالجوها كنقص 950 (البضاعة 2,400 − 950 = 1,450). لو السوق أعلى فعلًا يبقى تتفيد كزيادة مش نقص، '
            'وساعتها الخسارة تبقى 3,100 مش 5,000. الجدول هنا ماشي على أرقام السلايد.</div>\n') + anchor_q
for d in FILES:
    edit(f'{d}/05_m5.html', [(inv_old, inv_new), (anchor_q, inv_note)])

# 2) liquidation 700 + correction note (lecture 8 and section 8)
liq_old = ('<div class="note">مبيعات الأصول = 3,800 (آلات) + 4,200 (بضاعة) + 700 (أثاث) + '
           '(2,330 − 30) مدينون = <b>10,300</b> (بآلاف).</div>')
liq_new = ('<div class="note">مبيعات الأصول = 3,800 (آلات) + 4,200 (بضاعة) + (2,330 − 30) مدينون = '
           '<b>10,300</b> (بآلاف).</div>\n'
           '<div class="note">تصحيح: السلايد كاتبة في المعادلة 700 (أثاث) كمان، والـ 700 دي تمن الأثاث اللي '
           'اشتراه الشريك (أ) مش متحصلات نقدية، وبتتقيد على حسابه. مجموع السلايد بالـ 700 يطلع 11,000 مش 10,300.</div>')
for d in FILES:
    edit(f'{d}/08_m8.html', [(liq_old, liq_new)])
    edit(f'{d}/18_s8.html', [(liq_old, liq_new)])

# 3) p133 exercise correction (section 8 only)
p133_anchor = '<div class="rt"><div class="r head" style="grid-template-columns:31% 1fr"><div class="k"><i></i>الإجمالي المبين</div>'
p133_new = ('<div class="rt"><div class="r head" style="grid-template-columns:31% 1fr"><div class="k"><i></i>الطرف</div>'
            '<div class="v" style="grid-template-columns:repeat(1,minmax(0,1fr))"><span>التكوين الصح للحساب</span></div></div>'
            '<div class="r" style="grid-template-columns:31% 1fr"><div class="k"><i></i>مدين</div>'
            '<div class="v" style="grid-template-columns:repeat(1,minmax(0,1fr))">'
            '<span>أصول مختلفة 14,000 + مدينون 6,000 + مصاريف 300 + ضرائب 2,000 = 22,300</span></div></div>'
            '<div class="r" style="grid-template-columns:31% 1fr"><div class="k"><i></i>دائن</div>'
            '<div class="v" style="grid-template-columns:repeat(1,minmax(0,1fr))">'
            '<span>متحصلات 16,000 + تنازلات 800 + شراء (أ) 1,000 + خسارة 4,500 = 22,300</span></div></div></div>\n'
            '<div class="note">تصحيح: السلايد بتحمّل الشهرة 1,000 والدين غير المثبت 1,000 على حساب التصفية، وبتسيب '
            'ضريبة 2,000 اتسددت من البنك بره الحساب. الشهرة بتتحمل على رأس المال (600 و400)، والدين غير المثبت '
            'أصلًا داخل في رأس المال 12,000، فتحميلهم تاني تكرار. الخسارة 4,500 وتوزيعها 2,700 و1,800 والمستحق '
            'من البنك 2,160 و1,440 زي ما هي، لأن الزيادة والنقص بيعوّضو بعض.</div>\n') + p133_anchor
edit('ch/18_s8.html', [(p133_anchor, p133_new)])
edit('paginated/18_s8.html', [(p133_anchor, p133_new)])

# 4) management bonus after-deduction correction (lecture 3)
h3_old = '<div class="h3">الحالة الثانية: النسبة تُحسب بعد خصم المكافأة (المعتمد في المطلوب)</div>'
h3_new = '<div class="h3">الحالة الثانية: النسبة تُحسب بعد خصم المكافأة</div>'
b1 = ('<div class="rule"><span class="ar">▪</span><div>المكافأة = 10% × 1,000,000 = <b>100,000 جنيه</b>، '
      'والأرباح الموزعة بعد استبعادها = 1,000,000 − 100,000 = <b>900,000 جنيه</b>.</div></div>')
b2 = ('<div class="rule"><span class="ar">▪</span><div>الـ 900,000 تتوزع بالتساوي = <b>300,000 جنيه</b> لكل شريك.</div></div>')
b_new = ('<div class="rule"><span class="ar">▪</span><div>الحساب الصح: المكافأة = 1,000,000 × 10 ÷ 110 = '
         '<b>90,909.09 جنيه</b>، والباقي 1,000,000 − 90,909.09 = <b>909,090.91 جنيه</b> يتوزع بالتساوي = '
         '<b>303,030.30 جنيه</b> لكل شريك.</div></div>\n'
         '<div class="rule"><span class="ar">▪</span><div>إجمالي نصيب محيي الدين = 90,909.09 + 303,030.30 = '
         '<b>393,939.39 جنيه</b>.</div></div>\n'
         '<div class="note">تصحيح: السلايد كاتبة المكافأة = 10% × 1,000,000 = 100,000 وبعدها توزيع 900,000 على '
         '300,000 لكل شريك، وده حساب النسبة على الأرباح قبل خصم المكافأة مش بعدها. الجدول والقيود اللي تحت ماشية '
         'على أرقام السلايد.</div>')
for d in FILES:
    edit(f'{d}/03_m3.html', [(h3_old, h3_new), (b1, b_new), (b2, '')])
print('all edits applied')
