import re
p = r'C:\Users\kenic\Documents\realestate\blueprints\opt_A\hero_a_blueprint.svg'
s = open(p, encoding='utf-8').read()
for m in re.finditer(r'258', s):
    a = max(0, m.start()-70); b = min(len(s), m.end()+70)
    print(m.start(), repr(s[a:b]))
