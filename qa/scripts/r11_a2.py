import json
D = json.load(open(r'C:\Users\kenic\AppData\Local\Temp\opencode\r11_dump.json', encoding='utf-8'))

def f(el, k, d=0.0):
    try: return float(el.get(k))
    except (TypeError, ValueError): return d

S = 'A_bp'
els = D[S]['elements']
print('== horizontal lines y~816.5 (BAND rail) ==')
for e in els:
    if e['tag'] == 'line':
        y1, y2 = f(e,'y1'), f(e,'y2')
        if abs(y1-816.5) < 0.6 and abs(y2-816.5) < 0.6:
            print(f"ord{e['ord']} ({f(e,'x1'):.1f},{y1:.1f})->({f(e,'x2'):.1f},{y2:.1f}) stroke={e.get('stroke')} w={e.get('stroke-width')}")
print('== all #9aa lines ==')
for e in els:
    if e['tag'] == 'line' and e.get('stroke') == '#9aa':
        print(f"ord{e['ord']} ({f(e,'x1'):.1f},{f(e,'y1'):.1f})->({f(e,'x2'):.1f},{f(e,'y2'):.1f}) w={e.get('stroke-width')}")
print('== all #333 lines ==')
for e in els:
    if e['tag'] == 'line' and e.get('stroke') == '#333':
        print(f"ord{e['ord']} ({f(e,'x1'):.1f},{f(e,'y1'):.1f})->({f(e,'x2'):.1f},{f(e,'y2'):.1f}) w={e.get('stroke-width')}")
print('== texts with y > 1330 (bottom band / legend) ==')
for e in els:
    if e['tag'] == 'text' and f(e,'y') > 1330:
        print(f"ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) fs={e.get('font-size')} anchor={e.get('text-anchor')} fill={e.get('fill')} stroke={e.get('stroke')} :: {e.get('text')}")
