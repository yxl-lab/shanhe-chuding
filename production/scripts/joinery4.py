"""Three detail cuts of the east stretch of Fengtian Hall's south facade.
Coordinates, geometry and camera positions all in the common palace frame.
"""
from math import sin,cos,pi,sqrt,exp
import numpy as np

def install(ns):
    """Install before the call to track.record. Retain V3 timing outside 69..86s."""
    if ns.get('_joinery4'): return
    ns['_joinery4']=True
    v3=ns['take']; curve=ns['curve']; look=ns['look']
    # Keep the interpolation domain in the original take() intact for shots 6 and 7.
    import types
    base=types.FunctionType(v3.__code__,dict(v3.__globals__),v3.__name__,v3.__defaults__,v3.__closure__)
    ns['starts']=[0,15,33,40,47,55,64,69,73,77,81,86,97,112,120]
    ns['handles']=[0,0,.44,.28,.32,.36,.27,.135,.15,.16,.14,.22,.57,0,0]
    def take(i,t):
        if i<=6:return base(i,t)
        if i>=11:return base(i-2,t)
        if i==8:return base(7,t-.8)
        a,b=ns['starts'][i:i+2]
        u=(t-a)/(b-a)
        v=u-(.21 if i==9 else .08)*sin(2*pi*u)/(2*pi)
        if i==7:
            e=curve([(18.04,308.985,2.959),(17.91,308.886,3.019),(17.79,308.762,3.122),(17.66,308.661,3.221)],v)
            return look(e,curve([(16.454,308.26,2.99),(16.467,308.268,3.04 )],v),47)
        if i==9:
            e=curve([(30.992,323.499,13.16),(30.695,323.34,13.54),(30.26,323.22,14.17),(29.941,323.06,14.645)],v)
            return look(e,curve([(28.42,326.354,14.456),(28.13,325.804,15.803)],v),46)
        e=curve([(29.264,322.951,17.04),(29.102,322.938,17.116),(28.933,322.879,17.187),(28.771,322.818,17.26)],v)
        return look(e,curve([(28.126,323.741,17.142),(27.918,323.74,17.189 )],v),37)
    ns['take']=take

def _grid(g, rows, col, mat=2, loop=True, smooth=True):
    n=len(rows[0]); m=len(rows)
    ff=[]
    for j in range(m-1):
        for i in range(n if loop else n-1):
            a=j*n+i; b=j*n+(i+1)%n
            ff.append((a,b,b+n,a+n))
    g.mesh('',[p for row in rows for p in row],ff,col,mat,smooth)

def _path(points,N):
    # Centred cubic along an array of position and half-width knots.
    p=np.asarray([points[0],*points,points[-1]],float)
    f=np.arange((len(points)-1)*N+1,dtype=float)/N
    i=np.minimum(f.astype(int),len(points)-2); t=(f-i)[:,None]
    a,b,c,d=p[i],p[i+1],p[i+2],p[i+3]
    return b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a)))

def _cut(g,origin,path,colour,mat,detail=2,w=1.,thick=1.,scale=False):
    # Swept round chisel. Path coordinates belong to the unrolled ornament surface.
    n=5 if detail==0 else (8 if detail==1 else (40 if scale else 10))
    sample=1 if detail==0 else (2 if detail==1 else (30 if scale else 5))
    line=_path(path,sample)
    dx,dz=np.gradient(line[:,:2],axis=0).T
    ll=np.hypot(dx,dz)
    # Work in the chisel plane. Through-depth runs are handled in the side
    # plane by the tip moulding profile below, keeping their cross section.
    safe=ll>1.e-8
    dx[~safe]=1.; dz[~safe]=0.; ll[~safe]=1.
    dx/=ll; dz/=ll
    rows=[]
    for i,(x,z,d,r) in enumerate(line):
        row=[]
        for j in range(n):
            a=2*pi*j/n
            u=max(.0015 if mat==1 else .85,r)*w
            if scale and detail==2:
                # Alternating chevron cut into the outer back of the coiled body.
                tooth=.5+.5*cos(i*.794+2.95*abs(sin(a*4.)))
                u*=1-.118*tooth**3
                u*=1+.042*cos(7*a+.12*i)+.02*sin(.45*i+5*a)
            r0=cos(a)*u
            row.append(origin(x-dz[i]*r0,z+dx[i]*r0,d+sin(a)*u*thick))
        rows.append(row)
    _grid(g,rows,colour,mat)
    if scale and detail==2:
        # Overlapping lozenges run with the tangent, with beveled lower edges.
        # Each foot penetrates the swept body so silhouettes never detach.
        for j in range(20,len(line)-21,9):
            for rowidx in (-1,0,1):
                k=j+3*(rowidx!=0)
                x,z,d,r=line[k]
                if r<8:continue
                a=pi*.5+rowidx*.645
                rows0=[]
                for m,wide,rho in ((-.43,.04,.74),(-.28,.25,.99),(-.1,.365,1.065),(.14,.32,1.085),(.30,.23,1.04),(.43,.04,.82)):
                    section=[]
                    for q in range(9):
                        ang=a+wide*(q/4.-1.)
                        rad=r*w*(rho-.172*(q/4.-1.)**4)
                        forward=r*m
                        section.append(origin(x+dx[k]*forward-dz[k]*cos(ang)*rad,
                                              z+dz[k]*forward+dx[k]*cos(ang)*rad,
                                              d+sin(ang)*rad*thick))
                    rows0.append(section)
                _grid(g,rows0,colour,mat,False)
    # End faces on open sweeps. Closed loops meet under the carved bead.
    for idx in (0,-1):
        g.mesh('',rows[idx],[tuple(range(n)) if idx else tuple(reversed(range(n)))],colour,mat)

def _cloud(stroke,x,y,depth,R,s):
    # One spear tail, two interlocking volutes. Inner edges carry their own bead.
    for pts in (
        [(69,16,1),(36,6,6),(18,9,11),(10,19,10),(-4,20,9),(-14,11,9),(-4,4,7),(1,8,2)],
        [(20,7,7),(3,0,11),(-20,2,11),(-32,-5,9),(-26,-14,8),(-14,-11,5),(-16,-7,2)],
        [(-23,-3,7),(-43,-5,6),(-58,5,1)]):
        stroke([(x+s*R*u,y+R*v,depth,r*R)for u,v,r in pts])
    stroke([(x+s*R*u,y+R*v,depth+8*R,r*R)for u,v,r in ((53,10,.8),(28,7,2.7),(8,8,3.7),(-10,3,3),(-25,1,1))])

def _beast(stroke,hi):
    # Side view, head rising into the cloud. All widths measured in carving coordinates.
    stroke([(-12,64,6,15),(19,48,5,17),(53,40,1,18),(83,53,2,19),
            (91,33,1,20),(62,13,7,21),(11,-8,13,23),(-32,-28,11,21),
            (-49,-57,0,16),(-38,-83,3,12),(-14,-91,4,6),(4,-85,8,.8)],scale=True)
    stroke([(-50,3,0,12),(-7,-18,-7,25),(49,-23,-12,26),(96,-15,-16,22),
            (112,4,-7,16),(157,5,-17,10),(190,20,-23,.5)])
    # Open upper jaw, separate lower lip, brow ridge, horns and whisker swept back into mane.
    stroke([(-73,85,5,5),(-65,81,11,15),(-56,79,10,12),(-31,65,9,19),(-10,61,8,24),(7,63,1,6)])
    stroke([(-75,80,8,1),(-67,72,8,4),(-46,60,11,3),(-57,49,12,4),(-44,47,11,8),(-15,49,7,14),(9,37,1,6)])
    stroke([(-82,84,14,4),(-71,94,18,9),(-61,81,17,8),(-48,76,17,3),(-28,78,19,7),(-10,76,24,6),(9,85,23,2)])
    stroke([(-12,73,0,9),(0,92,1,5),(21,97,0,5),(30,110,3,4),(54,113,5,1)])
    stroke([(3,91,3,5),(28,92,6,4),(46,85,7,1)])
    stroke([(-28,70,23,2),(-19,67,28,7),(-10,66,26,2)])
    stroke([(-55,66,15,5),(-47,69,19,4),(-34,62,20,4),(-15,56,27,4),(2,42,29,2),(29,54,28,1)])
    if hi:
        # Model the upper cheek, lid, nostril, incisors and hooked lower lip.
        stroke([(-52,65,15,3),(-44,70,20,7),(-33,77,23,9),(-20,80,25,7),(-7,79,29,5),(1,84,22,1.5)])
        stroke([(-52,61,8,6),(-49,52,14,6),(-40,51,21,6),(-22,43,21,9),(-6,44,23,6),(11,47,15,1)])
        stroke([(-46,64,18,4),(-42,57,18,3),(-40,51,16,1)])
        stroke([(-57,70,14,4),(-60,63,16,3),(-59,57,17,1)])
        stroke([(-78,83,16,4),(-74,87,24,5),(-68,85,26,5),(-65,82,23,2)])
        stroke([(-15,70,31,3),(-5,69,26,5),(6,66,23,3),(17,75,15,1)])
        for j0 in range(4):
            stroke([(-58,46+j0,10+j0*2,4),(-49+j0*6,39-j0*3,11+j0,4),
                    (-43+j0*8,33-j0*3,12+j0*2,3),(-47+j0*9,24-j0*2,10+j0,1.)])
        # The mane ribs taper back into the cheek and around the upper coil.

        stroke([(-61,75,18,.5),(-54,70,22,2),(-51,57,22,2.25),(-57,36,21,2),(-81,29,19,1.7),(-94,14,17,.3)])
        for j in range(6):
            stroke([(-5,62-j*3,23-j,3),(9,67-j*3,20,3),(25,62-j*3,19,3),(41,72-j*3,17,2),(63,73-j*3,10,.2)])
    # Splayed foreleg and rear leg. Each terminal tendril tapers into a claw.
    for limb in ([(-39,-8,1,10),(-67,-12,2,11),(-93,-32,2,10),(-98,-56,0,6)],
                 [(63,-21,1,15),(59,-40,1,10),(82,-56,3,8),(79,-77,4,6)]):
        stroke(limb);u,v,d,_=limb[-1]
        for j in (-1,0,1):
            stroke([(u,v,d,5),(u+6*j,v-10,d+4,4),(u+16*j,v-14,d+6,2),(u+17*j,v-19,d+7,.7)])

def _trim(g):
    # Remove only the old low-LOD cap stones of the nearest eastern bay.
    for name,era,mid,buckets in g.groups:
        if name=='05 · 奉天殿外檐':
            # Remove the former diamond under each new drip apron. Keep the
            # original roof, rafters and barrel tiles behind the glazed ends.
            for vv,ff,cc,n in buckets.values():
                old={(175,116,50,1),(135,88,39,1),(188,123,41,1)}
                idx=np.array([i for i,c in enumerate(cc) if tuple(c) in old],int)
                if not len(idx):continue
                centres=np.asarray(vv)[np.asarray(ff)[idx]].mean(1)
                x,y,z=centres.T
                drop=set(idx[(x>23.52)&(x<29.92)&(y<324.)&(z>16.9)&(z<17.3)])
                ff[:]=[f for j,f in enumerate(ff) if j not in drop]
                cc[:]=[c for j,c in enumerate(cc) if j not in drop]
        if '奉天殿 / 须弥座、花栏' not in name:continue
        for vv,ff,cc,n in buckets.values():
            if not ff:continue
            selected=_trim_face(np.asarray(vv)[np.asarray(ff)])
            ff[:]=[f for j,f in enumerate(ff) if not selected[j]]
            cc[:]=[c for j,c in enumerate(cc) if not selected[j]]

def _trim_face(tri):
    x,y,z=tri.transpose(2,0,1)
    mask=np.all((x>=6.79)&(x<=21.21)&(abs(y-308.192)<.19)&(z>=2.589)&(z<=3.096),axis=1)
    # The two outer posts also touch a stair return. Its blocks must remain uncut.
    mask[mask] &= np.all(np.isin(np.rint(z[mask]*1000).astype(int),
                                  [2591,2662,2660,2777,2847,2947,3024,3095]),axis=1)
    return mask

def _post(g,j):
    X=7+14*j/6; Y=308.192; Z=1.7
    hi=j==4; n=128 if hi else 32
    c='#bcb09b'; p='#cfc3ab'; d='#8d806d'
    def lathe(seq,c):
        rows=[]
        for z,r in seq:
            row=[]
            for i in range(n):
                a=i*2*pi/n
                rho=r+.00123*(.67*sin(a*9+z*48.1)+.38*cos(21*a+z*15.1))
                row.append((X+rho*cos(a),Y+rho*sin(a),Z+z))
            rows.append(row)
        _grid(g,rows,c)
        if seq[-1][1]<.01:
            g.mesh('',rows[-1]+[(X,Y,Z+seq[-1][0])],[(m,(m+1)%n,n) for m in range(n)],c,2)
    rows=[]
    for z,r in ((.858,.134),(.871,.142),(.886,.144),(1.024,.143),(1.048,.139),(1.055,.132),(1.057,.119),(1.057,.003)):
        row=[]
        for i in range(n):
            a=i*2*pi/n
            R=r/(abs(cos(a))**18+abs(sin(a))**18)**(1/18)
            row.append((X+R*cos(a),Y+R*sin(a),Z+z))
        rows.append(row)
    _grid(g,rows,c)
    lathe([(1.048,.108),(1.063,.115),(1.074,.131),(1.091,.139),(1.111,.14),(1.119,.133),(1.127,.139),(1.138,.137),(1.141,.117),(1.141,.009)],p)
    lathe([(1.134,.097),(1.145,.105),(1.155,.096),(1.163,.086),(1.169,.072),(1.183,.079),(1.207,.086),(1.238,.079),(1.29,.083),(1.36,.087),(1.421,.081),(1.46,.083),(1.471,.078),(1.478,.105),(1.49,.111)],d)
    lathe([(1.468,.032),(1.465,.102),(1.473,.119),(1.488,.117),(1.502,.112),(1.512,.098),(1.517,.065),(1.52,.002)],c)
    def deco(u,z,w):
        t=u/101.+.29+.33*(j-4)
        R=.117+w*.00128
        if hi:R+=.00084*(.56*sin(.36*u+.14*z)+.62*cos(.32*z-.12*u)+.52*sin(.61*w+.34*u))
        return (X+R*cos(t),Y+R*sin(t),Z+1.319+z*.00121)
    def stroke(path,scale=False):
        _cut(g,deco,path,p if scale else c,2,2 if hi else 0,1.035,1.,scale)
    _beast(stroke,hi)
    if hi:
        def gem(u,v,d,w,h,q,colour):
            rings=[]
            for angle in (-1.52,-.99,-.54,-.25,.0,.35,.72,1.05,1.46):
                rings.append([deco(u+w*cos(angle)*cos(a*pi/10),v+h*cos(angle)*sin(a*pi/10),
                                   d+q*sin(angle))for a in range(20)])
            _grid(g,rings,colour,2)
        gem(-21,67,29,10,8.1,6,d)
        gem(-20,67,33,7.6,6.1,6,p)
        gem(-22,67,38,3.2,3.1,2.2,d)
        gem(-71,91,25,5.,4.1,3.4,d)
        stroke([(-83,85,20,3),(-76,89,22,4),(-65,86,23,4),(-61,74,22,2)])
        stroke([(-43,72,15,6),(-34,85,20,7),(-10,83,18,5),(13,94,12,4),(25,106,12,1)])
        for ii in (0,1):
            stroke([(-11,78,9,5),(-1,91+ii*4,11,5),(20+ii*4,93+ii*8,11,3.5),
                    (36+ii*6,105+ii*11,7,5),(49+ii*8,127+ii*2,4,4)])
        # Stone bridgework between the openwork dragon, volutes and core.
        for side in (-1,1):
            for v0 in (-107,109):
                stroke([(0,v0*1.34,-13,11),(side*33,v0*1.28,-12,16),
                        (side*53,v0*1.13,-8,12),(side*79,v0*1.03,-7,8)])
            stroke([(side*150,-87,-10,13),(side*174,-68,-12,18),(side*146,-11,-22,11),
                    (side*137,21,-14,18),(side*133,93,-22,13)])
        for dx0 in (-104,87,191,-210,305):
            stroke([(dx0,-103,-30,20),(dx0+9,-127,-13,14),(dx0+24,-119,-7,8)])
            stroke([(dx0,85,-41,25),(dx0-8,102,-19,14),(dx0+9,107,-5,9)])
        for z0,R0 in ((1.068,.124),(1.129,.137),(1.474,.116),(1.498,.112)):
            lathe([(z0-.006,R0-.008),(z0-.003,R0+.002),(z0,R0+.004),(z0+.003,R0+.002),(z0+.006,R0-.007)],p)
    for a,b,v,r,s in [(-37,-117,-2,1.19,1),(56,-98,0,.99,1),(-137,-86,0,1.21,-1),
                    (-90,16,0,.91,1),(-126,98,-4,.89,-1),(90,97,2,1.12,1),(7,122,-4,.8,-1),
                    (186,-93,-1,1.63,-1),(209,72,-3,1.72,-1),(281,-56,2,1.49,1),(344,8,2,1.5,-1),
                    (372,83,-1,1.4,-1),(-149,-30,-2,.89,1),(112,-23,2,.8,-1)]:
        _cloud(stroke,a,b,v,r,s)
    # Curled ribbons on the cylindrical cap, spiral beading around the foot.
    for z,R in [(1.095,.14),(1.49,.116)]:
        for i in range(6):
            def wave(u,v,d):
                a=u/107.+2*pi*i/6
                return (X+(R+d*.001)*cos(a),Y+(R+d*.001)*sin(a),Z+z+v*.00078)
            for path in (
              [(-64,7,0,2),(-33,1,-2,6),(-9,10,1,6),(17,9,1,7),(19,-6,1,6),(6,-9,2,5),(1,0,3,1)],
              [(-56,-2,0,2),(-22,-10,-1,3),(17,-14,0,4),(35,2,0,6),(55,7,0,1)]):
                _cut(g,wave,path,p,2,1 if hi else 0,1,.8)
    if hi:
        # Raised arched fillets on the post's four shoulders.
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            def field(u,z,d):return (X+dx*(.142+.001*d)-dy*u*.001,Y+dy*(.142+.001*d)+dx*u*.001,Z+z*.001)
            for w in (84,110):
                _cut(g,field,[(-w,732,-4,4),(-w,926,1,5),(-w+7,962,1,4),(-w+35,975,1,4),(0,990,1,5),(w-35,975,1,4),(w-7,962,1,4),(w,926,1,4),(w,732,-4,4)],p,2)

def build(g):
    _trim(g)
    g.group('05 · 奉天殿 / 东柱头铺作与卷草饰面',1)
    _corbel(g,28)
    for j in range(7):
        g.group('05 · 奉天殿 / 东阶望柱与云龙纹 / '+str(j+1),1)
        _post(g,j)
    for lo,hi in [(-14,-4),(-4,-1),(-1,2),(2,6)]:
        g.group('05 · 奉天殿 / 琉璃当面与滴水 / '+str(lo+15),1)
        for i in range(lo,hi):_tile(g,i)

def _tile(g,i):
    X=28.+.32*i
    Z=17.22+1.725*abs(X/43.5)**(43.5*.42)
    col=('#835021','#855725','#834c1a','#8f5721','#815622')[i%5]
    face=('#af7429','#ac7030','#9b6923','#a2702c','#986422')[(i*i+7*i+3)%5]
    # Position changes stay small compared to the pitch. The rear shoulder
    # stays embedded in the cap tile, while the face can vary in relief.
    slip=sin(i*37.55+1.7); burn=cos(i*74.32+1.25)
    tilt=.021*sin(i*7.81+.25); drop=cos(i*41.63-1.33)
    X+=.0021*burn; Z+=.0036*drop
    level=2 if -1<=i<=1 else (1 if -4<=i<=2 else 0)
    N=(30,60,108)[level]
    def pos(x,h,t):
        seating=max(0.,min(1.,(t+6)/160.))
        return (X+(x-.78*tilt*h)*.001,
                324.-.001*(t+seating*(10.*slip+tilt*h+.018*x*burn)),
                Z+.001*(h+x*tilt))
    def turn(seq,c):
        row=[]
        for r,d in seq:
            ring=[]
            for j in range(N):
                a=2*pi*j/N
                # Submillimetre glaze bulge and rim loss on a few adjacent tiles.
                chip=max(0.,.4+.6*sin(7*a+i))**7*max(0.,.13+.87*cos(17*a+i))**5
                R=r*(1.+.009*cos(5*a+i)-.022*chip+.011*burn+.007*sin(a*9+3*i))
                ring.append(pos(R*cos(a),R*sin(a),d-3.1*chip+sin(3*a+i)*.86))
            row.append(ring)
        _grid(g,row,c,3)
        if seq[-1][0]<8.:
            g.mesh('',row[-1]+[pos(0.,0.,251.)],[(m,(m+1)%N,N) for m in range(N)],c,3)

    # A turned shoulder, two moulded bands and a recessed round field.
    turn([(121,-76),(128,-40),(129,106),(132,114),(132,119),(127,125),(127,139),
          (131,140),(136,150),(137,174),(135,180),(134,184),(136,187),(137,226)],col)
    turn([(135,219),
          (137,227),(136,247),(133,254),(126,259),
          (121,257),(119,251),(116,254),(114,252),(112,248),(105,248),
          (90,249),(77,249),(62,250),(43,251),(21,251),(5.0,251)],face)
    turn([(126,255),(129,258),(126,262+burn),(122,263+burn),(120,259),(120,256)],face)
    turn([(129,122),(132,122),(134,126),(133,131),(129,135),(125,135)],'#855420')
    turn([(98,246),(101,248),(100,251),(98,252),(96,250),(96,246)],'#92571c')
    if level:
        # Slightly irregular stamped bead ring below the raised lip.
        for j in range(30):
            a=(j+.21*slip)*pi/15
            R=106.+.62*sin(i+j)
            rings=[]
            for r0,z0 in ((5.6,245.),(5.3,249.),(4.7,251.),(3.3,253.),(.84,254.)):
                rings.append([pos(R*cos(a)+r0*cos(k*pi/5),R*sin(a)+r0*sin(k*pi/5),z0)
                              for k in range(10)])
            _grid(g,rings,'#a16b29',3)

    # An unrolled coiled dragon in low relief. Low and high lod share the same silhouette.
    def medallion(u,z,d):
        x=u*.696+1.35*slip*sin(.043*z); h=z*.708+burn*cos(.045*u)
        return pos(x,h,249.9-.00025*(x*x+h*h)+d*(.443+.042*burn))
    def relief(path):
        _cut(g,medallion,path,face,3,level,1.,1.16,len(path)==10 and level==2)
    relief([(-12,42,8,22),(39,43,9,17),(76,12,14,19),(55,-22,7,18),(2,-39,10,17),
            (-40,-60,8,18),(-20,-105,5,12),(24,-115,4,10),(79,-89,2,7),(81,-69,1,1)])
    relief([(-80,59,4,5),(-68,53,13,15),(-49,47,8,11),(-25,37,13,21),(3,41,6,22),(42,59,2,.5)])
    relief([(-72,41,8,2),(-47,32,12,5),(-53,18,5,5),(-40,11,7,8),(-16,18,8,10),(5,12,5,2)])
    relief([(-29,51,29,1),(-13,46,41,7),(-6,48,37,2)])
    relief([(-3,49,24,5),(1,66,6,7),(30,74,11,5),(17,101,6,4),(49,104,1,.5)])
    relief([(-7,54,14,7),(-9,93,7,7),(-51,85,6,6),(-63,100,1,.5)])
    relief([(-80,51,10,5),(-102,33,12,6),(-107,6,2,8),(-124,-20,2,1)])
    relief([(-52,-61,4,6),(-77,-57,8,12),(-93,-39,9,9),(-86,-17,7,8),(-57,-9,3,1)])
    relief([(68,28,16,11),(95,48,3,13),(97,65,1,1)])
    relief([(32,-35,6,11),(54,-59,6,9),(34,-78,8,8),(9,-83,9,4)])
    if level:
        # Eyelid, snout and swept moustaches. The feet tie the body into the field.
        relief([(-69,60,19,2),(-62,55,22,6),(-52,53,10,4),(-44,67,6,2)])
        relief([(-55,46,20,3),(-34,44,32,6),(-24,25,30,5),(-10,20,28,3),(4,26,19,1)])
        relief([(-53,44,18,3),(-66,33,17,4),(-61,12,9,3),(-76,1,6,1)])
        relief([(-25,52,30,4),(-13,58,24,6),(0,57,24,5),(10,62,16,.5)])
        relief([(-11,45,49,2),(-12,43,50,3),(-11,41,48,1)])
        relief([(-33,-61,11,8),(-54,-74,6,6),(-79,-73,6,4),(-91,-83,4,1)])
        relief([(41,-19,8,5),(16,-16,9,6),(-9,-5,8,6),(-19,-13,4,1)])
        relief([(63,26,13,7),(89,43,10,6),(102,52,8,4),(108,67,7,.4)])
        for j in (-1,0,1):
            relief([(5,40+7*j,26,3.6),(33,46+7*j,29,4.6),(55,32+7*j,20,3),(81,38+7*j,6,.4)])
            relief([(11,-83,8,5),(2,-83+6*j,9,4),(-3,-80+14*j,9,1)])
        _cloud(relief,-26,122,2,.663,1)
        _cloud(relief,110,-26,2,.53,-1)
        _cloud(relief,-73,-82,2,.69,-1)
        _cloud(relief,-44,-15,4,.53,-1)
    # The drip apron is a convex folded shell, its bottom point stands proud.
    edge=[(-140,-13),(-137,-59),(-121,-99),(-92,-132),(-45,-174),
          (-6,-205),(0,-214),(6,-205),(45,-174),(92,-132),(121,-99),(137,-59),(140,-13)]
    rows=[]
    def apron(u,h,d):
        return pos(160+u*(1.+.017*burn),-95.+(h+95.)*(1.+.033*drop),
                   d+min(1.,max(0.,d/141.))*(11.*burn-4.*slip+.031*h))
    for r,d in ((.98,-6),(1.,37),(1.,136),(.985,146),(.961,150),(.919,149),(.903,144),(.885,141),(.851,145),(.81,146),(.753,143),(.48,159),(.049,166)):
        rows.append([apron(r*u,-95+r*(h+95),d-.071*h+min(1.,max(0.,(d-40)/90))*32) for u,h in edge])
    _grid(g,rows,col,3)
    g.mesh('',rows[-1]+[apron(0,-95.,204.)],[(m,(m+1)%len(edge),len(edge)) for m in range(len(edge))],col,3)
    def leaf(u,z,d):
        return apron(u,-89+z,200.3-.002*(u*u+z*z)+d*.44)
    def stroke(pp):_cut(g,leaf,pp,face,3,level,1.,1.)
    _cloud(stroke,0,-20,8,.81,1)
    stroke([(0,-28,7,7),(-5,-50,4,9),(0,-64,1,2)])
    for side in (1,-1):
        stroke([(side*7,5,3,6),(side*33,27,8,9),(side*55,21,6,8),(side*43,3,3,6),(side*33,11,1,2)])
        stroke([(side*54,20,4,5),(side*72,35,7,8),(side*93,39,7,2)])
    if level>0:
        for sign in (-1,1):
            stroke([(0,30,3,4),(sign*13,36,6,7),(sign*27,49,8,5),(sign*51,44,4,1)])

    if level:
        # Full-depth rounded edging and a tapered raised vein down the underside.
        rim=_path([(u,v,0,1) for u,v in edge],4)
        rows=[]
        for u,h,_,_ in rim:
            radius=3.5+.74*cos(.052*u)
            rows.append([apron(u*.959+radius*cos(q*pi/5),-.85+h*.998+radius*sin(q*pi/5),
                                179.-.071*h+radius*cos(q*pi/5)) for q in range(10)])
        _grid(g,rows,'#995f22',3)
        for side in (-1,1):
            path=[(side*72,-18,1,4),(side*53,-39,4,6),(side*30,-60,6,5),
                  (side*16,-74,3,7),(0,-97,-3,2)]
            stroke(path)

def _corbel(g,x):
    # Coordinates are tangential, inward-vertical, and outward, relative to the post.
    k=1.01
    def pt(u,h,d):
        return (x+k*u,327.-k*d,5.1+k*(9.93+h))
    gold='#b48144'; ivory='#c8a465'; red='#793829'; dark='#442819'
    jade='#486963'; blue='#244e4a'; pale='#72907d'; oxide='#934727'
    def line(items,c,level=1):
        _cut(g,pt,[(u,h,d,r)for u,h,d,r in items],c,1,level)
    def rect(x0,z0,d0,w,h,r,profile,c,sub=3):
        # Stepped arrises. Rounded corners cut the silhouette in grazing light.
        rows=[]
        for dz,dd in profile:
            row=[]
            for j in range(4):
                th=j*pi*.5
                a=(w*.5-r)*(1 if j in (0,3)else -1)
                b=(h*.5-r)*(1 if j in (0,1)else -1)
                for q in range(sub+1):
                    t=th+pi*.5*q/sub
                    row.append(pt(x0+a+(r+dz)*cos(t),z0+b+(r+dz)*sin(t),d0+dd))
            rows.append(row)
        _grid(g,rows,c,1)
        g.mesh('',rows[-1],[tuple(range(len(rows[-1])))],c,1)
    def bead(x0,z0,d0,r,c):
        rings=[]
        for q,t in ((1.,-.1),(1.,.02),(.91,.19),(.77,.20),(.72,.13),(.54,.19),(.45,.31),(.31,.40),(.14,.46),(.015,.47)):
            rings.append([pt(x0+r*q*cos(i*pi/12),z0+r*q*sin(i*pi/12),d0+r*t) for i in range(24)])
        _grid(g,rings,c,1)
    def curls(x0,z0,d0,r,c,detail=1):
        def offset(u,z,d):
            return pt(x0+u,z0+z,d0+d)
        def stroke(path):_cut(g,offset,path,c,1,detail,1,.59)
        for s in (-1,1):_cloud(stroke,.47*r*s,0,0,r*.0083,s)
    profile=[(-.003,-.098),(.008,-.064),(.011,-.021),(.005,-.006),(0.,0.)]
    for j in range(3):
        h=.28+j*.485
        v=1.46*(.10+.415*j)
        d=v+.335
        L=.68+.32*j
        c=blue if j!=1 else jade
        # Braced nose of the projecting member and its carved underside.
        rect(0,h+.097,d+.19,.329,.326,.024,
             [(-.011,-.34),(-.005,-.204),(.007,-.085),(.005,-.043),
              (0.,-.037),(-.004,-.024),(.012,-.019),(.013,-.007),(.008,.002),(.002,.007)],
              c)
        rect(0,h+.10,d+.212,.297,.284,.057,[(.005,-.026),(.004,-.007),(0.,0.)],gold)
        rect(0,h+.10,d+.219,.273,.262,.054,[(.004,-.019),(.004,-.003),(0.,0.)],red)
        bead(0,h+.10,d+.226,.10,dark)
        for m in range(8):
            a=m*pi/4
            path=[]
            for r,w,z in ((.01,.002,.035),(.037,.014,.029),(.058,.017,.022),(.071,.010,.022),(.082,.002,.012)):
                path.append((r*cos(a),h+.1+r*sin(a),d+.229+z,w))
            line(path,ivory if m%2==0 else gold,2)
        bead(0,h+.10,d+.277,.028,gold)
        # Lamb's-tongue cuts on the lower face. The end grain and the side are separate.
        ribbon=[(-.41,-.181),(-.191,-.192),(-.106,-.192),(-.072,-.181),
                (-.044,-.146),(-.015,-.132),(.023,-.125),(.066,-.094),(.099,-.072),
                (.143,-.066),(.182,-.051)]
        for ww,zz,cc in ((.176,-.027,dark),(.181,-.014,c),(.172,.009,pale)):
            rows=[]
            for depth,dz in ribbon:
                rows.append([pt(u*ww,h+dz+zz+t,d+depth) for u,t in
                    ((-.93,.128),(-1.,.089),(-1.,.015),(-.97,.004),(-.91,0),(.91,0),(.97,.004),(1.,.015),(1.,.089),(.93,.128))])
            _grid(g,rows,cc,1)
        for s in (-1,1):
            def sideplane(xx,yy,zz):return pt(s*(.178+zz),h+yy,d+xx)
            _cut(g,sideplane,[(depth,dz+.022,0.,.007)for depth,dz in ribbon],gold,1,2)
            # Deeply curved painted arms, with their wear strip along the lower edge.
            path=[]
            for m in range(20):
                f=m/19; u=s*(.123+(L-.123)*f)
                dz=.11+.101*f*f
                p0=h+dz
                path.append((u,p0,v+.151,.019+.017*(1-f)))
            line(path,pale)
            line([(u,h0-.04,v0+.003,.008)for u,h0,v0,r in path],gold)
            end=s*(L-.14)
            rect(end,h+.385,v+.239,.294,.126,.022,profile,red)
            rect(end,h+.385,v+.246,.267,.085,.022,[(.002,-.023),(.003,-.006),(0.,0.)],blue)
            bead(end,h+.385,v+.25,.041,gold)
            # Rounded timber end block just outside the seated dou.
            rect(s*(L-.075),h+.211,v+.171,.147,.114,.023,profile,dark)
            bead(s*(L-.075),h+.211,v+.173,.042,pale)
        curls(0,h+.20,v+.17,.382*L,gold)
    # Painted tie below the bracket. A staggered lip casts a real, narrow shadow.
    for s in (-1,1):
        arr=[(s*t,-.953+.021*sin(pi*t),.538,.015) for t in (.37,.62,.88,1.27,1.54,1.78,2.04,2.27)]
        line(arr,ivory)
        for h0,d0,w0 in ((-.775,.515,.013),(-.265,.515,.018),(-.172,.505,.014)):
            line([(s*u,h0,d0,w0)for u in (.5,.9,1.6,2.1,2.67,3.6,4.05)],gold)
        rect(s*2.11,-.114,.53,3.15,.108,.019,[(.001,-.088),(.007,-.008),(.003,-.003),(0.,0.)],red)
        for idx in range(12):
            u=s*(.658+idx*.262)
            d=.531; h=-.115
            path=[]
            for m in range(9):
                a=m*pi/8
                path.append((u+cos(a)*.132,h+.037*sin(a),d,.007))
            line(path,ivory)
        # Relief rosette with eight folded lobes and a turned centre.
        u=s*1.51; h=-.54; d=.714
        # The rosette and its cut rim share a turned tenon returning all the
        # way into the lintel. No daylight seam underneath the flower.
        for seq,c0 in [(((.214,.439),(.223,.553),(.234,.574),(.233,.58),
                        (.22,.588),(.21,.593),(.2,.634),(.19,.644),(.189,.685),
                        (.178,.708),(.11,.727),(.04,.732)),dark),
                       (((.217,.547),(.228,.556),(.231,.571),(.22,.585),(.213,.589)),gold),
                       (((.196,.625),(.207,.638),(.207,.651),(.202,.667),(.184,.69)),jade),
                       (((.181,.663),(.195,.682),(.199,.696),(.196,.708),(.176,.716)),gold)]:
            _grid(g,[[pt(u+r*cos(m*pi/32),h+r*sin(m*pi/32),depth) for m in range(64)]
                     for r,depth in seq],c0,1)
        bead(u,h,d,.194,blue)
        for j in range(8):
            a=2*pi*j/8
            rows=[]
            for ll,thick,depth in ((.018,.012,.073),(.052,.024,.067),(.089,.033,.056),(.102,.037,.051),(.118,.043,.05),(.136,.042,.041),(.157,.024,.037),(.17,.008,.018),(.165,.005,.005)):
                row=[]
                for m in range(18):
                    b=m*pi/9
                    y=cos(b)*thick
                    ridge=.008*max(0.,sin(b))**12
                    row.append(pt(u+ll*cos(a)-y*sin(a),h+ll*sin(a)+y*cos(a),d+depth+sin(b)*.022+ridge))
                rows.append(row)
            _grid(g,rows,pale if j%2 else gold,1)
        bead(u,h,d+.084,.047,gold)
        bead(u,h,d+.102,.024,ivory)
        for r0 in (.217,):
            path=[(u+r0*cos(a*pi/24),h+r0*sin(a*pi/24),.573,.009)for a in range(49)]
            line(path,gold)
    # Tangent fillet follows the column curvature near the post plate.
    for z0,r,c in [(8.842,.663,gold),(8.897,.661,red),(9.021,.735,dark)]:
        a=[(r*sin(t*pi/32),z0-9.93,r*cos(t*pi/32),.012)for t in range(-15,16)]
        line(a,c)

    # Broad faces on the bearing plate and the scalloped lap beneath it.
    # Keep gilding on moulding shoulders, so direct light does not flatten the timber.
    def crown(seq,c):
        rows=[]
        for z,r in seq:
            rows.append([pt(r*sin(j*pi/54),z,r*cos(j*pi/54)) for j in range(108)])
        _grid(g,rows,c,1)
    crown([(-1.07,.631),(-1.04,.665),(-1.013,.672),(-.985,.719),(-.962,.737),
           (-.935,.738),(-.93,.727),(-.905,.733),(-.882,.746),
           (-.865,.766),(-.845,.783),(-.819,.786),(-.802,.757),(-.79,.683)],'#652b21')
    crown([(-.934,.725),(-.929,.746),(-.922,.751),(-.915,.745),(-.911,.717)],gold)
    crown([(-.83,.761),(-.82,.792),(-.812,.796),(-.802,.788),(-.797,.745)],blue)
    # Fluted stone-like cuts in the painted support wood.
    for m in range(-10,11):
        a=m*pi/18
        rows=[]
        for ht,r,ang in ((-1.06,.646,.002),(-1.036,.669,.041),(-1.008,.698,.069),
                         (-.978,.726,.074),(-.956,.747,.063),(-.944,.741,.01)):
            row=[]
            for j in range(11):
                t=(j-5)/5.
                b=a+ang*t
                radius=r+.014*(1-t*t)-.011*t**4
                row.append(pt(radius*sin(b),ht,radius*cos(b)))
            rows.append(row)
        _grid(g,rows,('#885336','#8b5431','#815035')[m%3],1,False)
    # Deep post cap, stepped inwards at each reveal. Chamfers catch the return
    # skylight as the camera rises, leaving the actual handed supports visible.
    rect(0,-.489,.659,.764,.685,.048,[(.051,-.38),(.046,-.175),(.019,-.102),
            (.012,-.059),(.035,-.039),(.032,-.017),(.018,-.005),(.002,.0)],'#703123')
    rect(0,-.487,.678,.756,.627,.049,[(.012,-.07),(.005,-.008),(.000,.0)],'#432b22')
    rect(0,-.487,.684,.718,.603,.046,[(.006,-.02),(.004,-.004),(.0,.0)],'#986238')
    rect(0,-.487,.695,.688,.569,.044,[(.006,-.021),(.004,-.007),(.0,.0)],'#2e524b')
    # Lacquered key block and long bevelled bearing.
    rect(0,-.179,.654,.972,.114,.018,[(.005,-.287),(.022,-.034),(.012,-.013),(.0,.0)],'#46261e')
    rect(0,-.122,.679,1.072,.073,.017,[(.008,-.25),(.007,-.049),(.003,-.008),(.0,.0)],'#773527')
    rect(0,-.143,.694,1.05,.016,.007,[(.001,-.043),(.003,-.005),(.0,.0)],'#977047')
    # Carved paired ruyi scrolls centred below the bracket. Each root is keyed
    # into the block. Asymmetric relief gives the lower lip a short cast shadow.
    for s in (-1,1):
        def ornament(path,c=gold):
            line([(s*u,-.495+v,.703+depth,r)for u,v,depth,r in path],c,2)
        ornament([(.002,.01,-.007,.04),(.069,.09,.0,.05),(.13,.103,.005,.051),
                  (.17,.049,.008,.046),(.136,.008,.004,.04),(.094,.021,.008,.023),
                  (.092,.046,.001,.006)],'#8b9976')
        ornament([(.001,.132,-.007,.019),(.059,.177,-.005,.017),(.117,.166,-.002,.019),
                  (.178,.14,-.005,.023),(.233,.147,-.003,.019),(.277,.183,-.011,.007)],'#9f7a48')
        ornament([(.03,-.027,-.009,.038),(.092,-.095,.001,.046),(.177,-.047,.01,.043),
                  (.244,.004,.006,.034),(.266,.072,.005,.025),(.248,.088,-.003,.009)],'#708b75')
        ornament([(.003,-.122,-.005,.019),(.052,-.168,-.005,.026),(.142,-.161,-.006,.021),
                  (.206,-.112,-.002,.023),(.274,-.11,-.007,.009)],'#bd934e')
        ornament([(.014,-.017,.036,.011),(.065,.067,.043,.009),(.12,.082,.049,.012),
                  (.146,.047,.048,.01),(.124,.032,.038,.006)],'#bc9b62')
        for ht in (-.20,.20):bead(s*.275,-.487+ht,.697,.024,'#93653b')
    bead(0,-.489,.748,.086,dark)
    bead(0,-.489,.778,.049,'#b1925b')
    # Backing strips should carry their own colour and weight, rather than
    # meeting the gilded fillet at a screen-space tangent.
    for s in (-1,1):
        for h,w,c in ((-.828,.059,'#532a21'),(-.772,.041,'#947142'),(-.222,.041,'#6b3626')):
            rect(s*2.32,h,.556,3.724,w,.012,[(.004,-.152),(.004,-.013),(.0,.0)],c)
        for idx in range(2):
            xx=s*(.898+idx*1.272)
            rect(xx,-.53,.574,.735,.374,.114,[(.012,-.14),(.01,-.055),(.005,-.012),(.0,.0)],'#314e45')
            for sign in (-1,1):
                path=[(xx+s*u,-.53+sign*z,.579,r)for u,z,r in
                     ((-.349,.0,.009),(-.31,.081,.015),(-.214,.111,.013),(-.086,.086,.011),
                      (.005,.103,.012),(.093,.131,.012),(.208,.122,.015),(.294,.073,.012),(.338,.004,.006))]
                line(path,'#a6864c')
            curls(xx,-.539,.584,.365,'#819277',2)
