"""V2 environment layers; executed in palace.py after detail.py. Metres, +Y north.
All scatter and erosion fields are repeatable and independent of the cast.
"""
_land_stock_plinth=plinth
_land_stock_center=center

def _land_solid(x,y,z,r,d,h,c,k,rng):
    a=rng.random()*6.283
    V=[(x,y,z-h),(x,y,z+h)]
    F=[]
    for i in range(6):
        a+=pi/3; t=rng.uniform(.85,1.16)
        V.append((x+r*cos(a)*t,y+d*sin(a)*t,z+h*rng.uniform(-.34,.3)))
        F.extend([(i+2,2+(i+1)%6,1),(2+(i+1)%6,i+2,0)])
    M('',V,F,c,k,True)

def plinth(x,y,z=0,modern=True):
    if not modern:return _land_stock_plinth(x,y,z,False)
    # Consume precisely the V1 random sequence while retaining only its datum.
    G('plinth datum',2)
    _land_stock_plinth(x,y,z,True)
    g.groups.pop()
    G('07 · 首尾 / 石础 · 风化与侵蚀',2)
    rng=random.Random(3681);U,C=rng.uniform,rng.choice
    N=400; V=[]; F=[]
    def band(row):
        o=len(V);V.extend(row)
        if o:
            for j in range(N):
                i=o+j;q=o+(j+1)%N
                F.append((i-N,q-N,q,i))
    # Fine pitting is object locked. Protect the fan and petiole contact area.
    def protect(u,v):
        return max(0,min(1,(math.hypot((u-.185)*1.08,v+.598)-.139)*15))
    def grit(u,v):
        return (.00175*sin(76*u-24*v)*cos(43*v+6*u)+.00127*cos(153*u+52*v)*sin(116*v-14*u)
                +.00072*sin(254*u-307*v)*cos(154*v+56*u))
    pools=[(-.237,-.289,.226,.091,.014),(-.345,-.189,.094,.151,.012),
           (-.053,-.309,.136,.057,.008),(.129,.125,.224,.096,.009),
           (-.377,.223,.089,.066,.011),(-.168,-.526,.058,.032,.009)]
    def height(u,v):
        f=.0028*cos(19*u+9*v)*sin(24*v-8*u)+grit(u,v)
        for a,b,w,d,m in pools:
            t=((u-a)/w)**2+((v-b-.15*(u-a))/d)**2
            if t<5:f-=m*math.exp(-t)
        return .506+protect(u,v)*f
    circles=[]
    for i in range(N):
        a=2*pi*i/N;u=cos(a);v=sin(a)
        side=.90/(abs(u)**22+abs(v)**22)**(1/22)
        rough=.005*sin(31*a)+.007*sin(11*a+1)+.004*cos(95*a)
        notch=max(0,.36*cos(9*a)+.34*sin(21*a)+.22*cos(47*a)+.11*cos(121*a)+.22)
        chip=notch**1.45
        worn=protect(u*.71,v*.71)
        circles.append((a,u,v,side,rough,chip,worn))
    def shelf(a,r,side):
        u=r*cos(a);v=r*sin(a)
        return .361+grit(u,v)+.005*cos(8*a+3*r)+.003*sin(27*a-5*r)-.075*max(0,1-(side-r)*12)**2
    for j in range(46):
        row=[]
        for a,u,v,s,b,c,p in circles:
            if j<=13:
                h=-.098+j*.032
                r=s+b+.005*sin(a*70+h*57)+.009*cos(19*a-47*h)-.017*c+.004*sin(33*a+h*39)
                h-=(.008+.064*c)*(j/13)**3
            elif j<19:
                t=(j-13)/5
                r=s+b-.022*c-(.071+.029*c)*(1-cos(t*pi*.5))
                h=.31-.064*c+(.05+.059*c)*sin(t*pi*.5)+grit(r*u,r*v)
            else:
                t=(j-18)/27
                r=(s+b-.071-.051*c)*(1-t)+.762*t
                h=shelf(a,r,s)-.009*c*(1-t)**4
            row.append((x+r*u,y+r*v,z+h))
        band(row)
    for j in range(1,24):
        row=[];t=j/23
        for a,u,v,s,b,c,p in circles:
            q=t*pi*.5
            # The drip edge retreats in localized shelves. Leaf side keeps its original profile.
            flaw=.52*c+.48*max(0,.17+.37*sin(34*a+5*t)+.23*cos(96*a-6*t)+.14*sin(155*a+13*t))
            r=.762-.088*(1-cos(q))**.71+p*(b*.29-.032*flaw+.006*cos(21*a-6*t))*sin(pi*t)
            h=.36+.146*sin(q)-p*.049*flaw*sin(t*pi)**1.6
            h+=p*grit(u*r+.074*t,v*r)*1.22*sin(pi*t)+t**6*(height(u*r,v*r)-.506)
            if p<1:
                d=.506-.58*max(0,r-.694)-.76*max(0,r-.707)
                h=min(h,d+(h-d)*p)
            row.append((x+r*u,y+r*v,z+h))
        band(row)
    for j in range(1,83):
        r=.674*(1-j/83)
        band([(x+r*u,y+r*v,z+height(r*u,r*v)) for _,u,v,*_ in circles])
    o=len(V);V.append((x,y,z+height(0,0)))
    F.extend([(o-N+j,o-N+(j+1)%N,o) for j in range(N)])
    M('',V,F,'#948b7a',10,True)
    G('07 · 现代 / 雨后石洼',2)
    M('',[(x+.629*cos(i*pi/64),y+.629*sin(i*pi/64),z+.5012)for i in range(128)],[tuple(range(128))],'#708181',8)
    G('07 · 现代 / 苔衣与碎砾',2)
    for _ in range(84):
        a=U(-pi,pi);radius=U(.773,.823)
        for j in range(rng.randrange(6,36)):
            t=a+rng.gauss(0,.047);r=radius+rng.gauss(0,.015)
            u,v=cos(t),sin(t);s=.90/(abs(u)**22+abs(v)**22)**(1/22)
            if r<.753 or r>s-.124:continue
            w=U(.003,.017)
            _land_solid(x+r*u,y+r*v,z+shelf(t,r,s)-.001,w,w*U(.5,1.3),w*U(.4,.9),
                        C(['#4f5734','#555f36','#75763a','#354225','#858449']),16,rng)
    # Isolated mats on the crown avoid the leaf, the water and the column match point.
    for _ in range(36):
        a=U(-pi,pi);radius=U(.565,.664)
        for j in range(18):
            t=a+rng.gauss(0,.041);r=radius+rng.gauss(0,.013)
            u,v=r*cos(t),r*sin(t)
            if r>.674 or protect(u,v)<.95 or height(u,v)<.502:continue
            w=U(.0014,.0066)
            _land_solid(x+u,y+v,z+height(u,v)-.0008,w,w*.8,w*.7,C(['#4f5734','#555f36','#75763a','#645a45']),16,rng)
    G('07 · 现代 / 石脚草丛',2)
    for j in range(125):
        a=U(-pi,pi);r=U(.93,1.57)/max(abs(cos(a)),abs(sin(a)))
        u,v=x+r*cos(a),y+r*sin(a)
        if math.hypot(u-x,v-y)<1.24:
            _land_solid(u,v,-.008,U(.02,.07),U(.02,.08),U(.012,.04),C(['#746e55','#796a4c','#444b2f']),16,rng)
        h0=U(.034,.15)
        for _ in range(15):
            b=U(0,2*pi);p=u+U(-.047,.047);q=v+U(-.047,.047)
            w=U(.001,.005);h=h0*U(.6,1.48);m=h*U(.15,.95)
            pts=[]
            for t in (0,.47,1):
                for s in (-1,1):
                    pts.append((p+cos(b)*m*t*t-s*sin(b)*w*(1-t*.99),q+sin(b)*m*t*t+s*cos(b)*w*(1-t*.99),-.017+h*t*(1.3-t*.33)))
            M('',pts,[(0,1,3,2),(2,3,5,4)],C(['#849247','#72833e','#8d893e','#b3a055']),14,True)

exec(open('scripts/terrain8.py').read())

def _land_villages():
    rng=random.Random(512689)
    U,C,R=rng.uniform,rng.choice,rng.random
    houses=defaultdict(list)
    def places(x0,y0,x1,y1):
        for u in range(math.floor(x0/30),1+math.floor(x1/30)):
            for v in range(math.floor(y0/30),1+math.floor(y1/30)):yield (u,v)
    def permitted(x,y,w,d):
        return all(abs(x-p)>w+a or abs(y-q)>d+b for k in places(x-w,y-d,x+w,y+d) for p,q,a,b in houses.get(k,()))
    def cottage(x,y,a,w,d,h):
        ca=cos(a);sa=sin(a);w*=.5;d*=.5
        sw=abs(ca)*w+abs(sa)*d+.35;sd=abs(sa)*w+abs(ca)*d+.35
        if abs(x)<470+sw and y<871+sd:return
        if not permitted(x,y,sw,sd):return
        for k in places(x-sw,y-sd,x+sw,y+sd):houses[k].append((x,y,sw,sd))
        def local(u,v,z):return x+ca*u-sa*v,y+sa*u+ca*v,z
        verts=[local((w-.68)*p,(d-.67)*q,z)for z in (-.34,h*.67)for p,q in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        M('',verts,[(i,(i+1)%4,4+(i+1)%4,4+i)for i in range(4)],
          C(['#ada084','#bcb299','#9f927c','#877963']),11)
        roofcol=C(['#4d5050','#555454','#555755','#544d46','#635d56'])
        verts=[local(p*w,q*d,h*.659)for p,q in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        verts.extend([local(p*w*.92,0,h) for p in (-1,1)])
        M('',verts,[(0,1,5,4),(5,2,3,4),(4,3,0),(5,1,2)],roofcol,7)
        if abs(x)<940 and y<945:
            M('',[local(p*w*.94,q*.21,h+.095)for p,q in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,1,2,3)],'#73695e',7)
    # Small family compounds follow their own lane directions. Leave irregular open fields.
    G('02 · 宫外坊巷 / 里巷与村舍',1)
    for side in (-1,1):
        for band in range(2):
            count=[372,157][band]
            for _ in range(count):
                if band==0:
                    x=side*U(478,1320);y=U(-440,1120)
                else:
                    x=side*U(0,1770);y=U(886,1380)
                gap=sin(x*.011)*cos(y*.012)+.55*sin(.024*y-.018*x)
                if gap>.77 and R()<.85:continue
                far=abs(x)>900 or y>1030
                a=U(-.23,.23) if far else U(-.086,.086)
                if R()<.29:a+=pi/2
                nx=rng.randrange(2,5);ny=rng.randrange(2,5)
                for i in range(nx):
                    depth=U(12.6,18.2)
                    for j in range(ny):
                        if R()<.11:continue
                        u=(i-(nx-1)*.5)*29+U(-2,2);v=(j-(ny-1)*.5)*depth+U(-1,1)
                        cottage(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),a,U(13,24.6),U(8,depth-2),U(4.8,10.2))
    def grove(x,y,h):
        r=.32*h
        if (abs(x)<462+r and y<861+r) or not permitted(x,y,r,r):return
        T((x,y,-.3),(x+.23,y,h*.71),h*.036,'#423728',1,4,h*.018)
        col=C(['#405635','#515d36','#536442','#454f36','#797440','#60693b','#586745'])
        for i in range(3 if abs(x)<834 and y<1034 else 2):
            w=U(.16,.248)*h;a=U(-pi,pi)
            _t6grove(x+cos(a)*h*.09,y+sin(a)*h*.09,h*(.71-i*.107),w,w*U(.85,1.23),U(.21,.33)*h,col,rng)
    G('02 · 宫外坊巷 / 林丛与田埂',1)
    for _ in range(764):
        if R()<.64:
            x=C([-1,1])*U(472,1385);y=U(-380,1130)
        else:
            x=U(-1410,1460);y=U(875,1310)
        a=U(0,pi);s=U(8,19)
        for i in range(rng.randrange(7,22)):
            u=rng.gauss(0,27);v=rng.gauss(0,8)
            grove(x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v,s*U(.64,1.17))
    for side in (-1,1):
        for i in range(128):
            if R()>.18:grove(side*U(464,474),-202+9*i+U(-2,2),U(8,17))
    for i in range(200):
        if R()>.28:grove(-780+8*i,U(866,881),U(8,16))

def center():
    # Discard only the old exterior scatter; the entire inner city and actor RNG survive intact.
    _land_stock_center()
    old={'02 · 皇城景深 / 绵延坊巷','02 · 北郊山麓','02 · 坊间林木'}
    g.groups[:]=[item for item in g.groups if item[0] not in old]
    _land_villages()

_land_stock_today=today
def today():
    _land_stock_today()
    # The original subpixel round veins caused intermittent dark dots in motion.
    # Replace their silhouette with fine tapered ribbons lying along the very same fan.
    for name,period,_,buckets in g.groups:
        if name!='07 · 现代 / 一叶 · 银杏':continue
        veins=[]
        for (part,smooth),(pts,tri,cols,_) in buckets.items():
            keep=[i for i,col in enumerate(cols) if col[:3]!=(255,210,98)]
            if smooth:
                starts=[tri[i][0] for i,col in enumerate(cols) if col[:3]==(255,210,98)][::8]
                for k in starts:
                    a,b=[np.mean(pts[j:j+4],axis=0) for j in (k,k+4)]
                    w=unit(np.array([a[1]-b[1],b[0]-a[0],0]))*.00047
                    a[2]+=.00027;b[2]+=.00027
                    veins.append([a-w,b-w,b+w,a+w])
            tri[:]=[tri[i] for i in keep];cols[:]=[cols[i] for i in keep]
        G('07 · 现代 / 银杏叶脉',2)
        for v in veins:M('',v,[(0,1,2,3)],'#ffd262',0)
        break
    G('07 · 现代 / 林下枝叶',2)
    rng=random.Random(50456);U,C=rng.uniform,rng.choice
    # Thin tree line behind the stone, outside the old column grid.
    for x,y in [(-33.4,339.8),(-30.7,341.9),(-40.1,342.0),(-24,341.2),(-34,350.2),(-32,352.1),(-24.5,352),(-42.6,349),(-27.4,351)]:
        a=(x,y,-.12);b=(x+U(-.32,.32),y+U(-.12,.12),U(2.,3.2))
        bark=C(['#5c5647','#615141','#4a443b'])
        T(a,b,.38,bark,0,11,.24)
        for i in range(7):
            theta=i*2*pi/7
            T((x,y,.25),(x+.9*cos(theta),y+.9*sin(theta),-.087),.13,bark,0,5,.04)
            c=(b[0]+U(1.2,2.5)*cos(theta),b[1]+U(1.3,2.8)*sin(theta),b[2]+U(.33,2.3))
            T(b,c,.151,bark,0,7,.053)
            for k in range(4):
                p=(c[0]+U(-1.25,1.25),c[1]+U(-1.45,1.45),c[2]+U(.6,2.73))
                T(c,p,.062,bark,0,5,.017)
                for l in range(5):
                    _land_solid(p[0]+U(-.85,.85),p[1]+U(-1,1),p[2]+U(-.5,.6),U(.6,1.6),U(.86,1.47),U(.69,1.73),C(['#52643a','#6a783f','#5e663d','#808342','#73853d']),13,rng)
    # Narrow twigs against the background sky. Keep a clear line above the leaf.
    for p,q in [((-38.8,330.7,1.62),(-36.58,329.45,1.43)),((-31.18,330.22,1.62),(-33.49,329.96,1.11))]:
        T(p,q,.042,'#494539',0,7,.019)
        for i in range(6):
            a=U(-pi,pi);l=U(.33,1.04);r=(q[0]+l*cos(a),q[1]+l*sin(a),q[2]+U(-.24,.32))
            T(q,r,.021,'#494539',0,6,.009)
            for j in range(7):
                b=a+U(-1.34,1.34);l=U(.17,.55)
                tip=(r[0]+l*cos(b),r[1]+l*sin(b),r[2]+U(-.18,.13))
                T(r,tip,.009,'#494539',0,5,.003)
                for k in range(8):
                    t=U(.21,1);x,y,z=[r[v]*(1-t)+tip[v]*t for v in range(3)]
                    c=b+(-1)**k*U(.62,1.57);l=U(.047,.132);u=l*cos(c);v=l*sin(c)
                    verts=[(x+u,y+v,z-.2*l)]
                    for m,n in ((0,0),(.37,.72),(.72,.51),(.88,.96),(1.18,.47),(1.94,0),(1.36,-.36),(.86,-.85),(.73,-.47),(.41,-.61)):
                        verts.append((x+m*u-n*v,y+m*v+n*u,z+l*(-.36*m+.27*n)))
                    M('',verts,[(0,i+1,1+(i+1)%10) for i in range(10)],C(['#535f2e','#747b37','#af983f','#8d8630','#69723a']),13,True)

# Replace the flat six-sided outline of the foreground deciduous trees with a
# branch line and rosettes of layered irregular clusters. Keep the shared RNG.
_thinTree=tree
def tree(x,y,size):
    if abs(x)>412 or y>810 or y<0:return _thinTree(x,y,size)
    T((x,y,0),(x,y,size*.68),size*.032,'#443a31',1,6,size*.015)
    rng=random.Random(round(x*6143)+round(417*y))
    U=rng.uniform
    for j in range(3):
        X=x+uniform(-.2,.2)*size; Y=y+uniform(-.2,.2)*size
        z=size*uniform(.53,.83);r=size*uniform(.18,.33)
        base=choice(['#40482e','#535531','#344833','#2a3a2a','#64633a'])
        for i in range(6):uniform(.72,1.2);uniform(-.44,.34)
        T((x,y,size*.28),(X,Y,z),size*.018,'#493d33',1,5,size*.006)
        for k in range(7):
            a=2*pi*k/6+U(-.31,.31); rr=r*U(.49,.81) if k!=6 else 0
            cx=X+cos(a)*rr;cy=Y+sin(a)*rr;cz=z+r*(U(-.27,.38) if k!=6 else .49)
            radius=r*U(.54,.78);colour=tint(base,U(.74,1.29))
            verts=[(cx,cy,cz-radius*.75),(cx,cy,cz+radius*.85)]
            for h in [-.41,.42]:
                for l in range(6):
                    p=pi*l/3+h*.44;R=radius*U(.73,1.08)
                    verts.append((cx+R*cos(p),cy+R*sin(p),cz+radius*(h+U(-.14,.14))))
            faces=[]
            for l in range(6):
                t=l+2;u=(l+1)%6+2
                faces.extend([(0,u,t),(1,t+6,u+6),(t,u,u+6,t+6)])
            M('',verts,faces,colour,16,True)
