from PIL import Image
import numpy as np,os
PEOPLE="morning tempt call night calm peek onphone rest".split()
S="out/";O="apna_circuit/static/"
for n in "strike expiry callput ways option lot iv selling spread charges orders mind scams pearls voice morning tempt call night calm peek onphone rest".split():
    f=S+n+".png"; 
    if not os.path.exists(f): f=S+"strike.png"; print("placeholder",n)
    a=np.asarray(Image.open(f).convert("RGBA")).astype(np.float32)/255; h,w=a.shape[:2]; al=a[...,3]
    lum=a[...,:3].max(-1); shadow=lum<.02                                             # caught shadow is pure black with alpha
    X=np.linspace(0,1,w)[None,:]*w; Y=np.linspace(0,1,h)[:,None]*h; fall=np.minimum(np.minimum(X,w-X),np.minimum(Y,h-Y))/(.13*w); fall=np.clip(fall,0,1); fall=fall*fall*(3-2*fall)
    al=a[...,3] if n in PEOPLE else np.where(shadow,np.clip((al-.05)/.95,0,1)*fall,al); a[...,3]=al
    Image.fromarray((a*255+.5).astype(np.uint8)).save(O+n+".webp",quality=82,method=6,alpha_quality=80)
print(sum(os.path.getsize(O+n) for n in os.listdir(O) if n.endswith(".webp"))//1024,"KB all")
