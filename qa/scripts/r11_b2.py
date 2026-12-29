import json
D = json.load(open(r'C:\Users\kenic\AppData\Local\Temp\opencode\r11_dump.json', encoding='utf-8'))

def f(el, k, d=0.0):
    try: return float(el.get(k))
    except (TypeError, ValueError): return d

S = 'B_bp'
els = D[S]['elements']
print('== #111 lines (rules + ticks) ==')
for e in els:
    if e['tag'] == 'line' and e.get('stroke') == '#111':
        x1, y1, x2, y2 = f(e,'x1'), f(e,'y1'), f(e,'x2'), f(e,'y2')
        print(f"ord{e['ord']} ({x1:.1f},{y1:.1f})->({x2:.1f},{y2:.1f}) w={e.get('stroke-width')}")
print('== #444 lines ==')
for e in els:
    if e['tag'] == 'line' and e.get('stroke') == '#444':
        x1, y1, x2, y2 = f(e,'x1'), f(e,'y1'), f(e,'x2'), f(e,'y2')
        horiz = abs(y1-y2) < 0.01
        print(f"ord{e['ord']} {'H' if horiz else 'V'} ({x1:.1f},{y1:.1f})->({x2:.1f},{y2:.1f}) w={e.get('stroke-width')}")
print('== #9aa lines ==')
for e in els:
    if e['tag'] == 'line' and e.get('stroke') == '#9aa':
        x1, y1, x2, y2 = f(e,'x1'), f(e,'y1'), f(e,'x2'), f(e,'y2')
        horiz = abs(y1-y2) < 0.01
        print(f"ord{e['ord']} {'H' if horiz else 'V'} ({x1:.1f},{y1:.1f})->({x2:.1f},{y2:.1f}) w={e.get('stroke-width')}")
