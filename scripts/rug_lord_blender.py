# Sculpts THE RUG LORD in Blender (three.js axes: y up, z forward, units = zombie mesh units) and writes rug.json
import bpy, math, json, base64, struct, random
from mathutils import Vector, Matrix, noise, Euler
from mathutils.bvhtree import BVHTree
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
SC=bpy.context.scene
def link(o): SC.collection.objects.link(o); return o
def meshobj(name,v,f):
    m=bpy.data.meshes.new(name); m.from_pydata(v,[],f); m.update(); return link(bpy.data.objects.new(name,m))
def sph(c,r,rot=(0,0,0),n=20):
    v=[];f=[]
    M=Matrix.Translation(Vector(c))@Euler(rot).to_matrix().to_4x4()@Matrix.Diagonal(Vector((*r,1)))
    for i in range(n+1):
        t=math.pi*i/n
        for j in range(n*2):
            a=math.pi*j/n
            v.append(M@Vector((math.sin(t)*math.cos(a),math.cos(t),math.sin(t)*math.sin(a))))
    k=n*2
    for i in range(n):
        for j in range(k): f.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    return v,f
def cap(a,b,ra,rb,n=10,flat=1.0):
    a=Vector(a);b=Vector(b);out=[]
    for i in range(n+1):
        t=i/n; r=ra+(rb-ra)*t; out.append(sph(a.lerp(b,t),(r,r,r*flat),n=10))
    return out
GROUPS=[]  # (bone, colour, verts, faces)
def sculpt(bone,col,prims,vox=0.02,smooth=6,tris=600,fur=0,fscale=16,gash=None):
    V=[];F=[]
    for v,f in prims:
        o=len(V); V+=v; F+=[tuple(i+o for i in q) for q in f]
    ob=meshobj('g',V,F)
    m=ob.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox
    if smooth: s=ob.modifiers.new('s','SMOOTH'); s.factor=0.5; s.iterations=smooth
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    if fur:
        for v in me.vertices:
            p=v.co*fscale; n=noise.noise(p)+0.5*noise.noise(p*2.1)
            v.co+=v.normal*(max(-.2,n)*fur)+Vector((0,-abs(n)*fur*.5,0))
    ob2=link(bpy.data.objects.new('h',me)); d=ob2.modifiers.new('d','DECIMATE'); nt=sum(len(p.vertices)-2 for p in me.polygons); d.ratio=min(1,tris/nt)
    t=ob2.modifiers.new('t','TRIANGULATE')
    dg=bpy.context.evaluated_depsgraph_get(); me2=bpy.data.meshes.new_from_object(ob2.evaluated_get(dg))
    GROUPS.append((bone,col,[tuple(v.co) for v in me2.vertices],[tuple(p.vertices) for p in me2.polygons]))
    bpy.data.objects.remove(ob); bpy.data.objects.remove(ob2)
def raw(bone,col,v,f):
    T=[]
    for q in f:
        for i in range(1,len(q)-1): T.append((q[0],q[i],q[i+1]))
    GROUPS.append((bone,col,[tuple(x) for x in v],T))
def box(c,s,rot=(0,0,0)):
    M=Matrix.Translation(Vector(c))@Euler(rot).to_matrix().to_4x4()
    v=[M@Vector((x*s[0]/2,y*s[1]/2,z*s[2]/2)) for x in(-1,1) for y in(-1,1) for z in(-1,1)]
    return v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def cone(a,b,r,n=6,r2=0):
    a=Vector(a);b=Vector(b);d=(b-a).normalized();u=d.orthogonal().normalized();w=d.cross(u)
    v=[a+(u*math.cos(2*math.pi*i/n)+w*math.sin(2*math.pi*i/n))*r for i in range(n)]
    if r2:
        v+=[b+(u*math.cos(2*math.pi*i/n)+w*math.sin(2*math.pi*i/n))*r2 for i in range(n)]
        return v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))]
    v.append(b); return v,[(i,(i+1)%n,n) for i in range(n)]+[tuple(range(n))[::-1]]
def multi(bone,col,ps):
    V=[];F=[]
    for v,f in ps:
        o=len(V);V+=list(v);F+=[tuple(i+o for i in q) for q in f]
    raw(bone,col,V,F)
COAT='#5b1fa6';COATD='#3b1273';GOLD='gold';BLK='#25262c';WHT='#ece8dc';CRM='#d6cfbd';RUG='#b3202c';NAVY='#1c2550';GLD='#e6b23c';CREAM='#efe2c0';VEST='#17171f';PANT='#20202c';TOOTH='#efe6c4';GUM='#6d1420';SHOE='#101116'
# ---------- BODY (bone 0): a hulking, hunched mob boss ----------
sculpt(0,VEST,[sph((0,.98,.06),(.30,.30,.24)),sph((0,1.16,.1),(.30,.2,.2)),sph((0,.8,.02),(.26,.16,.2))],tris=360)          # waistcoat over the paunch
coat=[sph((0,1.22,-.03),(.40,.24,.25)),sph((-.36,1.33,.0),(.2,.17,.2)),sph((.36,1.33,.0),(.2,.17,.2)),sph((0,.95,-.08),(.33,.3,.2)),sph((-.24,.98,.03),(.13,.34,.2),(0,0,-.08)),sph((.24,.98,.03),(.13,.34,.2),(0,0,.08))]
sculpt(0,COAT,coat,tris=620)
# coat skirt: two flared panels, open at the front
for s_ in(-1,1):
    V=[];F=[];na,nv=9,5
    for side,off in((0,0),(1,-.022)):
        for a in range(na+1):
            for v in range(nv+1):
                t=v/nv; ang=math.radians(26+a*112/na); fold=.022*math.sin(a*1.9)*t
                rx=.33+.11*t+fold+off; rz=.27+.10*t+fold+off
                V.append(Vector((s_*math.sin(ang)*rx,.93-.55*t-.03*t*math.cos(a*1.9),math.cos(ang)*rz+.0)))
    n=(na+1)*(nv+1)
    for a in range(na):
        for v in range(nv):
            q=(a*(nv+1)+v,a*(nv+1)+v+1,(a+1)*(nv+1)+v+1,(a+1)*(nv+1)+v)
            F.append(q[::s_]); F.append(tuple(x+n for x in q)[::-s_])
    for a in range(na): q=(a*(nv+1)+nv,a*(nv+1)+nv+n,(a+1)*(nv+1)+nv+n,(a+1)*(nv+1)+nv); F.append(q[::s_])
    for v in range(nv): q=(v,v+n,v+1+n,v+1); F.append(q[::s_])
    raw(0,COAT,V,F)
    multi(0,GLD,[cone(V[v],V[v+1],.014,4,.014) for v in range(nv)]+[cone(V[a*(nv+1)+nv],V[(a+1)*(nv+1)+nv],.014,4,.014) for a in range(na)])
# lapels and hem piping
for s in(-1,1):
    multi(0,GLD,[cone((s*.10,.80,.27),(s*.15,1.08,.315),.016,5,.016),cone((s*.15,1.08,.315),(s*.27,1.36,.22),.018,5,.018)])
    raw(0,COATD,[(s*.27,1.38,.2),(s*.12,1.02,.335),(s*.30,1.10,.30),(s*.36,1.30,.21),(s*.25,1.36,.17),(s*.14,1.02,.30),(s*.29,1.10,.26),(s*.35,1.30,.17)],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
# huge shaggy white fur collar
ring=[]
for i in range(15):
    a=math.radians(-215+i*250/14); ring.append(sph((math.cos(a)*.33,1.42+.05*math.sin(a+math.pi)*1.2,-.02-math.sin(a)*-.2),(.115,.10,.115)))
sculpt(0,WHT,ring,vox=.018,smooth=2,tris=720,fur=.035,fscale=22)
# gold rope chain + medallion, buttons, belt buckle
ch=[]
for i in range(13):
    t=i/12; x=(t-.5)*.44; y=1.29-.20*math.sin(math.pi*t); z=.30+.05*math.sin(math.pi*t); ch.append(sph((x,y,z),(.026,.026,.02),n=4))
multi(0,GOLD,ch+[cone((0,1.02,.33),(0,1.01,.38),.115,16,.108)]+[cone((0,.93-i*.08,.30-i*.012),(0,.93-i*.08,.325-i*.012),.017,6,.015) for i in range(1,3)])
multi(0,'ruby',[sph((0,1.013,.385),(.05,.06,.028),n=5)])
# ---------- the PERSIAN RUG cape ----------
NX,NY=22,20
def cape(u,v):  # u -1..1 across, v 0..1 down
    a=u*1.45; r=.27+.17*v+.035*math.sin(u*9+v*2)*v; w=.40+.20*v
    y=1.42-1.30*v+.05*abs(u)*(1-v)-.03*math.cos(u*9)*v
    return Vector((math.sin(a)*w,y,-.05-math.cos(a)*r-.05*v))
def rugcol(i,j):
    x=min(i,NX-1-i); y=min(j,NY-1-j)
    if x==0 or y==0: return NAVY
    if x==1 or y==1: return GLD
    if x==2 or y==2: return RUG if (i+j)%2 else CREAM
    if x==3 or y==3: return NAVY
    cx=abs(i-(NX-1)/2); m=(j-4)%6; cy=abs(m-2.5)
    d=cx+cy*1.35
    if d<1.3: return CREAM
    if d<2.6: return NAVY
    if d<3.9: return GLD
    if cx>5 and (i*3+j*5)%7==0: return CREAM
    return RUG
bycol={}
def th(p,n,s): return p+n*s
for i in range(NX):
    for j in range(NY):
        q=[cape(-1+2*(i+a)/NX,(j+b)/NY) for a,b in((0,0),(1,0),(1,1),(0,1))]
        c=rugcol(i,j); V,F=bycol.setdefault(c,([],[])); o=len(V); V+=q; F.append((o,o+1,o+2,o+3))
for c,(V,F) in bycol.items(): raw(0,c,V,F)
V=[];F=[] # lining, seen from the front
for i in range(NX//2+1):
    for j in range(NY//2+1): p=cape(-1+2*i/(NX//2),j/(NY//2)); V.append(p+Vector((-p.x*.02,0,.02)))
k=NY//2+1
for i in range(NX//2):
    for j in range(NY//2): a=i*k+j; F.append((a,a+1,a+k+1,a+k))
raw(0,'#4a0f18',V,F)
fr=[]
for i in range(26):
    u=-1+2*(i+.5)/26; p=cape(u,1); fr.append(cone(p+Vector((0,.01,0)),p+Vector((p.x*.03,-.085-.02*random.random(),-.02)),.016,4))
multi(0,CREAM,fr)
# ---------- HEAD (bone 1, pivot at neck 0,1.44,.12) ----------
P=(0,1.44,.12)
def h(x,y,z): return (P[0]+x,P[1]+y,P[2]+z)
sculpt(1,WHT,[sph(h(0,.17,.03),(.235,.215,.215)),sph(h(-.16,.07,.07),(.14,.125,.14)),sph(h(.16,.07,.07),(.14,.125,.14)),sph(h(0,.25,.0),(.19,.13,.17)),sph(h(0,.02,.05),(.19,.10,.15))]+[cone(h(s*.22,.10-k*.05,.05),h(s*(.36-.03*k),.03-k*.075,.0),.06,8) for s in(-1,1) for k in range(3)],vox=.015,smooth=3,tris=760,fur=.014,fscale=30)
sculpt(1,BLK,[sph(h(-.2,.36,-.01),(.095,.10,.055),(0,0,.4))],vox=.014,smooth=2,tris=130,fur=.01,fscale=34)
sculpt(1,BLK,[sph(h(.19,.36,-.01),(.095,.10,.055),(0,0,-.4))],vox=.014,smooth=2,tris=130,fur=.01,fscale=34)
sculpt(1,BLK,[sph(h(s*.105,.17,.185),(.082,.062,.05),(0,0,s*.55)) for s in(-1,1)]+[sph(h(s*.15,.12,.18),(.05,.06,.045),(0,0,s*.7)) for s in(-1,1)],vox=.012,smooth=3,tris=240)
sculpt(1,WHT,cap(h(-.17,.275,.17),h(-.03,.205,.245),.035,.042,6)+cap(h(.17,.275,.17),h(.03,.205,.245),.035,.042,6),vox=.012,smooth=3,tris=200) # angry brow ridge
sculpt(1,CRM,[sph(h(0,.085,.235),(.115,.075,.09)),sph(h(-.06,.065,.25),(.07,.058,.075)),sph(h(.06,.065,.25),(.07,.058,.075))],vox=.012,smooth=4,tris=240)
sculpt(1,BLK,[sph(h(0,.12,.325),(.055,.034,.034))],vox=.01,smooth=2,tris=70)
sculpt(1,GUM,[sph(h(0,.012,.22),(.125,.045,.095))],vox=.012,smooth=2,tris=100)
sculpt(1,CRM,[sph(h(0,-.055,.18),(.145,.055,.135)),sph(h(0,-.045,.27),(.09,.04,.05))],vox=.013,smooth=4,tris=200) # jutting jaw
teeth=[cone(h(s*.095,-.03,.285),h(s*.105,.095,.31),.026,6) for s in(-1,1)] # underbite tusks
teeth+=[cone(h(x,-.03,.305-abs(x)*.25),h(x,.012,.315-abs(x)*.25),.013,4) for x in(-.05,-.017,.017,.05)]
teeth+=[cone(h(x,.045,.31-abs(x)*.3),h(x,-.004,.315-abs(x)*.3),.015,4) for x in(-.07,-.035,0,.035,.07)]
multi(1,TOOTH,teeth)
multi(1,'#a02634',[cone(h(.155,.30,.215),h(.10,.235,.29),.012,4,.014),cone(h(.10,.235,.29),h(.075,.095,.285),.014,4,.006)])
# crown: heavy, jagged, tilted
cr=[];n=20;tilt=Matrix.Rotation(.13,4,'Z')@Matrix.Rotation(-.1,4,'X')
V=[];F=[]
for i in range(n):
    a=2*math.pi*i/n; hh=.20 if i%4==0 else (.075 if i%2 else .11)
    for r,y in((.172,0),(.196,hh),(.180,hh),(.156,0)): V.append(Vector(h(0,.325,-.01))+tilt@Vector((math.sin(a)*r,y,math.cos(a)*r)))
for i in range(n):
    a=i*4;b=((i+1)%n)*4
    for k in range(4): F.append((a+k,b+k,b+(k+1)%4,a+(k+1)%4))
band=[cone(Vector(h(0,.318,-.01)),Vector(h(0,.355,-.012)),.186,20,.188)]
multi(1,GOLD,[(V,F)]+band+[sph(Vector(h(0,.325,-.01))+tilt@Vector((math.sin(2*math.pi*i/5)*.196,.215,math.cos(2*math.pi*i/5)*.196)),(.022,.022,.022),n=4) for i in range(5)])
multi(1,'ruby',[sph(Vector(h(0,.325,-.01))+tilt@Vector((math.sin(2*math.pi*i/5)*.19,.05,math.cos(2*math.pi*i/5)*.19)),(.026,.032,.018) if i==0 else (.018,.022,.014),n=4) for i in range(5)])
multi(1,'eye',[sph(h(s*.1,.165,.236),(.036,.02,.016),(0,0,s*.45),n=5) for s in(-1,1)])
# ---------- ARMS (bones 2,3; pivot shoulder; along +z) ----------
for bi,s in((2,-1),(3,1)):
    S=(s*.42,1.32,.03)
    def A(x,y,z): return (S[0]+x,S[1]+y,S[2]+z)
    sculpt(bi,COAT,[sph(A(0,.03,.02),(.165,.16,.17))]+cap(A(0,0,.05),A(s*.03,-.03,.34),.145,.135,6),tris=330)
    multi(bi,GOLD,[cone(A(s*.03,-.03,.345),A(s*.032,-.036,.385),.158,14,.158)])
    sculpt(bi,BLK,cap(A(s*.03,-.04,.36),A(s*.01,-.10,.62),.125,.15,6)+[sph(A(0,-.12,.74),(.15,.11,.14))]+[sph(A((k-1.5)*.075,-.13,.84),(.044,.05,.075)) for k in range(4)]+[sph(A(-s*.15,-.11,.73),(.05,.045,.08))],vox=.016,smooth=2,tris=560,fur=.02,fscale=24)
    multi(bi,TOOTH,[cone(A((k-1.5)*.075,-.14,.89),A((k-1.5)*.08,-.235,.985),.027,5) for k in range(4)])
    multi(bi,GOLD,[cone(A((k-1.5)*.075,-.125,.845),A((k-1.5)*.075,-.132,.872),.056,8,.056) for k in(1,2)])
    if s<0: # rolled-up rug as a club, standing up out of the left fist
        c=A(.0,-.12,.80); ax=Vector((.12,1,.22)).normalized(); c=Vector(c); L0,L1=-.36,.68
        u=ax.orthogonal().normalized();w=ax.cross(u); R=.088
        rg=[(L0,NAVY),(L0+.07,GLD),(L0+.10,RUG),(.30,GLD),(.33,NAVY),(.43,GLD),(.46,RUG),(.58,GLD),(.61,NAVY),(L1,None)]
        by={}
        for (a0,col),(b0,_) in zip(rg,rg[1:]):
            V,F=by.setdefault(col,([],[])); o=len(V)
            for e in(a0,b0): V+=[c+ax*e+(u*math.cos(2*math.pi*k/14)+w*math.sin(2*math.pi*k/14))*R for k in range(14)]
            F+=[(o+k,o+(k+1)%14,o+14+(k+1)%14,o+14+k) for k in range(14)]
        for col,(V,F) in by.items(): raw(bi,col,V,F)
        sp=[] # spiral end caps
        for e,sg in((L1-.02,1),(L0+.02,-1)):
            for r,col in((.088,CREAM),(.066,RUG),(.045,CREAM),(.025,NAVY)): multi(bi,col,[cone(c+ax*e,c+ax*(e+sg*(.03-r*.14)),r,12,r*.96)])
        fr=[]
        u=ax.orthogonal().normalized();w=ax.cross(u)
        for k in range(12):
            a=2*math.pi*k/12; q=u*math.cos(a)+w*math.sin(a); fr.append(cone(c+ax*(L1-.03)+q*.084,c+ax*(L1+.07)+q*.11,.017,4)); fr.append(cone(c+ax*(L0+.03)+q*.084,c+ax*(L0-.06)+q*.11,.017,4))
        multi(bi,CREAM,fr)
        for t in(.20,): multi(bi,GOLD,[cone(c+ax*(t-.018),c+ax*(t+.018),.096,14,.096)])
# ---------- LEGS (bones 4,5) ----------
for bi,s in((4,-1),(5,1)):
    x=s*.17
    sculpt(bi,PANT,cap((x,.74,0),(x+s*.02,.40,.02),.15,.115,6)+cap((x+s*.02,.40,.02),(x+s*.02,.15,.0),.115,.12,5),tris=230)
    multi(bi,'#4a4a60',[cone((x+s*.02+k*.05,.62,.14-abs(k)*.03),(x+s*.02+k*.045,.16,.125-abs(k)*.02),.006,3,.006) for k in(-1,0,1)])
    sculpt(bi,SHOE,[sph((x+s*.03,.06,.06),(.115,.075,.19)),sph((x+s*.03,.1,-.02),(.11,.09,.11))],vox=.016,smooth=3,tris=150)
    multi(bi,GOLD,[cone((x+s*.03,.10,.215),(x+s*.03,.07,.262),.04,8,.03)])
# ---------- ambient occlusion per vertex (rest pose with arms hanging would differ, so each bone only sees itself + the body) ----------
AV=[];AF=[]
for b,c,v,f in GROUPS:
    if b in(0,1): o=len(AV); AV+=v; AF+=[tuple(i+o for i in q) for q in f]
bodyT=BVHTree.FromPolygons(AV,AF)
def tree(bone):
    V=[];F=[]
    for b,c,v,f in GROUPS:
        if b==bone: o=len(V);V+=v;F+=[tuple(i+o for i in q) for q in f]
    return BVHTree.FromPolygons(V,F)
T={b:(bodyT if b in(0,1) else tree(b)) for b in range(6)}
dirs=[]
for i in range(40):
    y=1-2*(i+.5)/40;r=math.sqrt(1-y*y);a=i*2.39996; dirs.append(Vector((math.cos(a)*r,y,math.sin(a)*r)))
out=[];tot=0
for b,c,v,f in GROUPS:
    N=[Vector((0,0,0)) for _ in v]
    for q in f:
        a,bb,cc=(Vector(v[i]) for i in q); n=(bb-a).cross(cc-a)
        for i in q: N[i]+=n
    ao=[]
    for p,n in zip(v,N):
        n=n.normalized() if n.length>1e-9 else Vector((0,1,0)); p=Vector(p)+n*.006; hit=0;tt=0
        for d in dirs:
            w=d.dot(n)
            if w<.05: continue
            tt+=w; r=T[b].ray_cast(p,d,.32)
            if r[0] is not None: hit+=w*(1-r[3]/.32*.6)
        ao.append(max(0,1-.72*hit/max(tt,1e-6)))
    pb=b''.join(struct.pack('<3h',*(max(-32767,min(32767,round(x*12000))) for x in p)) for p in v)
    ib=b''.join(struct.pack('<3H',*q) for q in f); ab=bytes(round(x*255) for x in ao)
    out.append([b,c,base64.b64encode(pb).decode(),base64.b64encode(ab).decode(),base64.b64encode(ib).decode()]); tot+=len(f)
json.dump(out,open('rug.json','w'),separators=(',',':'))
import os; print('groups',len(out),'tris',tot,'KB',os.path.getsize('rug.json')//1024)
