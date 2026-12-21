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
            ring.append(point(p+ref*(cos(a)*r)+b*(sin(a)*(rest[0] if rest else r)),c[i] if isinstance(c,list) else c,1 if j%3 else .87))
        if last:
            for j in range(n):face(last[j-1],last[j],ring[j],ring[j-1])
        else:face(*ring[::-1])
        last=ring
    face(*last)
def ball(x,y,z,l,w,h,c,tilt=0):
    tube([(x+l*cos(t),y,z+tilt*cos(t),w*sin(t),h*sin(t)) for t in [pi-.03,2.68,2.22,1.91,1.57,1.21,.8,.42,.03]],c,16)
# Three pairs of weight-bearing legs. Each ends in a black hooked foot.
ball(-11,0,-2,34,26,21,hide)
for s in [-1,1]:
    for i in [-1,0,1]:
        x=i*29-9
        y=s*(67-abs(i)*12)
        z=-6+i*8
        ball(x*.63,18*s,-7,13,11,13,shell)
        tube([(x*.6,16*s,-6,8),(x,34*s,-14,8),(x*1.43,y,z,5)],ink)
        tube([(x*.77,25*s,-11,7),(x,35*s,-12,10),(x*1.35,y*.91,z-1,6)], [hide,shell,edge])
        ball(x*1.43,y,z,8,8,8,ink)
        a=x*1.93+6
        tube([(x*1.43,y,z,5),(x*1.55,y*1.07,z-9,8),(a,y*1.01,-51,5),(a-6,y*.95,-78,3),(a+5,y*.93,-90,.35)],[gold,edge,hide,ink,ink])
        tube([(x*1.43,y,z,4),(x*1.43-8,y*1.13,z+13,.2)],[shell,bone])
export('SM_ThornbackLegs')
# Domed shield and overlapping dorsal armor
ball(-9,0,23,40,31,37,hide,8)
ball(-45,0,17,42,27,25,ink,13)
for i in range(5):
    x=-14-i*14
    w=32-i*2.8
    z=38-i*6
    tube([(x-20,0,z-5,w*.65,10),(x-16,0,z,w,18),(x,0,z+7,w*.96,19),(x+7,0,z+10,w*.68,14)],[gold,edge,shell,hide],16)
    tube([(x-6,0,z+13,8),(x-14,0,z+24,5),(x-31,0,z+35,.25)],[ink,gold,bone])
for i in range(4):
    ball(17+i*2,0,4+i*9,12,21+i,7,shell,1)
ball(32,0,40,26,24,21,ink,-7)
ball(35,0,53,26,26,13,shell,-8)
tube([(59,0,44,3),(47,0,59,11),(26,0,68,8),(7,0,88,.4)],[gold,edge,shell,ink])
for s in (-1,1):
    ball(44,15*s,45,13,11,10,hide,-5)
    ball(52,17*s,46,8,8,5,eye,-3)
    ball(46,23*s,51,4,4,3,eye)
    tube([(57,11*s,49,2),(45,21*s,56,6),(23,26*s,66,4),(6,29*s,76,.3)],[gold,edge,shell,ink])
    tube([(43,17*s,33,8),(59,21*s,26,7),(68,16*s,16,4),(71,5*s,13,.2)],[hide,edge,bone,bone])
    for i in range(3):
        tube([(55,(4+i*4)*s,32,2),(60,(3+i*4)*s,21+i*2,.1)],bone)
    # Sickle-like grasping forelimbs with an ivory cutting edge
    ball(1,30*s,37,17,14,16,shell)
    tube([(3,29*s,38,10),(-6,46*s,23,9),(4,58*s,34,7),(23,65*s,65,8)],[hide,ink,hide,ink])
    tube([(3,55*s,32,9),(10,60*s,45,12),(22,66*s,62,8),(21,70*s,82,.2)],[shell,edge,shell,gold])
    tube([(22,65*s,62,6),(42,68*s,62,7,12),(68,65*s,48,5,10),(81,53*s,25,3,6),(83,40*s,1,.3)],[ink,shell,edge,gold,bone])
    tube([(31,64*s,55,2),(50,64*s,48,3),(67,59*s,36,2),(83,40*s,1,.15)],bone)
    for j in range(3):
        tube([(-8-j*12,24*s,45-j*4,6),(-24-j*13,42*s,58-j*5,.2)],[edge,bone])
export('SM_ThornbackShell')
