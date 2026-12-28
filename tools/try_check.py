import sys; sys.path.insert(0,'.')
from apna_circuit import told
for t,w in (("1200 2500 1800 ka loss",[-1200,-2500,-1800]),("500, 700 aur 900 ka nuksaan",[-500,-700,-900]),("600 gaya, ek barabar, 900 aaya",[-600,0,900]),("teen loss 400 650 900",[-400,-650,-900])):
    g=[]
    for _ in range(6):
        try: r=told.find(t,told.ANY_DAY); g.append("ok" if r[0]==w else str(r[:2]))
        except Exception as e: g.append(type(e).__name__)
    print(t,g,flush=True)
