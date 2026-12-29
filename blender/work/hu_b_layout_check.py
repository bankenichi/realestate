# HUB layout checker v3 - FINAL tiling
import math
EPS = 1e-6

def area(r): return round((r[2]-r[0])*(r[3]-r[1]), 4)

def overlap(a, b):
    ix = min(a[2],b[2])-max(a[0],b[0]); iy = min(a[3],b[3])-max(a[1],b[1])
    return ix > EPS and iy > EPS and ix*iy > 1e-6

def vover(rect, voids):
    s = 0.0
    for V in voids:
        ix = min(rect[2],V[2])-max(rect[0],V[0]); iy = min(rect[3],V[3])-max(rect[1],V[1])
        if ix > EPS and iy > EPS: s += ix*iy
    return s

def check(rooms, voids, stairs, clear_h=2.70, ceil_h=5.70):
    errs, warns = [], []
    for f in (1,2):
        ks = [k for k,v in rooms.items() if v[4]==f]
        for i in range(len(ks)):
            for j in range(i+1,len(ks)):
                if overlap(rooms[ks[i]][:4], rooms[ks[j]][:4]):
                    errs.append(f"OVERLAP {ks[i]} vs {ks[j]}")
    net1 = sum(area(v[:4]) for v in rooms.values() if v[4]==1 and v[5] not in ("garage","outdoor"))
    net2 = sum(area(v[:4])-vover(v[:4],voids) for v in rooms.values() if v[4]==2 and v[5] not in ("garage","outdoor"))
    net = net1+net2
    if abs(net-100.0)>0.5+EPS: errs.append(f"NET={net:.4f} off by {net-100.0:+.4f} (tolerance +-0.5 per S6.2)")
    g = rooms.get("garage")
    if g:
        ga = area(g[:4])
        if not (30-1e-6<=ga<=36+1e-6): errs.append(f"garage {ga} out of 30-36")
        if (g[2]-g[0])<5.50-EPS or (g[3]-g[1])<5.20-EPS: errs.append("garage below 5.50x5.20")
    for k,v in rooms.items():
        if v[5] in ("garage","outdoor","stair","circ","living"): continue
        w, d = v[2]-v[0], v[3]-v[1]
        if v[5]=="bath":
            if not (min(w,d)>=1.80-EPS and max(w,d)>=2.10-EPS): errs.append(f"{k} bath {w:.2f}x{d:.2f} < 1.80x2.10")
        else:
            if min(w,d) < 1.80-EPS: errs.append(f"{k} width {min(w,d):.2f} < 1.80")
    soft = {"master":(12,14),"mbath":(3.5,4.5),"bed2":(9,11),"bed1":(6,12)}
    for k,(lo,hi) in soft.items():
        if k in rooms:
            a = area(rooms[k][:4])
            if not (lo-0.6 <= a <= hi+0.6): warns.append(f"{k} area {a:.2f} outside soft {lo}-{hi}")
    liv = sum(area(v[:4])-vover(v[:4],voids) for v in rooms.values() if v[4]==2 and v[5]=="living")
    if not (27.0 <= liv <= 34.6): warns.append(f"living total {liv:.2f} outside ~28-34")
    sx0,sy0,sx1,sy1,risers,tread = stairs
    rise = 3.00/risers
    if rise > 0.185+EPS: errs.append(f"riser {rise:.4f} > 0.185")
    if tread < 0.25-EPS: errs.append(f"tread {tread} < 0.25")
    if not (0.90-EPS <= (sx1-sx0) <= 1.00+EPS): errs.append("stair width out of 0.90-1.00")
    if abs((sy1-sy0)-(risers-1)*tread) > 1e-6: errs.append("stair run mismatch")
    i_v = math.ceil((clear_h-2.05)/rise - EPS)
    y_open = sy0 + (i_v-1)*tread
    worst, wi = 99.0, -1
    for i in range(1,risers):
        z = i*rise
        ty0 = sy0+(i-1)*tread
        hr = (ceil_h - z) if ty0 >= y_open-EPS else (clear_h - z)
        if hr < worst: worst, wi = hr, i
    if worst < 2.05-EPS: errs.append(f"stair headroom {worst:.3f} at tread {wi}")
    print(f"NET1={net1:.4f} NET2={net2:.4f} NET={net:.4f} living={liv:.3f} y_open={y_open:.3f} worstHR={worst:.3f}@t{wi}")
    for k,v in sorted(rooms.items()):
        a = area(v[:4]) - (vover(v[:4],voids) if v[4]==2 else 0)
        print(f"  {k:12s} f{v[4]} {v[5]:8s} net={a:7.3f} rect={tuple(round(x,2) for x in v[:4])}")
    for e in errs: print("ERR :", e)
    for w in warns: print("WARN:", w)
    return net, errs, warns

if __name__ == "__main__":
    YI = 10.60
    rooms = {
      "garage":  (0.00,5.00,5.90,YI,1,"garage"),
      "foyer":   (6.00,9.10,7.20,YI,1,"circ"),
      "hall_g":  (6.00,5.00,7.20,9.10,1,"circ"),
      "lobbyA":  (0.00,0.00,1.00,1.00,1,"circ"),
      "lobbyB":  (1.10,0.00,2.10,3.20,1,"circ"),
      "stair":   (0.00,1.00,1.00,5.00,1,"stair"),
      "bed1":    (2.20,0.00,4.10,3.20,1,"bed"),
      "bath1":   (4.20,0.00,6.50,3.20,1,"bath"),
      "hall_m":  (1.10,3.30,4.60,4.90,1,"circ"),
      "study":   (4.70,3.30,7.20,4.90,1,"circ"),
      "living":  (0.00,0.00,7.20,4.90,2,"living"),
      "dining_ext": (3.40,4.90,5.40,6.50,2,"living"),
      "hall_u":  (0.00,5.00,3.40,6.70,2,"circ"),
      "master":  (0.00,6.80,3.40,YI,2,"bed"),
      "mbath":   (3.50,8.50,5.30,YI,2,"bath"),
      "wic":     (3.50,6.60,5.30,8.40,2,"closet"),
      "bed2":    (5.40,5.40,7.20,YI,2,"bed"),
      "living_strip": (5.40,4.90,7.20,5.40,2,"living"),
    }
    voids = [ (0.00,1.70,1.00,5.00),     # stair opening (S6: y0=1.70, x1=1.00)
              (4.70,3.30,7.20,4.90),     # V1 double-height over study nook
              (4.20,0.00,6.50,2.20) ]    # V4 double-height over bath1 south (clerestory)
    stairs = (0.00,1.00,1.00,5.00, 17, 0.25)
    net, errs, warns = check(rooms, voids, stairs)
    print("offset:", round(net-100.0,4))
