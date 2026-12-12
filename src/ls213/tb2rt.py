import re
import sys
import glob

pat_head = re.compile(
    r'<div class="tr" style="grid-template-columns:[^"]*"><div class="th">(.*?)</div><div class="th">(.*?)</div></div>')
pat_row = re.compile(
    r'<div class="tr" style="grid-template-columns:[^"]*"><div class="td r">(.*?)</div><div class="td">(.*?)</div></div>')

for f in sys.argv[1:]:
    s = open(f, encoding='utf-8').read()
    n0 = s.count('class="tb"')
    s = s.replace('<div class="tb">', '<div class="rt">')
    s = pat_head.sub(lambda m: '<div class="r head"><div class="k"><i></i>%s</div><div class="v"><span>%s</span></div></div>' % (m.group(1), m.group(2)), s)
    s = pat_row.sub(lambda m: '<div class="r"><div class="k"><i></i>%s</div><div class="v"><span>%s</span></div></div>' % (m.group(1), m.group(2)), s)
    open(f, 'w', encoding='utf-8').write(s)
    print(f, 'tb blocks:', n0, 'left:', s.count('class="tb"'), 'remaining tr:', s.count('class="tr"'))
