import json
D = json.load(open(r'C:\Users\kenic\AppData\Local\Temp\opencode\r11_dump.json', encoding='utf-8'))

def f(el, k, d=0.0):
    try: return float(el.get(k))
    except (TypeError, ValueError): return d

for S in ('A_bp', 'B_bp', 'A_el', 'B_el'):
    els = D[S]['elements']
    print(f'== {S} circles ==')
    for e in els:
        if e['tag'] == 'circle':
            print(f"ord{e['ord']} c=({f(e,'cx'):.1f},{f(e,'cy'):.1f}) r={e.get('r')} fill={e.get('fill')} stroke={e.get('stroke')}")
