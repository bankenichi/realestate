import json, re
D = json.load(open(r'C:\Users\kenic\AppData\Local\Temp\opencode\r11_dump.json', encoding='utf-8'))
def f(el, k, d=0.0):
    try: return float(el.get(k))
    except (TypeError, ValueError): return d
def T(S):
    return [e for e in D[S]['elements'] if e['tag'] == 'text']
def R(S):
    return [e for e in D[S]['elements'] if e['tag'] == 'rect']

OUT = open(r'C:\Users\kenic\AppData\Local\Temp\opencode\r11_c4_out.txt', 'w', encoding='utf-8')
def P(*a):
    print(*a, file=OUT)

# ---------- Helvetica-ish width estimate (em units) ----------
def est_w(txt, fs):
    wmap = {'|':0.24,' ':0.278,'.':0.278,',':0.278,':':0.278,'-':0.333,'/':0.278,'(':0.333,')':0.333,"'":0.222}
    w = 0.0
    for ch in txt:
        if ch.isdigit(): w += 0.556
        elif ch.isupper(): w += 0.70
        elif ch.islower(): w += 0.52
        else: w += wmap.get(ch, 0.55)
    return w * fs

# ---------- 1) A_bp room labels vs A rooms ----------
A = json.load(open(r'C:\Users\kenic\Documents\realestate\blueprints\opt_A\hero_a_room_schedule.json', encoding='utf-8'))
P('== A_bp room-label check (scale 110 px/m, origin 133,284.5) ==')
atexts = T('A_bp')
for r in A['rooms']:
    cx = 133 + (r['x'] + r['w']/2) * 110
    cy = 284.5 + (r['y'] + r['d']/2) * 110
    x0, y0 = 133 + r['x']*110, 284.5 + r['y']*110
    x1, y1 = x0 + r['w']*110, y0 + r['d']*110
    cands = [e for e in atexts if abs(f(e,'x')-cx) <= 3 and cy-12 <= f(e,'y') <= cy+12]
    descs = [(e['ord'], round(f(e,'x'),1), round(f(e,'y'),1), e.get('fill'), e.get('text')) for e in cands]
    inside = all(x0-2 <= f(e,'x') <= x1+2 and y0-2 <= f(e,'y') <= y1+2 for e in cands) if cands else False
    P(f"{r['name']}: center=({cx:.1f},{cy:.1f}) rect=({x0:.1f},{y0:.1f})-({x1:.1f},{y1:.1f}) labels={descs} inside={inside}")

# ---------- 2) B_bp room labels vs rooms[].rect_m ----------
B = json.load(open(r'C:\Users\kenic\Documents\realestate\blueprints\opt_B\hero_b_room_schedule.json', encoding='utf-8'))
P('== B_bp room-label check (scale 44 px/m; GF origin 96,90; UF origin 590.8,90) ==')
btexts = T('B_bp')
for r in B['rooms']:
    ox, oy = (96.0, 90.0) if r['floor'] == '1' else (590.8, 90.0)
    x0, y0, x1, y1 = r['rect_m']
    px = (ox + x0*44, oy + y0*44, ox + x1*44, oy + y1*44)
    cx, cy = (px[0]+px[2])/2, (px[1]+px[3])/2
    cands = [e for e in btexts if abs(f(e,'x')-cx) <= 3 and cy-14 <= f(e,'y') <= cy+14 and (e.get('fill') in ('#333','#0a6e6e'))]
    descs = [(e['ord'], round(f(e,'x'),1), round(f(e,'y'),1), e.get('fill'), e.get('text')) for e in cands]
    P(f"F{r['floor']} {r['name']}: center=({cx:.1f},{cy:.1f}) labels={descs}")

# ---------- 3) A_el full texts + panel rects ----------
P('== A_el panel rects ==')
arects = [e for e in R('A_el') if e.get('stroke') == '#3a3a3a' and f(e,'width') > 100]
for e in arects:
    P(f"ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) {f(e,'width'):.1f}x{f(e,'height'):.1f}")
P('== A_el panel-rect overlap / containment (sheet 1100x2496, bottom margin 60) ==')
for i in range(len(arects)):
    for j in range(i+1, len(arects)):
        a, b = arects[i], arects[j]
        ax0, ay0 = f(a,'x'), f(a,'y'); ax1, ay1 = ax0+f(a,'width'), ay0+f(a,'height')
        bx0, by0 = f(b,'x'), f(b,'y'); bx1, by1 = bx0+f(b,'width'), by0+f(b,'height')
        if ax0 < bx1 and bx0 < ax1 and ay0 < by1 and by0 < ay1:
            P(f'OVERLAP ord{a["ord"]} x ord{b["ord"]}')
for e in arects:
    x1, y1 = f(e,'x')+f(e,'width'), f(e,'y')+f(e,'height')
    if f(e,'x') < 0 or f(e,'y') < 0 or x1 > 1100 or y1 > 2496-60+0.01:
        P(f'OUTSIDE/MARGIN ord{e["ord"]} ends ({x1:.1f},{y1:.1f})')
P('== A_el all texts ==')
for e in T('A_el'):
    tr = e.get('transform','')
    P(f"ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) fs={e.get('font-size')} anc={e.get('text-anchor')} rot={'Y' if 'rotate' in tr else 'N'} fill={e.get('fill')} strk={e.get('stroke')} :: {e.get('text')}")

# ---------- 4) B_el full dump ----------
P('== B_el rects (stroke #3a3a3a or fill #f6f4ef) ==')
for e in R('B_el'):
    if e.get('stroke') == '#3a3a3a' or e.get('fill') == '#f6f4ef':
        P(f"ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) {f(e,'width'):.1f}x{f(e,'height'):.1f} fill={e.get('fill')} stroke={e.get('stroke')}")
P('== B_el all texts ==')
for e in T('B_el'):
    tr = e.get('transform','')
    P(f"ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) fs={e.get('font-size')} anc={e.get('text-anchor')} rot={'Y' if 'rotate' in tr else 'N'} fill={e.get('fill')} strk={e.get('stroke')} :: {e.get('text')}")

# ---------- 5) B_el schedule rows vs JSON ----------
P('== B_el schedule rows vs hero_b_room_schedule.json ==')
cols = [96, 613, 1130, 1647, 2164, 2681, 3198]
rows = {}
for e in T('B_el'):
    x = f(e,'x'); y = f(e,'y')
    if 110 <= y <= 540:
        for ci, cx in enumerate(cols):
            if abs(x-cx) < 1:
                rows.setdefault(round(y), {})[ci] = e.get('text')
doors = B['door_schedule']; wins = B['window_schedule']
cw = B['wall_key_crosswalk']
expect = []
for d in doors:
    wall = cw.get(d['wall'], d['wall'])
    expect.append([d['name'], wall, d['kind'], f"{d['a']:.2f}-{d['b']:.2f}", f"{d['b']-d['a']:.2f}", f"{d['z0']:.2f}", f"{d['z1']:.2f}"])
for w_ in wins:
    wall = cw.get(w_['wall'], w_['wall'])
    expect.append([w_['name'], wall, w_['kind'], f"{w_['a0']:.2f}-{w_['a1']:.2f}", f"{w_['a1']-w_['a0']:.2f}", f"{w_['z0']:.2f}", f"{w_['z1']:.2f}"])
ids = [f"D{i+1}" for i in range(len(doors))] + [f"W{i+1}" for i in range(len(wins))]
sheet_rows = sorted(rows.items())
P(f'schedule rows found: {len(sheet_rows)}; expect {len(expect)} (D1..D{len(doors)}, W1..W{len(wins)})')
for k, (y, cells) in enumerate(sheet_rows):
    exp = expect[k] if k < len(expect) else None
    got = [cells.get(i) for i in range(7)]
    # ID column in sheet is D#/W#; expect[0] is name -> compare cols 1..6
    ok = exp is not None and got[1:] == exp[1:]
    if not ok:
        P(f'MISMATCH row y={y} id={got[0]} got={got} expect_name={exp[0] if exp else None} expect={exp[1:] if exp else None}')
P('row-by-row compare done (mismatches listed above, if none: all 27 rows match)')

# ---------- 6) halo twins for A_bp / A_el / B_el ----------
P('== halo twin check ==')
for S in ('A_bp','A_el','B_el'):
    ts = T(S)
    halos = [e for e in ts if e.get('stroke') == '#ffffff']
    bad = 0
    for e in halos:
        twin = any(o is not e and o.get('text') == e.get('text') and abs(f(o,'x')-f(e,'x')) < 0.01 and abs(f(o,'y')-f(e,'y')) < 0.01 and o.get('fill') not in ('none', None) for o in ts)
        if not twin:
            bad += 1; P(f'{S} UNPAIRED ord{e["ord"]} {e.get("text")}')
    P(f'{S}: halo texts={len(halos)} unpaired={bad}')

# ---------- 7) pitch collision checks ----------
P('== schedule-text collision checks ==')
def colcheck(S, colx, ylo, yhi, pitch, tol=4.0):
    ts = [e for e in T(S) if ylo <= f(e,'y') <= yhi]
    worst = None
    for e in ts:
        x = f(e,'x'); txt = e.get('text',''); fs = float(e.get('font-size',0) or 0)
        w = est_w(txt, fs)
        # which column does x belong to?
        ci = min(range(len(colx)), key=lambda i: abs(x-colx[i]))
        if abs(x-colx[ci]) > 1: continue
        nxt = colx[ci+1] if ci+1 < len(colx) else None
        if nxt is not None:
            gap = nxt - (x + w)
            if worst is None or gap < worst[0]:
                worst = (gap, e['ord'], txt[:40], round(x+w,1), nxt)
    P(f'{S} cols={colx} y[{ylo},{yhi}]: tightest gap={worst}')
colcheck('A_el', [90,502,914], 100, 170, 412)
colcheck('B_el', cols, 100, 540, 517)
colcheck('A_bp', [100,717,1334], 1690, 1830, 617)
OUT.close()
print('done')