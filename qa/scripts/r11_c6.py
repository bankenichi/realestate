import json
D = json.load(open(r'C:\Users\kenic\AppData\Local\Temp\opencode\r11_dump.json', encoding='utf-8'))
def f(el, k, d=0.0):
    try: return float(el.get(k))
    except (TypeError, ValueError): return d

print('== A_bp S-tag texts ==')
for e in D['A_bp']['elements']:
    if e['tag'] == 'text' and e.get('text') in ('S1','S2'):
        print(f"ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) fs={e.get('font-size')} fill={e.get('fill')}")

print('== B_bp #444 chain lines grouped (rails H len>100, ticks) ==')
els = D['B_bp']['elements']
rails = []
ticks = []
for e in els:
    if e['tag'] != 'line' or e.get('stroke') != '#444':
        continue
    x1,y1,x2,y2 = f(e,'x1'),f(e,'y1'),f(e,'x2'),f(e,'y2')
    horiz = abs(y1-y2) < 0.01
    ln = abs(x2-x1) if horiz else abs(y2-y1)
    if horiz and ln > 100:
        rails.append(('H', y1, min(x1,x2), max(x1,x2), e['ord']))
    elif not horiz and ln > 100:
        rails.append(('V', x1, min(y1,y2), max(y1,y2), e['ord']))
    else:
        ticks.append((e['ord'], 'H' if horiz else 'V', x1, y1, x2, y2, ln))
for r in sorted(rails, key=lambda r: (r[0], r[1])):
    print('RAIL', r)
# group ticks by rail line
for r in sorted(rails, key=lambda r: (r[0], r[1])):
    if r[0] == 'H':
        gt = [t for t in ticks if abs(t[2]-t[4]) < 0.01 and abs(t[3]-r[1]) < 0.01 or (abs(t[2]-t[4]) < 0.01 and abs(t[3]-r[1]) < 13)]
        xs = sorted(set(round(t[2],1) for t in gt))
        segs = [round((b-a)/44, 2) for a, b in zip(xs, xs[1:])]
        print(f"H rail y={r[1]} x {r[2]}..{r[3]} ticks@{xs}")
        print(f"   segs={segs} sum={round(sum(segs),2)}")
    else:
        gt = [t for t in ticks if abs(t[2]-r[1]) < 13]
        ys = sorted(set(round(t[3],1) for t in gt))
        segs = [round((b-a)/44, 2) for a, b in zip(ys, ys[1:])]
        print(f"V rail x={r[1]} y {r[2]}..{r[3]} ticks@{ys}")
        print(f"   segs={segs} sum={round(sum(segs),2)}")
print('== B_bp chain label texts (fs 6.5/7 fill #667 or #333, near rails) ==')
for e in els:
    if e['tag'] == 'text' and e.get('font-size') in ('6.5','7','6'):
        y = f(e,'y'); x = f(e,'x')
        if y < 88 or (740 < y < 790) or x < 92 or x > 1000:
            tr = e.get('transform','')
            print(f"ord{e['ord']} ({x:.1f},{y:.1f}) fs={e.get('font-size')} rot={'Y' if 'rotate' in tr else 'N'} fill={e.get('fill')} :: {e.get('text')}")