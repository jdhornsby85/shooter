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

# Whiptail. Dark violet plates with turquoise seams and amber sensory organs.
ink=(20,14,39)
plum=(62,31,88)
indigo=(75,56,139)
violet=(141,93,184)
cyan=(45,224,216)
bone=(255,208,137)
amber=(255,101,12)
ball(-12,0,-8,79,46,31,ink)
for s in [-1,1]:
    # Three pairs of walking legs with spurs
    for j in [-1,0,1]:
        x=40*j-18
        y=s*(134-abs(j)*20)
        k=2*x+4
        ball(x*.85,38*s,-6,17,16,16,plum)
        tube([(x*.85,38*s,-9,11),(x,64*s,-22,14),(x*1.4,y*.76,9,9),(k,y,20,7)],[ink,indigo,plum,cyan])
        ball(k,y,20,10,10,10,ink)
        tube([(k,y,19,8),(k+4*j,y+8*s,10,12),(k+16*j,y+12*s,-44,6),(k+12*j,y+8*s,-68,4),(k+18*j+6,y+16*s,-93,.5)],[violet,indigo,plum,cyan,ink])
        tube([(k,y,15,7),(k-12,y+10*s,32,.25)],[plum,bone])
    # Slender, elongated first pair of legs forms the feelers
    tube([(36,38*s,8,7),(28,84*s,50,5),(64,127*s,66,3),(139,156*s,36,2),(187,144*s,-15,1.1),(197,128*s,-48,.3)],[ink,indigo,cyan,plum,ink,amber])
export('SM_WhiptailLegs')
# Ridged abdomen
ball(-74,0,2,80,53,38,ink,4)
for j in range(7):
    x=-119+17*j
    w=37+18*sin(.52*j)
    tube([(x-17,0,6,w*.78,24),(x-11,0,9,w,35),(x-8,0,9,w,36),(x+7,0,9,w*.86,32)],[ink,cyan,indigo,plum],20)
    for s in [-1,1]:
        tube([(x-8,s*w*.6,31,6),(x-23,s*w*.8,40,.35)],[violet,plum])
# Segmented flagellum sweeps sideways above the back. No stinger.
path=[(-135,0,3),(-156,3,11),(-173,8,29),(-180,16,54),(-178,26,78),(-167,37,98),(-146,53,113),(-117,71,123),(-82,87,132),(-44,98,141),(-6,97,149),(22,87,154),(43,69,154),(55,47,148),(61,31,134)]
for j,(a,b) in enumerate(zip(path,path[1:])):
    r=16*(1-j/14)**1.7+1
    tube([(*a,r),(*V(a).lerp(V(b),.2),r*1.03),(*b,r*.77)],[cyan if j%2==0 else violet,indigo if j<10 else ink,plum if j<11 else amber],10)
ball(62,30,133,2,2,3,amber)
# Cephalothorax, brows and eye clusters
ball(17,0,12,61,56,41,plum)
ball(16,0,28,53,51,31,indigo,-4)
ball(60,0,14,34,39,27,ink)
for s in [-1,1]:
    tube([(-8,26*s,53,7),(35,32*s,47,10),(74,17*s,39,6),(89,11*s,17,1)],[plum,violet,cyan,ink])
    for i in range(3):
        r=10-2*i
        x=84-8*i
        y=s*(12+10*i)
        ball(x,y,24,r+3,r+3,r+3,ink)
        ball(x+4,y,25,r,r,r,amber)
        ball(x+8,y,28,r*.6,r*.74,r*.65,bone)
    tube([(78,13*s,7,10),(94,16*s,-2,8),(98,9*s,-19,.3)],[plum,amber,bone])
    # Powerful hooked chelae; toothed opposing fingers
    tube([(36,41*s,10,19),(29,69*s,-9,17),(53,92*s,-18,13),(89,99*s,2,15)],[plum,indigo,cyan,ink])
    ball(100,99*s,6,39,29,30,plum,12)
    ball(100,105*s,15,37,24,26,indigo,12)
    tube([(83,122*s,16,8),(110,126*s,30,10),(137,113*s,42,6),(158,94*s,39,.2)],[violet,cyan,indigo,plum])
    tube([(111,104*s,18,21),(135,99*s,27,20),(155,83*s,34,13),(166,59*s,30,8),(164,42*s,15,.3)],[plum,indigo,violet,amber,bone])
    tube([(108,94*s,2,14),(129,77*s,-5,13),(139,59*s,-4,7),(141,43*s,6,.2)],[ink,plum,amber,bone])
    for i in range(3):
        tube([(131+9*i,(88-8*i)*s,20,5),(132+9*i,(80-8*i)*s,8,.2)],[amber,bone])
export('SM_Whiptail')
