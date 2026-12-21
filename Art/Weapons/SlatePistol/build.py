"""Slate starting pistol. Blender 5.3. Run with -- --no-render for FBX only."""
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

M={
 'Shroud':make_mat('M_Shroud',(.103,.097,.094),.64,.36),
 'Edge':make_mat('M_Edge',(.154,.149,.144),.72,.31),
 'Frame':make_mat('M_Frame',(.055,.054,.055),.39,.46),
 'Grip':make_mat('M_Grip',(.036,.034,.033),.04,.74),
 'Inset':make_mat('M_Inset',(.008,.009,.011),.15,.6),
 'Steel':make_mat('M_Steel',(.205,.204,.196),.76,.34),
 'Sight':make_mat('M_Sight',(.42,.88,.77),0,.32,(.19,.93,.77),2.2)
}
S,E,F,P,I,T,L=M.keys()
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
def at(x,y,z):return mm((x,y,z))
def fastener(x,z,y,r):
    for side in [-1,1]:
        for offset,ratio,mat,n in [(0,1,I,24),(.36,.79,E,16),(.61,.38,I,6)]:
            cyl('Recessed pin',at(x,side*(y+offset),z),r*ratio*.001,.00062,mat,'Y',n,.00009)
def shell(name,sections,mat,bev=.55):
    vs=[];fs=[]
    for x,w,top,low,c in sections:
        for y,z in [(-w+c,low),(w-c,low),(w,low+c),(w,top-c),(w-c,top),(-w+c,top),(-w,top-c),(-w,low+c)]:
            vs.append(at(x,y,z))
    fs.append(tuple(reversed(range(8))))
    for j in range(len(sections)-1):
        for k in range(8):
            a=j*8+k;b=j*8+(k+1)%8
            fs.append((a,b,b+8,a+8))
    fs.append(tuple(range(len(vs)-8,len(vs))))
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vs,[],fs);mesh.update()
    o=bpy.data.objects.new(name,mesh);scene.collection.objects.link(o)
    return finish(o,mat,bev*.001)
# Stepped slide and exposed breech
shell('Slide spine',[(-54,15,-5,-34,4),(-49,17,0,-34,5),(85,17,0,-34,5)],F)
shell('Rear end plate',[(-55,14,-6,-32,4),(-53.6,15,-4,-32,4)],I)
shell('Striker cover',[(-56,10,-8,-29,3),(-54.7,10,-8,-29,3)],S)
for z in [-13,-16,-19,-22,-25]:
    block('Rear mill line',-56.1,z,.6,15,1.1,I,.15)
for side in [-1,1]:
    for x in [-11,11]:
        cyl('Slide back pin',at(-55.4,x,-29),.00145,.0008,T,'X',16,.0001)
    # Angled ribs with open dark channels
    for j in range(7):
        x=-53+j*9.2
        slab('Slide serration',[(x,-26),(x+5,-26),(x+19,-3),(x+13.8,-3)],2.6,E,.47,side*17.35)
    slab('Shoulder',[(8,-26),(22,-3),(40,-3),(32,-17),(33,-21),(85,-21),(85,-26)],2.1,S,.5,side*17.56)
    slab('Port well',[(31,-20),(40,-4),(79,-4),(79,-20)],1.3,I,.35,side*17.12)
    slab('Breech',[(42,-18),(44,-10),(72,-10),(72,-18)],1.1,T,.45,side*17.95)
    block('Port locking lug',78,-10,14,2.2,19,E,.6,side*17.7)
    block('Catch',14,-29,27,3.8,5,E,.8,side*19)
    for x in [5,8,11,14]:block('Catch grooves',x,-29,.9,.5,3.8,I,.1,side*21)
# Long angular front housing, with restrained inset facets and segmented bevels
shell('Undercut',[(83,18,-11,-46,5),(142,22,-11,-85,8),(260,21,-11,-82,8),(272,19,-11,-74,7)],F)
shell('Upper casing',[(85,20,1,-41,6),(139,23,2,-72,8),(264,22,2,-68,8),(273,20,-4,-65,7)],S)
for side in [-1,1]:
    for i,(x1,x2) in enumerate([(86,161),(161.7,216),(216.7,250),(250.7,268)]):
        def patch(name,coords,mat):
            verts=[]
            for x,z in coords:
                w=20+min(54,x-85)*3/54-max(0,x-139)/125
                verts.append(at(x,side*(w+.64),z))
            mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],[tuple(range(len(verts)))]);mesh.update()
            o=bpy.data.objects.new(name,mesh);scene.collection.objects.link(o)
            mod=o.modifiers.new('Skin','SOLIDIFY');mod.thickness=.0008;mod.offset=0
            finish(o,mat,.00022)
        a=x1;b=x2
        def ridge(x):return -19-abs(x-151)*.063
        def lower(x):return -39-min(54,x-85)*.48+max(0,x-139)*.09
        patch('Upper satin facet',[(a,-5),(b,-5),(b+2,ridge(b)),(a+2,ridge(a))],S)
        patch('Lower bevel line',[(a+2,ridge(a)-1),(b+2,ridge(b)-1),(b+3,lower(b)),(a+3,lower(a))],E if i==3 else S)
    block('End panel break',261,-38,1,1.1,17,F,.22,side*22.8,-5)
fastener(224,-41,23,1.55)
shell('Muzzle cap',[(272,19,-4,-74,7),(275,18,-5,-72,7)],F)
for z,r,m,x in [(-23,14,I,275),(-23,11,E,275.6),(-23,8,I,276.2),(-56,6,I,275),(-56,4,S,275.5)]:
    cyl('Muzzle face',at(x,0,z),r*.001,.001,m,'X',40,.00025)
# Grip, trigger, guard
slab('Frame',[(-55,-31),(85,-27),(86,-46),(41,-48),(27,-55),(17,-81),(-18,-76),(-27,-57),(-46,-56),(-55,-46)],36,F,2)
slab('Backstrap',[(-27,-50),(38,-52),(22,-73),(14,-86),(4,-113),(-5,-145),(-8,-165),(-72,-169),(-70,-150),(-63,-126),(-53,-102),(-40,-78)],34.6,P,4)
pair('Molded grip panel',[(-25,-63),(22,-66),(9,-87),(-5,-133),(-9,-163),(-69,-166),(-66,-145),(-55,-110)],17,3,F,1.6)
for i in range(31):
    z=-77-i*2.8
    a=max(-66,-27-i*1.66)
    b=10-i*.94
    for side in [-1,1]:
        block('Grip texture',(a+b)/2,z,b-a,.55,.94,P,.19,side*18.54)
for i in range(4):
    block('Finger swell',11-i*6.7,-93-i*19,14,35,23,P,5,0,18)
mag_start=len(parts)
block('Magazine lip',-41,-169,65,37,5,I,1)
block('Floorplate',-42,-175,64,38,8,F,2)
mag_base=parts[mag_start:]
slab('Guard',[(9,-76),(46,-88),(84,-88),(95,-69),(116,-69),(126,-75),(100,-75),(89,-94),(44,-94),(8,-83)],15,F,1.35)
slab('Trigger',[(39,-49),(54,-49),(52,-59),(55,-72),(62,-83),(54,-82),(43,-66)],10,T,1.2)
pair('Safety',[(45,-59),(50,-62),(55,-78),(51,-76)],5.1,1.2,I,.35)
fastener(45,-36,18.2,3.3);fastener(76,-35,18.2,2.7)
# Open combat sights. Center of the front bead is 6.5 mm above the root.
block('Sight base',-41,1,16,28,3,F,1)
for side in [-1,1]:
    slab('Notch ear',[(-49,2),(-49,8),(-43,8),(-34,3),(-34,2)],8,F,.45,side*8.8)
    block('Rear index',-49.1,6.5,.7,3.3,.95,L,.15,side*8.8)
block('Blade',247,5,11,3.8,7,F,.65)
cyl('Sight pip',at(241.34,0,6.5),.00125,.00055,L,'X',24,.00015)
slots=list(M.values())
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
export_mesh('SM_SlatePistol',parts,slots,Vector((0,0,0)))
export_mesh('SM_SlateFrame',[o for o in parts if o not in mag_base],slots,Vector((0,0,0)))
# The upper section of the removable magazine fits inside the sloped grip.
extra=len(parts)
slab('Magazine shell',[(-65,-169),(-17,-169),(14,-77),(-23,-77)],24,F,2)
pair('Follower channel',[(-58,-164),(-50,-164),(-18,-86),(-24,-86)],12,.65,E,.2)
for i in range(8):
    for sign in [-1,1]:
        cyl('Witness port',at(-13-i*3.65,sign*12.15,-87-i*10.1),.0023,.0006,I,'Y',16,.00015)
        cyl('Brass',at(-13-i*3.65,sign*12.48,-87-i*10.1),.0016,.0003,T,'Y',16,.0001)
block('Feed lips',-5,-77,34,25,7,I,1.5)
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
export_mesh('SM_SlateMagazine',mag_base+parts[extra:],slots,Vector((0,0,0)))
scene.world=bpy.data.worlds.new('Studio')
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.19,.22,.26,1)
target=Vector((.098,0,-.068))
def lamp(loc,power,size,color):
    d=bpy.data.lights.new('Strip','AREA')
    d.energy=power;d.size=size;d.color=color
    o=bpy.data.objects.new('Strip',d);scene.collection.objects.link(o)
    o.location=loc;o.rotation_euler=(target-Vector(loc)).to_track_quat('-Z','Y').to_euler()
lamp((-.25,-.35,.41),6,.4,(1,.92,.83))
lamp((.32,.11,.19),10,.32,(.73,.85,1))
lamp((.37,-.25,-.18),2,.2,(1,.86,.68))
cam=bpy.data.objects.new('Product',bpy.data.cameras.new('Product'))
scene.collection.objects.link(cam);scene.camera=cam
cam.location=(.29,-.86,.106);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=78;cam.data.clip_start=.005
scene.render.engine='CYCLES';scene.cycles.samples=10;scene.cycles.use_denoising=True
scene.render.resolution_x=1400;scene.render.resolution_y=820;scene.render.resolution_percentage=100
scene.render.filepath='//preview.png'
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR,'SlatePistol.blend'))
if RENDER:bpy.ops.render.render(write_still=True)
