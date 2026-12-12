import re

s = open('/downloads/build/ch/05_m5.html', encoding='utf-8').read()
p = s.split('<!--PAGE-->')[0]
lines = p.split('\n')
d = 0
for i, l in enumerate(lines):
    d += len(re.findall(r'<div\b', l)) - len(re.findall(r'</div>', l))
    print(i + 1, d, l[:80])
print('final', d)
