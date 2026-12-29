import json
D = json.load(open(r'C:\Users\kenic\AppData\Local\Temp\opencode\r11_dump.json', encoding='utf-8'))

def f(el, k, d=0.0):
    try: return float(el.get(k))
    except (TypeError, ValueError): return d

S = 'A_el'
els = D[S]['elements']
print('root:', {k: v for k, v in els[0].items()})
print('== rects ==')
for e in els:
    if e['tag'] == 'rect':
        print(f"ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) {e.get('width')}x{e.get('height')} fill={e.get('fill')} stroke={e.get('stroke')}")
print('== texts ==')
for e in els:
    if e['tag'] == 'text':
        tr = e.get('transform', '')
        print(f"ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) fs={e.get('font-size')} anc={e.get('text-anchor')} rot={'Y' if 'rotate' in tr else 'N'} fill={e.get('fill')} strk={e.get('stroke')} :: {e.get('text')}")
