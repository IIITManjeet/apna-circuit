from kit import *
SKIN,HAIR,SHIRT,SCARF,PURP,HORN='#b9713f','#17162b','#f0a21c','#b8203f','#5b2a86','#d9b98a'
def parent(objs,loc=(0,0,0),rot=(0,0,0),k=1):
    e=bpy.data.objects.new('e',None); bpy.context.scene.collection.objects.link(e)
    for o in objs:
        if o.parent is None: o.parent=e
    e.location=loc; e.rotation_euler=[math.radians(a) for a in rot]; e.scale=(k,)*3; return e
def egg(x,y,z,sx,sy,sz,m,rot=(0,0,0)):
    o=ball(x,y,z,1,m); o.scale=(sx,sy,sz); o.rotation_euler=[math.radians(a) for a in rot]; return o
def tube(pts,r,m,taper=None,res=10):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=8; c.use_fill_caps=True; c.resolution_u=16; s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for i,(p,b) in enumerate(zip(pts,s.bezier_points)): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'; b.radius=taper[i] if taper else 1
    o=bpy.data.objects.new('c',c); c.materials.append(m); bpy.context.scene.collection.objects.link(o); return o
def fuse(objs,m,voxel=.035,smooth=6):
    """Melts several shapes into one smooth sculpted piece."""
    bpy.context.view_layer.update(); b=bmesh.new(); dg=bpy.context.evaluated_depsgraph_get()
    for o in objs:
        e=o.evaluated_get(dg); me=e.to_mesh(); t=bmesh.new(); t.from_mesh(me); t.transform(o.matrix_world); tmp=bpy.data.meshes.new('t'); t.to_mesh(tmp); b.from_mesh(tmp); t.free(); e.to_mesh_clear()
    me=bpy.data.meshes.new('f'); b.to_mesh(me); b.free()
    for o in objs: bpy.data.objects.remove(o,do_unlink=True)
    o=bpy.data.objects.new('f',me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    q=o.modifiers.new('r','REMESH'); q.mode='VOXEL'; q.voxel_size=voxel; q.use_smooth_shade=True; z=o.modifiers.new('s','SMOOTH'); z.iterations=smooth; z.factor=.6; return o
def eye(x,y,z,r,m_white,look=(0,0),lid=0,lidm=None,iris='#4a2411'):
    out=[egg(x,y,z,r,r*.62,r*1.12,m_white)]; ix,iz=x+look[0]*r*.38,z+look[1]*r*.38; out+=[egg(ix,y-r*.47,iz,r*.52,r*.2,r*.55,mat(iris,.15)),egg(ix,y-r*.6,iz,r*.27,r*.13,r*.29,mat('#0c0a12',.1,0,1)),egg(ix-r*.16,y-r*.7,iz+r*.2,r*.1,r*.06,r*.1,mat('#ffffff',.1))]
    if lid: out.append(egg(x,y-.004,z+r*(1.02-lid*.9),r*1.1,r*.74,r*.62,lidm))
    return out
def bablu(mood='calm',look=(0,0),up=0):
    """A bust, facing the camera (towards minus y)."""
    sk=mat(SKIN,.42,0,.25); h=mat(HAIR,.2,0,1); w=mat('#fbf8f2',.2,0,.8); O=[]
    O+=[fuse([egg(0,0,1.62,.62,.58,.74,sk),egg(0,-.05,1.3,.5,.5,.45,sk),egg(-.62,.02,1.6,.11,.1,.18,sk),egg(.62,.02,1.6,.11,.1,.18,sk),egg(0,.02,.85,.26,.26,.4,sk)],sk,.03,8)]
    # shirt, collar, scarf
    sh=mat(SHIRT,.5,0,.2); O.append(fuse([egg(0,.06,.12,.78,.46,.62,sh),egg(0,.06,-.5,.74,.46,.8,sh),egg(-.72,.06,.2,.3,.32,.3,sh),egg(.72,.06,.2,.3,.32,.3,sh),*[egg(q*.88,.03,-.35,.25,.28,.62,sh,(0,-q*8,0)) for q in(-1,1) if q!=up]],sh,.04,14))
    for z in(-.02,-.34): O.append(egg(0,-.44 if z>-.1 else -.45,z,.05,.03,.05,mat('#fbf8f2',.2,0,.8)))
    t=torus(.36,.17,mat(SCARF,.6,0,.1)); t.scale=(1.1,.98,1); t.location=(0,0,.82); t.rotation_euler=(math.radians(9),0,0); O.append(t); O+=[egg(.2,-.42,.46,.16,.09,.36,mat(SCARF,.6,0,.1),(0,10,0)),egg(-.03,-.45,.52,.14,.09,.3,mat('#971a34',.6,0,.1),(0,-8,0))]
    # hair: cap, sides, quiff
    q=[egg(0,.13,1.9,.66,.6,.56,h),egg(-.55,.08,1.78,.13,.33,.32,h),egg(.55,.08,1.78,.13,.33,.32,h)]
    for x,z,k,r in ((-.38,2.2,.27,-24),(-.14,2.34,.32,-10),(.14,2.4,.34,6),(.4,2.26,.28,28)): q.append(egg(x,-.24,z,k,.32,.24,h,(-16,r,0)))
    q+=[egg(.02,-.28,2.5,.42,.26,.2,h,(-10,10,0)),egg(.34,-.3,2.56,.2,.2,.13,h,(-10,34,0))]; O.append(fuse(q,h,.03,18))
    sad={'calm':0,'worry':1,'asleep':0,'angry':-1}[mood]; closed=mood=='asleep'
    for s in(-1,1):
        if closed: O.append(tube([(s*.37,-.5,1.66),(s*.25,-.565,1.61),(s*.13,-.565,1.66)],.02,h))
        else: O+=eye(s*.25,-.46,1.68,.17,w,look,.06 if mood=='calm' else 0 if mood=='worry' else .42,sk)
        a=(s*.42,-.5,1.9+(-.05 if sad>0 else .07 if sad<0 else .02)); b=(s*.27,-.57,1.955+(.02 if sad>0 else .06 if sad==0 else 0)); c=(s*.1,-.58,1.92+(.09 if sad>0 else -.07 if sad<0 else .05)); O.append(tube([a,b,c],.045,h,(.5,1,.9)))
    O+=[egg(0,-.63,1.5,.1,.13,.12,sk),egg(-.075,-.58,1.46,.06,.07,.055,sk),egg(.075,-.58,1.46,.06,.07,.055,sk)]
    for s in(-1,1): O.append(tube([(0,-.62,1.36),(s*.16,-.61,1.33),(s*.32,-.53,1.33),(s*.43,-.44,1.44)],.075,h,(.95,1.1,.7,.16)))
    if mood=='worry': O+=[egg(0,-.515,1.17,.11,.05,.1,mat('#5a1420',.4)),egg(-.5,-.42,1.98,.05,.05,.08,mat('#bfe6f5',.05,0,1,.5)),egg(.53,-.36,1.72,.045,.045,.075,mat('#bfe6f5',.05,0,1,.5))]
    elif mood=='angry': O.append(tube([(-.12,-.53,1.18),(0,-.55,1.2),(.12,-.53,1.18)],.022,mat('#5a1420',.4)))
    else: O.append(tube([(-.19,-.5,1.235),(0,-.55,1.155),(.19,-.5,1.235)],.028,mat('#7a2a2a',.4)))
    return O
def lalach(k=1):
    p=mat(PURP,.25,0,.8); d=mat('#34124f',.3,0,.8); cl=mat('#7d1440',.35,0,.6); O=[fuse([egg(0,0,1.6,.6,.52,.78,p),egg(0,-.12,1.12,.36,.38,.34,p),egg(-.68,.0,1.72,.32,.07,.16,p,(0,26,0)),egg(.68,.0,1.72,.32,.07,.16,p,(0,-26,0)),egg(0,.05,.75,.26,.24,.4,p)],p,.03,6),fuse([egg(0,.1,.0,.95,.5,.6,cl),egg(0,.1,-.7,.95,.5,.9,cl),egg(-.85,.1,.1,.34,.36,.34,cl),egg(.85,.1,.1,.34,.36,.34,cl)],cl,.045,14)]
    for s in(-1,1):
        O+=[tube([(s*.3,-.05,2.2),(s*.6,-.08,2.5),(s*.68,-.12,2.9),(s*.42,-.16,3.15)],.15,mat(HORN,.3,0,.6),(1,.8,.5,.08)),egg(s*.24,-.44,1.72,.17,.09,.085,mat('#ffc526',.15,0,1),(0,s*20,0)),egg(s*.22,-.52,1.72,.045,.04,.085,mat('#1a0626',.2)),tube([(s*.46,-.42,1.96),(s*.26,-.52,1.86),(s*.07,-.54,1.76)],.05,d,(.4,1,1)),tube([(0,-.53,1.4),(s*.2,-.53,1.33),(s*.42,-.44,1.38),(s*.55,-.38,1.56),(s*.44,-.42,1.66)],.06,mat('#17081f',.2,0,1),(1,1.1,.8,.5,.15))]
    O+=[egg(0,-.56,1.55,.075,.13,.14,p,(12,0,0)),tube([(-.26,-.45,1.24),(0,-.54,1.13),(.26,-.45,1.24)],.045,mat('#fbf8f2',.2,0,.8),(.4,1,.4)),tube([(0,-.44,.95),(0,-.5,.7),(.02,-.42,.45)],.1,mat('#17081f',.2,0,1),(1,.7,.1))]
    return O

def phone(side,m):
    """A handset held at one ear, with the hand."""
    x=side*.7; O=[tube([(x+side*.02,-.18,1.98),(x+side*.2,-.24,1.6),(x-side*.06,-.42,1.22)],.085,m),egg(x-side*.03,-.16,1.96,.16,.14,.15,m,(0,side*24,0)),egg(x-side*.12,-.44,1.2,.16,.14,.14,m,(20,-side*20,0))]
    sk=mat(SKIN,.42,0,.25); O.append(fuse([egg(x+side*.2,-.22,1.55,.17,.14,.2,sk)]+[egg(x+side*.08,-.36,1.68-i*.105,.15,.07,.06,sk,(0,0,side*18)) for i in range(4)],sk,.02,4)); sh=mat(SHIRT,.5,0,.2)
    O.append(tube([(side*.66,.06,.2),(side*1.12,.0,.06),(side*1.3,-.12,.62),(side*.96,-.21,1.36)],.21,sh,(1.25,1.15,1,.8))); return O
def chai(x,y,z,k=1):
    O=[]
    for r1,r2,h,zz,m in ((.25,.16,.5,.25,mat('#b5532c',.55,0,.1)),(.27,.265,.06,.5,mat('#c4643a',.5,0,.1)),(.225,.225,.02,.525,mat('#9a5a2c',.7,0,0))):
        bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=r2,radius2=r1,depth=h,location=(x,y,z+zz)); o=bpy.context.object; o.data.materials.append(m); O.append(o)
        for p in o.data.polygons: p.use_smooth=len(p.vertices)==4
    return O
def light(s,power=260,loc=(-1.5,-7,3.5),size=4,to=(0,0,1.3),col=(1,.97,.93)):
    l=bpy.data.lights.new('k','AREA'); l.size=size; l.energy=power; l.color=col; o=bpy.data.objects.new('k',l); s.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def disc(r,m,loc):
    bpy.ops.mesh.primitive_cylinder_add(vertices=160,radius=r,depth=.12,location=loc,rotation=(math.pi/2,0,0)); o=bpy.context.object; o.data.materials.append(m); q=o.modifiers.new('b','BEVEL'); q.width=.04; q.segments=4; return o
def candles(spec):
    for x,y,z,h,c in spec: box(x,y,z,.24,.24,h,mat(c),.04); box(x,y,z,.045,.045,h+.7,mat(c),.01)
def morning():
    disc(1.6,mat('#f39a12',.4,0,.4),(.1,1.3,1.75)); parent(bablu('calm',(.25,.1)),rot=(0,0,8)); parent(chai(0,0,0),(1.25,-.55,-.35),k=1.15); return 5.2,(.15,0,1.5)
def tempt():
    parent(lalach(),(.05,.95,.72),(0,0,-4),1.32); parent(bablu('worry',(.1,-.35)),rot=(0,0,-6)); p=mat(PURP,.25,0,.8)
    for d in(-1,1): fuse([egg(d*.82,-.18,.42,.2,.17,.13,p)]+[egg(d*(.68+.13*i),-.34,.3-.02*abs(i-1),.055,.08,.15,p,(16,0,0)) for i in range(4)],p,.022,3)
    candles([(-1.95,.3,1.7,.7,GAIN),(-1.55,.1,1.2,.55,LOSS),(1.65,.1,1.0,.6,LOSS),(2.05,.3,.45,.95,LOSS)]); return 7.0,(0,0,2.2)
def call():
    m=mat('#ffffff',.18,0,1); parent(bablu('calm',(.5,0),-1)+phone(-1,m),(-1.28,0,0),(0,0,16)); parent(bablu('worry',(-.45,-.1),1)+phone(1,m),(1.28,0,0),(0,0,-16))
    tube([(-1.95+3.9*i/160+.0,-.75+.12*math.cos(i*.9),.32-.62*math.sin(math.pi*i/160)+.12*math.sin(i*.9)) for i in range(161)],.035,m); return 6.1,(0,0,1.72)
def night():
    parent(bablu('asleep'),(-.55,0,0),(0,0,10)); parent(chai(0,0,0),(.75,-.7,-.35),k=1.15); parent(lalach(),(1.75,.6,.02),(0,0,-14),.52); b=mat('#f4a91c',.2,0,1)
    for i in range(12): a=i/12*2*math.pi; tube([(1.75+.72*math.cos(a),.6+.72*math.sin(a),-.5),(1.75+.72*math.cos(a),.6+.72*math.sin(a),1.75)],.028,b)
    for z in(-.4,1.75): t=torus(.72,.045,b); t.location=(1.75,.6,z)
    disc(.62,mat('#ffeec4',.5,0,.2),(-2.05,1.5,2.95)); return 5.9,(.1,0,1.7)
def portrait(mood,look,extra=None,up=0):
    def f(): parent(bablu(mood,look,up)+(extra() if extra else []),rot=(0,0,6)); return 3.05,(0,0,1.33)
    return f
def peek():
    parent(lalach(),(.72,.95,.5),(0,-9,-10),1.0); parent(bablu('worry',(.45,-.1)),(-.22,0,0),(0,0,4)); return 3.7,(.1,0,1.5)
SC=dict(morning=(morning,1200,960),tempt=(tempt,1200,960),call=(call,1200,960),night=(night,1200,960),calm=(portrait('calm',(.1,.1)),640,640),peek=(peek,640,640),onphone=(portrait('calm',(.35,0),lambda:phone(-1,mat('#ffffff',.18,0,1)),-1),640,640),rest=(portrait('asleep',(0,0)),640,640))
if __name__=='__main__':
    import time,os
    for n in sys.argv[1:] or SC:
        t=time.time(); f,w,h=SC[n]; s=reset(); sc,to=f(); light(s); light(s,230,(3.5,4,4.5),3,(0,0,1.6),(.8,.9,1)); q=int(sys.argv[0]=='x') or 48
        shoot(s,'tmp_'+n,w,h,sc,to,yaw=-4,pitch=7,samples=q); os.replace(f'tmp_{n}.png',f'{n}.png'); print(n,round(time.time()-t),flush=True)
