import bpy,bmesh,math,json,sys
from mathutils import Vector
HEX=lambda h:tuple(((int(h[i:i+2],16)/255)/12.92 if int(h[i:i+2],16)/255<=.04045 else ((int(h[i:i+2],16)/255+.055)/1.055)**2.4) for i in (1,3,5))+(1,)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.caustics_reflective=c.caustics_refractive=False; c.use_adaptive_sampling=True
    s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.view_settings.look='None'; MATS.clear()
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; n=w.node_tree.nodes; bg=n.get('Background') or n.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.86,.92,1,1); bg.inputs[1].default_value=.42
    for loc,size,power,col in (((-5,-4,8),4.5,560,(1,.96,.9)),((6,-3,5),5,170,(.85,.93,1)),((1,6,5),4,200,(1,1,1))):
        l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=power; l.color=col; o=bpy.data.objects.new('a',l); s.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,.4))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return s
MATS={}
def mat(h,rough=.28,metal=0,coat=.6,glass=0):
    k=(h,rough,metal,coat,glass)
    if k in MATS: return MATS[k]
    m=bpy.data.materials.new('m'); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=HEX(h); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if 'Coat Weight' in b.inputs: b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.06
    if glass: b.inputs['Transmission Weight'].default_value=glass
    MATS[k]=m; return m
LOSS,GAIN,GOLD,INK,WHITE='#cf1f56','#00808d','#f4a91c','#12283f','#f3f1ee'
def obj(me,m,bevel=.03,smooth=False):
    o=bpy.data.objects.new('o',me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    if bevel: q=o.modifiers.new('b','BEVEL'); q.width=bevel; q.segments=4; q.limit_method='ANGLE'; q.angle_limit=math.radians(40)
    for p in me.polygons: p.use_smooth=smooth or bool(bevel)
    if bevel: o.modifiers.new('n','WEIGHTED_NORMAL')
    return o
def box(x,y,z,sx,sy,sz,m,bevel=.03,rot=(0,0,0)):
    me=bpy.data.meshes.new('b'); b=bmesh.new(); bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=(sx,sy,sz),verts=b.verts); b.to_mesh(me); o=obj(me,m,bevel); o.location=(x,y,z); o.rotation_euler=rot; return o
BALLS={}
def ball(x,y,z,r,m):
    me=bpy.data.meshes.new('s'); b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=48,v_segments=24,radius=r); b.to_mesh(me); o=obj(me,m,0,True); o.location=(x,y,z); return o
def prism(pts,y,depth,m,bevel=.025):
    """A flat outline (x,z) pulled out along y."""
    me=bpy.data.meshes.new('p'); b=bmesh.new(); a=[b.verts.new((px,y-depth/2,pz)) for px,pz in pts]; f=b.faces.new(a); r=bmesh.ops.extrude_face_region(b,geom=[f]); bmesh.ops.translate(b,vec=(0,depth,0),verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); return obj(me,m,bevel)
def torus(R,r,m,arc=1,z=0):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=12; c.use_fill_caps=True; n=160; sp=c.splines.new('POLY'); k=int(n*arc); sp.points.add(k)
    for i in range(k+1): a=math.pi/2-i/n*2*math.pi; sp.points[i].co=(math.cos(a)*R,math.sin(a)*R,z,1)
    if arc>=1: sp.use_cyclic_u=True
    o=bpy.data.objects.new('t',c); c.materials.append(m); bpy.context.scene.collection.objects.link(o); return o
def floor(z=0):
    me=bpy.data.meshes.new('f'); b=bmesh.new(); bmesh.ops.create_grid(b,x_segments=1,y_segments=1,size=40); b.to_mesh(me); o=obj(me,mat('#ffffff',.9,0,0),0); o.location=(0,0,z); o.is_shadow_catcher=True; return o
def shoot(s,name,w,h,scale,to=(0,0,.6),yaw=-32,pitch=32,samples=72,ortho=True):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); s.camera=o; a,p=math.radians(yaw),math.radians(pitch); d=Vector((math.sin(a)*math.cos(p),-math.cos(a)*math.cos(p),math.sin(p))); o.location=Vector(to)+d*14; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    if ortho: c.type='ORTHO'; c.ortho_scale=scale
    else: c.lens=scale
    r=s.render; r.resolution_x,r.resolution_y=w,h; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; s.cycles.samples=samples; r.filepath=f'out/{name}.png'; bpy.ops.render.render(write_still=True)
