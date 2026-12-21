"""Blender 5.3 background generator. Coordinates in centimetres, X forward, Y right."""
import bpy, os, json, random
from math import *
from mathutils import Vector as V
from random import uniform as R, choice
random.seed(19283)
out=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
verts,faces,col=[],[],[]
def mix(a,b,f):
    f=min(1,max(0,f))
    return tuple(x+(y-x)*f for x,y in zip(a,b))
def point(p,c,k=1):
    x,y,z=p
    verts.append((x/100,-y/100,z/100))
    col.extend([min(1,max(0,ch*k/255)) for ch in c]+[1])
    return len(verts)-1
def face(*ids): faces.append(ids[::-1])
def export(name,smooth=False):
    m=bpy.data.meshes.new(name)
    m.from_pydata(verts,[],faces)
    m.update()
    if smooth: m.polygons.foreach_set('use_smooth',[True]*len(faces))
    m.color_attributes.new(name='Color',type='BYTE_COLOR',domain='POINT').data.foreach_set('color_srgb',col)
    o=bpy.data.objects.new(name,m)
    bpy.context.collection.objects.link(o)
    o.select_set(True)
    bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=os.path.join(out,name+'.fbx'),use_selection=True,apply_scale_options='FBX_SCALE_UNITS',mesh_smooth_type='FACE',colors_type='SRGB',bake_anim=False)
    bpy.data.objects.remove(o,do_unlink=True)
    verts.clear();faces.clear();col.clear()
# Fluted chitin plates, horn tips and ball joints
ink=(29,19,41)
hide=(65,35,69)
shell=(136,40,62)
edge=(222,67,37)
gold=(255,154,39)
bone=(255,221,145)
eye=(92,255,246)
def tube(path,c,n=12):
    last=None
    ref=V((0,1,0))
    for i,(x,y,z,r,*rest) in enumerate(path):
        p=V((x,y,z))
        axis=(V(path[min(i+1,len(path)-1)][:3])-V(path[max(0,i-1)][:3])).normalized()
        if abs(axis.dot(ref))>.995:ref=V((1,0,0))
        b=axis.cross(ref).normalized()
        ref=b.cross(axis)
        ring=[]
        for j in range(n):
            a=tau*j/n
            ring.append(point(p+ref*(cos(a)*r)+b*(sin(a)*(rest[0] if rest else r)),c[i] if isinstance(c,list) else c,1 if j%3 else .96))
        if last:
            for j in range(n):face(last[j-1],last[j],ring[j],ring[j-1])
        else:face(*ring[::-1])
        last=ring
    face(*last)
def ball(x,y,z,l,w,h,c,tilt=0):
    tube([(x+l*cos(t),y,z+tilt*cos(t),w*sin(t),h*sin(t)) for t in [pi-.03,2.68,2.22,1.91,1.57,1.21,.8,.42,.03]],c,16)

# Paul, a giant jewel stag beetle. Origin at the center of the character capsule.
ink=(15,17,37)
navy=(31,36,83)
jade=(12,123,121)
blue=(24,69,120)
aqua=(42,200,163)
gold=(240,157,42)
light=(255,218,96)
# Coxae, femora, flared toothed tibiae, hooked feet
ball(-6,0,-29,66,45,21,ink)
for s in (-1,1):
    for i in (-1,0,1):
        x=i*41-6
        y=s*(88-abs(i)*13)
        z=-7+5*i
        t=1.66*x+6
        ball(x*.82,31*s,-29,16,15,13,navy)
        tube([(x*.82,31*s,-30,10),(x,51*s,-26,13),(x*1.32,y*.9,z-3,9),(x*1.37,y,z,7)],[ink,blue,jade,gold])
        ball(x*1.37,y,z,10,10,10,ink)
        tube([(x*1.37,y,z,8),(1.5*x,y*1.09,z-10,11),(t,y*1.1,-50,7),(t,y*1.08,-63,4)],[aqua,jade,blue,ink])
        for k in range(3):
            tube([(1.5*x+k*x*.05,y*1.08,-19-k*11,4),(1.5*x+k*x*.05-5,y*1.23,-25-k*11,.25)],[navy,gold])
        tube([(t,y*1.08,-58,5),(t-5,y*1.08,-76,4),(t+4,y*1.12,-85,5),(t+16,y*1.14,-91,.3)],[gold,ink,navy,ink])
export('SM_PaulLegs')
# Paired emerald wing cases with recessed center seam and arched gold inlay
ball(-26,0,1,80,60,51,ink)
for s in [-1,1]:
    def case(a,b,lift=0):
        return (-28+81*sin(a),s*(1.1+62*cos(a)*sin(b)),6+(61+lift)*cos(a)*cos(b))
    for j in range(27):
        a=-1.54+2.41*j/26
        for k in range(21):
            b=k*1.72/20
            c=mix(aqua,blue,.18+.86*sin(b)**2)
            if k==0:c=navy
            if k in (17,18):c=gold
            if k==20:c=ink
            q=point(case(a,b),c,.92+.08*cos(3*b*10))
            if j*k:
                ids=[q-22,q-1,q,q-21]
                face(*(ids if s>0 else ids[::-1]))
    for j in range(4):
        a=-.95+.41*j
        tube([(*case(a+.19*cos(b*2),b,1.4),r) for b,r in [(.15,.3),(.4,1.7),(.67,2),(.94,1.2),(1.16,.2)]],gold,8)
# Neck armor and broad shield-shaped head
ball(29,0,10,38,59,50,navy,-7)
tube([(12,0,11,57,47),(19,0,12,61,50),(39,0,10,60,47),(53,0,6,49,38),(57,0,5,46,32)],[gold,jade,blue,gold,ink],24)
ball(69,0,1,35,43,32,ink,-4)
ball(73,0,12,29,38,25,jade,-6)
tube([(44,0,36,5),(61,0,35,10),(84,0,29,9),(105,0,14,1)],[gold,light,gold,gold])
for s in [-1,1]:
    ball(85,s*31,7,15,13,14,ink)
    ball(92,s*32,8,10,10,10,(255,97,12))
    ball(99,s*32,9,5,7,7,light)
    ball(101,s*33,12,3,4,3,(255,250,211))
    # Forked stag mandibles and smaller mouthparts
    tube([(84,25*s,-9,12),(102,36*s,-13,13),(125,42*s,-4,10),(143,38*s,14,7),(151,27*s,31,4),(154,13*s,42,.3)],[ink,navy,blue,jade,gold,light])
    tube([(120,40*s,-4,8),(130,24*s,2,5),(132,13*s,15,.25)],[navy,gold,light])
    tube([(139,39*s,12,5),(146,24*s,19,.2)],[jade,light])
    tube([(89,14*s,-13,6),(108,12*s,-15,5),(117,3*s,-7,.2)],[ink,gold,light])
    tube([(64,34*s,12,3.4),(77,53*s,29,2.8),(87,65*s,48,2),(100,70*s,52,1.4)],ink)
    for j in range(3):
        ball(97+j*4,(70-j)*s,51+j*3,6,3,3, gold if j<2 else light,3)
export('SM_Paul')
