import json
D = json.load(open(r'C:\Users\kenic\AppData\Local\Temp\opencode\r11_dump.json', encoding='utf-8'))
def f(el, k, d=0.0):
    try: return float(el.get(k))
    except (TypeError, ValueError): return d
els = D['B_bp']['elements']
# all #444 lines at y~763.6 (rails+ticks) for both plans
print('== B_bp south chain (y 757..770) ==')
for e in els:
    if e['tag'] == 'line' and e.get('stroke') == '#444':
        y1, y2 = f(e,'y1'), f(e,'y2')
        if 755 <= y1 <= 772 and 755 <= y2 <= 772:
            x1, x2 = f(e,'x1'), f(e,'x2')
            print(f"ord{e['ord']} ({x1:.1f},{y1:.1f})->({x2:.1f},{y2:.1f}) w={e.get('stroke-width')}")
# ticks: vertical #444 lines crossing y763.6 (len 12: 757.6..769.6?)
print('== vertical ticks near y763.6 ==')
xs = set()
for e in els:
    if e['tag'] == 'line' and e.get('stroke') == '#444':
        x1, y1, x2, y2 = f(e,'x1'), f(e,'y1'), f(e,'x2'), f(e,'y2')
        if abs(x1-x2) < 0.01 and min(y1,y2) <= 763.6 <= max(y1,y2):
            xs.add(round(x1,1))
xs = sorted(xs)
gf = [x for x in xs if x <= 500.8]
uf = [x for x in xs if x >= 590.8]
for name, grp in (('GF', gf), ('UF', uf)):
    segs = [round((b-a)/44, 2) for a, b in zip(grp, grp[1:])]
    print(f'{name} south ticks {grp}')
    print(f'{name} south segs {segs} sum {round(sum(segs),2)}')