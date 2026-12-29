import re, json
# raw-byte verification of B_bp D2/W1 overlap + D4 tag
s = open(r'C:\Users\kenic\Documents\realestate\blueprints\opt_B\hero_b_blueprint.svg', encoding='utf-8').read()
print('== raw text elements containing >D2< or >W1< or >D4< ==')
for m in re.finditer(r'<text[^>]*>[^<]*</text>', s):
    t = m.group(0)
    if re.search(r'>\s*(D2|W1|D4)\s*<', t):
        print(t)
# A room schedule full
a = json.load(open(r'C:\Users\kenic\Documents\realestate\blueprints\opt_A\hero_a_room_schedule.json', encoding='utf-8'))
print('== A rooms ==')
for r in a['rooms']:
    print(r['name'], r['x'], r['y'], r['w'], r['d'])
print('A keys:', list(a.keys()))
if 'door_schedule' in a: print('A doors:', json.dumps(a['door_schedule']))
if 'window_schedule' in a: print('A windows:', json.dumps(a['window_schedule']))
# B_bp full text list (utf8) -> file
D = json.load(open(r'C:\Users\kenic\AppData\Local\Temp\opencode\r11_dump.json', encoding='utf-8'))
def f(el, k, d=0.0):
    try: return float(el.get(k))
    except (TypeError, ValueError): return d
with open(r'C:\Users\kenic\AppData\Local\Temp\opencode\r11_b3_utf8.txt', 'w', encoding='utf-8') as fh:
    for e in D['B_bp']['elements']:
        if e['tag'] == 'text':
            tr = e.get('transform', '')
            fh.write(f"ord{e['ord']} ({f(e,'x'):.1f},{f(e,'y'):.1f}) fs={e.get('font-size')} anc={e.get('text-anchor')} rot={'Y' if 'rotate' in tr else 'N'} fill={e.get('fill')} strk={e.get('stroke')} :: {e.get('text')}\n")
print('B_bp text dump written')