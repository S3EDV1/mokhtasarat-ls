# -*- coding: utf-8 -*-
"""Lecture 7 (قاموس G) — built from the source deck:
المصطلحات الاقتصادية - المحاضرة السابعة (1).pptx  (12 slides)
"""

L7 = [
    {"t": "sec", "lec": 7, "text": "المحاضرة ٧: مصطلحات G (الإنفاق الحكومي والعولمة)"},
    {"t": "intro", "lec": 7, "items": [
        "المحاضرة السابعة قاموس مصطلحات اقتصادية بيبدأ من حرف G، وكل مصطلح في شريحة مستقلة: النص الأصلي بالإنجليزي، والترجمة العربية، والشرح والتطبيق العملي.",
        "عدد المصطلحات في سلايدات المحاضرة: ٩ مصطلحات، وفيها ٣ سلايدات فيها عناصر فرعية (الأهداف الاقتصادية للحكومة، مكونات الإنفاق الحكومي، ومكونات الإنفاق القومي الإجمالي).",
    ]},

    {"t": "pill", "text": "جدول المصطلحات"},
    {"t": "table", "lec": 7, "widths": [26, 26, 48],
     "cols": ["المصطلح", "English", "تعريف في سطر"],
     "rows": [
         ["الإنفاق الرأسمالي الحكومي", "Government Capital Expenditure",
          "فلوس الحكومة اللي بتتصرف على سلع استثمارية بتعيش فترة، زي المستشفيات والمدارس والمعدات والطرق."],
         ["الناتج المحلي الإجمالي (GDP)", "Gross Domestic Product",
          "قيمة السوق لكل السلع والخدمات النهائية اللي اتنتجت في فترة معينة (سنة عادة)، من غير صافي دخل الملكية من بره."],
         ["المنح الحكومية", "Government Grants",
          "فلوس الحكومة بتديها للشركات ومش مطلوب منها ترجعها."],
         ["الأهداف الاقتصادية للحكومة", "Government’s Economic Objectives",
          "منها التوظيف الكامل، والتضخم المنخفض، والنمو الاقتصادي، وإنهاء عجز ميزان المدفوعات."],
         ["الإيرادات الحكومية (الدخل الحكومي)", "Government Income (Revenue)",
          "بتيجي أساساً من الضرايب، ومعاها دخل الإيجارات وأرباح الصناعات الحكومية والغرامات وحصيلة بيع الصناعات المملوكة للدولة."],
         ["الإنفاق الحكومي العام", "Government Expenditure",
          "المبلغ اللي الحكومة بتصرفه، زي الدفاع والضمان الاجتماعي والصحة."],
         ["العولمة الاقتصادية", "Globalization",
          "عملية تاريخية عامة بيحصل فيها نشاط اقتصادي أكتر عبر الحدود الوطنية: تجارة دولية واستثمار أجنبي مباشر وتدفقات مالية وهجرة."],
         ["الرسم البياني", "Graph",
          "تمثيل بصري لعلاقة بين متغيرين، وبيترسم عادة بمقياس محدد."],
         ["الإنفاق القومي الإجمالي (GNE)", "Gross National Expenditure",
          "مجموع الإنفاق على الاستهلاك والاستثمار، زايد إنفاق الحكومة على السلع والخدمات، زايد صافي الصادرات (الصادرات ناقص الواردات) — والصح إن GNE = GDP + M − X (السلايد كان كاتب إنه بيساوي GDP)."],
     ]},

    {"t": "pill", "text": "الشرح التفصيلي لكل مصطلح"},

    {"t": "term", "lec": 7, "ar": "الإنفاق الرأسمالي الحكومي", "en": "Government Capital Expenditure",
     "def_en": "Original Text: Government spending on investment goods that last for a period of time, including hospitals, schools, equipment and roads.",
     "def_ar": "إنفاق الدولة على الأصول طويلة الأجل لتعزيز البنية التحتية مثل المستشفيات والمدارس والطرق.",
     "eg": "الإنفاق الرأسمالي الحكومي هو فلوس الحكومة اللي بتروح على سلع استثمارية بتعيش فترة طويلة، زي المستشفيات والمدارس والمعدات والطرق. يعني مش مصروف يومي، ده استثمار في أصول طويلة الأجل بتقوّي البنية التحتية."},

    {"t": "term", "lec": 7, "ar": "الناتج المحلي الإجمالي (GDP)", "en": "Gross Domestic Product",
     "def_en": "Original Text: The market value of all final goods and services produced over a given time period (usually a year) excluding net property income from abroad.",
     "def_ar": "القيمة السوقية لجميع السلع والخدمات النهائية المنتجة داخل حدود الدولة خلال عام واحد دون صافي دخل الملكية من الخارج.",
     "eg": "GDP هو قيمة السوق لكل السلع والخدمات النهائية اللي اتنتجت في فترة معينة، والغالب سنة. وفيه شرط مهم في التعريف: بنستثني صافي دخل الملكية اللي جاي من بره، يعني التركيز على اللي اتنتج جوه حدود الدولة."},

    {"t": "term", "lec": 7, "ar": "المنح الحكومية", "en": "Government Grants",
     "def_en": "Original Text: Money given to firms by the government which does not have to be repaid.",
     "def_ar": "مبالغ مالية غير مستردة تقدمها الحكومة لدعم الشركات وتحفيز الاستثمار والابتكار.",
     "eg": "المنح الحكومية هي فلوس الحكومة بتديها للشركات ومش مطلوب ترجعها تاني. والهدف منها إنها تدعم الشركات وتشجع الاستثمار والابتكار."},

    {"t": "term", "lec": 7, "ar": "الأهداف الاقتصادية للحكومة", "en": "Government’s Economic Objectives",
     "def_en": "Original Text: These include full employment, low inflation, economic growth and eliminating balance of payments deficits.",
     "def_ar": "الركائز الأربع لتحقيق الاستقرار والازدهار الاقتصادي الكلي للدولة.",
     "eg": "السلايد بيقول إن أهداف الحكومة الاقتصادية ٤: التوظيف الكامل (Full Employment)، والتضخم المنخفض (Low Inflation)، والنمو الاقتصادي (Economic Growth)، وإنهاء عجز ميزان المدفوعات (No BoP Deficits). والسلايد بيسمّيهم الركائز الأربع اللي بتحقق الاستقرار والازدهار الاقتصادي الكلي للدولة."},
    {"t": "kv", "lec": 7, "title": "الركائز الأربع كما وردت في السلايد",
     "rows": [
         ["١", "التوظيف الكامل", "Full Employment"],
         ["٢", "تضخم منخفض", "Low Inflation"],
         ["٣", "نمو اقتصادي", "Economic Growth"],
         ["٤", "توازن المدفوعات", "No BoP Deficits"],
     ]},

    {"t": "term", "lec": 7, "ar": "الإيرادات الحكومية (الدخل الحكومي)", "en": "Government Income (Revenue)",
     "def_en": "Original Text: Obtained mainly from taxation, including income from rent, profits of state industries, fines and revenue from the sale of state-owned industries.",
     "def_ar": "الموارد المالية التي تحصل عليها الحكومة أساساً من الضرائب، إضافة إلى أرباح الشركات العامة والإيجارات والغرامات.",
     "eg": "الإيرادات الحكومية (Government Income / Revenue) بتيجي أساساً من الضرايب. والسلايد بيضيف معاها: دخل الإيجارات، وأرباح الصناعات الحكومية، والغرامات، وحصيلة بيع الصناعات المملوكة للدولة."},

    {"t": "term", "lec": 7, "ar": "الإنفاق الحكومي العام", "en": "Government Expenditure",
     "def_en": "Original Text: The amount a government spends, e.g. on defence, social security benefits, and health.",
     "def_ar": "إجمالي المبالغ التي تنفقها الدولة لتوفير الخدمات العامة وحماية المجتمع.",
     "eg": "الإنفاق الحكومي العام هو المبلغ اللي الحكومة بتصرفه، والسلايد بيضرب أمثلة: الدفاع، والضمان الاجتماعي، والصحة. والهدف منه إن الدولة توفّر الخدمات العامة وتحمي المجتمع."},
    {"t": "kv", "lec": 7, "title": "أمثلة الإنفاق الحكومي كما وردت في السلايد",
     "rows": [
         ["١", "الدفاع والأمن", "Defence"],
         ["٢", "الضمان الاجتماعي", "Social Security Benefits"],
         ["٣", "الرعاية الصحية", "Health Services"],
     ]},

    {"t": "term", "lec": 7, "ar": "العولمة الاقتصادية", "en": "Globalization",
     "def_en": "Original Text: A generalized historical process through which more economic activity takes place across national borders: international trade, FDI, financial flows, and migration.",
     "def_ar": "توسع النشاط الاقتصادي عبر الحدود الوطنية، ويشمل التجارة الدولية، الاستثمار الأجنبي المباشر، التدفقات المالية، والهجرة.",
     "eg": "العولمة هي عملية تاريخية عامة بيحصل فيها نشاط اقتصادي أكتر عبر الحدود الوطنية. والسلايد بيحدد أشكالها: التجارة الدولية (international trade)، والاستثمار الأجنبي المباشر (FDI)، والتدفقات المالية (financial flows)، والهجرة (migration)."},

    {"t": "term", "lec": 7, "ar": "الرسم البياني", "en": "Graph",
     "def_en": "Original Text: A visual representation of a relationship between two variables, usually drawn to some specified scale.",
     "def_ar": "تمثيل مرئي يوضح العلاقة الرياضية أو الاقتصادية بين متغيرين وفق مقياس رسم محدد لتسهيل التحليل.",
     "eg": "الرسم البياني (Graph) هو تمثيل بصري لعلاقة بين متغيرين، وبيترسم عادة بمقياس رسم محدد. الهدف منه إنه يسهّل تحليل العلاقة بين المتغيرين."},

    {"t": "term", "lec": 7, "ar": "الإنفاق القومي الإجمالي (GNE)", "en": "Gross National Expenditure",
     "def_en": "Original Text: The sum of all spending on consumption and investment plus government spending on goods and services and net exports (exports minus imports). Equivalent in value to GDP.",
     "def_ar": "مجموع الإنفاق الاستهلاكي والاستثماري والحكومي مضافاً إليه صافي الصادرات، وتتعادل قيمته مع الناتج المحلي الإجمالي (GDP).",
     "eg": "الإنفاق القومي الإجمالي هو مجموع كل الإنفاق على الاستهلاك والاستثمار، زايد إنفاق الحكومة على السلع والخدمات، زايد صافي الصادرات (الصادرات ناقص الواردات). والسلايد بيقول إن قيمته بتساوي الناتج المحلي الإجمالي (GDP)."},
    {"t": "note", "lec": 7, "eq": True, "text": "المعادلة الصح للإنفاق القومي الإجمالي: GNE = GDP + M − X"},
        {"t": "note", "lec": 7, "text": "تصحيح: السلايد مكتوب فيها GNE = C + I + G + (X − M)، ودي صيغة حساب الناتج المحلي الإجمالي مش GNE."},
{"t": "kv", "lec": 7, "title": "رموز المعادلة كما وردت في السلايد",
     "rows": [
         ["GNE", "الإنفاق القومي", "Gross National Expenditure"],
         ["C", "الاستهلاك", "Consumption"],
         ["I", "الاستثمار", "Investment"],
         ["G", "الإنفاق الحكومي", "Government Spending"],
         ["X − M", "صافي الصادرات", "Net Exports"],
     ]},

    {"t": "note", "lec": 7, "text": "آخر سلايدين في المحاضرة: سلايد شكر («شكراً لحسن استماعكم — تمت مراجعة جميع مصطلحات المحاضرة السابعة»)، وسلايد مصادر الصور: prefabex.com و quickbooks.intuit.com و porta-stor.com."},
]
