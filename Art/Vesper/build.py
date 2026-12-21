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

# Head in character-local axes, centered at the head joint.
ink=(12,14,27)
teal=(16,61,72)
jade=(30,128,126)
gold=(211,137,46)
ivory=(255,210,106)
ball(0,0,5,14,14,15,teal)
ball(-4,0,9,12,14.4,12,jade)
ball(9,0,-1,7,9,8,ink,-1)
for i in range(4):
    ball(15-i*.4,0,1-i*2,1.5,5.8-i*.75,1.3,teal)
tube([(-14,0,10,2),(-8,0,19,4),(1,0,21,3),(10,0,16,2),(16,0,5,.5)],[teal,jade,gold,ivory,gold])
for s in (-1,1):
    # Rounded socket with a slanted array of convex ommatidia
    def eye(u,v,d):
        return V((9.7+d*.875-u*.484,s*(9.5+d*.484+u*.875+v*.23),6.6+v))
    for depth,w,h,color in [(0,8.9,11.2,gold),(.65,8.5,10.8,ink)]:
        last=None
        for j in range(13):
            t=.03+(pi-.06)*j/12
            ring=[point(eye(w*sin(t)*cos(k*tau/32),h*sin(t)*sin(k*tau/32),depth-6.9*cos(t)),color) for k in range(32)]
            if last:
                for k in range(32):
                    ids=[last[k-1],last[k],ring[k],ring[k-1]]
                    face(*(ids if s>0 else ids[::-1]))
            last=ring
    def lens(u,v,r):
        return eye(u,v,.8+6.9*sqrt(max(0,1-(u/8.5)**2-(v/10.8)**2))+r)
    for j in range(-5,6):
        for i in range(-5,6):
            u=(i+.5*(j%2))*2.01
            v=j*1.74
            if (u/7.65)**2+(v/9.96)**2>1: continue
            f=(v+10)/20
            c=mix((165,10,16),(255,119,6),f)
            c=mix(c,(255,239,108),max(0,1-hypot(u+2,v-4)*.19))
            mid=point(lens(u,v,.51),c,1.25)
            ring=[point(lens(u+1.085*cos(k*tau/6+pi/6),v+1.085*sin(k*tau/6+pi/6),.19),c,random.uniform(.68,.96)) for k in range(6)]
            for k in range(6):face(mid,ring[k-1],ring[k]) if s>0 else face(mid,ring[k],ring[k-1])
    tube([(-2,7*s,17,1.7),(1,10*s,24,1),(6,16*s,31,.55),(11,19*s,33,.38)],[gold,ink,ink,gold])
    ball(11,19*s,33,1.9,.92,1,ivory,.7)
    tube([(6,10*s,0,4),(13,9*s,-4,3),(17,6*s,-8,1.8),(19,2*s,-5,.16)],[jade,teal,gold,ivory])
    for i in range(3):
        tube([(-4,12*s,5-i*3,3.1),(-11,14*s,5-i*3,2.1),(-17,13*s,9-i*3,.15)],[teal,jade,gold])
export('SM_VesperHead')
