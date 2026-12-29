import json
D = json.load(open(r'C:\Users\kenic\AppData\Local\Temp\opencode\r11_dump.json', encoding='utf-8'))

def f(el, k, d=0.0):
    try: return float(el.get(k))
    except (TypeError, ValueError): return d

S = 'B_bp'
els = D[S]['elements']
print('root:', {k: v for k, v in els[0].items()})
print('== rects (non-white-fill or stroked) ==')
for e in els:
    if e['tag'] == 'rect':
        print(f"ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) {e.get('width')}x{e.get('height')} fill={e.get('fill')} stroke={e.get('stroke')}")
print('== polylines ==')
for e in els:
    if e['tag'] == 'polyline':
        print(f"ord{e['ord']} stroke={e.get('stroke')} pts={e.get('points')[:120]}")
print('== paths ==')
for e in els:
    if e['tag'] == 'path':
        print(f"ord{e['ord']} stroke={e.get('stroke')} fill={e.get('fill')} d={e.get('d')[:140]}")
print('== vertical rules x~34 / x~528.8 and neighbours (long lines) ==')
for e in els:
    if e['tag'] == 'line':
        x1, y1, x2, y2 = f(e,'x1'), f(e,'y1'), f(e,'x2'), f(e,'y2')
        if abs(x1-x2) < 0.01 and abs(y2-y1) > 300:
            print(f"ord{e['ord']} V x={x1:.1f} y{y1:.1f}->{y2:.1f} stroke={e.get('stroke')} w={e.get('stroke-width')}")
        if abs(y1-y2) < 0.01 and abs(x2-x1) > 300:
            print(f"ord{e['ord']} H y={y1:.1f} x{x1:.1f}->{x2:.1f} stroke={e.get('stroke')} w={e.get('stroke-width')}")
