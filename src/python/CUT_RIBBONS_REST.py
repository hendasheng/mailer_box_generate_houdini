# Fixed die-space sampling. No dependence on fold angle.
import hou, math
from math import sin,cos,pi,hypot
g=hou.pwd().geometry()
c=hou.pwd().node('../FOLD_CTRL')
def param(k,lo,hi): return max(lo,min(hi,c.evalParm(k)))
pitch=param('pitch',2.8,5.)
liner=param('liner',.12,.22)
core=param('medium',.08,.15)
depth=param('depth',3.,5.)
density=int(param('density',8,24))
axis=1 if c.evalParm('across') else 0
P=[tuple(p.position()*1000) for p in g.points()]
m=len(P)//2
scored=[p.intAttribValue("ra")!=p.intAttribValue("rb") for p in g.points()]
th=P[0][1]*2
h=th/2-liner
amp=h-core*.5-.008
freq=2*pi/pitch
rim={}
prev={}
uvattr=g.findVertexAttrib('uv')
for p in g.findPrimGroup('cut_edge').prims():
    vv=p.vertices()
    for i in range(4):
        a=vv[i].point().number()
        b=vv[(i+1)%4].point().number()
        if max(a,b)<m:
            uv=vv[i].attribValue(uvattr)
            rim[a]=(b,uv[0],uv[1],vv[(i+1)%4].attribValue(uvattr)[0])
            prev[b]=a
            break
tile=g.attribValue('uv_tile_mm')
def vec(a,b):
    x=P[b][0]-P[a][0]; z=P[b][2]-P[a][2]
    l=hypot(x,z)
    return x/l,z/l,l
def inset(i):
    a,b,l=vec(prev[i],i)
    x,z,r=vec(i,rim[i][0])
    # positive skin rim, inward is cross(+Y, tangent)
    dx,dz=b+z,-a-x
    den=max(.0001,hypot(dx,dz))
    scale=min(depth/max(.5,.5*den),.33*min(l,r)/max(.15,abs(a*z-b*x))) if a*x+b*z<.995 else depth
    scale=min(scale,.26*min(l,r),.68)
    scale*=.65
    return dx/den*scale,dz/den*scale
width=c.evalParm("size_x")*.5
offset={i:inset(i) for i in rim}
g.clear()
positions=[]; refs=[]; coords=[]; uvs=[]; quads=[]; parts=[]
def quad(a,b,c,d,part):
    quads.append((a,b,c,d));parts.append(part)
def vertex(u,y,deep):
    dx,dz=reach(u)
    dx*=deep
    dz*=deep
    x=P[a][0]+tx*length*u+dx
    z=P[a][2]+tz*length*u+dz
    positions.append((x*.001,y*.001,z*.001))
    refs.extend((a,b))
    coords.extend((u,y/th+.5,(dx*tx+dz*tz)*.001,(dx*tz-dz*tx)*.001))
    uvs.extend((u0+(u1-u0)*u,v0-(th*.5-y)/tile,0.))
    return len(positions)-1
def reach(u):
    base=(dx0+(dx1-dx0)*u,dz0+(dz1-dz0)*u)
    if not extend: return base
    w=min(1.,min(u,1.-u)/ramp)
    return base[0]*(1-w)+tz*depth*w,base[1]*(1-w)-tx*depth*w
for a,(b,u0,v0,u1) in rim.items():
    tx,tz,length=vec(a,b)
    dx0,dz0=offset[a]; dx1,dz1=offset[b]
    # Leave clearance near slots, scored corners and short returns.
    extend=length>12 and min(abs(P[a][0]),abs(P[b][0]))<width+2*c.evalParm("size_y")-1
    if abs(P[a][0]-P[b][0])<.01 and abs(abs(P[a][0])-(width-6.6))<2: extend=False
    ramp=min(.47,depth*2.4/length)
    stations=[0.,ramp,1.-ramp,1.] if extend else [0.,1.]
    # Separate top/bottom liners; the space between the returns is open.
    for sign in (-1,1):
        outer=[vertex(u,sign*th*.5,0.) for u in (0.,1.)]
        lip=[vertex(u,sign*h,0.) for u in (0.,1.)]
        inside=[vertex(u,sign*h,1.) for u in stations]
        if sign<0: quad(outer[0],lip[0],lip[1],outer[1],1)
        else: quad(lip[0],outer[0],outer[1],lip[1],1)
        path=[lip[0]]+inside+[lip[1]]
        if sign>0: path.reverse()
        for ii in range(1,len(path)-1):
            quads.append((path[0],path[ii],path[ii+1]))
            parts.append(2)
    span=abs((tx,tz)[axis])*length
    n=max(1,math.ceil((span+abs(offset[a][axis]-offset[b][axis]))*density/pitch))
    # One shared depth step per rim keeps a consistent seam across corners.
    rows=max(1,math.ceil(abs((tz,tx)[axis])*depth*density/pitch)) if extend else 1
    if extend: n=max(6,n)
    for j in range(n+1):
        u=j/n
        strip=[]
        nr=1 if j==0 or j==n else rows
        for k in range(nr+1):
            d=k/nr
            pos=P[a][2*axis]+(tx,tz)[axis]*length*u+reach(u)[axis]*d
            clearance=(.065+.04*d)*((1-u)*scored[a]+u*scored[b])
            mid=(amp-clearance)*sin(freq*pos)
            half=.5*core*math.sqrt(1+(amp*freq*cos(freq*pos))**2)
            strip.append((vertex(u,mid-half,d),vertex(u,mid+half,d)))
        if j:
            quad(last[0][0],last[0][1],strip[0][1],strip[0][0],4)
            for side in (0,1):
                l=[r[side] for r in last]
                r=[r[side] for r in strip]
                i0=i1=0
                while i0<len(l)-1 or i1<len(r)-1:
                    if (i0+1)*(len(r)-1)<=(i1+1)*(len(l)-1):
                        tri=(l[i0],l[i0+1],r[i1]); i0+=1
                    else:
                        tri=(l[i0],r[i1+1],r[i1]); i1+=1
                    quads.append(tri if side else tri[::-1])
                    parts.append(5)
        last=strip
pts=g.createPoints(positions)
if hasattr(g,'createPolygons'):
    g.createPolygons([tuple(pts[k] for k in r) for r in quads])
else:
    for r in quads:
        p=g.createPolygon()
        for k in r: p.addVertex(pts[k])
for key,default,vals in [('end_a',0,refs[::2]),('end_b',0,refs[1::2]),('rimcoord',(0.,0.,0.,0.),coords),('localuv',(0.,0.,0.),uvs)]:
    g.addAttrib(hou.attribType.Point,key,default)
    if key.startswith('end_'): g.setPointIntAttribValues(key,vals)
    else: g.setPointFloatAttribValues(key,vals)
g.addAttrib(hou.attribType.Prim,'part',0)
g.setPrimIntAttribValues('part',parts)
g.addAttrib(hou.attribType.Global,'skin_offset',m)
