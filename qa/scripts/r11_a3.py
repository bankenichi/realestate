import json, re
D = json.load(open(r'C:\Users\kenic\AppData\Local\Temp\opencode\r11_dump.json', encoding='utf-8'))
s = open(r'C:\Users\kenic\Documents\realestate\blueprints\opt_A\hero_a_blueprint.svg', encoding='utf-8').read()
print('font-family census:', sorted(set(re.findall(r'font-family="([^"]+)"', s))))
print('root attrs:', {k: v for k, v in D['A_bp']['elements'][0].items() if k != 'elements'})

def f(el, k, d=0.0):
    try: return float(el.get(k))
    except (TypeError, ValueError): return d

els = D['A_bp']['elements']
print('== circles ==')
for e in els:
    if e['tag'] == 'circle':
        print(f"ord{e['ord']} c=({f(e,'cx'):.1f},{f(e,'cy'):.1f}) r={e.get('r')} fill={e.get('fill')} stroke={e.get('stroke')}")
print('== paths ==')
for e in els:
    if e['tag'] == 'path':
        print(f"ord{e['ord']} stroke={e.get('stroke')} fill={e.get('fill')} d={e.get('d')[:100]}")
print('== texts (all) ==')
for e in els:
    if e['tag'] == 'text':
        tr = e.get('transform', '')
        print(f"ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) fs={e.get('font-size')} anc={e.get('text-anchor')} rot={'Y' if 'rotate' in tr else 'N'} fill={e.get('fill')} strk={e.get('stroke')} sw={e.get('stroke-width')} :: {e.get('text')}")
