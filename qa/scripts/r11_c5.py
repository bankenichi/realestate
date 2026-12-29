import json, re, os
D = json.load(open(r'C:\Users\kenic\AppData\Local\Temp\opencode\r11_dump.json', encoding='utf-8'))
def f(el, k, d=0.0):
    try: return float(el.get(k))
    except (TypeError, ValueError): return d

print('== A_bp texts: room-name candidates + white-halo list ==')
names = ('Living','Master','Suite','Kitchen','Bedroom','Hall','Laundry','Bath','WIC','Terrace','Foyer','Study')
for e in D['A_bp']['elements']:
    if e['tag'] == 'text':
        t = e.get('text','')
        if any(n in t for n in names):
            print(f"NAME ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) fs={e.get('font-size')} fill={e.get('fill')} :: {t}")
print('== A_bp white-stroke texts (ord order) ==')
for e in D['A_bp']['elements']:
    if e['tag'] == 'text' and e.get('stroke') == '#ffffff':
        print(f"ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) :: {e.get('text')}")
print('== B_bp Great Room lines ==')
for e in D['B_bp']['elements']:
    if e['tag'] == 'text' and 'Great' in e.get('text',''):
        print(f"ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) fs={e.get('font-size')} fill={e.get('fill')} :: {e.get('text')}")
print('== B_el panel-rect pairwise overlap (auto) ==')
panels = [e for e in D['B_el']['elements'] if e['tag']=='rect' and e.get('stroke')=='#3a3a3a' and e.get('fill')=='none']
print('panel count:', len(panels))
for i in range(len(panels)):
    for j in range(i+1, len(panels)):
        a,b = panels[i], panels[j]
        ax0,ay0 = f(a,'x'),f(a,'y'); ax1,ay1 = ax0+f(a,'width'),ay0+f(a,'height')
        bx0,by0 = f(b,'x'),f(b,'y'); bx1,by1 = bx0+f(b,'width'),by0+f(b,'height')
        if ax0<bx1 and bx0<ax1 and ay0<by1 and by0<ay1:
            print('OVERLAP', a['ord'], b['ord'])
# containment in sheet 3336x1648, bottom margin 60 -> content <= 1588
for e in panels:
    x1,y1 = f(e,'x')+f(e,'width'), f(e,'y')+f(e,'height')
    if x1 > 3336 or y1 > 1648-60+0.01 or f(e,'x')<0 or f(e,'y')<0:
        print('OUTSIDE', e['ord'], x1, y1)
print('B_el panel check done')
print('== hero_a_plan.svg references across repo ==')
root = r'C:\Users\kenic\Documents\realestate'
skip = {'.git','node_modules','vendor'}
for dirpath, dirnames, filenames in os.walk(root):
    dirnames[:] = [d for d in dirnames if d not in skip]
    for fn in filenames:
        if fn.endswith(('.py','.js','.mjs','.md','.json','.html')):
            p = os.path.join(dirpath, fn)
            try: s = open(p, encoding='utf-8', errors='ignore').read()
            except Exception: continue
            if 'hero_a_plan' in s:
                for m in re.finditer(r'.{0,60}hero_a_plan.{0,60}', s):
                    print(p.replace(root,'.'), '::', m.group(0).replace('\n',' '))