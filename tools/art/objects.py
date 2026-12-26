from kit import *
import time,random
def pay(f,x0,x1,be,y=0,depth=1.6,n=1,lossleft=True,base=.0,kinks=()):
    """One profit-and-loss shape. f gives the height; be is where the colour changes."""
    xs=sorted({x0,x1,be,*kinks,*([x0+(x1-x0)*i/40 for i in range(41)] if n>1 else [])})
    for a,b,h in ((x0,be-.012,LOSS if lossleft else GAIN),(be+.012,x1,GAIN if lossleft else LOSS)):
        t=[x for x in xs if a<x<b]; p=[(a,base),(b,base),(b,f(b))]+[(x,f(x)) for x in reversed(t)]+[(a,f(a))]; prism(p,y,depth,mat(h))
gold=lambda x,z,y=0,r=.26: ball(x,y,z+r,r,mat(GOLD,.12,0,1))
def ways():
    for i,(l,over) in enumerate(((1.7,0),(3,0),(3,0),(3,1),(3,1))):
        y=1.6-i*.8; box(-2.4+l/2,y,.22,l,.5,.44,mat('#f0a3bb' if not over else LOSS),.05)
        if over: prism([(.62,.0),(2.2,0),(2.75,.22),(2.2,.44),(.62,.44)],y,.5,mat(LOSS))
    box(.6,0,.62,.05,4.3,1.24,mat('#dfe9ec',.05,0,1,.92),.01)
    return 6.6,(0,0,.3)
def option():
    for i in range(7): h=2.3*(1-i/7.6)**1.15+.12; box(-2.5+i*.72,0,h/2,.52,1.3,h,mat(GAIN),.05)
    box(2.65,0,1.25,.14,1.9,2.5,mat(LOSS),.04); return 6.6,(0,0,.95)
def callput():
    g=lambda x:.24+max(0,x)*.95; pay(g,-1.5,1.5,.3,-1.05,1.1,kinks=(0,)); pay(lambda x:.24+max(0,-x)*.95,-1.5,1.5,-.3,1.15,1.1,lossleft=False,kinks=(0,)); gold(.95,g(.95)+.09,-1.05,.22); gold(-.95,g(.95)+.09,1.15,.22); return 5.8,(0,0,.7)
def lot():
    box(0,0,.09,5.5,2.35,.18,mat(WHITE,.35),.08)
    for i in range(65): ball(-2.4+i%13*.4,-.8+i//13*.4,.34,.175,mat(LOSS if i else GOLD,.15,0,1))
    return 6.6,(0,0,.1)
def strike():
    g=lambda x:.28+max(0,x)*1.05; pay(g,-2.3,2.1,.42,0,1.6,kinks=(0,)); box(0,0,1.0,.035,2.1,2.0,mat('#dfe9ec',.05,0,1,.92),.008); box(.42,0,1.0,.035,2.1,2.0,mat('#f7d58d',.05,0,1,.85),.008); gold(.21,g(.21)+.05,-.45,.2); return 6.3,(0,0,.85)
def bs(x,d):
    if d<=0: return max(0,x)
    n=lambda q:.5*(1+math.erf(q/2**.5)); s=.62*d**.5; return x*n(x/s)+s*math.exp(-(x/s)**2/2)/(2*math.pi)**.5
def expiry():
    for i in range(7):
        d=(1-i/6)**1.3; f=lambda x:.26+bs(x,d)*1.02; pay(f,-2.0,1.9,.25-(.0 if 0 else 0),1.75-i*.58,.42,2)
    for i in (0,3,6): gold(.12,.26+bs(.12,(1-i/6)**1.3)*1.02+.02,1.75-i*.58,.2)
    return 6.6,(0,0,.65)
def iv():
    ball(-1.05,0,1.32,1.32,mat(GAIN,.1,0,1)); ball(1.55,-.2,.46,.46,mat(LOSS,.1,0,1)); 
    for i in range(3): torus(1.36,.022,mat(WHITE)).matrix_world.translation=(-1.05,0,1.32); bpy.context.scene.collection.objects[-1].rotation_euler=(math.pi/2,0,i*math.pi/3)
    torus(.95,.03,mat('#e58aa5'),z=.03).location=(1.55,-.2,0); torus(1.32,.03,mat('#e58aa5'),z=.03).location=(1.55,-.2,0); return 6.4,(0,0,.95)
def selling():
    g=lambda x:2.35-max(0,x+.5)*1.02; pay(g,-2.4,1.75,-.05,0,1.6,lossleft=False,kinks=(-.5,)); gold(-.72,2.35,0,.27); return 6.4,(0,0,1.05)
def spread():
    g=lambda x:.32+min(1.35,max(0,x+.6)*1.1); pay(g,-2.4,2.4,-.05,0,1.6,kinks=(-.6,.627)); gold(1.4,1.67,0,.27); return 6.4,(0,0,.8)
def charges():
    m=mat(GOLD,.22,.0,1)
    for i in range(8):
        for k in range(i+1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=72,radius=.31,depth=.13,location=(-2.45+i*.7+random.uniform(-.02,.02),random.uniform(-.02,.02),.075+k*.145)); o=bpy.context.object; o.data.materials.append(m); q=o.modifiers.new('b','BEVEL'); q.width=.025; q.segments=3; q.limit_method='ANGLE'
            for p in o.data.polygons: p.use_smooth=len(p.vertices)==4
    box(0,.0,-.0,5.9,1.0,.02,mat(LOSS),.0); return 6.6,(0,0,.45)
def orders():
    prism([(-2.6,0),(-.55,0),(-.55,1.7),(-2.6,2.25)],0,1.4,mat(GAIN)); prism([(.55,0),(2.6,0),(2.6,.22),(.55,.6)],0,1.4,mat(LOSS)); box(.05,0,1.42,5.6,.035,.035,mat(INK),.01).location.y=-.78; gold(.75,.98,0,.27); gold(.0,1.62,0,.0001); return 6.6,(0,0,.85)
def mind():
    x=-2.55
    for i,(z,r) in enumerate(((.5,0),(.62,0),(.95,2),(1.35,-4),(1.85,9))): box(x+z/2,0,z/2+(.13 if r==9 else .02 if r else 0),z*.94,z*.94,z*.94,mat('#9fc9cf' if i<2 else LOSS),.05,(0,math.radians(r),math.radians(r*1.5))); x+=z*.98+.03
    return 6.7,(0,0,.65)
def scams():
    for i in range(20):
        a,b=i%5,i//5; x,y=-1.9+a*.95,1.45-b*.95
        if i==12: box(x,y,.62,.62,.12,1.0,mat(GOLD,.15,0,1),.05,(math.radians(-8),0,0))
        else: box(x,y,.06,.62,.9,.1,mat('#8fa9b3' if i%3 else '#a9bfc7',.4),.03,(0,0,math.radians(random.uniform(-7,7))))
    return 6.0,(0,0,.1)
def pearls():
    random.seed(4); up=set(random.sample(range(100),12))
    for i in range(100): ball(-2.7+i%10*.6,-2.7+i//10*.6,.27,.262,mat(GAIN2 if i in up else LOSS,.13,0,1))
    return 7.6,(0,0,.1)
GAIN2='#8fe0e0'
def voice():
    P=json.load(open('peaks.json')); torus(1.55,.17,mat(WHITE,.2),z=.17); torus(1.55,.19,mat(GOLD,.15,0,1),.8,z=.2)
    for i,v in enumerate(P): a=math.pi/2-i/len(P)*2*math.pi; l=.12+v; r=1.95+l/2; box(math.cos(a)*r,math.sin(a)*r,.09,l,.055,.18,mat(WHITE,.25),.02,(0,0,a))
    return 7.0,(0,0,0)
ALL=dict(strike=strike,expiry=expiry,callput=callput,ways=ways,option=option,lot=lot,iv=iv,selling=selling,spread=spread,charges=charges,orders=orders,mind=mind,scams=scams,pearls=pearls,voice=voice)
import os
for n in sys.argv[1:] or ALL:
    t=time.time(); random.seed(2); s=reset(); floor(); sc,to=ALL[n](); big=n in('pearls','voice')
    shoot(s,'tmp_'+n,1080 if big else 1000,1080 if big else 750,sc*(1.0),to,yaw=-24 if big else -30,pitch=50 if n=='voice' else 46 if n in('pearls','scams','lot') else 30,samples=44); os.replace(f'tmp_{n}.png',f'{n}.png'); print(n,round(time.time()-t),flush=True)
