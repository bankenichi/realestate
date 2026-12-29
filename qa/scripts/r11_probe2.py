import re
p = r'C:\Users\kenic\Documents\realestate\blueprints\opt_A\hero_a_blueprint.svg'
s = open(p, encoding='utf-8').read()
print('occurrences of 258:', len(re.findall(r'258', s)))
for m in re.finditer(r'.{60}258.{60}', s):
    print(repr(m.group(0)))
print('--- all distinct y1 values of horizontal #333 lines ---')
ys = set()
for m in re.finditer(r'<line[^>]*/>', s):
    t = m.group(0)
    if 'stroke="#333"' in t:
        y1 = re.search(r'y1="([^"]+)"', t).group(1)
        y2 = re.search(r'y2="([^"]+)"', t).group(1)
        x1 = re.search(r'x1="([^"]+)"', t).group(1)
        x2 = re.search(r'x2="([^"]+)"', t).group(1)
        if y1 == y2:
            ys.add((round(float(y1),1), x1, x2))
for y in sorted(ys):
    print(y)
