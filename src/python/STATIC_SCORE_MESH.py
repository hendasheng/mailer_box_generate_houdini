import hou, math
from math import sin,cos
g=hou.pwd().geometry()
C=W=S=B=I=G=L=A=0.
def rot(x,y,a):
    return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)
# Tooling allowances in mm, referenced to the original 300 x 200 blank
def position(n,x,z):
    side=1 if x>=0 else -1
    x=abs(x)
    y=0.
    if n=='base':
        if x==150: z=max(2,min(198,z))
    elif 'wall' in n and n in ('front_wall','rear_wall') or 'corner' in n:
        rear='rear' in n
        d=z-200 if rear else -z
        if d==58.5: d=56
        if d==60: d=60 if rear else 58.3
        if x>=150:
            x,y=rot(x-150,0,C)
            x+=146

        y,d=rot(y,d,-W)
        z=200+d if rear else -d
    elif n in ('lid','front_apron') or 'wing' in n or 'ear' in n:
        q=z-260
        if n=='lid' or 'wing' in n:
            if q==0: x=146
            else: x,y=rot(x-150,0,G); x+=141.78
            if q==200: x=148
            if q>100: q=201.72 if q==200 else (198.8 if q==198.5 else q-5)
        else:
            x,y=rot(x-150,0,G)
            x+=148
            d=(q-200)*.976
            if d>0 and d<30: d=6+d*.8
            y,d=rot(y,d,-A)
            q=201.72+d
        y,q=rot(y,q,-L)
        y,q=rot(y,q+60,-W)
        z=200+q
    else:
        z=max(2,min(198,z))
        if x>=213:
            u,y=rot((x-213)*(61.2/60) if x>268 else x-213 + (.04 if z in (46,154) else 0),0,I)
            x=u+6.6
        else: x=x-210
        if x>=0 or 'inner' in n or 'lock' in n: x,y=rot(x,y,B)
        x,y=rot(x+60,y,S)
        x+=150
    return (round(side*x,6),round(y,6),round(z,6))
# Shared crease coordinates are identical across adjacent panels
faces=[]
for p in g.prims():
    n=p.attribValue('name')
    ring=[]
    for pt in p.points():
        x,_,z=[round(v*1000,3) for v in pt.position()]
        if abs(x)==147.525: x=math.copysign(144.95,x)
        if abs(x)==146.475: x=math.copysign(142.15,x)
        ring.append((x,z))
    poly=[]
    for j,(x,z) in enumerate(ring):
        a,b=ring[j-1]
        if n=='base' and b==z and z in (0,200) and max(abs(x),abs(a))==150:
            poly.append((math.copysign(146,x),0.,z))
        if n=='front_apron' and a==x:
            poly.append((math.copysign(148,x),0.,464.72))
        v=position(n,x,z)
        if 'ear' in n and z==460: v=(v[0],0.,464.72)
        if not poly or poly[-1]!=v: poly.append(v)
    if poly[0]==poly[-1]: poly.pop()
    if 'outer_wall' in n:
        # Extend just the upright outer panel, leaving relief at both scores.
        outline=[]
        for k,v in enumerate(poly):
            prev=poly[k-1]
            if prev[2]==v[2]==2 and abs(prev[0]-v[0])>50:
                for xx in ((153,207) if abs(prev[0])<160 else (207,153)):
                    outline.append((math.copysign(xx,v[0]),0.,-1.28))
            outline.append(v)
        poly=outline
        j=next(i for i,v in enumerate(poly) if abs(v[0])==210 and v[2]==2)
        chain=poly[j:]+poly[:j]
        for a,b in zip(chain[1:],chain[2:]): faces.append((n,[chain[0],a,b]))
    elif n=='lid':
        # Split the concave lid into convex strips along paired die vertices.
        rows={}
        for (x,z),v in zip(ring,poly):
            rows.setdefault(z,{})[x>0]=v
        rows=[rows[k] for k in sorted(rows)]
        for a,b in zip(rows,rows[1:]):
            faces.append((n,[a[False],b[False],b[True],a[True]]))
    else:
        faces.append((n,poly))
# Identify shared score edges on the flat blank
import numpy as np
pts={}
ids=[]
for n,poly in faces:
    ids.append([pts.setdefault(v,len(pts)) for v in poly])
P=np.array(list(pts))
edges={}
adj=[[] for v in P]
for j,r in enumerate(ids):
    for a,b in zip(r,r[1:]+r[:1]):
        edges.setdefault(tuple(sorted((a,b))),[]).append((j,a,b))
# Make adjacent face windings consistent
links=[[] for r in ids]
for e in edges.values():
    if len(e)==2:
        (i,a,b),(j,c,d)=e
        links[i].append((j,a==c));links[j].append((i,a==c))
flip={0:False}
todo=[0]
while todo:
    i=todo.pop()
    for j,s in links[i]:
        if j not in flip:
            flip[j]=flip[i]^s
            todo.append(j)
for i,r in enumerate(ids):
    if flip.get(i,False): r.reverse()

# Rigid regions with shared lock and inner wall motion
def region(n):
    for i,key in enumerate(['base','front_wall','rear_wall','front_corner','rear_corner','outer_wall','roll_bridge','inner_wall','lid_wing','lid','apron_ear','front_apron']):
        if key in n: return i
    if 'lock' in n: return 7
    raise ValueError(n)
R=[region(n) for n,r in faces]
crease={}
pairs=[]
for e in edges.values():
    if len(e)!=2: continue
    (i,a,b),(j,c,d)=e
    u,v=R[i],R[j]
    if u==v: continue
    if flip[i]: a,b=b,a
    direction=P[b]-P[a]
    direction/=np.linalg.norm(direction)
    inward=np.cross([0.,1.,0.],direction)
    if np.dot(P[ids[i]].mean(axis=0)-P[a],inward)<0: inward=-inward
    if u>v: u,v=v,u; a,b=b,a; inward=-inward
    for k in (a,b):
        if k in crease and crease[k][:2]!=(u,v): raise ValueError(('multiple hinges',k))
        crease[k]=(u,v,inward)
    pairs.append((a,b,u,v))
steps=10
meta=[]
lookup={}
for k in range(len(P)):
    if k in crease:
        u,v,d=crease[k]
        for h in range(steps+1):
            lookup[k,h]=len(meta)
            meta.append((k,u,v,d,h/steps))
    else:
        u=next(R[i] for i,r in enumerate(ids) if k in r)
        lookup[k,0]=len(meta)
        meta.append((k,u,u,np.zeros(3),0.))
def idx(k,u):
    return lookup[k,steps if k in crease and crease[k][1]==u else 0]
sheet=[(faces[i][0],[idx(k,R[i]) for k in r]) for i,r in enumerate(ids)]
for a,b,u,v in pairs:
    for h in range(steps):
        sheet.append(('score_%d_%d'%(u,v),[lookup[b,h],lookup[a,h],lookup[a,h+1],lookup[b,h+1]]))
g.clear()
attrs=[g.addAttrib(hou.attribType.Point,k,v) for k,v in [('ra',0),('rb',0),('inward',(0.,0.,0.)),('arc_u',0.),('skin',0.),('pivot_mm',(0.,0.,0.))]]
P *= np.array([-1.,1.,-1.])
V=[]
for sign in (1.,-1.):
    for k,u,v,d,w in meta:
        d=-d
        p=g.createPoint()
        p.setPosition(tuple((P[k]+d*(1-2*w)*.98+[0.,sign*.75,0.])*.001))
        for attr,value in zip(attrs,(u,v,tuple(d.tolist()),float(w),sign,tuple(P[k].tolist()))): p.setAttribValue(attr,value)
        V.append(p)
name=g.addAttrib(hou.attribType.Prim,'name','')
cd=g.addAttrib(hou.attribType.Prim,'Cd',(0.,0.,0.))
def face(r,n,col):
    p=g.createPolygon()
    for k in reversed(r): p.addVertex(V[k])
    p.setAttribValue(name,n)
    p.setAttribValue(cd,col)
m=len(meta)
boundary={}
for n,r in sheet:
    face(r,n,(.58,.365,.19))
    face([k+m for k in reversed(r)],n,(.58,.365,.19))
    for a,b in zip(r,r[1:]+r[:1]):
        if (b,a) in boundary: del boundary[b,a]
        else: boundary[a,b]=n
for (a,b),n in boundary.items(): face([b,a,a+m,b+m],n,(.32,.16,.065))
g.addAttrib(hou.attribType.Global,'score_segments',len(pairs))
