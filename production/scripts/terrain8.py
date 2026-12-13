"""North ridges. Called in the palace namespace from land.py.
All controls are scenic approximations in metres. Local random streams are
deliberately independent of the number of mountains and of palace animation.
"""
_t6layers=[
 # x,y,crest, colour, inner width half, grid pitch, depth rings, total width, crown groups.
 (1510,1580,141,'#374d3b',1180,3.15,86,910,29100),
 (1750,2070,278,'#364d3e',1580,4.4,72,975,14650),
 (2480,2570,409,'#364f48',1730,6.0,59,1060,6770),
 (1290,3180,314,'#3d5451',2090,9.4,48,1150,3210),
 (3190,3840,451,'#405455',2260,13.2,41,1190,1380),
 (-910,4700,278,'#455259',2470,18.8,36,1200,960)]
# Each small crown has a broad, uneven shoulder which overlaps the next.
# Signed winding is identical on its base and sides. Its embedded point sits
# beneath the locally interpolated slope in the same XY position.
def _t8faces(n):
    return [f for j in range(n) for f in ((0,2+(j+1)%n,2+j),
        (2+j,2+(j+1)%n,2+n+(j+1)%n,2+n+j),
        (1,2+n+j,2+n+(j+1)%n))]
_t8crowns={n:_t8faces(n) for n in [4,5,6]}
_t8side=[f for j in range(4) for f in ((0,2+(j+1)%4,2+j),(1,2+j,2+(j+1)%4))]
def _t8lob(x,y,z,r,h,theta,c):
    # Broad side sprays with an off-centre high point.
    pts=[(x,y,z-.9*h),(x+.24*r*cos(theta),y+.24*r*sin(theta),z+.84*h)]
    for i in range(4):
        a=theta+1.57079633*i
        pts.append((x+r*cos(a),y+.89*r*sin(a),z+h*(.23*cos(3*a+theta)+.15)))
    M('',pts,_t8side,c,16,True)
def _t8tint(c,f):
    c=rgb(c)
    return tuple(max(8,min(178,round(v*f))) for v in c)
def _t6ridge(j,spec):
    cx,cy,peak,col,span,step,ny,width,nwood=spec
    G('01 · 地貌 / 山脊 %02d'%(j+1))
    # Smoothly densify in the portions occupied by the optical axis.
    axis=np.linspace(-span,span,1+round(2*span/step))
    outside=span+np.cumsum(np.linspace(step,64,1+round(2*(5850-span)/(step+64))))
    xx=np.r_[-outside[::-1],axis,outside]
    nx=len(xx)
    X,T0=np.meshgrid(xx,np.linspace(0,1,ny))
    seeds=np.random.default_rng(13296+j)
    grad=seeds.uniform(-1.,1.,(512,512))
    def field(x,y,i):
        x=x+31.21*(i+1);y=y-13.53*i
        a=np.floor(x).astype(int);b=np.floor(y).astype(int)
        u=x-a;v=y-b
        u*=u*(3-2*u);v*=v*(3-2*v)
        f0=grad[b%512,a%512]*(1-u)+grad[b%512,(a+1)%512]*u
        f1=grad[(b+1)%512,a%512]*(1-u)+grad[(b+1)%512,(a+1)%512]*u
        return f0+(f1-f0)*v
    # Centre-line bends, overlapping shoulders, subsidiary spurs. Retain the
    # eastern mass while bringing a wooded shoulder into view north of the gates.
    line=(105*np.sin(.00174*X+1.32*j)+67*field(X/366,0,1)+18*field(X/122,2,3))
    Y=cy+line+width*(T0-.5)
    if not j:Y+=np.maximum(0.,1087+18*np.sin(.0051*X)-(cy+line-width*.5))
    az=.0039*X+2.117*j
    broad=(46+11*j)+(peak-55-j*11)*np.exp(-((X-cx)/(1100+120*j))**2)
    hood=[(454,430,57),(605,440,84),(-260,610,56),(-810,706,78),(-450,791,100),(540,750,103)][j]
    broad+=hood[2]*np.exp(-((X-hood[0])/hood[1])**2)
    broad+=15*np.sin(.61*az)+11*np.cos(.93*az-j)+17*field(X/220,0,0)
    # Slight domain warping prevents aligned drainage channels and periodic peaks.
    bend=field(X/230,Y/286,1)
    XX=X+47*bend+17*field(X/82,Y/145,4)+.19*(Y-cy)
    YY=Y+26*field(X/189,Y/240,7)
    W=T0+.077*np.sin(pi*T0)*np.cos(az*1.81)+.046*bend*np.sin(pi*T0)
    flank=np.maximum(.0,np.sin(pi*W))
    foot=flank**1.61
    # Multiscale shallow hollows; taper micro-relief at the foot of each ridge.
    H=np.maximum(19,broad)*foot
    H+=flank*(21*field(XX/131,YY/260,1)+9*field(XX/51,YY/107,0)
              +12*(.33-np.abs(field(XX/76,YY/172,3)))
              +4.6*field(XX/24,YY/64,5)+2*field(XX/13,YY/24,7)
              +1.35*field(XX/8.8,YY/11.6,3))
    # Spur noses converge on the valleys. Short-wavelength displacement
    # tapers away with grid pitch; there is no view-dependent tessellation.
    ridge=field(XX/97+field(XX/275,YY/180,5)*.38,YY/282,j+1)
    pinch=(.33-np.abs(ridge))
    H+=flank*(22*pinch+9.3*field(XX/63,YY/155,8))
    H+=np.exp(-((W-.30)/.16)**2)*(13*field(XX/119,YY/163,9)+13*field(XX/236,YY/220,11))
    H+=flank*min(1.,4.8/step)*(1.58*field(XX/6.7,YY/11.0,15)+1.26*field(XX/4.7,YY/10.,13))
    Z=-6+np.maximum(9*foot,H)
    P=np.stack((X,Y,Z),-1)
    V=P.reshape(-1,3).tolist()
    F=[(i,i+1,i+nx+1,i+nx)for i in range(nx*(ny-1)) if (i+1)%nx]
    M('',V,F,col,9,True)
    if not nwood:return
    # Place overlapping crowns on the actual two triangles of each grid cell.
    # The nearest ridges receive irregular clusters along their skyline and
    # broader connected masses downslope. Keep valley bottoms open.
    rng=random.Random(78391+31*j);U=rng.uniform
    G('01 · 地貌 / 叠翠 %02d'%(j+1))
    season=['#526041','#4f5b42','#425742','#526749','#415446','#656841','#565d38','#374836','#415546']
    pine=['#36483e','#384c3f','#32483c','#3d5044','#44563f','#4c5b42']
    strip=[1130,1450,1700,2020,2260,2440][j]
    xs=seeds.uniform(-strip,strip,nwood*2)
    # Feather the edge of dense woodland on oblique views so there is
    # no straight boundary where the central high-resolution strip ends.
    edgeRange=np.random.default_rng(62091+j)
    xs[::6]*=edgeRange.uniform(1.08,1.55,len(xs[::6]))
    ids=np.searchsorted(xx,xs)-1
    at=(xs-xx[ids])/(xx[ids+1]-xx[ids])
    heights=Z[:,ids]*(1-at)+Z[:,ids+1]*at
    top=np.argmax(heights,axis=0)
    rows=seeds.uniform(.05,.50,len(xs))*(ny-1)
    align=seeds.random(len(xs))
    rows=np.where(align<.21,top+seeds.normal(-.3,1.13,len(xs)),rows)
    rows=np.clip(rows,.2,ny-1.01)
    lo=rows.astype(int);frac=rows-lo
    patch=field(xs/61,rows/5,2)
    good=np.flatnonzero((patch+.86*seeds.random(len(xs)))>-.13)
    actual=0
    for k in good:
        idx=lo[k]*nx+ids[k];u,v=at[k],frac[k]
        a,b,d,e=V[idx],V[idx+1],V[idx+nx],V[idx+nx+1]
        z=a[2]*(1-max(u,v))+b[2]*max(0,u-v)+d[2]*max(0,v-u)+e[2]*min(u,v)
        if z<5:continue
        x=xs[k];y=(a[1]*(1-u)+b[1]*u)+(d[1]-a[1])*v
        if y<1198:continue
        # The first two slopes are modelled at a finer scale. Most of the
        # high-contrast silhouette is formed by offsets among small tops.
        evergreen=patch[k]<U(-.41,.21)
        topzone=align[k]<.21
        r=U(2.45,5.78)*(1+j*.15)
        h=U(3.4,7.0)*(1.07 if evergreen else .83)
        if topzone:r*=.69
        # Broad colour patches follow the folds rather than per-face RNG.
        gradient=.5+.22*sin(.017*x+.031*y)+.15*cos(.036*x-.008*y)+.10*sin(.065*x+.037*y)
        gradcol=pine if evergreen else season
        blend=gradcol[min(len(gradcol)-1,max(0,int((gradient+U(-.09,.09))*len(gradcol))))]
        c=_t8tint(blend,U(.90,1.06))
        theta=U(-pi,pi)
        n=5 if j<2 and abs(x)<(808+j*160) and not topzone else 4
        cap=U(.49,.79) if evergreen else U(.73,.95)
        pts=[(x,y,z-1.33*r),(x+.14*r*cos(theta),y+.14*r*sin(theta),z+h)]
        for level in range(2):
            for l in range(n):
                a=theta+l*2*pi/n+.47*level
                w=r*U(.82,1.14)*(cap if level else 1.)
                pts.append((x+cos(a)*w,y+sin(a)*w*.91,z+h*(U(.52,.91) if level else U(-.16,.34))))
        M('',pts,_t8crowns[n],c,16,True)
        if j<2 and abs(x)<1030 and (topzone or U(0.,1.)<.33):
            for l in range(2 if topzone else 1):
                X0,Y0,Z0=pts[2+n+(l*2)%n]
                _t8lob(X0,Y0,Z0,.49*r,.44*h,theta+l,_t8tint(c,U(.96,1.15)))
        actual+=1
        if actual>=nwood:break
    print('Terrain foliage',j+1,actual,flush=True)
_t6head=[(0,2+(i+1)%5,2+i) for i in range(5)]+[(1,2+i,2+(i+1)%5) for i in range(5)]
def terrain():
    G('01 · 地貌 / 宫城外')
    block(0,400,-8,12000,11000,4,'#5f6548',9)
    for x,y,w,d in [(0,-1200,4000,2300),(0,1850,4000,2000),(-1260,400,1600,940),(1260,400,1600,940)]:
        block(x,y,-4,w,d,3.78,'#687047',9)
    for j,spec in enumerate(_t6layers):_t6ridge(j,spec)

def _t6grove(x,y,z,r,d,h,c,rng):
    # Thirteen calls keep all subsequent location draws unchanged.
    base=rng.random()*2*pi
    p=[(x-.08*r,y+.12*d,z-.82*h),(x+.29*r*cos(base),y+.21*d*sin(base),z+h*.98)]
    coeff=[(rng.uniform(.74,1.13),rng.uniform(-.17,.16)) for i in range(6)]
    for k in range(2):
        for i in range(5):
            theta=base+2*pi*i/5+.38*k
            a,b=coeff[(i+k)%6]
            p.append((x+r*a*cos(theta),y+d*a*sin(theta),z+h*(k*.9-.34+b)))
    M('',p,_t6grovefaces,c,16,True)
    # Village crowns. Re-use the same angular coefficients to keep the
    # subsequent settlement and tree locations identical to the source.
    if abs(x)<840 and y>475:
        for i in range(3 if abs(x)<610 and y<1110 else 2):
            X0,Y0,Z0=p[7+(i*2)%5]
            _t8lob(X0,Y0,Z0,r*.51,h*.49,base+i,_t8tint(c,.93+coeff[i][0]*.14))

_t6grovefaces=[q for i in range(5) for q in ((0,2+(i+1)%5,2+i),(1,7+i,7+(i+1)%5),(2+i,2+(i+1)%5,7+(i+1)%5,7+i))]
