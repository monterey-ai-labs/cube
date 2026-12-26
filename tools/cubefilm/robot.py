import bpy as b, math, random
from math import sin,cos,pi
from mathutils import Vector as V
S=b.context.scene
def mat(name,c,r=.3,metal=0):
    m=b.data.materials.new(name);m.use_nodes=True
    sh=m.node_tree.nodes['Principled BSDF'];sh.inputs['Base Color'].default_value=(*c,1)
    sh.inputs['Metallic'].default_value=metal;sh.inputs['Roughness'].default_value=r
    return m
metal=mat('Satin aluminum',(.49,.48,.46),.24,.82)
gun=mat('Hard anodized',(.04,.047,.056),.31,.68)
dark=mat('ABS',(.006,.008,.012),.38)
edge=mat('Piano black',(.007,.011,.015),.24)
bronze=mat('Brass',(.57,.27,.055),.24,.81)
cable=mat('Blue silicone',(.014,.074,.42),.4)
wood=walnut()
colors=[mat('Tile '+str(i),c,.31) for i,c in enumerate([(.88,.9,.92),(.97,.63,.008),(.91,.135,.004),(.54,.007,.014),(.003,.014,.205),(.003,.14,.66)])]
def obj(name,data,p,parent=None):
    o=b.data.objects.new(name,data);S.collection.objects.link(o)
    if parent:o.parent=parent
    o.location=p
    return o
def bevel(o,r,n=3):
    m=o.modifiers.new('Radiused','BEVEL');m.width=r;m.segments=n;m.harden_normals=True
    return o
def boxes(name,bs,mats,r=.0006,n=3,parent=None):
    verts=[];faces=[];ids=[]
    for (x,y,z),(w,d,h),idx in bs:
        i=len(verts)
        verts.extend([(x+u*w*.5,y+v*d*.5,z+s*h*.5) for s in (-1,1) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        faces.extend([tuple(i+j for j in k) for k in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])
        ids.extend([idx]*6)
    mesh=b.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    for m in mats:mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',ids)
    o=obj(name,mesh,(0,0,0),parent)
    return bevel(o,r,n) if r else o
def box(pos,size,m,r=.001,parent=None):
    return boxes(m.name,[(pos,size,0)],[m],r,4,parent)
def pin(pos,r,h,m,parent=None,axis=1,n=32):
    b.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h)
    o=b.context.object;o.data.materials.append(m);o.parent=parent;o.location=pos
    if axis==1:o.rotation_euler.x=pi/2
    if axis==0:o.rotation_euler.y=pi/2
    return bevel(o,min(.0004,r*.08))
def cableCurve(coords,p,parent=None):
    c=b.data.curves.new('Feed','CURVE');c.dimensions='3D';c.bevel_depth=.0022;c.bevel_resolution=3;c.resolution_u=12
    spl=c.splines.new('BEZIER');spl.bezier_points.add(len(coords)-1)
    for knot,co in zip(spl.bezier_points,coords):
        knot.co=co;knot.handle_left_type=knot.handle_right_type='AUTO'
    c.materials.append(cable)
    return obj('Tube',c,p,parent)
from sunset import sunset
# A solved face is divided into nine separate colored plastic tiles.
s=.057; pitch=.0185; z0=.144; slot=6
X=(slot-10)*s;Z=z0+20*s
rows=[];dots=[]
for i in range(21):
 for j in range(21):
    if i==slot and j==20: continue
    x=(i-10)*s;z=j*s+z0
    rows.append(((x,0,z),(.0559,.0554,.0559),0))
    for u in range(3):
        for v in range(3):
            dots.append(((x+(u-1)*pitch,-.0277,z+(v-1)*pitch),(.01786,.002,.01786),sunset(3*i+u,j*3+v)))
boxes('440 inserts',rows,[dark],.00125,2)
boxes('Hand polished faces',dots,colors,.00082,3)
box((0,.054,.714),(1.26,.048,1.25),gun,.012)
for sign in [-1,1]:
    box((sign*.611,.004,.714),(.025,.072,1.24),metal,.003)
    box((sign*.607,-.033,.714),(.006,.002,1.234),bronze,.0005)
    for j in range(9):
        pin((sign*.612,-.033,.132+j*.146),.0045,.004,gun)
        pin((sign*.612,-.035,.132+j*.146),.0024,.001,dark,None,1,6)
    box((0,.002,.714+sign*.613),(1.21,.071,.026),metal,.003)
    box((0,-.035,.714+sign*.607),(1.211,.002,.006),bronze,.0008)
box((0,0,-.024),(2.4,1.35,.047),wood,.008)
box((0,0,-.17),(2.33,1.3,.25),gun,.013)
for i in range(3):box(((i-1)*.767,-.659,-.21),(.762,.023,.316),wood,.002)
box((0,.63,1),(7,.1,3.8),mat('Stucco',(.078,.066,.06),.78))
for i in range(11):box((1.05+i*.058,.55,.95),(.038,.04,2.5),wood,.003)
# Two guide columns, full-length traverse and vacuum spindle
for x in [-.735,.735]:
    box((x,-.217,.775),(.061,.055,1.55),gun,.004)
    box((x,-.217,.012),(.136,.195,.022),metal,.003)
    for i in [-1,1]:pin((x+i*.022,-.253,.76),.007,1.5,metal,None,2)
    for z in [.071,1.49]:
        box((x,-.251,z),(.082,.04,.073),metal,.004)
        for dx in [-.03,.03]:pin((x+dx,-.274,z),.005,.007,gun,None,1,6)
bridge=obj('Crosshead',None,(0,0,0))
box((0,-.305,.113),(1.516,.058,.061),metal,.004,bridge)
for z in [.096,.13]:
    box((0,-.335,z),(1.46,.005,.008),dark,.001,bridge)
    pin((0,-.345,z),.004,1.5,metal,bridge,0)
for x in [-.735,.735]:
    box((x,-.287,.114),(.096,.1,.107),gun,.004,bridge)
    for z in [.085,.139]:pin((x,-.34,z),.012,.012,metal,bridge)
head=obj('Slide',None,(0,0,0),bridge)
box((0,-.366,.111),(.11,.034,.089),gun,.006,head)
box((0,-.388,.108),(.094,.018,.079),metal,.005,head)
for x in [-.036,.036]:
    for z in [.081,.135]:
        pin((x,-.399,z),.006,.004,gun,head)
        pin((x,-.401,z),.003,.002,dark,head,1,6)
box((0,-.307,.045),(.038,.049,.11),gun,.004,head)
for x in [-.022,.022]:
    box((x,-.309,.04),(.005,.042,.102),metal,.001,head)
pin((0,-.322,0),.023,.113,metal,head)
for y in [-.361,-.338,-.275]:pin((0,y,0),.0245,.009,gun,head)
pin((0,-.381,0),.017,.006,bronze,head)
cableCurve([(0,-.39,0),(.049,-.434,.044),(.084,-.357,.168),(.02,-.34,.168)],(0,0,0),head)
spindle=obj('Spindle',None,(0,0,0),head)
pin((0,-.185,0),.009,.281,metal,spindle)
pin((0,-.054,0),.012,.022,gun,spindle)
pin((0,-.042,0),.0095,.006,bronze,spindle)
for k in range(4):pin((0,-.039+.0028*k,0),.007+k*.0017,.003,edge,spindle)
# Moving last cube with rotating upper layer
piece=obj('Last cube',None,(0,0,0))
cap=obj('Top',None,(0,0,0),piece)
for i in [-1,0,1]:
 for j in [-1,0,1]:
  for k in [-1,0,1]:
    p=cap if k==1 else piece
    x,y,z=i*pitch,j*pitch,k*pitch
    box((x,y,z),(.01835,)*3,dark,.00125,p)
    if j==-1:box((x,y-.0092,z),(.01786,.002,.01786),colors[sunset(slot*3+i+1,61+k)],.00079,p)
    if i:box((x+i*.0092,y,z),(.002,.01786,.01786),colors[1 if i<0 else 2],.00079,p)
    if k:box((x,y,z+k*.0092),(.01786,.01786,.002),colors[0 if k==1 else 4],.00079,p)
    if j==1:box((x,y+.0092,z),(.01786,.002,.01786),colors[3],.00079,p)
# Handoff station with rubber wheels twisting the top.
feed=(-.492,-.169,.082)
station=obj('Turntable',None,feed)
box((0,0,-.056),(.158,.16,.048),gun,.004,station)
pin((0,0,-.037),.038,.019,metal,station,2)
for d in [-1,1]:
    box((d*.045,.003,-.017),(.031,.056,.033),metal,.002,station)
    box((d*.03,0,-.01),(.003,.043,.016),edge,.0008,station)
    for y in [-.018,.018]:
        pin((d*.047,y,.002),.006,.007,gun,station,2)
        pin((d*.047,y,.006),.003,.001,dark,station,2,6)
rot=obj('Wrist',None,(0,0,0),station)
for d in [-1,1]:
    box((d*.033,0,.022),(.007,.043,.014),gun,.001,rot)
    box((d*.0295,0,.022),(.002,.035,.011),edge,.0005,rot)
    pin((d*.033,0,.034),.003,.015,metal,rot,2)
box((0,0,.04),(.076,.02,.007),metal,.0012,rot)
pin((0,0,.057),.012,.034,metal,rot,2)
pin((0,0,.074),.016,.01,gun,rot,2)
# Lift the twisting head up and left after the cube settles.
guide=obj('Lift station',None,feed)
pin((-.14,0,.068),.010,.298,metal,guide,2)
pin((-.14,0,-.074),.023,.012,gun,guide,2)
box((-.070,0,.213),(.174,.041,.021),metal,.003,guide)
pin((0,0,.214),.018,.036,gun,guide,2)
pin((0,0,.148),.008,.152,metal,rot,2)
for i in range(5):
    pin((0,0,.081+i*.005),.012,.004,gun,rot,2)
for side in (-1,1):
    for i in range(5):
        for j in [-1,1]:
            pin((side*.735+j*.022,-.28,.3+i*.23),.002,.004,gun)
def area(p,target,power,color,size,h):
    l=b.data.lights.new('Softbox','AREA');l.energy=power;l.color=color;l.shape='RECTANGLE';l.size=size;l.size_y=h
    o=obj('Studio',l,p);o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
area((1.85,-1.1,1.7),(0,0,.7),122,(1,.92,.8),1.3,1.7)
area((-1.45,-1.15,1.85),(0,0,.66),148,(.72,.82,1),1.36,1.2)
area((0,.42,1.92),(0,.5,.44),116,(1,.55,.24),1.92,.36)
area((0,.2,1.64),(0,-.19,.22),49,(1,.87,.63),1.3,.48)
cam=obj('Dolly',b.data.cameras.new('Cinema'),(0,0,0));S.camera=cam;cam.data.clip_start=.005;cam.data.dof.use_dof=True
def aim(pos,t,lens,fstop):
    cam.location=pos;delta=V(t)-cam.location;cam.rotation_euler=delta.to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
    cam.data.dof.focus_distance=delta.length;cam.data.dof.aperture_fstop=fstop
def ease(x,a,z):
    u=max(0,min(1,(x-a)/(z-a)))
    return u*u*u*(u*(u*6-15)+10)
def pose(f):
    cap.rotation_euler.z=rot.rotation_euler.z=(1-ease(f,10,38))*pi/2
    rot.location.z=.065*ease(f,39,49)
    guide.location.x=feed[0]-.102*ease(f,46,55)
    rot.location.x=guide.location.x-feed[0]
    px,py,pz=feed
    x=px+(X-px)*ease(f,60,101)
    z=pz+(Z-pz)*ease(f,56,109)
    y=py*(1-ease(f,108,130))
    piece.location=(x,y,z)
    bridge.location.z=z
    head.location.x=x+.895*ease(f,150,196)
    spindle.location.y=y-.12*ease(f,141,163)
    if f<55:
        t=f/55;aim((px+.103-.072*t,py-.204,pz+.082),(px,py,pz+.008),58,9)
        bridge.location.z=.42
    elif f<109:
        q=(f-55)/54;aim((x+.405+.19*q,-.648-.19*q,z+.13-.27*q),(x,-.177,z+.034),52,5.6)
    elif f<150:
        t=(f-109)/41;aim((x-.25,-.203-.07*t,z+.085),(x,y-.008,z),66,9)
    else:
        t=ease(f,142,218);aim((-.57+.43*t,-1.13-2.17*t,1.52-.49*t),(-.176*(1-t),-.042,1.16-.495*t),47-6*t,5.6)
