import unreal as u
import random
from math import sin, cos, pi, sqrt, exp, atan2, degrees, hypot
from random import uniform as rand, choice

if "-run=pythonscript" not in u.SystemLibrary.get_command_line().lower():
    raise RuntimeError("Run via the Unreal PythonScript commandlet")

random.seed(8721)
V=u.Vector
C=u.LinearColor
R=u.Rotator
root="/Game/ProjectWild/"
art=root+"Art/Environment/Amberwood"
target=root+"Maps/L_Amberwood"
lib=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
world=None
mat=None

def spawn(cls,p,pitch=0,yaw=0):
    a=actors.spawn_actor_from_class(cls,V(*(100*v for v in p)),R(pitch=pitch,yaw=yaw))
    if not a:
        raise RuntimeError(str(cls))
    return a

def material():
    name="M_Amberwood"
    if lib.does_asset_exist(art+"/"+name):
        return u.load_asset(art+"/"+name)
    m=tools.create_asset(name,art,u.Material,u.MaterialFactoryNew())
    m.set_editor_property("two_sided",True)
    mel=u.MaterialEditingLibrary
    vc=mel.create_material_expression(m,u.MaterialExpressionVertexColor,-450,-60)
    rough=mel.create_material_expression(m,u.MaterialExpressionConstant,-320,170)
    rough.set_editor_property("r",0.9)
    if not mel.connect_material_property(vc,"",u.MaterialProperty.MP_BASE_COLOR):
        raise RuntimeError("Missing vertex color")
    if not mel.connect_material_property(rough,"",u.MaterialProperty.MP_ROUGHNESS):
        raise RuntimeError("Missing roughness")
    mel.recompile_material(m)
    lib.save_loaded_asset(m)
    return m

def add(a,b):
    return tuple(x+y for x,y in zip(a,b))
def mul(a,t):
    return tuple(t*x for x in a)
def unit(v):
    return mul(v,1/sqrt(sum(x*x for x in v)))
def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def mix(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))
def radial(r,a,h=0):
    return (r*cos(a),r*sin(a),h)
def clamp(t):
    return min(1,max(0,t))

class Mesh:
    def __init__(self):
        self.v=[]
        self.c=[]
        self.f=[]
    def point(self,p,col):
        self.v.append(V(p[0]*100,p[1]*100,p[2]*100))
        self.c.append(C(*col,1))
        return len(self.v)-1
    def tri(self,i,j,k):
        self.f.append(u.IntVector(i,k,j))
    def quad(self,i,j,k,l):
        self.tri(i,j,k)
        self.tri(i,k,l)
    def strip(self,a,b,n):
        for i in range(n):
            j=(i+1)%n
            self.quad(a+i,a+j,b+j,b+i)
    def append(self,dm,section):
        buf=u.GeometryScriptSimpleMeshBuffers()
        buf.set_editor_property("vertices",self.v)
        buf.set_editor_property("triangles",self.f)
        buf.set_editor_property("vertex_colors",self.c)
        buf.set_editor_property("uv0",[u.Vector2D((v.x+0.29*v.z)/500,(v.y+0.48*v.z)/500) for v in self.v])
        dm.append_buffers_to_mesh(buf,material_id=section)
    def save(self,name,collision=False,smooth=False,foliage=None,materials=None):
        path=art+"/SM_"+name
        if lib.does_asset_exist(path) and not foliage and not materials:
            return u.load_asset(path)
        dm=u.DynamicMesh()
        self.append(dm,0)
        if foliage:
            foliage.append(dm,1)
        if smooth:
            dm.set_per_vertex_normals()
        else:
            dm.set_per_face_normals()
        opt=u.GeometryScriptCreateNewStaticMeshAssetOptions()
        opt.enable_collision=collision
        opt.enable_recompute_tangents=True
        if collision:
            opt.collision_mode=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        if lib.does_asset_exist(path):
            mesh=u.load_asset(path)
        else:
            mesh,result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,path,opt)
        if not mesh:
            raise RuntimeError(path)
        if foliage or materials:
            edit=u.GeometryScriptCopyMeshToAssetOptions()
            edit.enable_recompute_tangents=True
            edit.replace_materials=True
            edit.new_materials=materials or [mat,mat]
            edit.new_material_slot_names=["Wood","Leaves"] if foliage else ["Details"]
            _,result=u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm,mesh,edit,u.GeometryScriptMeshWriteLOD(),False)
            subsystem=u.get_default_object(u.StaticMeshEditorSubsystem)
            if result!=u.GeometryScriptOutcomePins.SUCCESS or mesh.get_num_sections(0)!=len(edit.new_materials):
                raise RuntimeError(str(result)+" "+str(mesh.get_num_sections(0)))
            for idx,solid in enumerate([True,False] if foliage else [collision]):
                subsystem.enable_section_collision(mesh,solid,0,idx)
                assert subsystem.is_section_collision_enabled(mesh,0,idx)==solid
            print("PW_MESH",name,len(self.f),len(foliage.f) if foliage else 0)
        else:
            mesh.set_material(0,mat)
        if not lib.save_loaded_asset(mesh,False):
            raise RuntimeError(path)
        return mesh
    def tube(self,pts,radii,col,n=7,caps=True,jitter=0.07):
        start=len(self.v)
        direction=unit(add(pts[-1],mul(pts[0],-1)))
        ref=(0,0,1) if abs(direction[2])<0.92 else (0,1,0)
        basis=unit(cross(direction,ref))
        side=cross(direction,basis)
        phase=rand(0,pi*2/n) if jitter else 0
        facets=[rand(0.73,1.15) for i in range(n)]
        for k,(p,r) in enumerate(zip(pts,radii)):
            ring=len(self.v)
            for i in range(n):
                ang=2*pi*i/n+phase
                v=add(mul(basis,cos(ang)),mul(side,sin(ang)))
                self.point(add(p,mul(v,r*rand(1-jitter,1+jitter))),mul(col,facets[i]*(0.78+0.22*k/(len(pts)-1))))
            if k:
                self.strip(ring-n,ring,n)
        if caps:
            for i in range(1,n-1):
                self.tri(start,start+i+1,start+i)
                self.tri(ring,ring+i,ring+i+1)
    def crown(self,p,scale,col,n=8,moss=False):
        phase=rand(0,6.28)
        for k,(z,r) in enumerate([(-0.88,0.42),(-0.27,0.94),(0.37,0.91),(0.82,0.55)]):
            ring=len(self.v)
            for i in range(n):
                ang=phase+2*pi*(i+0.29*(k%2))/n
                t=r*rand(0.78,1.19)
                q=(cos(ang)*scale[0]*t,sin(ang)*scale[1]*t,(z+rand(-0.14,0.14))*scale[2])
                shade=mul(col,rand(0.78,1.19)*[0.45,0.69,1,1.22][k])
                if moss and k==3:
                    shade=mul((0.145,0.245,0.032),rand(0.68,1.3))
                self.point(add(p,q),shade)
            if k:
                self.strip(ring-n,ring,n)
            else:
                base=ring
        t=self.point(add(p,(0,0,scale[2])),mul((0.14,0.26,0.04) if moss else col,1.25))
        b=self.point(add(p,(0,0,-scale[2])),mul(col,0.4))
        for i in range(n):
            self.tri(ring+i,ring+(i+1)%n,t)
            self.tri(base+(i+1)%n,base+i,b)
    def box(self,p,size,col,a=0):
        base=len(self.v)
        for h in [-1,1]:
            for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                x,y=i*size[0]/2,j*size[1]/2
                self.point(add(p,(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),h*size[2]/2)),mul(col,rand(0.88,1.1)))
        self.strip(base,base+4,4)
        self.quad(base,base+3,base+2,base+1)
        self.quad(base+4,base+5,base+6,base+7)

def place(mesh,p=(0,0,0),yaw=0,scale=1,solid=True,shadow=True):
    a=spawn(u.StaticMeshActor,p,yaw=yaw)
    a.set_actor_label(mesh.get_name())
    c=a.static_mesh_component
    c.set_static_mesh(mesh)
    if mesh.get_name().startswith(("SM_WildGrass","SM_Fern")):
        c.set_editor_property("ld_max_draw_distance",2150.0)
    if mesh.get_name()=="SM_MossStone":
        c.set_editor_property("ld_max_draw_distance",6200.0)
    a.set_actor_scale3d(V(*(scale if isinstance(scale,tuple) else (scale,scale,scale))))
    if not solid:
        c.set_collision_profile_name("NoCollision")
        c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    c.set_cast_shadow(shadow)
    return a

def trail(x):
    return 2.8*sin(x*0.152)-1.4*sin(x*0.305)
def path_z(x):
    return 0.045*x-0.8*sin(0.123*x)-0.25*sin(x*0.32)+2.4*exp(-((x-55)/10)**2)
def width(x):
    return 1.67+0.15*sin(x*0.86)+0.13*cos(x*1.72)
def ground(x,y):
    d=abs(y-trail(x))
    side=clamp((d-1.6)/8.5)
    h=path_z(x)+side*(1.55+0.84*sin(0.32*x+0.33*y)+0.68*sin(0.61*y-0.08*x)+0.22*cos(0.83*x-y))
    h+=0.7*max(0,abs(y)-17)+0.55*max(0,-x-7)+0.62*max(0,x-68)
    return h

def valley(source_only=False):
    m=Mesh()
    for i in range(181):
        x=-12+i*0.5
        for j in range(113):
            y=trail(x)+(j-56)*0.46
            if i not in (0,180) and j not in (0,112):
                xx=x+rand(-0.09,0.09)
                y+=rand(-0.11,0.11)
            else:
                xx=x
            d=abs(y-trail(xx))
            dirt=mix((0.31,0.162,0.066),(0.49,0.32,0.134),clamp(0.47+0.32*sin(xx*2+y)+rand(-0.22,0.22)))
            grass=mix((0.049,0.106,0.026),(0.182,0.258,0.041),clamp(0.5+0.2*sin(xx*0.65+y)+0.17*cos(y*0.63-xx*0.11)+rand(-0.18,0.18)))
            col=mix(dirt,grass,clamp((d-width(xx)+0.19)*2.1))
            n=m.point((xx,y,ground(xx,y)),col)
            if i and j:
                m.quad(n-114,n-1,n,n-113)
    if source_only:
        return m
    place(m.save("Valley",True,True))

wood=(0.133,0.060,0.025)
timber=(0.225,0.103,0.034)
stone=(0.275,0.262,0.215)
charcoal=(0.045,0.028,0.019)
cream=(0.79,0.62,0.37)
roof=(0.405,0.079,0.025)
def leaf(m,p,a,w,l,h,col):
    mid=add(p,radial(l*0.52,a,h*0.72))
    nd=m.point(p,mul(col,0.45))
    m.point(add(mid,radial(w,a+pi/2)),col)
    m.point(add(p,radial(l,a,h)),mul(col,1.32))
    m.point(add(mid,radial(w,a-pi/2)),mul(col,0.91))
    m.quad(nd,nd+3,nd+2,nd+1)

def oak_silhouette(idx,wood_mesh,foliage,roots,bark):
    spread,depth,height,lean,twist=[
        (1.08,0.93,0.94,0.72,0.16),
        (0.86,0.92,1.14,-0.87,-0.23),
        (1.03,1.08,0.89,-1.16,0.27),
        (0.93,0.84,1.09,1.29,-0.16)
    ][idx]
    for mesh in (wood_mesh,foliage):
        for i,v in enumerate(mesh.v):
            t=clamp((v.z-250)/920)
            if t==0:
                continue
            a=twist*t
            x=(v.x*cos(a)-v.y*sin(a))*(1+(spread-1)*t)
            y=(v.x*sin(a)+v.y*cos(a))*(1+(depth-1)*t)
            mesh.v[i]=V(x+lean*100*t,y+lean*41*sin(t*pi),250+(v.z-250)*height)
    state=random.getstate()
    random.seed(3217+idx)
    for i,(a,end) in enumerate(roots):
        if (i+idx)%3==0:
            continue
        bend=rand(0.25,0.49)*(-1 if i%2 else 1)
        path=[radial(0.93,a,0.35),radial(1.31,a+bend*0.52,0.17),
              radial(end*0.79,a+bend,0.024),radial(end,a+bend*0.83,-0.55)]
        wood_mesh.tube(path,[0.19,0.138,0.079,0.027],mul(bark,rand(0.77,1.13)),5)
    random.setstate(state)

def oak(idx,source_only=False):
    m=Mesh()
    canopy=Mesh()
    hue=[(0.13,0.28,0.035),(0.059,0.174,0.045),(0.28,0.37,0.042),(0.084,0.226,0.082)][idx]
    bark=wood if idx!=3 else (0.32,0.25,0.145)
    p=[(0,0,-0.65),(0,0,0.23),(0.13,0,1.5),(0.42,0.16,3.55),(0.27,0.08,4.7),(-0.3,-0.16,6.1),(-0.93,0,8.35)]
    m.tube(p,[1.32,1.06,0.76,0.65,0.64,0.46,0.12],bark,12)
    roots=[]
    for i in range(9):
        a=i*pi*2/9+rand(-0.28,0.28)
        end=rand(1.7,2.7)
        roots.append((a,end))
        m.tube([radial(0.37,a,1.5),radial(0.92,a,0.37),radial(end*0.78,a+0.12,0.05),radial(end,a,-0.48)],[0.25,0.47,0.23,0.065],bark)
    for k in range(8):
        a=2.4*k+idx
        h=3.45+k*0.52
        end=rand(3.35,5.25)
        b0=mix(p[3],p[6],(h-3.45)/5)
        b1=add(b0,radial(1.36,a,1.05))
        b2=add(b0,radial(end*0.71,a+0.17,1.62))
        b3=add(b0,radial(end,a,rand(2.5,3.9)))
        m.tube([b0,b1,b2,b3],[0.39-k*0.018,0.31,0.18,0.05],bark)
        for side in (-1,1):
            tip=add(b2,radial(rand(1.35,2.4),a+side*0.86,rand(0.86,2.15)))
            m.tube([b2,tip],[0.185,0.028],bark,5)
            center=add(tip,(0,0,0.55))
            r=rand(1.42,2.28)
            col=mul(hue,rand(0.69,1.08)+0.038*k)
            canopy.crown(center,(r,r*0.9,r*0.66),col,9)
            for j in range(5):
                ang=a+j*1.257
                v=add(center,radial(r*0.71,ang,rand(-0.54,0.42)))
                rim=len(canopy.v)+5
                canopy.crown(v,(0.99,0.88,0.72),mul(col,rand(0.72,1.22)),5)
                for l in range(8):
                    anchor=canopy.v[rim+l]
                    origin=(anchor.x/100,anchor.y/100,anchor.z/100)
                    yaw=atan2(origin[1]-v[1],origin[0]-v[0])+rand(-0.52,0.52)
                    size=rand(0.72,1.06)
                    fall=rand(-0.17,0.05)
                    leaf(canopy,origin,yaw,size*rand(0.08,0.16),size*rand(0.25,0.47),fall+rand(-0.16,0.11),mul(col,rand(0.84,1.24)))
    crown_base=len(canopy.v)
    canopy.crown((-0.6,0,10.36),(3.3,3.1,2.4),mul(hue,1.38),11)
    for i in range(3):
        a=rand(0,6.28)
        for j in range(23):
            anchor=canopy.v[crown_base+i*11+j%11]
            v=(anchor.x/100,anchor.y/100,anchor.z/100)
            angle=atan2(v[1],v[0]+0.6)+0.68*sin(a+j*2.4)
            leaf(canopy,v,angle,0.11,0.42,rand(-0.16,0.2),mul(hue,rand(0.74,1.37)))
    oak_silhouette(idx,m,canopy,roots,bark)
    if source_only:
        return m,canopy
    return m.save("Oak"+str(idx),True,foliage=canopy)

def rocks(source_only=False):
    m=Mesh()
    m.crown((0,0,0.35),(1.2,0.87,1.03),stone,7,True)
    m.crown((0.72,0.56,0.21),(0.68,0.56,0.69),mul(stone,0.76),6,True)
    m.crown((-0.97,-0.29,0.15),(0.5,0.48,0.51),mul(stone,1.22),5)
    return m if source_only else m.save("MossStone",True)

def fern(details=None):
    m=Mesh()
    for j in range(12):
        a=j*2.4
        l=rand(0.5,1.15)
        h=rand(0.33,0.8)
        col=mul((0.096,0.31,0.056),rand(0.58,1.28))
        def q(t):
            return radial(l*t,a,h*(2.5*t-1.9*t*t)-0.07)
        m.tube([q(k/6) for k in range(7)],[0.014]*7,mul(col,1.4),3)
        edge=radial(0.018,a+pi/2)
        for lod in details or ():
            for k in range(7):
                p=q(k/6)
                base=lod.point(add(p,edge),mul(col,1.22))
                lod.point(add(p,mul(edge,-1)),mul(col,1.22))
                if k:
                    lod.quad(base-2,base-1,base+1,base)
        for k in range(1,10):
            t=k/10
            for s in (-1,1):
                angle=a+s*0.94
                width=0.047*(1-0.61*t)
                length=0.255*(1-0.77*t)
                leaf(m,q(t),angle,width,length,0.075,col)
                if details:
                    middle,far=details
                    leaf(middle,q(t),angle,width,length,0.075,col)
                    offset=radial(width,angle+pi/2)
                    base=far.point(add(q(t),offset),mul(col,0.62))
                    far.point(add(q(t),radial(length,angle,0.075)),mul(col,1.32))
                    far.point(add(q(t),mul(offset,-1)),mul(col,0.9))
                    far.tri(base,base+2,base+1)
    return m if details else m.save("Fern")

def fern_levels():
    state=random.getstate()
    try:
        random.seed(8721)
        valley(True)
        for index in range(4):
            oak(index,True)
        rocks(True)
        details=[Mesh(),Mesh()]
        return [fern(details),*details]
    finally:
        random.setstate(state)

def tuft(idx):
    m=Mesh()
    tone=[(0.24,0.375,0.043),(0.135,0.268,0.037),(0.315,0.443,0.043)][idx]
    for i in range(46):
        p=radial(rand(0,0.68),rand(0,6.28),-0.095)
        h=rand(0.15,0.36)
        col=mul(tone,rand(0.64,1.38))
        for k in range(5):
            a=k*1.257+rand(-0.65,0.65)
            start=add(p,radial(0.07,a))
            tip=add(start,radial(rand(0.055,0.18)+0.064,a,h*rand(0.75,1.5)+0.08))
            base=m.point(add(start,radial(-0.03,a+pi/2)),mul(col,0.25))
            m.point(add(start,radial(0.03,a+pi/2)),mul(col,0.25))
            m.point(tip,mul(col,1.36))
            m.tri(base,base+1,base+2)
        if idx==2 and i%3==0:
            top=add(p,(0,0,h+0.29))
            m.tube([p,top],[0.012,0.008],tone,3)
            for k in range(5):
                leaf(m,top,k*pi*0.4,0.036,0.09,0.036,(0.96,0.85,0.62) if i%2 else (1,0.48,0.035))
            m.crown(add(top,(0,0,0.03)),(0.041,0.041,0.04),(0.97,0.46,0.01),4)
    return m.save("WildGrass"+str(idx))

def woodland():
    oaks=[oak(i) for i in range(4)]
    boulder=rocks()
    frond=fern()
    grasses=[tuft(i) for i in range(3)]
    def plant(mesh,x,y,s,solid=True,shadow=True):
        place(mesh,(x,y,ground(x,y)),rand(0,360),s,solid,shadow)
    trunks=[(4.4,-4.55,1.12),(5.5,4.75,1.16),(11,-6.8,0.89),(15,8.3,0.9),(21,-4.9,1.04),(28,3.6,1.08),(34,-8.6,1),(39,7.3,1.14),(47,-6.3,1.13),(53,10.3,1.1),(60,-7.2,0.97)]
    for i in range(500):
        x,y=rand(-11,74),rand(-22,22)
        if abs(trail(x)-y)<7.2 and x>-3 and x<65:
            continue
        if x>42 and -8<y<12 and x<70:
            continue
        if all(hypot(x-a,y-b)>4.4 for a,b,c in trunks):
            trunks.append((x,y,rand(0.59,1.24)))
    for i,(x,y,s) in enumerate(trunks):
        plant(oaks[choice([0,0,0,1,1,2,3])],x,y,s)
        if i<11:
            for k in range(7):
                angle=rand(0,6.28)
                plant(frond,x+1.66*cos(angle),y+1.66*sin(angle),rand(0.7,1.3),False)
    for i in range(230):
        x=rand(-9,69)
        y=rand(-19,19)
        if abs(y-trail(x))>3.45 and (x<46 or abs(y)>10):
            plant(boulder,x,y,rand(0.3,1.3))
    for x,y,s in [(3.5,3.15,0.65),(5.5,-2.62,0.55),(11.8,5.7,0.88),(16,-3.6,0.74),(28,-6.8,0.72)]:
        plant(boulder,x,y,s)
    for i in range(950):
        x=rand(-6,65)
        d=choice([-1,1])*(width(x)+0.45+rand(0,1)**1.8*8.6)
        y=trail(x)+d
        if abs(d)<2.8 and i%4==0:
            plant(frond,x,y,rand(0.37,0.82),False)
        else:
            plant(choice(grasses if i%5==0 else grasses[:2]),x,y,rand(0.72,1.45),False,False)
    m=Mesh()
    for i in range(970):
        x=rand(-6,65)
        y=trail(x)+choice([-1,1])*rand(0.2,2.3)
        r=rand(0.025,0.115)
        if i%3==0:
            leaf(m,(x,y,ground(x,y)+0.02),rand(0,6.28),r*0.43,r*2.2,0.023,choice([roof,(0.72,0.33,0.018),timber]))
        else:
            m.crown((x,y,ground(x,y)),(r,0.74*r,0.44*r),mul(stone,rand(0.65,1.5)),4)
    place(m.save("TrailDetails"),solid=False,shadow=False)

def arch():
    m=Mesh()
    def brick():
        return mul(stone,rand(0.65,1.34))
    for sign in (-1,1):
        y=sign*2.85
        m.box((0,y,-0.01),(1.6,1.57,0.88),brick())
        for i in range(6):
            m.box((rand(-0.06,0.06),y,0.69+i*0.52),(1.24,1.09,0.496),brick(),rand(-0.06,0.06))
        m.box((0,y,3.54),(1.64,1.47,0.36),brick())
        m.box((0,y,3.74),(1.49,1.37,0.08),(0.17,0.24,0.028))
        for j in range(3):
            for k in range(5-j*2):
                m.box((0.2*sign,sign*(4+k*1.04+0.29*j),j*0.46+0.19),(0.95,1.01,0.44),brick(),rand(-0.11,0.11))
        for k in range(6):
            y0=y+rand(-0.67,0.68)
            for j in range(random.randint(4,17)):
                leaf(m,(-0.71+rand(-0.05,0.05),y0+0.075*sin(j),3.7-j*0.107),rand(1.9,4.4),0.103,0.14,-0.19,mul((0.12,0.274,0.035),rand(0.45,1.22)))
        m.box((-0.65,y,2.44),(0.055,0.53,1.58),(0.37,0.046,0.012))
        for z in [1.73,3.14]:
            m.box((-0.697,y,z),(0.046,0.55,0.045),cream)
        for j in range(4):
            ang=j*pi/2
            m.tube([(-0.71,y+0.19*cos(t),2.48+0.36*sin(t)) for t in (ang,ang+pi/2)],[0.026,0.026],cream,4)
    for k in range(15):
        i=len(m.v)
        col=brick() if k!=7 else (0.52,0.383,0.19)
        for x in [-0.66,0.66]:
            for radius,edge in [(2.31,0.02),(3.36,0.02),(3.36,0.98),(2.31,0.98)]:
                a=(k+edge)*pi/15
                r=radius+(0.17 if radius>3 and k==7 else 0)
                m.point((x,r*cos(a),3.8+r*sin(a)),col)
        m.strip(i,i+4,4)
        m.quad(i,i+3,i+2,i+1)
        m.quad(i+4,i+5,i+6,i+7)
    for i in range(9):
        y=rand(-1.9,1.9)
        m.crown((0,y,3.72+sqrt(3.35**2-y*y)),(0.58,0.48,0.27),(0.115,0.24,0.03),5)
    place(m.save("WayfarerArch",True),(16,trail(16),path_z(16)),-13)

def mill():
    m=Mesh()
    m.tube([(0,0,-2),(0,0,1.1),(0,0,7.8),(0,0,10.2)],[3.25,3.1,2.24,2.16],cream,16,True,0)
    for z,r,h,col in [(0.23,3.28,1.1,stone),(1,3.19,0.32,wood),(5.6,2.71,0.27,timber),(9.94,2.66,0.6,wood)]:
        m.tube([(0,0,z-h/2),(0,0,z+h/2)],[r,r],col,16,True,0)
    m.tube([(0,0,10.2),(0,0,10.68),(0,0,12.95)],[3.04,2.17,0.18],roof,16,True,0)
    m.tube([(0,0,12.7),(0,0,14.4)],[0.11,0.06],timber,6)
    m.box((0,0.63,14),(0.06,1.3,0.61),(0.73,0.105,0.025))
    for i in range(12):
        a=i*pi/6
        m.tube([radial(3.12,a,1.03),radial(2.55,a,5.6),radial(2.2,a,9.97)],[0.1]*3,wood,5)
        if i%2==0:
            m.box(radial(2.89,a,3.87),(0.15,0.74,1.41),charcoal,a)
            m.box(radial(2.98,a,3.87),(0.04,0.52,1.16),(0.91,0.45,0.094),a)
            m.box(radial(3.01,a,3.86),(0.09,0.07,1.3),wood,a)
            m.box(radial(3.02,a,3.88),(0.07,0.72,0.085),wood,a)
    m.box((-3.1,0,1.28),(0.39,1.7,2.6),wood)
    for i in range(9):
        m.box((-3.34,(i-4)*0.154,1.24),(0.09,0.145,2.42),mul(timber,rand(0.61,1.12)))
    m.tube([(-2.01,0,8.4),(-4.39,0,8.4)],[0.49,0.4],wood,12)
    m.tube([(-4.35,0,8.4),(-4.57,0,8.4)],[0.33,0.24],(0.81,0.37,0.04),9)
    for k in range(4):
        a=k*pi/2+0.62
        def q(r,w,x=-4.1):
            return (x,r*cos(a)-w*sin(a),8.4+r*sin(a)+w*cos(a))
        m.tube([q(0,0),q(6.32,0)],[0.18,0.108],timber,6)
        m.tube([q(1.25,0.78),q(6,1.31)],[0.054,0.054],wood,5)
        for i in range(9):
            r=1.26+i*0.53
            w=0.78+0.059*i
            m.tube([q(r,-0.21),q(r,w+0.1)],[0.056,0.056],timber,5)
            if i<8:
                idx=len(m.v)
                for p in (q(r,0.06,-4.06),q(r+0.5,0.06,-4.06),q(r+0.5,w+0.065,-4.06),q(r,w,-4.06)):
                    m.point(p,cream if i!=6 else roof)
                m.quad(idx,idx+1,idx+2,idx+3)
    place(m.save("Windmill",True),(59,6.85,ground(59,6.85)),-4)

def scenery():
    m=Mesh()
    for sign in [-1,1]:
        for k in range(7):
            x=39+2.55*k
            y=trail(x)+sign*3.35
            z=ground(x,y)
            m.tube([(x,y,z-0.43),(x,y,z+1.12)],[0.125,0.095],timber,6)
            if k:
                for h in (0.42,0.86):
                    m.tube([(px,py,pz+h),(x,y,z+h)],[0.075,0.075],timber,5)
            px,py,pz=x,y,z
    for x,side in [(7,-1),(27,1),(37,-1),(57,-1)]:
        y=trail(x)+2.23*side
        z=ground(x,y)
        m.tube([(x,y,z-0.17),(x,y,z+2.42)],[0.12,0.087],wood,7)
        m.box((x,y-side*0.35,z+2.25),(0.15,1.17,0.13),timber)
        yy=y-side*0.76
        m.box((x,yy,z+1.94),(0.22,0.22,0.44),(1,0.48,0.038))
        for off in [1.68,2.15]:
            m.box((x,yy,z+off),(0.33,0.33,0.087),charcoal)
        for j in [-1,1]:
            for k in [-1,1]:
                m.box((x+0.112*j,yy+0.112*k,z+1.94),(0.028,0.028,0.44),wood)
    place(m.save("Wayside",True))
    m=Mesh()
    for i in range(42):
        a=i*pi/21
        r=rand(75,118)
        p=add((30,0,-15),radial(r,a))
        h=rand(27,54)
        m.tube([p,add(p,(0,0,21)),add(p,(rand(-9,9),rand(-6,6),h))],[29,20,2],mul((0.115,0.174,0.212),rand(0.58,1.15)),9)
    place(m.save("FarHills"),solid=False,shadow=False)
    for x,y,w,d in [(-9,0,0.7,48),(70,0,0.7,48),(30,-19,84,0.7),(30,19,84,0.7)]:
        a=place(u.load_asset("/Engine/BasicShapes/Cube"),(x,y,5),0,(w,d,30),True,False)
        a.set_actor_hidden_in_game(True)
        a.static_mesh_component.set_visibility(False)
        a.set_actor_label("PrototypeBoundary")

def hazel_leaf(m, origin, angle, length, width, rise, lean, color, lod):
    def blade(t, side, height, light):
        middle = add(origin, radial(length*t, angle, rise*t+length*height))
        p = add(middle, radial(side*width, angle+pi/2, lean*side*width))
        return m.point(p, mul(color,light))

    start = blade(0,0,0,0.48)
    if lod == 2:
        blade(0.44,1.3,0.12,0.94)
        blade(1,0,0,1.29)
        blade(0.44,-1.3,0.12,0.85)
        m.quad(start,start+3,start+2,start+1)
        return
    tip = blade(1,0,0,1.32)
    ridge = blade(0.43,0,0.19,1.15)
    for sign in (-1,1):
        shoulder = blade(0.39,sign,0.092,0.85+0.07*sign)
        outer = blade(0.73,0.68*sign,0.072,1.05+0.09*sign) if lod == 0 else tip
        edge = [start,shoulder,outer,tip] if lod == 0 else [start,shoulder,tip]
        if sign == 1:
            edge.reverse()
        for a,b in zip(edge,edge[1:]):
            m.tri(a,b,ridge)


def hazel(lod=0):
    seed = random.Random(2735)
    m = Mesh()
    for i in range(16):
        angle = i*2.39996 + seed.uniform(-0.15,0.15)
        tier = i/15
        radius = (1.21-0.98*tier) * seed.uniform(0.84,1.18)
        height = (0.66+0.91*tier) * seed.uniform(0.89,1.13)
        base = radial(radius*0.14, angle, -0.32)
        fork = radial(radius*0.52, angle-0.16, height*0.51)
        end = radial(radius, angle, height)
        stem = [base,fork,end]
        stem_color = (0.13,0.112,0.036)
        for j in range(3):
            for corner in range(3):
                offset = radial([0.038,0.021,0.01][j],corner*2*pi/3)
                m.point(add(stem[j],offset),mul(stem_color,0.5+j*0.22))
            if j:
                m.strip(len(m.v)-6,len(m.v)-3,3)
        hue = seed.uniform(-0.02,0.022)
        for j,t in enumerate([0.37,0.58,0.8,1]):
            p = mix(base,fork,2*t) if t<0.5 else mix(fork,end,2*t-1)
            shade = clamp((p[2]-0.18)/1.62)
            color = mix((0.026,0.116,0.035),(0.196+hue,0.332,0.057),shade)
            for k in range(3):
                direction = angle+2*pi*k/3+j*2.88+seed.uniform(-0.24,0.24)
                length = seed.uniform(0.36,0.55)*(1.08-0.21*tier)
                width = length*seed.uniform(0.29,0.44)
                rise = length*(seed.uniform(-0.41,0.18)+0.36*tier+0.18*(t-0.5))
                lean = seed.uniform(-0.48,0.48)
                tint = mul(color,seed.uniform(0.74,1.22))
                if lod == 2 and j == 0:
                    continue
                hazel_leaf(m,p,direction,length,width,rise,lean,tint,lod)
    return m


def undergrowth():
    shrub=hazel().save("Hazel")
    for i in range(220):
        x=rand(-8,69)
        y=trail(x)+choice([-1,1])*rand(4.5,17)
        scale=rand(0.57,1.57)
        place(shrub,(x,y,ground(x,y)-0.25),rand(0,359),scale,False,False)
    for i in range(55):
        x=rand(-7,60)
        y=trail(x)+choice([-1,1])*rand(2.85,4.7)
        place(shrub,(x,y,ground(x,y)-0.17),rand(0,359),rand(0.29,0.63),False,False)
    for a in u.GameplayStatics.get_all_actors_of_class(world,u.StaticMeshActor):
        c=a.static_mesh_component
        name=c.static_mesh.get_name()
        p=a.get_actor_location()
        if name.startswith("SM_Oak"):
            c.set_cast_shadow(abs(p.y)<1050 and p.x<6500)
            p.z-=min(110,24+max(0,abs(p.y)-700)*0.064)
            a.set_actor_location(p,False,True)
        if name=="SM_Hazel":
            c.set_editor_property("ld_max_draw_distance",3300.0)
        if name.startswith(("SM_Fern","SM_WildGrass","SM_MossStone")):
            p.z-=max(0,abs(p.y)-280)*0.015
            a.set_actor_location(p,False,True)

def clear_roots():
    plants=[]
    oaks=[]
    stones=[]
    for actor in u.GameplayStatics.get_all_actors_of_class(world,u.StaticMeshActor):
        c=actor.static_mesh_component
        name=c.static_mesh.get_name()
        p=actor.get_actor_location()
        if name.startswith("SM_Oak"):
            x,y,s=p.x/100,p.y/100,actor.get_actor_scale3d().x
            oaks.append((x,y,1.85*s))
            low=min(ground(x+2.55*s*cos(i*pi/12),y+2.55*s*sin(i*pi/12)) for i in range(24))
            p.z=min(p.z,100*(low+0.32*s))
            actor.set_actor_location(p,False,True)
        if name=="SM_MossStone":
            stones.append((p.x/100,p.y/100,1.38*actor.get_actor_scale3d().x))
        if name.startswith(("SM_Fern","SM_WildGrass","SM_Hazel")):
            plants.append(actor)
    entrance=[(x,y,r*1.28) for x,y,r in oaks if 4<x<6 and abs(y)<5]
    pillars=[(16+side*0.64,trail(16)+side*2.78,1.14) for side in (-1,1)]
    landmarks=entrance+pillars
    for obstacles,clearances in [(oaks,oaks),(stones,oaks+stones),(landmarks,oaks+stones+landmarks)]:
        for actor in plants:
            p=actor.get_actor_location()
            move_plant(actor,p.x/100,p.y/100,obstacles,clearances,obstacles is landmarks)

def move_plant(actor,x,y,obstacles,clearances,near_landmarks):
    name=actor.static_mesh_component.static_mesh.get_name()
    radius=0.86 if name=="SM_Fern" else 1.15 if name=="SM_Hazel" else 0.42
    radius*=actor.get_actor_scale3d().x
    if near_landmarks and name=="SM_Hazel":
        radius*=1.9
    distance,ox,oy,limit=min((hypot(x-a,y-b)-r-radius,a,b,r+radius) for a,b,r in obstacles)
    if distance>=-0.001:
        return
    angle=atan2(y-oy,x-ox)
    for i in range(144 if near_landmarks else 24):
        theta=angle+((i+1)//2)*(-1 if i%2 else 1)*pi/12
        ring=limit+0.65*(i//24)
        px=ox+ring*cos(theta)
        py=oy+ring*sin(theta)
        if abs(py-trail(px))<width(px)+radius or abs(py)>24 or not -11<px<75:
            continue
        if any(hypot(px-a,py-b)<r+radius-0.001 for a,b,r in clearances):
            continue
        z=ground(px,py)-(0.21 if name=="SM_Hazel" else max(0,abs(py)-2.8)*0.015)
        actor.set_actor_location(V(px*100,py*100,z*100),False,True)
        return
    if near_landmarks:
        if actor.get_actor_scale3d().x>0.5:
            actor.set_actor_scale3d(V(0.5,0.5,0.5))
            return move_plant(actor,x,y,obstacles,clearances,True)
        raise RuntimeError("No free space around "+actor.get_actor_label())

def setup():
    spawn(u.PlayerStart,(0,0,1.06),-4,2)
    sun=spawn(u.DirectionalLight,(0,0,24),-40,-153)
    light=sun.get_component_by_class(u.DirectionalLightComponent)
    light.set_mobility(u.ComponentMobility.MOVABLE)
    light.set_editor_property("atmosphere_sun_light",True)
    light.set_editor_property("dynamic_shadow_distance_movable_light",3800.0)
    light.set_editor_property("light_source_angle",1.3)
    light.set_editor_property("shadow_bias",0.31)
    light.set_editor_property("shadow_slope_bias",0.4)
    light.set_light_color(C(1,0.685,0.35,1))
    light.set_intensity(6.7)
    spawn(u.SkyAtmosphere,(0,0,0))
    sky=spawn(u.SkyLight,(0,0,15))
    sl=sky.get_component_by_class(u.SkyLightComponent)
    sl.set_mobility(u.ComponentMobility.MOVABLE)
    sl.set_editor_property("real_time_capture",False)
    sl.set_intensity(1.23)
    fog=spawn(u.ExponentialHeightFog,(0,0,3))
    fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
    fc.set_editor_property("fog_density",0.024)
    fc.set_editor_property("fog_height_falloff",0.17)
    fc.set_editor_property("fog_inscattering_luminance",C(0.158,0.158,0.125,1))
    fc.set_editor_property("start_distance",540.0)
    pp=spawn(u.PostProcessVolume,(0,0,5))
    pp.set_editor_property("unbound",True)
    settings=pp.get_editor_property("settings")
    for k,v in [("auto_exposure_bias",-1.27),("bloom_intensity",0.23),("vignette_intensity",0.38),("color_contrast",u.Vector4(1,1,1,1.07))]:
        settings.set_editor_property("override_"+k,True)
        settings.set_editor_property(k,v)
    pp.set_editor_property("settings",settings)
    source=root+"Art/Sprites/Scout/"
    faces="Front FrontRight Right BackRight Back BackLeft Left FrontLeft".split()
    x,y=5.4,trail(5.4)+1.2
    t=spawn(u.WildSpriteTarget,(x,y,ground(x,y)+0.729),yaw=161)
    comp=t.get_component_by_class(u.DirectionalSpriteComponent)
    for action in ["Idle","Walk"]:
        clips=[u.load_asset(source+"FB_Scout_"+action+"_"+face) for face in faces]
        comp.set_editor_property(action.lower()+"_views",clips)
    visual=t.get_component_by_class(u.PaperFlipbookComponent)
    visual.set_flipbook(u.load_asset(source+"FB_Scout_Idle_Front"))
    visual.set_material(0,u.load_asset("/Paper2D/MaskedUnlitSpriteMaterial"))
    visual.set_sprite_color(C(0.32,0.28,0.23,1))
    shadow=t.get_component_by_class(u.PaperSpriteComponent)
    shadow.set_sprite(u.load_asset(source+"SPR_ScoutShadow"))
    shadow.set_material(0,u.load_asset("/Paper2D/TranslucentUnlitSpriteMaterial"))
    slope=degrees(atan2(ground(x+0.3,y)-ground(x-0.3,y),0.6))
    shadow.set_world_rotation(R(pitch=0,yaw=90,roll=90+slope),False,True)

if __name__=="__main__":
    if lib.does_asset_exist(target) or lib.does_directory_have_assets(art):
        raise RuntimeError("Amberwood already exists")
    world=u.EditorLoadingAndSavingUtils.new_blank_map(False)
    mat=material()
    valley()
    woodland()
    arch()
    mill()
    scenery()
    undergrowth()
    clear_roots()
    setup()
    if not u.EditorLoadingAndSavingUtils.save_map(world,target):
        raise RuntimeError(target)
    print("PW_SAVED",target)
