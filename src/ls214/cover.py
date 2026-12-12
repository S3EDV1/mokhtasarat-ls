# -*- coding: utf-8 -*-
"""Cover page measured to match the LS211 cover (positions, sizes, fonts)."""
import base64

BLUE = '#1D4ED7'
GREY = '#E6E7EB'


def cover(code='LS214', title='إدارة الإنتاج', sub='إدارة الإنتاج (1)'):
    logo = base64.b64encode(open('/downloads/kit214/logo.png', 'rb').read()).decode()
    return f'''
<div class="sheet"><div class="pg" style="background:#fff">
  <div style="position:absolute;left:0;top:0;width:268px;height:1697px;background:#fff"></div>
  <div style="position:absolute;left:268px;top:0;width:932px;height:1220px;background:{BLUE};
       clip-path:polygon(0 0,100% 0,100% 1036px,0 1216px)">
    <div style="position:absolute;left:33px;top:30px;right:29px;height:1224px;
         border:1.1px solid rgba(255,255,255,.5);border-bottom:0"></div>
    <div style="position:absolute;left:45px;top:42px;right:41px;height:1210px;
         border:1.1px solid rgba(255,255,255,.22);border-bottom:0"></div>
  </div>
  <div style="position:absolute;left:268px;top:0;width:932px;height:1697px;background:{GREY};
       clip-path:polygon(0 1216px,100% 1036px,100% 1697px,0 1697px);z-index:0"></div>

  <img src="data:image/png;base64,{logo}" style="position:absolute;left:43px;top:63px;width:187px">

  <div style="position:absolute;left:300px;right:74px;top:111px;text-align:right;
       font-family:'Noto Sans Arabic';font-weight:800;font-size:31px;color:#fff;line-height:1.45">
       المعهد العالي للحاسبات وإدارة الأعمال بالزرقا - دمياط</div>
  <div style="position:absolute;left:300px;right:74px;top:170px;text-align:right;
       font-family:'Noto Sans Arabic';font-weight:600;font-size:21px;color:#DCE6FF;line-height:1.4">
       الفرقة الثانية - الفصل الدراسي الأول <span style="unicode-bidi:isolate;direction:ltr">(2026 / 2027)</span></div>
  <div style="position:absolute;left:340px;right:70px;top:235px;height:1.1px;background:rgba(255,255,255,.35)"></div>
  <div style="position:absolute;left:340px;right:70px;top:240px;height:1.1px;background:rgba(255,255,255,.35)"></div>

  <div style="position:absolute;left:420px;right:83px;top:649px;text-align:right;
       font-family:'Noto Sans Arabic';font-weight:600;font-size:25px;color:#fff">المراجعة النهائية الشاملة في:</div>
  <div style="position:absolute;left:420px;right:83px;top:704px;text-align:right;
       font-family:'Noto Sans Arabic';font-weight:900;font-size:28px;color:#fff;letter-spacing:1px">{code}</div>
  <div style="position:absolute;left:300px;right:83px;top:790px;text-align:center;
       font-family:'Noto Sans Arabic';font-weight:900;font-size:87px;color:#fff;line-height:1.2">{title}</div>
  <div style="position:absolute;right:83px;top:937px;width:170px;height:2.6px;background:#fff;border-radius:2px"></div>

  <div style="position:absolute;left:340px;right:83px;top:1338px;text-align:right;
       font-family:'Noto Sans Arabic';font-weight:800;font-size:24px;color:#1B2437">تشمل هذه المذكرة:</div>
  <div style="position:absolute;left:340px;right:83px;top:1397px;text-align:right;
       font-family:'Noto Sans Arabic';font-weight:500;font-size:22px;color:#2A3346">
       شرح مبسط للمنهج بالكامل &nbsp;•&nbsp; أمثلة وتطبيقات عملية</div>
  <div style="position:absolute;left:340px;right:83px;top:1520px;height:1.2px;background:#B9BEC9"></div>
  <div style="position:absolute;left:340px;right:83px;top:1541px;text-align:right;
       font-family:'Noto Sans Arabic';font-weight:500;font-size:21px;color:#4A5265">
       شعبة / قسم: نظم المعلومات الإدارية | الفرقة: الثانية (الفصل الدراسي الأول)</div>
  <div style="position:absolute;left:340px;right:83px;top:1591px;text-align:right;
       font-family:'Noto Sans Arabic';font-weight:800;font-size:26px;color:#111827">
       إعداد وتنسيق: الطالب / ياسين عماد محمد رأفت</div>

  <div style="position:absolute;left:45px;top:1478px;font-family:'Noto Sans Arabic';font-weight:900;
       font-size:62px;color:{BLUE};letter-spacing:1px">{code}</div>
  <div style="position:absolute;left:0;top:1582px;width:268px;text-align:center;font-family:'Noto Sans Arabic';font-weight:700;
       font-size:34px;color:{BLUE};line-height:1.3">إدارة الإنتاج</div>
  <div style="position:absolute;left:48px;top:1652px;width:100px;height:2.4px;background:#8FB0F0"></div>
</div></div>'''
