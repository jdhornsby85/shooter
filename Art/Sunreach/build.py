"""Blender 5.3 background generator. Coordinates in metres, X forward, Y right."""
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
    verts.append((x,-y,z))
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
def polar(a,r,z=0): return V((r*cos(a),r*sin(a),z))
def join(a,b):
    for i in range(len(a)): face(a[i-1],a[i],b[i],b[i-1])
def blob(p,r,c,n=8):
    x,y,z=r
    last=None
    start=R(0,6)
    for f,w in [(-.92,.39),(-.45,.91),(.22,1),(.8,.65),(.99,.26)]:
        ring=[]
        for j in range(n):
            a=j*tau/n+start+R(-.1,.1)
            d=w*R(.83,1.16)
            ring.append(point(p+V((cos(a)*x*d,sin(a)*y*d,z*(f+R(-.12,.12)))),c,(.88+.24*f)*R(.92,1.08)))
        if last: join(last,ring)
        else: face(*ring[::-1])
        last=ring
    face(*last)
def limb(path,n=8):
    last=None
    ref=V((1,0,0))
    for i,(p,r) in enumerate(path):
        axis=(path[min(i+1,len(path)-1)][0]-path[max(i-1,0)][0]).normalized()
        side=axis.cross(ref).normalized()
        ref=side.cross(axis)
        ring=[]
        for j in range(n):
            a=j*tau/n
            ring.append(point(p+(ref*cos(a)+side*sin(a))*r*R(.92,1.09),(112,69,52),(.76+.24*min(1,max(0,p.z/3)))*(.85 if j%3==0 else 1.08)))
        if last: join(last,ring)
        else: face(*ring[::-1])
        last=ring
    face(*last)
for t in range(5):
    crown=[(121,180,54),(78,159,73),(157,191,48),(66,143,92),(245,162,38)][t]
    base=V((0,0,0))
    bend=polar(R(0,tau),R(.65,1.5))
    fork=bend+V((0,0,3.8))
    limb([(V((0,0,-1.3)),1.25),(base,1.19),(-bend*.19+V((0,0,1.25)),.81),(bend*.33+V((0,0,2.4)),.71),(fork,.58),(fork+V((0,0,.7)),.36)],12)
    for j in range(8):
        a=j*tau/8
        limb([(polar(a,2.9,-.44),.14),(polar(a+.2,1.4,.17),.38),(polar(a,.41,1.55),.36)],6)
    for j in range(8):
        a=j*2.4+R(-.25,.25)
        h=R(6,7.4)+.57*j
        reach=R(5,7)-.46*j
        p=fork+polar(a+.35,reach*.42,(h-4)*.49)
        q=fork+polar(a,reach*.82,h-5.2)
        tip=fork+polar(a-.08,reach,h-3.8)
        limb([(fork-V((0,0,.6)),.43),(p,.33),(q,.21),(tip,.08)])
        tip2=q+polar(a+1.3,1.88,1.1)
        limb([(p,.22),(q+polar(a+1.3,1,.16),.15),(tip2,.06)],6)
        blob(tip,(3.15,3,1.22),crown,11)
        blob(tip2,(2.1,1.88,.94),crown)
        for k in range(8):
            s=R(.87,1.71)
            blob(tip+polar(k*.785,R(1.5,2.7),R(-.44,.68)),(s,s*.92,s*.69),mix(crown,(255,232,83),R(0,.21)),7)
    export('SM_Windbough'+str(t))
lakes=[(-9,24,44,28),(75,-66,38,32),(-105,-91,31,44)]
def shore(x,y):
    return min((hypot((x-a+3*sin(y*.14))/w,(y-b+2.8*sin(x*.13))/h)-1)*min(w,h) for a,b,w,h in lakes)
def height(x,y):
    d=shore(x,y)
    r=hypot(x,y)
    hills=4+1.5*sin(x*.047+y*.04)+1.3*cos(.075*y)+.96*sin(.077*x-.03*y)+.25*sin(.17*x)*sin(.19*y)
    return max(-.6,min(d*.18,1.1+d*.065*(hills*.54),hills)) + max(0,r-160)*(.37+.15*sin(.07*x+.06*y)+.09*cos(y*.14)) + max(0,r-196)*(.3+.17*sin(.21*x)*cos(.13*y))
def grid(a,b,size,step,fn):
    for i in range(size+1):
        for j in range(size+1):
            x=a+i*step;y=b+j*step
            z,c=fn(x,y,shore(x,y))
            k=point((x,y,z),c)
            if i*j:
                face(k-size-2,k-1,k)
                face(k-size-2,k,k-size-1)
def ground(x,y,d):
    z=height(x,y)
    f=.5+.2*cos(y*.25+x*.08)+.22*sin(x*.18-y*.09)+.12*sin(y*.6)*sin(x*.5)+R(-.08,.08)
    c=mix((82,147,59),(192,208,75),f)
    c=mix((233,193,120),c,(d-1.6+.68*sin(x+y))*.5)
    c=mix(c,(107,102,124), (z-10)/17)
    return z,mix(c,(229,226,210),(z-45)/12)
grid(-240,-240,320,1.5,ground)
export('SM_Uplands',True)
for a,b,w,h in lakes:
    grid(a-51,b-51,102,1,lambda x,y,d:(.008*sin(x*2+y),mix((89,226,203),(14,117,175),-d*.077+.05*sin(x*.64+y))))
    for j in range(850):
        x=a+R(-w,w);y=b+R(-h,h)
        if shore(x,y)>-.3: continue
        s=R(.15,1.16)
        ids=[point((x+i*s,y+k,.025),(172,247,236)) for i,k in [(-1,0),(.25,-.045),(1,0),(0,.04)]]
        face(*ids)
export('SM_Lakes',True)
layout=[]
def plant(x,y,t,s):
    layout.append([t,x,y,height(x,y)-.15,R(0,360),s])
plant(-59,-13,0,1.36)
plant(-54,24,1,1.1)
plant(-37,-18,4,.83)
for j in range(83):
    a=R(-165,165);b=R(-165,165)
    for k in range(random.randint(2,6)):
        x=a+R(-16,16);y=b+R(-16,16)
        if hypot(x,y)>175 or shore(x,y)<4 or (-90<x<0 and -13<y<22):continue
        if all(hypot(x-i,y-l)>9 for _,i,l,*_ in layout):
            plant(x,y,choice([0,0,1,1,2,2,3,3,4]),R(.59,1.51))
with open(os.path.join(out,'groves.json'),'w') as f: json.dump(dict(start=[-76,0,height(-76,0)+1.15],trees=layout),f,indent=1)
for j in range(365):
    x=R(-168,168);y=R(-168,168)
    d=shore(x,y)
    if d<-2 or hypot(x+76,y)<9:continue
    s=R(.34,1.4) if d<10 else R(.44,2.45)
    for k in range(4):
        u=x+R(-s,s);v=y+R(-s,s)
        blob(V((u,v,height(u,v)-.2*s)),(s,s*.81,s*R(.65,1.39)),choice([(138,122,111),(130,122,128),(164,150,131)]),6)
        s*=.72
export('SM_Stones')
for j in range(19000):
    x=R(-155,155);y=R(-155,155)
    d=shore(x,y)
    if d<1 or hypot(x,y)>165:continue
    flower=j%13==0
    tint=choice([(255,202,38),(245,240,209),(164,108,224)])
    for k in range(7):
        u=x+R(-1,1);v=y+R(-1,1)
        p=V((u,v,height(u,v)-.09))
        a=R(0,tau)
        w=polar(a,.078)
        tip=p+polar(a+1.57,.14,R(.19,.51)*(2 if d<2.6 else 1))
        face(point(p-w,(61,117,44)),point(p+w,(67,134,42)),point(tip,(203,218,68)))
        if flower and k<3:
            face(*[point(tip+polar(i*1.57,.115,i%2*.074),tint) for i in range(4)])
export('SM_Meadow')
print(len(layout),'trees')
