# -*- coding: utf-8 -*-
"""Cover built literally to the approved unified cover spec (cover_spec.md).

Every number is the spec's value in points, converted to canvas px (1200x1697
canvas == 595.28x841.89pt).  Only the per-subject items change (spec section 5).
"""
import base64

S = 1200 / 595.28            # canvas px per point
BLUE = '#1D4ED7'
GREY = '#E6E7EB'


def p(v):
    """pt -> canvas px"""
    return f'{v * S:.2f}px'


def cover(code='LS214', title='إدارة الإنتاج', sub='إدارة الإنتاج (1)', nlines=1):
    logo = base64.b64encode(open('/downloads/kit214/institute_logo.png', 'rb').read()).decode()
    # section 3 title rules: 1 line -> 62pt / rule at 354.4 ; n lines -> 53.5pt
    tsize = 53.5
    return f'''
<div class="sheet"><div class="pg" style="background:#fff">
  <div class="cv-grey" style="position:absolute;left:{p(135)};top:0;width:{p(460)};height:{p(842)};background:{GREY}"></div>
  <div class="cv-panel" style="position:absolute;left:{p(135)};top:0;width:{p(460)};height:{p(842)};background:{BLUE};
       clip-path:polygon(0 0, 100% 0, 100% 61.08%, 0 71.65%)">
    <div class="cv-f1" style="position:absolute;left:{p(14.1)};top:{p(14.4)};width:{p(431.5)};height:{p(700)};
         border:{p(0.6)} solid rgba(255,255,255,.22);border-bottom:0"></div>
    <div class="cv-f2" style="position:absolute;left:{p(20.6)};top:{p(20.6)};width:{p(418.8)};height:{p(700)};
         border:{p(0.6)} solid rgba(255,255,255,.22);border-bottom:0"></div>
  </div>

  <img class="cv-logo" src="data:image/png;base64,{logo}"
       style="position:absolute;left:{p(20.9)};top:{p(30.7)};width:{p(93)}">

  <div class="cv-inst" style="position:absolute;top:{p(57.5)};right:{p(35.6)};text-align:right;white-space:nowrap;
       font-family:'Noto Sans Arabic';font-weight:700;font-size:{p(15.9)};line-height:1;color:#FFFFFF">
       المعهد العالي للحاسبات وإدارة الأعمال بالزرقا - دمياط</div>
  <div class="cv-year" style="position:absolute;top:{p(86)};right:{p(35.4)};text-align:right;white-space:nowrap;
       font-family:'Noto Sans Arabic';font-weight:400;font-size:{p(11.1)};line-height:1;color:rgba(255,255,255,.9)">
       الفرقة الثانية - الفصل الدراسي الأول <span style="unicode-bidi:isolate;direction:ltr">(2026 / 2027)</span></div>
  <div class="cv-rule1" style="position:absolute;left:{p(149.1)};top:{p(117.2)};width:{p(431.5)};height:{p(0.7)};background:rgba(255,255,255,.42)"></div>

  <div class="cv-pre" style="position:absolute;top:{p(266.9)};right:{p(34.6)};text-align:right;white-space:nowrap;
       font-family:'Noto Sans Arabic';font-weight:700;font-size:{p(12)};line-height:1;color:rgba(255,255,255,.92)">
       المراجعة النهائية الشاملة في:</div>
  <div class="cv-code" style="position:absolute;top:{p(297.8)};right:{p(36.8)};text-align:right;white-space:nowrap;
       font-family:'Liberation Serif';font-weight:700;font-size:{p(17.5)};line-height:1;color:#FFFFFF;
       background:transparent;border:0;padding:0">{code}</div>
  <div class="cv-title" style="position:absolute;top:{p(338)};left:{p(135)};width:{p(460)};text-align:center;
       font-family:'Noto Kufi Arabic';font-weight:900;font-size:{p(tsize)};line-height:1.1;color:#FFFFFF">{title}</div>

  <div class="cv-inc" style="position:absolute;top:{p(670.7)};right:{p(34.3)};text-align:right;white-space:nowrap;
       font-family:'Noto Sans Arabic';font-weight:700;font-size:{p(12.9)};line-height:1;color:#1A2430">
       تشمل هذه المذكرة:</div>
  <div class="cv-inc2" style="position:absolute;top:{p(700.3)};right:{p(34.3)};text-align:right;white-space:nowrap;
       font-family:'Noto Sans Arabic';font-weight:400;font-size:{p(11.9)};line-height:1;color:#1A2430">
       شرح مبسط للمنهج بالكامل &nbsp;•&nbsp; أمثلة وتطبيقات عملية</div>
  <div class="cv-rule2" style="position:absolute;left:{p(170.7)};top:{p(724)};width:{p(388.3)};height:{p(0.65)};background:#D0D1D5"></div>
  <div class="cv-sec" style="position:absolute;top:{p(736)};right:{p(34.3)};text-align:right;white-space:nowrap;
       font-family:'Noto Sans Arabic';font-weight:400;font-size:{p(10.6)};line-height:1;color:#393E46">
       شعبة / قسم: نظم المعلومات الإدارية | الفرقة: الثانية (الفصل الدراسي الأول)</div>
  <div class="cv-name" style="position:absolute;top:{p(758)};right:{p(34.2)};text-align:right;white-space:nowrap;
       font-family:'Noto Sans Arabic';font-weight:700;font-size:{p(14)};line-height:1;color:#1A2430">
       إعداد وتنسيق: الطالب / ياسين عماد محمد رأفت</div>

  <div class="cv-footcode" style="position:absolute;left:{p(25)};top:{p(780)};width:{p(110)};text-align:left;
       font-family:'Liberation Serif';font-weight:700;font-size:{p(34)};line-height:1;color:{BLUE};
       background:transparent;border:0;padding:0">{code}</div>
  <div class="cv-footsub" style="position:absolute;left:{p(25)};top:{p(822)};width:{p(110)};text-align:left;
       font-family:'Noto Sans Arabic';font-weight:600;font-size:{p(9.5)};line-height:1.25;color:#0C1425">{sub}</div>
  <div class="cv-footrule" style="position:absolute;left:{p(40.35)};top:{p(813.5)};width:{p(61.5)};height:{p(2.8)};
       background:rgba(29,78,215,.47)"></div>
</div></div>'''
