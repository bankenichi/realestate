T=0.10; DS=4.20; DN=4.30; D=DS+T+DN
NK=2.10; N3=1.86; HALL=1.80; COL=1.80; MS=3.30; WB2=2.30; NOOK=1.80
LN=1.45; WIC=1.75
Y_CB=DS+T; Y_LN1=Y_CB+LN; Y_LNT=Y_LN1+T; Y_WIC1=Y_CB+WIC; Y_WICT=Y_WIC1+T
B2=D-Y_LNT; MB=D-Y_WICT
W=NK+T+N3+T+HALL+T+WB2+T+COL+T+COL
print("W north-band sum =",round(W,4)," W south =",round(NOOK+MS+DS*0+ (W-NOOK-MS-2*T),4))
# south band: living A + MS + nook + 2T = W  -> A = W - MS - NOOK - 2T
A=W-MS-NOOK-2*T
print("A =",round(A,4)," living =",round(A*DS,3))
rooms=[("Living",0,0,A,DS),("MasterBed",A+T,0,MS,DS),("Nook",A+MS+2*T,0,NOOK,DS),
       ("Kitchen",0,DS+T,NK,DN),("Bed3",NK+T,DS+T,N3,DN),("Hall",NK+T+N3+T,DS+T,HALL,DN),
       ("Bed2",NK+T+N3+T+HALL+T,DS+T,WB2,DN),
       ("Bath2",NK+T+N3+T+HALL+T+WB2+T,Y_LNT,COL,B2),
       ("Laun",NK+T+N3+T+HALL+T+WB2+T,Y_CB,COL,LN),
       ("MBath",NK+T+N3+T+HALL+T+WB2+T+COL+T,Y_WICT,COL,MB),
       ("WIC",NK+T+N3+T+HALL+T+WB2+T+COL+T,Y_CB,COL,WIC)]
net=sum(r[3]*r[4] for r in rooms)
for r in rooms: print(f"  {r[0]:9s} x0={r[1]:7.3f} y0={r[2]:6.3f} w={r[3]:6.3f} d={r[4]:5.3f} A={r[3]*r[4]:7.3f}")
print("NET =",round(net,4))
print("key x: hall",NK+T+N3+T,"..",NK+T+N3+T+HALL," bed2",NK+T+N3+T+HALL+T,"..",NK+T+N3+T+HALL+T+WB2,
      " bathcol",NK+T+N3+T+HALL+T+WB2+T,"..",NK+T+N3+T+HALL+T+WB2+T+COL,
      " mbc ol",NK+T+N3+T+HALL+T+WB2+T+COL+T,"..",W)
print("master x",A+T,"..",A+MS+T," nook x",A+MS+2*T,"..",W)
