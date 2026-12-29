import json, re, unicodedata
D = json.load(open(r'C:\Users\kenic\AppData\Local\Temp\opencode\r11_dump.json', encoding='utf-8'))

def f(el, k, d=0.0):
    try: return float(el.get(k))
    except (TypeError, ValueError): return d

def texts(S):
    return [e for e in D[S]['elements'] if e['tag'] == 'text']

print('===== B_bp D/W tags =====')
for e in texts('B_bp'):
    t = e.get('text', '')
    if re.fullmatch(r'D\d{1,2}', t) or re.fullmatch(r'W\d{1,2}', t):
        print(f"ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) {t}")
print('===== A_bp D/W tags =====')
for e in texts('A_bp'):
    t = e.get('text', '')
    if re.fullmatch(r'D\d{1,2}', t) or re.fullmatch(r'W\d{1,2}', t):
        print(f"ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) {t}")
print('===== B_bp halo twins check (white-stroke texts must have same-coord twin) =====')
halos = [e for e in texts('B_bp') if e.get('stroke') == '#ffffff']
for e in halos:
    twin = any(o is not e and o.get('text') == e.get('text') and abs(f(o,'x')-f(e,'x')) < 0.01 and abs(f(o,'y')-f(e,'y')) < 0.01 and o.get('fill') not in ('none', None) for o in texts('B_bp'))
    if not twin: print('UNPAIRED', e['ord'], e.get('text'))
print('halo texts B_bp:', len(halos), 'all paired:', all(any(o is not e and o.get('text')==e.get('text') and abs(f(o,'x')-f(e,'x'))<0.01 and abs(f(o,'y')-f(e,'y'))<0.01 and o.get('fill') not in ('none',None) for o in texts('B_bp')) for e in halos))
print('===== A_bp/B_bp legend key lines + panel titles =====')
for S in ('A_bp','B_bp'):
    print('--', S, 'texts y>1330 or legend-ish (A) / schedule rows:')
    for e in texts(S):
        y = f(e,'y')
        t = e.get('text','')
        if S == 'A_bp' and y > 1330:
            print(f"ord{e['ord']} ({f(e,'x'):.1f},{y:.1f}) fs={e.get('font-size')} :: {t}")
print('===== A_el panel titles =====')
for e in texts('A_el'):
    t = e.get('text','')
    fs = float(e.get('font-size', 0) or 0)
    if fs >= 9 and f(e,'y') < 2400:
        print(f"ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) fs={fs} fill={e.get('fill')} :: {t}")
print('===== B_el panel titles =====')
for e in texts('B_el'):
    t = e.get('text','')
    fs = float(e.get('font-size', 0) or 0)
    if fs >= 9:
        print(f"ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) fs={fs} fill={e.get('fill')} :: {t}")