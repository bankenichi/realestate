import re
from collections import Counter
p = r'C:\Users\kenic\Documents\realestate\blueprints\opt_A\hero_a_blueprint.svg'
s = open(p, encoding='utf-8').read()
c = Counter(re.findall(r'stroke="(#[0-9a-fA-F]{3,6})"', s))
print('A_bp strokes:', c.most_common())
print('--- lines mentioning 258.5 ---')
for m in re.finditer(r'<line[^>]*/>', s):
    t = m.group(0)
    if '258.5' in t:
        print(t)
print('--- first 30 lines elements ---')
lines = re.findall(r'<line[^>]*/>', s)
for t in lines[:30]:
    print(t)
