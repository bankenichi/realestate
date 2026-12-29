"""R11 A_bp audit: chains, ticks, labels, legend, overall rules, halo pairs, overlaps."""
import json, re, itertools, math

D = json.load(open(r'C:\Users\kenic\AppData\Local\Temp\opencode\r11_dump.json', encoding='utf-8'))

def f(el, k, d=0.0):
    v = el.get(k)
    try:
        return float(v)
    except (TypeError, ValueError):
        return d

def els(sheet, tag):
    return [e for e in D[sheet]['elements'] if e['tag'] == tag]

def lines(sheet):
    return els(sheet, 'line')

def texts(sheet):
    return els(sheet, 'text')

def num(s):
    try:
        return float(s)
    except ValueError:
        return None

# ---------- 1. rail/tick inventory for A_bp ----------
S = 'A_bp'
L = lines(S)
print('== A_bp #444 0.7 lines (chain rails+ticks) ==')
for e in L:
    if e.get('stroke') == '#444' and e.get('stroke-width') in ('0.7', 0.7):
        x1, y1, x2, y2 = f(e,'x1'), f(e,'y1'), f(e,'x2'), f(e,'y2')
        horiz = abs(y1-y2) < 0.01
        length = abs(x2-x1) if horiz else abs(y2-y1)
        print(f"ord{e['ord']} {'H' if horiz else 'V'} ({x1:.1f},{y1:.1f})->({x2:.1f},{y2:.1f}) len={length:.1f}")
