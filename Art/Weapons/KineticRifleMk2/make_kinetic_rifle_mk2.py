"""
Builds a futuristic *kinetic* (bullet-firing) assault rifle in Blender.

Run headless:
  blender --background --factory-startup --python make_kinetic_rifle_mk2.py

Outputs include SM_Mk2Reflex.fbx (rail pivot at 6, 0, 13.3 cm on RifleMesh).
  KineticRifleMk2.blend      editable Blender file
  SM_KineticRifleMk2.fbx     static mesh for Unreal (origin at the grip)
  preview.png             3/4 view render

Axes: barrel points along +X, up is +Z, units are meters (real-world size, ~0.95 m long).
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
RENDER = "--no-render" not in sys.argv

# ---------------------------------------------------------------- scene reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

# ---------------------------------------------------------------- materials
def make_mat(name, color, metallic=0.0, rough=0.5, emission=None, strength=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1.0)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = rough
    if emission:
        p.inputs["Emission Color"].default_value = (*emission, 1.0)
        p.inputs["Emission Strength"].default_value = strength
    if alpha < 1.0:
        p.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except AttributeError:
            pass
    m.diffuse_color = (*color, 1.0)
    return m

M = {
    "shell":   make_mat("M_Shell",   (0.64, 0.65, 0.59), 0.0, 0.45),   # light composite armor
    "frame":   make_mat("M_Frame",   (0.095, 0.125, 0.16), 0.72, 0.32),  # dark gunmetal
    "polymer": make_mat("M_Polymer", (0.022, 0.033, 0.047), 0.0, 0.7),    # grips, stock
    "accent":  make_mat("M_Accent",  (0.95, 0.105, 0.009), 0.0, 0.4),    # orange paint
    "inset":   make_mat("M_Inset",   (0.006, 0.006, 0.007), 0.2, 0.8),  # vents, ports
    "brass":   make_mat("M_Brass",   (0.85, 0.58, 0.22), 1.0, 0.25),    # cartridges
    "copper":  make_mat("M_Copper",  (0.78, 0.38, 0.22), 1.0, 0.3),     # bullet tips
    "glow":    make_mat("M_Glow",    (0.0, 0.0, 0.0), 0.0, 0.5, (0.1, 0.85, 1.0), 4.0),
    "glass":   make_mat("M_Glass",   (0.2, 0.9, 1.0), 0.0, 0.05, (0.1, 0.8, 1.0), 0.4, alpha=0.25),
}

parts = []

def finish(obj, mat, bevel=0.0, smooth=False):
    obj.data.materials.append(M[mat])
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 5 if bevel >= .005 else 2
        mod.limit_method = "ANGLE"
    if smooth:
        for poly in obj.data.polygons:
            poly.use_smooth = True
    parts.append(obj)
    return obj

def box(name, center, size, mat, bevel=0.002, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center, rotation=[math.radians(a) for a in rot])
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, mat, bevel)

def cyl(name, center, radius, depth, mat, axis="X", verts=32, bevel=0.0):
    rot = {"X": (0, math.radians(90), 0), "Y": (math.radians(90), 0, 0), "Z": (0, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=center, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish(o, mat, bevel, smooth=True)

def cone(name, center, r1, r2, depth, mat, axis="X", verts=24):
    rot = {"X": (0, math.radians(90), 0), "Z": (0, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=center, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish(o, mat, 0.0, smooth=True)


# Profile coordinates below are millimetres in the original rifle's design space.
S,F,P,A,I,B,C,G,L = M.keys()
def mm(v): return tuple(x/1000 for x in v)
def slab(name, pts, w, mat, b=1, y=0):
    n=len(pts)
    if sum(x*v-z*u for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1]))<0: pts=pts[::-1]
    verts=[mm((x,t,z)) for t in (y-w/2,y+w/2) for x,z in pts]
    faces=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    faces.extend((i,i+n,n+(i+1)%n,(i+1)%n) for i in range(n))
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    o=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(o)
    return finish(o,mat,b/1000)
def pair(name,pts,y,w,mat,b=.6):
    for side in [-1,1]: slab(name,pts,w,mat,b,y*side)
def block(name,x,z,dx,dy,dz,m,b=1,y=0,a=0):
    return box(name,mm((x,y,z)),mm((dx,dy,dz)),m,b/1000,(0,a,0))
def shaft(x,r,d,m,z=18,n=32):
    return cyl('Barrel detail',mm((x,0,z)),r/1000,d/1000,m,'X',n,.0007)
def bolt(x,z,y,r=4):
    for s in [-1,1]:
        for depth,rad,m,n in [(0,r+1,I,16),(1, r,F,12),(2,r*.5,I,6)]:
            cyl('Fastener',mm((x,s*(y+depth),z)),rad/1000,.0014,m,'Y',n,.00018)
def label(body,x,y,z,size,m):
    for side in [-1,1]:
        bpy.ops.object.text_add(location=mm((x,y*side,z)),rotation=(math.pi/2,0,math.pi if side>0 else 0))
        o=bpy.context.object
        t=o.data
        t.body=body
        t.size=size/1000
        t.align_x='CENTER'
        t.align_y='CENTER'
        t.extrude=.00013
        t.resolution_u=3
        bpy.ops.object.convert(target='MESH')
        finish(bpy.context.object,m)

def turn(name,profile,z,mat,stretch=1,arc=(0,360),n=48,sweep=0):
    # Sweep a closed cross-section around the rifle axis, with optional cutaway.
    full=arc[1]-arc[0]==360
    count=n if full else n+1
    vs,fs=[],[]
    for x,r in profile:
        for i in range(count):
            t=math.radians(arc[0]+(arc[1]-arc[0])*i/n)
            vs.append(mm((x+sweep*math.sin(t),r*math.cos(t),z+r*stretch*math.sin(t))))
    for j in range(len(profile)):
        a=j*count
        b=((j+1)%len(profile))*count
        for i in range(n):
            k=(i+1)%count
            fs.append((a+i,a+k,b+k,b+i))
    if not full:
        fs.append(tuple(range(0,len(vs),count)))
        fs.append(tuple(reversed(range(count-1,len(vs),count))))
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vs,[],fs)
    mesh.update()
    o=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(o)
    return finish(o,mat)

def band(name,x1,x2,r,inner,z,mat,edge=.45,**kw):
    return turn(name,[(x1,r-edge),(x1+edge,r),(x2-edge,r),(x2,r-edge),
                      (x2,inner),(x1,inner)],z,mat,**kw)

# Open truss, shoulder pad and floating cheek armour
slab('Stock bridge',[(-395,31),(-141,31),(-141,-8),(-207,-8),(-230,5),(-349,5),(-367,-62),(-394,-62)],44,P,4)
slab('Heel strut',[(-379,-65),(-344,-65),(-180,-8),(-180,8),(-350,-45),(-373,-45)],32,F,3)
slab('Comb',[(-381,28),(-365,49),(-349,55),(-249,55),(-232,51),(-210,33),(-228,14),(-370,14)],54,S,10)
slab('Butt',[(-404,40),(-382,40),(-376,-68),(-400,-68)],55,P,8)
slab('Heel cap',[(-405,-42),(-373,-42),(-368,-68),(-401,-68)],57,A,2)
pair('Cheek insert',[(-367,18),(-351,36),(-267,36),(-245,18)],27,3,F)
pair('Signal',[(-345,25),(-338,30),(-286,30),(-293,25)],29,1,G,.2)
band('Stock collar',-229,-165,24.5,18,13,F,1.3)
for x in range(-214,-174,9):band('Bellows',x,x+5,26,24,13,I,.8,n=32)
band('Stock lock',-224,-217,26.5,23,13,A,1)
for z in range(-32,34,8): block('Rubber tread',-403,z,6,47,4,I,.6,a=3)
bolt(-233,32,27)
bolt(-383,-51,29)
# Receiver and rail
slab('Chassis',[(-174,39),(171,39),(171,-14),(139,-22),(120,-52),(29,-52),(15,-39),(-97,-39),(-124,-16),(-174,-8)],57,F,6)
slab('Upper',[(-178,46),(-158,63),(187,63),(216,39),(188,10),(-154,10),(-178,28)],61,P,3)
slab('Rear shield',[(-181,44),(-163,61),(-21,61),(-45,7),(-156,7),(-181,24)],68,S,8)
slab('Band',[(-40,7),(-16,61),(4,61),(-20,7)],68,A,1.5)
slab('Breech shield',[(-14,7),(10,61),(170,61),(188,46),(165,7)],66,S,7)
pair('Service recess',[(22,-3),(29,2),(110,2),(104,-10),(22,-10)],28.6,2,I)
for i in range(6):
    block('Recess ribs',36+11*i,-4,4,60,8,F,.6,a=-24)
bolt(145,-6,29,5)
bolt(-117,-12,30,3)
pair('Lower relief',[(-139,-4),(-113,-26),(-56,-26),(-44,-5)],29,3,P)
label('K R  /  0 2',-106,34.15,39,19,P)
label('KINETIC    SERIES',-106,34.15,21,6,F)
bolt(-160,31,34)
bolt(152,49,33)
bolt(-78,-15,31,6)
pair('Chamber surround',[(12,17),(23,41),(122,41),(112,17)],33,3,F)
slab('Port',[(21,21),(28,36),(112,36),(106,21)],2,I,.6,-35)
cyl('Case',mm((68,-35,28)),.0048,.043,B,'X',20,.0004)
block('Latch',84,29,38,13,11,A,2,39)
block('Rail base',24,65,348,29,8,F)
for x in range(-140,190,14): block('Rail',x,72,9,35,8,F,.7)
for s in [-1,1]:
    for i in range(3): block('Status',-32+i*10,-11,6,2,10,G,.5,29*s,-23)
# Curved vented shell around a dark inner liner.
def wrap(name,x1,x2,r,inner,mat,arc=(0,360),steps=48,sweep=0,edge=1):
    return band(name,x1,x2,r,inner,15,mat,edge,stretch=1.26,arc=arc,n=steps,sweep=sweep)
wrap('Heat sink',157,453,31,12,I)
wrap('Rear sleeve',161,199,39,28,S,edge=4)
wrap('Joint',179,185,39.7,38,F)
wrap('Dorsal fairing',181,438,38,32,S,(17,163),26,13)
wrap('Lower fairing',190,439,38,32,S,(197,343),26,13)
for i in range(8):
    x=196+i*31
    for mid in (0,180):
        wrap('Swept rib',x,x+13,38,30,S,(mid-17,mid+17),6,13)
        wrap('Cooling fin',x+19,x+22,33,30,F,(mid-16,mid+16),5,13,.55)
for lo,hi in [(29,41),(139,151)]:
    wrap('Racing stripe',193,388,38.6,37,A,(lo,hi),4,14,.25)
    for x in (393,402):wrap('Stripe end',x,x+5,38.6,37,A,(lo,hi),4,14,.25)
for mid in (223,317):
    wrap('Palm insert',210,401,39,37,P,(mid-19,mid+19),9,-10)
    for x in range(220,396,14):
        wrap('Grip tread',x,x+6,40.5,38,F,(mid-15,mid+15),6,-10,.8)
wrap('Front sleeve',422,444,38.8,30,S,edge=2)
turn('Radiused nose',[(433,39),(438,39.4),(449,38),(458,32),(463,25),(463,14),(433,14)],15,A,1.26)
wrap('Nose seam',430,433,39.2,38,F,edge=.35)
for x in (191,446):bolt(x,15,39)
block('Lower rail',310,-37,192,48,12,P,2)
for x in range(227,398,14):block('Hand stop',x,-42,8,51,6,F)
block('Top insert',311,63,164,24,4,P)
block('Light guide',311,65,145,6,2,G,.3)
# Barrel and faceted muzzle
shaft(510,13,130,F)
for x,r,d,m in [(463,26,14,F),(473,21,7,A),(486,18,20,P),(548,16,17,P),(560,20,8,A),(588,24,49,F),(615,21,6,P),(618,13,2,F),(619.5,9,2,I)]:
    shaft(x,r,d,m,18,36)
for x in range(498,540,8): shaft(x,14,3,F)
for x in [573,586,599]:
    block('Brake inset',x,18,7,48,18,I,.8,a=-12)
# Curved magazine and its witness strip
mag_start=len(parts)
slab('Magazine',[(42,-42),(109,-42),(115,-104),(139,-186),(68,-201),(48,-117)],39,P,3)
slab('Socket',[(26,-31),(128,-31),(119,-66),(34,-66)],53,F,3)
slab('Floor plate',[(62,-187),(141,-173),(147,-191),(66,-207)],47,A,2)
pair('Reinforcement',[(48,-71),(61,-71),(68,-119),(83,-179),(73,-181),(56,-119)],20,3,F)
pair('Window',[(76,-78),(104,-78),(107,-108),(122,-165),(94,-170),(80,-113)],20,2,I)
for i in range(7):
    z=-87-11*i
    x=90+i*1.5+max(i-2,0)*1.3
    for s in [-1,1]:
        cyl('Round',mm((x-3,s*20,z)),.0037,.013,B,'X',12)
        cone('Tip',mm((x+6,s*20,z)),.0034,.0008,.005,C,'X',12)
magazine=[o for o in parts[mag_start:] if not o.name.startswith('Socket')]
label('02',78,28.65,-24,18,S)
# Handle and guard
slab('Grip',[(-83,-30),(-28,-30),(-44,-65),(-73,-144),(-69,-157),(-122,-157),(-118,-140)],42,P,9)
pair('Grip panel',[(-80,-50),(-49,-50),(-80,-140),(-109,-140)],21,3,F)
for i in range(9):block('Grip rib',-68-i*3,-59-i*9,26,46,4,P,.6,a=-9)
block('Grip heel',-95,-155,56,46,12,P,2)
slab('Guard',[(-54,-80),(23,-80),(41,-58),(33,-49),(17,-72),(-54,-72)],16,F,1.4)
slab('Trigger',[(-19,-36),(-6,-36),(-13,-56),(-6,-65),(-19,-59)],9,A,1)
# The counter remains on the rail. The separate sight pivots at the rail top.
block('Display bracket',-32,81,13,35,11,F,1)
for j in range(3):
    block('Latch tread',74+9*j,29,3,2,8,P,.3,46)
first_sight_part=len(parts)
K='optic'
M[K]=make_mat('M_OpticBlack',(.009,.012,.016),.35,.42)
block('Rail shoe',5,81.1,62,38,8.2,K,1.4)
block('Optic base',1,89,70,38,10,K,2)
block('Emitter',-21,96,23,31,11,K,2)
for side in [-1,1]:
    for x in (-14,24):
        block('Clamp jaw',x,77.5,19,5.2,10,K,1.1,side*19.9)
        cyl('Clamp screw',mm((x,side*22.65,77.5)),.0034,.0015,F,'Y',16,.00022)
        cyl('Socket',mm((x,side*23.45,77.5)),.0018,.00045,I,'Y',6)
    block('Foot seam',5,84.5,55,1,1,F,.14,19.1*side)
# Single open reflex window with a shallow arched hood and vertical sides.
band('Arched hood',14,30,19,14,113,K,.65,arc=(0,180),n=36)
outline=[(14.18,91)]+[(14.18*math.cos(math.pi*i/36),113+14.18*math.sin(math.pi*i/36)) for i in range(37)]+[(-14.18,91)]
count=len(outline)
vs=[mm((x,y,z)) for x in (21.25,22.75) for y,z in outline]
fs=[tuple(reversed(range(count))),tuple(range(count,2*count))]
fs.extend((i,(i+1)%count,count+(i+1)%count,count+i) for i in range(count))
glass_mesh=bpy.data.meshes.new('Reflex glass')
glass_mesh.from_pydata(vs,[],fs)
glass_mesh.update()
glass=bpy.data.objects.new('Reflex glass',glass_mesh)
scene.collection.objects.link(glass)
finish(glass,L)
block('Indicator',-33,96,2,10,2,G,.3)
for s in [-1,1]:
    block('Post',22,101,16,5,24.8,K,.55,16.5*s)
    block('Pad',22,99,20,6,16,K,1,19*s)
    cyl('Dial',mm((-16,22*s,89)),.009,.009,K,'Y',16,.001)
    cyl('Dial hub',mm((-16,26.55*s,89)),.005,.0006,F,'Y',24,.00015)
    block('Dial slot',-16,89,1,1,6,K,.1,26.9*s,30)
    block('Locator',13.6,109,1.2,3,5.5,G,.3,16.5*s)
    for j in range(12):
        angle=math.radians(j*30)
        block('Dial tread',-16+9*math.sin(angle),89+9*math.cos(angle),2,8,1.6,K,.3,22*s,j*30)
    block('Rear bumper',-32,88,9,6,10,K,1,17*s)
sight=parts[first_sight_part:]
# Machined rear sight housing. The live Unreal text sits inside the opening.
def surround(name, profile, material):
    verts,faces=[],[]
    for x,w,h,k in profile:
        for y,z in [(-w+k,-h),(w-k,-h),(w,-h+k),(w,h-k),
                    (w-k,h),(-w+k,h),(-w,h-k),(-w,-h+k)]:
            verts.append(mm((x,y,82.5+z)))
    for j in range(len(profile)):
        a,b=j*8,((j+1)%len(profile))*8
        for i in range(8):
            t=(i+1)%8
            faces.append((a+i,a+t,b+t,b+i))
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.update()
    o=bpy.data.objects.new(name,data)
    scene.collection.objects.link(o)
    finish(o,material,.00010)
surround('Counter housing',[(-40.4,18.8,5.9,1.6),(-39.4,20,6.9,2),
    (-34.8,20,6.9,2),(-34.8,12,4.2,.65),(-39.5,12,4.2,.65),
    (-40.4,12.9,5.1,1.05)],F)
surround('Display gasket',[(-39.65,12.12,4.33,.7),(-37,12.12,4.33,.7),
    (-37,11.5,3.92,.53),(-39.65,11.5,3.92,.53)],I)
block('Screen bed',-37.2,82.5,2.4,25,9,I,.16)
for side in (-1,1):
    for x,r,length,mat,n in [(-40.42,1.68,.24,I,20),(-40.57,1.21,.18,F,16),(-40.68,.62,.12,I,6)]:
        cyl('Display fastener',mm((x,side*15.85,82.5)),r*.001,length*.001,mat,'X',n,.00004)

# Retain editable parts in the source. Bake a temporary copy for Unreal.
# The original export baked a 12 mm offset from its active object during join.
pivot=Vector((-.06,0,-.057))
slots=[M[k] for k in (F,S,A,G,I,B,P,C,L)]
for obj in parts: obj.location-=pivot
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
def export_mesh(asset_name,objects,slots,origin):
    verts=[];faces=[];indices=[]
    for obj in objects:
        ev=obj.evaluated_get(deps)
        mesh=ev.to_mesh()
        offset=len(verts)
        verts.extend((obj.matrix_world @ v.co)-origin for v in mesh.vertices)
        faces.extend(tuple(offset+k for k in p.vertices) for p in mesh.polygons)
        indices.extend([slots.index(obj.data.materials[0])]*len(mesh.polygons))
        ev.to_mesh_clear()
    mesh=bpy.data.meshes.new(asset_name)
    mesh.from_pydata(verts,[],faces)
    for mat in slots:mesh.materials.append(mat)
    mesh.polygons.foreach_set('material_index',indices)
    mesh.update()
    # Face-local UVs give the solid-colour materials a valid tangent frame.
    # Islands overlap by design. Use a separate unwrap for baked texture maps.
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.normal_update()
    uv=bm.loops.layers.uv.new('UVMap')
    for face in list(bm.faces):
        if face.calc_area()<1e-13:
            bm.faces.remove(face)
            continue
        edge=max(face.edges,key=lambda edge:edge.calc_length())
        origin=edge.verts[0].co
        axis=(edge.verts[1].co-origin).normalized()
        cross=face.normal.cross(axis).normalized()
        coords=[((loop.vert.co-origin).dot(axis),(loop.vert.co-origin).dot(cross)) for loop in face.loops]
        height=max(abs(v) for _,v in coords)
        for loop,(u,v) in zip(face.loops,coords):
            loop[uv].uv=(.1+.8*u/edge.calc_length(),.5+.4*v/max(height,1e-12))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    print('Triangles',len(mesh.loop_triangles))
    obj=bpy.data.objects.new(mesh.name,mesh)
    scene.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT_DIR,obj.name+'.fbx'),use_selection=True,object_types={'MESH'},apply_scale_options='FBX_SCALE_UNITS',mesh_smooth_type='FACE',bake_anim=False)
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.meshes.remove(mesh)
export_mesh('SM_KineticRifleMk2',[o for o in parts if o not in sight],slots,Vector((0,0,0)))
export_mesh('SM_Mk2Receiver',[o for o in parts if o not in sight and o not in magazine],slots,Vector((0,0,0)))
export_mesh('SM_Mk2Magazine',magazine,slots,Vector((0,0,0)))
export_mesh('SM_Mk2Reflex',sight,[M[k] for k in (K,F,I,G,L)],Vector((.06,0,.133)))
optic_collection=bpy.data.collections.new('Rail attachment - open reflex')
scene.collection.children.link(optic_collection)
for o in sight:
    optic_collection.objects.link(o)
    scene.collection.objects.unlink(o)
for mat in M.values():
    group=bpy.data.collections.new(mat.name)
    scene.collection.children.link(group)
    for o in parts:
        if o not in sight and o.data.materials[0]==mat:
            group.objects.link(o)
            scene.collection.objects.unlink(o)
world=bpy.data.worlds.new('Slate')
scene.world=world
world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(.018,.029,.047,1)
def lamp(loc,power,size,color):
    data=bpy.data.lights.new('Studio','AREA')
    data.energy=power
    data.size=size
    data.color=color
    ob=bpy.data.objects.new('Studio',data)
    scene.collection.objects.link(ob)
    ob.location=loc
    ob.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
lamp((.3,-.7,1),26,1.1,(1,.94,.86))
lamp((-.6,-.6,.1),7,.8,(.66,.83,1))
lamp((.45,.55,.5),48,.7,(.7,.86,1))
lamp((.8,-.45,-.35),9,.5,(1,.69,.45))
cam=bpy.data.objects.new('Showcase',bpy.data.cameras.new('Camera'))
scene.collection.objects.link(cam)
scene.camera=cam
def view(loc,target,lens):
    cam.location=loc
    cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    cam.data.clip_start=.005
view((.82,-1.77,.49),(.19,0,.026),59)
scene.render.engine='CYCLES'
scene.cycles.samples=20
scene.cycles.use_denoising=True
scene.render.resolution_x=1800
scene.render.resolution_y=850
scene.render.filepath='//preview.png'
bpy.context.view_layer.objects.active=parts[0]
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR,'KineticRifleMk2.blend'))
if RENDER:
    bpy.ops.render.render(write_still=True)
    view((-.235,.108,.225),(.19,0,.085),27)
    scene.render.resolution_x=1280
    scene.render.resolution_y=720
    scene.render.filepath='//first_person.png'
    bpy.ops.render.render(write_still=True)
