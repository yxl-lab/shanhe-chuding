"""V3. Detail layers for the ancient side precinct and today's park.
All transforms are local world coordinates in metres. The two base scenes own their
placement, structure, marks of the past, camera, cast and water. Use private RNGs.
"""
_botany_base_today=today
_botany_base_center=center
def _b3mix(c,d,t):
    return tuple(max(0,min(255,round(a*(1-t)+t*b))) for a,b in zip(rgb(c),rgb(d)))

def _b3leaf(x,y,z,a,r,bend,roll,c):
    u=r*cos(a);v=r*sin(a)
    # Serrated plane leaves are attached to their petioles at (-.04,0).
    profile=((-0.04,0),(.14,-.29),(.106,-.49),(.33,-.44),(.35,-.64),(.54,-.33),(.63,-.41),(.66,-.24),(.86,-.25),(1.17,0),(.79,.17),(.82,.29),(.64,.23),(.45,.56),(.36,.44),(.31,.55),(.11,.45),(.15,.22))
    V=[(x+.42*u,y+.42*v,z+r*(.42*bend+.076))]
    for m,n in profile:
        V.append((x+m*u-n*v,y+m*v+n*u,z+r*(m*bend+n*roll-.21*n*n-.073*m**3)))
    M('',V,[(0,i+1,1+(i+1)%len(profile)) for i in range(len(profile))],c,13,True)

def _b3tree():
    # Slender secondary stem. Its roots run north of the stone's original footprint.
    G('07 · 拾景 / 树皮与板根',2)
    rng=random.Random(193867);U,C,A,R=rng.uniform,rng.choice,lambda:rng.random()*2*pi,rng.random
    x,y=-37.21,328.72
    rr=[(-.10,.398),(.065,.331),(.24,.243),(.68,.219),(1.03,.202),(1.21,.187),(1.5,.172),(2.01,.154),(2.5,.112),(3.26,.054)]
    def axis(z):
        return x+.204*z-.052*sin(z*3.8),y+.136*z-.05*cos(z*3),z
    def skin(z,a,gap=0):
        for (p,r0),(q,r1) in zip(rr,rr[1:]):
            if z<=q:break
        t=(z-p)/(q-p)
        r=(r0*(1-t)+r1*t)*(1+.062*sin(a*9+z)+.035*sin(a*17-2*z)+.035*sin(a*5+4*z))+gap
        xx,yy,_=axis(z)
        return (xx+r*cos(a),yy+r*sin(a),z)
    n=72
    V=[skin(z,2*pi*j/n) for z,_ in rr for j in range(n)]
    F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rr)-1) for i in range(n)]
    M('',V,F,'#3d352a',1,True)
    for _ in range(1180):
        a=A();z=U(.018,2.51);dz=U(.03,.172);w=U(.023,.32)
        c=C(['#594f3d','#71614c','#524338','#252319','#716853','#89826a','#907d60','#322a23','#574d39','#a28a6c'])
        if z<.3 and R()<.7:c=C(['#455333','#5d613b','#46442a'])
        outline=[(-.56,.12),(-.21,-.17),(.29,-.12),(.42,.34),(.24,.51),(.68,.74),(.19,.94),(-.35,1.01),(-.44,.65),(-.23,.42)]
        pts=[skin(z+.4*dz,a,.004)]+[skin(z+dz*k,a+w*(j+.17*k),U(-.003,.0045)) for j,k in outline]
        M('',pts,[(0,j+1,1+(j+1)%len(outline)) for j in range(len(outline))],c,0,True)
    for i in range(13):
        a=2*pi*i/13;d=U(.57,.99)
        u,v=cos(a),sin(a);base=axis(.23);bend=(x+.38*u,y+.38*v,.109)
        T(base,bend,.114,'#43382c',1,8,.105)
        T(bend,(x+u*d,y+v*d,-.048),.105,'#48402f',1,8,.036)
    G('07 · 拾景 / 枝脉与悬叶',2)
    for i in range(9):
        a=i*pi*2/9;z=U(1.6,2.74)
        p=axis(z);d=U(.78,1.6)
        r=(p[0]+d*cos(a),p[1]+d*sin(a),p[2]+U(.72,2.12))
        T(p,r,.09,'#413526',1,7,.039)
        for j in range(4):
            b=a+U(-1.3,1.3);d=U(.29,1.13)
            t=(r[0]+d*cos(b),r[1]+d*sin(b),r[2]+U(.2,1.23))
            T(r,t,.039,'#4d4028',1,6,.01)
            _land_solid(*t,U(.67,1.02),U(.7,.95),U(.59,.91),C(['#465334','#5f5a37','#3f462d']),13,rng)
    for i,(xx,yy,zz) in enumerate([(-36.1,329.22,1.35),(-36.27,329.79,1.76),(-37.44,328.92,1.36),(-37.1,328.18,1.71)]):
        p=axis(1.03+.078*i)
        r=(xx,yy,zz)
        T(p,r,.083,'#433923',1,8,.033)
        for j in range(6):
            a=U(-1.7,1.4) if i<2 else A();d=U(.24,1.26)
            tip=(xx+d*cos(a),yy+d*sin(a),zz+U(-.15,.37))
            T(r,tip,.031,'#413425',1,6,.009)
            for k in range(3):
                b=a+U(-1.55,1.55);d=U(.18,.51)
                end=(tip[0]+d*cos(b),tip[1]+d*sin(b),tip[2]+U(-.106,.06))
                T(tip,end,.009,'#483723',0,5,.0024)
                for u in range(6):
                    f=(1+u)/6
                    X,Y,Z=[a0+f*(a1-a0)for a0,a1 in zip(tip,end)]
                    c=C(['#5f712e','#453f1e','#927434','#7d812d','#9c8438','#7c7a38','#45572a','#303d24'])
                    _b3leaf(X,Y,Z,b+(-1)**u*U(.58,1.44),U(.065,.126),U(-1.2,-.38),U(-.57,.53),c)

def _b3herbs():
    G('07 · 拾景 / 麦冬 · 芒穗与三叶草',2)
    rng=random.Random(86123);U,C,R=rng.uniform,rng.choice,rng.random
    # Curved blades are backed by a central keel. Low plants leave the water and leaf clear.
    for i in range(137):
        sign=C([-1,1])
        if i<56:
            x,y=sign*U(.38,1.04),-U(.93,1.18)
            h=U(.17,.36)*(.74 if abs(x)<.56 else 1)
        elif i<102:
            x,y=sign*U(.944,1.18),U(-.85,.79)
            h=U(.18,.36)
        else:
            x,y=U(-1.21,1.23),-U(1.18,1.45)
            h=U(.21,.32)*(.63 if abs(x)<.43 else 1)
        x-=36;y+=327
        blade=C(['#485522','#516029','#54612d','#616426','#88933b','#69712b','#434727'])
        count=rng.randrange(9,16)
        for j in range(count):
            t=j/count;a=j*2.399962+U(-.21,.21)+i
            w=U(.0019,.0061);d=h*(.07+.65*t);height=h*U(.86,1.32)
            def point(f,u):
                xx=.011+d*(f*.27+.77*f*f)
                yy=w*(1-.98*f*f)*u+.16*d*sin(t*7)*f*f
                return x+cos(a)*xx-sin(a)*yy,y+sin(a)*xx+cos(a)*yy,-.02+height*f*(1.1-.868*t*f*f)+w*(1-abs(u))*f*.41
            pts=[point(f,u) for f in (0,.31,.60,.82,1) for u in (-1,0,1)]
            M('',pts,[(j,j+1,j+4,j+3)for j in range(12)if j%3<2],tint(blade,U(.72,1.34)),14,True)
        if R()<.4:
            a=U(-pi,pi);u,v=.04*cos(a),.04*sin(a)
            mid=(x+u*.5,y+v*.5,h*.74);end=(x+u,y+v,h*1.21)
            T((x,y,-.02),mid,.0008,'#687036',14,4,.00061)
            T(mid,end,.00061,'#977c43',14,4,.00035)
            for j in range(7):
                t=.51+j/13;a+=2.4
                p=tuple(q+t*(r-q) for q,r in zip(mid,end))
                q=(p[0]+.007*cos(a),p[1]+.007*sin(a),p[2]+.017)
                T(p,q,.0018,C(['#ae9553','#b79855','#baa969']),14,4,.00013)
        if i%3==0:
            k=i*3.391;x+=.013;y-=.014
            z=U(.147,.247)
            T((x-.018,y,-.02),(x,y,z),.0019,'#41612a',14,5,.0014)
            for side in range(3):
                t=k+2*pi/3*side;r=U(.031,.057);u,v=r*cos(t),r*sin(t)
                profile=[(0,0),(.36,-.32),(.71,-.46),(.95,-.33),(1,-.24),(.89,0),(1.02,.2),(.97,.31),(.72,.43),(.3,.24)]
                P=[(x+.63*u,y+.63*v,z+r*.24)]+[(x+m*u-n*v,y+m*v+n*u,z+r*(m*.25+abs(n)*.53)) for m,n in profile]
                M('',P,[(0,j+1,(j+1)%len(profile)+1)for j in range(len(profile))],C(['#6e7827','#456628','#526934','#74893c']),14,True)

def _b3moss():
    # Follow actual front-face samples in the older plinth mesh. Never displace the stone.
    V=None
    for name,_,_,bucket in g.groups:
        if '风化与侵蚀' in name:
            for vv,_,_,_ in bucket.values():
                if len(vv)==60401:V=vv;break
    if V is None:return
    G('07 · 拾景 / 立面苔斑',2)
    rng=random.Random(41623);U,C=rng.uniform,rng.choice
    for j in range(103):
        a=rng.randrange(197,387)
        b=C([4,6,9,10,13,14,15,17,18,46,47,48,50,52,54,55])
        if b>42 and 285<a<341:continue
        for _ in range(rng.randrange(6,29)):
            u=rng.gauss(a,3.2);v=max(.2,min(60.1,rng.gauss(b,1.51)))
            i=math.floor(v);k=math.floor(u)
            m,n=u-k,v-i
            ia=i*400+k%400;ib=i*400+(k+1)%400
            v0=V[ia];v1=V[ib];v2=V[ia+400];v3=V[ib+400]
            p=tuple(v0[d]*(1-max(m,n))+v1[d]*max(0,m-n)+v2[d]*max(0,n-m)+v3[d]*min(m,n) for d in (0,1,2))
            r=U(.003,.014) if b<20 else U(.0016,.0062)
            _land_solid(*p,r,r*U(.52,.98),r*U(.34,1.05),C(['#4e5931','#655e3e','#4e4f2b','#313c20','#525a2c','#616435','#384526']),16,rng)

class _B3Grove:
    """Uneven interlocked canopies. Finest foliage is reserved for the low camera."""
    def __init__(self,seed):
        rng=random.Random(seed)
        self.U,self.R,self.C=rng.uniform,rng.random,rng.choice
        self.used=0
    def crown(self,x,y,z,r,h,c):
        U=self.U
        start=U(-pi,pi)
        pts=[(x+.09*r,y,z-.96*h),(x-.15*r,y+.16*r,z+.96*h)]
        for k in [-1,1]:
            for j in range(5):
                a=start+j*2*pi/5+.22*k
                l=r*U(.65,1.09)
                pts.append((x+l*cos(a),y+l*sin(a),z+(k*.44+U(-.24,.22))*h))
        fs=[]
        for j in range(5):
            a=j+2;b=(j+1)%5+2
            fs.extend(((a,0,b),(a+5,b+5,1),(a,b,b+5,a+5)))
        M('',pts,fs,c,16,True)
        self.used+=20
        # Rounded and broken outer contour for crowns facing the south gallery.
        if (-162<x<-102 and 197<y<445) or (101<x<135 and 238<y<355):
            rng=random.Random(round(4801*x)+round(y*173)+round(z*27))
            for k in range(8):
                a=start+2*pi*k/8
                t=rng.uniform(.07,.9)
                X=x+.81*r*cos(a)*cos(t);Y=y+.81*r*sin(a)*cos(t);Z=z+h*sin(t)*.81
                l=r*rng.uniform(.25,.44)
                ps=[(X,Y,Z-l*.83),(X,Y,Z+l)]
                for j in range(7):
                    v=a+2*pi*j/7; R=l*rng.uniform(.74,1.2)
                    ps.append((X+R*cos(v),Y+R*sin(v),Z+l*rng.uniform(-.28,.27)))
                M('',ps,[q for i in range(7) for q in ((0,2+(i+1)%7,i+2),(1,i+2,2+(i+1)%7))],tint(c,rng.uniform(.8,1.24)),16,True)
    def tree(self,x,y,h,n=4,deciduous=True):
        U,R,C=self.U,self.R,self.C
        if deciduous:
            c=C(['#40482e','#454931','#505432','#3f512f','#364838','#566033','#535942','#354632','#394431','#41452f','#63612c'])
            if R()<.096:c=C(['#82632c','#856132','#71723a','#876132'])
        else:c=C(['#32412d','#334532','#2a4035','#444933','#304339','#475340','#394a35'])
        q=.71 if deciduous else .62
        r=h*U(.245,.378)*(1 if deciduous else .72)
        a=U(-.12,.12)
        T((x,y,-.075),(x+a*r,y,h*q),h*.026,'#453d2e',1,4,h*.012)
        self.used+=12
        for i in range(n):
            theta=2*pi*i/(n-1)+a*12 if n>1 else a
            R0=r*U(.48,.83) if i else 0
            w=r*U(.54,.72) if i else r*.87
            v=h*(q+(U(-.19,.10) if i else .071))
            self.crown(x+a*r+R0*cos(theta),y+R0*sin(theta),v,w,U(.15,.27)*h if i else (1.07-q)*h,tint(c,U(.76,1.25)))

def _b3modern():
    # The tree groups already exist along the central road. Alter their value by
    # individual crown and add some dark side shoots to break the regular silhouettes.
    G('07 · 拾景 / 行道树冠与巷口',2)
    grove=_B3Grove(48293)
    U,C,R=grove.U,grove.C,grove.R
    homes=[]
    for name,era,_,buckets in list(g.groups):
        if era!=2:continue
        avenue='行道树' in name
        city='城东 · 居住' in name
        if not (avenue or city or '侧巷树冠' in name or '城东天际线' in name):continue
        for (_,smooth),(vv,ff,cc,_) in buckets.items():
            if smooth:
                last=-999
                for k,(face,col) in enumerate(zip(ff,cc)):
                    if col[-1]!=13:continue
                    if k-last>=20:
                        # The first face in an egg-shaped crown starts at its lower pole.
                        last=k;v=face[0];P=vv[v];Q=vv[v+1]
                        x=P[0];y=P[1];z=(P[2]+Q[2])*.5
                        r=(Q[2]-P[2])*.5
                        color=_b3mix(col[:3],C(['#264432','#313e27','#414934','#626534','#3a4e37']),.69)
                        color=tint(color,U(.73,.96))
                        if not (2<r<9 and -85<y<716 and abs(x)<470):continue
                        if avenue and (abs(x)<95 or R()<.34) and grove.used<43100:
                            for l in range(3):
                                a=2*pi*l/3+U(-.41,.44);u=r*U(.62,.94)
                                grove.crown(x+u*cos(a),y+u*sin(a),z+r*U(-.41,.56),r*U(.41,.81),r*U(.44,.81),tint(color,U(.83,1.37)))
                    cc[k]=(*color,13)
            elif city:
                # Use the true coordinates of every base box; roofs and additions stay
                # bounded by their own buildings even in the randomly varied compounds.
                for k,(face,col) in enumerate(zip(ff,cc)):
                    if col[-1]!=12:continue
                    a,b,d=face
                    if b!=a+3 or d!=a+2 or vv[a][2]>0:continue
                    x,y,z=vv[a];w=vv[a+1][0]-x;t=vv[a+3][1]-y
                    if w<12 or t<11:continue
                    h=vv[a+4][2]
                    _tone=U(.79,1.04)
                    for ix in range(k,k+12):cc[ix]=(*tint(cc[ix][:3],_tone),12)
                    if abs(x)>500 or y<-43 or y>840:continue
                    flat=abs(vv[a+12][2]-h-.53)<.02
                    homes.append((x+w*.5,y,w,t,h,flat,col[:3]))
    G('07 · 拾景 / 城东街坊屋面与阳台',2)
    for x,y,w,d,h,flat,c in homes:
        if flat:
            cap=C(['#8d8476','#aba495','#a1947d','#706d67'])
            if R()<.8:
                # North and south parapet and ventilation boxes on the margin.
                for v in (.17,d-.17):block(x,y+v,h+.51,w,.23,.57,cap,0)
                if w>23:
                    for i in range(1+int(R()*4)):
                        p=x+U(-.35,.35)*w
                        block(p,y+.86,h+.52,U(.67,1.45),1.25,U(.58,1.16),C(['#786e5f','#545554','#d1c8ae','#88887d']),0)
        elif w>21:
            shade=C(['#52443a','#575552','#47433e','#8e6852'])
            for offset in (.16,.43,.69):
                p=x+w*(offset-.41)
                block(p,y+d*.5,h+min(3.8,.18*d)-.31,.89,.9,U(.63,1.08),shade,0)
        if abs(x)<338 and y<648 and w>24:
            # Long vertical stair enclosures and a few thin sun hoods on the south facade.
            panels=C([1,2,2,3])
            for i in range(panels):
                u=x+(.5*(1-panels)+i)*min(.38*w,11)
                if R()<.75:
                    block(u,y-.29,.035,2.11,.62,h-.12,tint(c,U(.67,.86)),12)
                    block(u,y-.41,h-.31,2.48,.87,.39,'#ac9e88',0)
                for k in range(2,int(h/3.11)+1,2 if h<30 else 4):
                    block(u-1.9,y-.48,3.11*k-.37,3.31,.96,.26,C(['#968d7e','#a9a391','#ac9785','#8c837b']),0)
    G('07 · 拾景 / 院边树带与疏林',2)
    for side in (-1,1):
        for j in range(7):
            x=side*(77+128*j+64)
            for k in range(-2,5):
                y=218+132*k+66
                for _ in range(19):
                    if grove.used>97000:break
                    xx=x+U(-47,47);yy=y+C([-1,1])*U(46,50)
                    if abs(yy-218)<29:continue
                    grove.tree(xx,yy,U(7,17),3,deciduous=R()<.78)
    G('07 · 拾景 / 园径疏植',2)
    for side in (-1,1):
        # Open gaps where the stone street edges and foundation traces run.
        for yc in (12,67,97,179,264,283,391,504,541,647,688):
            if yc in (67,179) and side<0:continue
            for _ in range(C([3,4,5,7])):
                xx=side*U(20,41)
                yy=yc+U(-5,6)
                if yc==12:xx=side*U(43,45)
                if yc==391 and abs(xx)<29:continue
                grove.tree(xx,yy,U(6.7,14.9),6,deciduous=R()<.87)
        for xc,yc in [(26,79),(33,112),(32,277),(28,513),(26,533),(32,612)]:
            c=C(['#617139','#586932','#536238','#687344'])
            for i in range(9):
                grove.crown(side*(xc+i*.48),yc+U(-.34,.34),.55,U(.61,.97),U(.57,.93),tint(c,U(.72,1.14)))

# Modern detail is executed once the original park, canopy and plinth coexist.
def today():
    _botany_base_today()
    _b3tree()
    _b3herbs()
    _b3moss()
    _b3modern()

# Only the existing secondary footprints receive a threshold and pierced screens.
# No trees or planting are introduced in front of the main halls, by the water,
# on the processional road, in the gate throats, or on the stairs.
_botany_hut=hut
def hut(x,y,w,d,z,h,c,level=0):
    _botany_hut(x,y,w,d,z,h,c,level)
    if abs(x)>405 or y>786 or y<42:return
    block(x,y,z-.01,w+.44,d+.44,.41,'#877965',2)
    block(x,y,z+.41,w+.62,d+.62,.18,'#b3a58a',2)
    # Main facade either faces south or overlooks the existing inset court.
    long=w>=d
    L=max(w,d); D=min(w,d); N=max(3,2*round(L/10)+1)
    normal=(-1 if x>0 else 1) if not long else -1
    H=h*.69
    def timber(u,v,a,b,l,height,color,kind=1):
        if long:block(x+u,y+normal*(v+D*.5),z+a,b,l,height,color,kind)
        else:block(x+normal*(v+D*.5),y+u,z+a,l,b,height,color,kind)
    timber(0,-.18,.57,L-.62,.35,H-.68,'#592e22')
    timber(0,-.02,H-.52,L-.55,.38,.45,'#40322a')
    timber(0,.35,.08,3.64,.69,.28,'#bcb29a',2)
    step=(L-1.24)/N
    for i in range(N+1):
        u=(i-N*.5)*step
        timber(u,.06,.56,.31,.36,H-.57,'#81362a')
        if i==N:continue
        a=1.59 if i!=N//2 else .65
        timber(u+.5*step,.036,a,step-.66,.14,H-a-.84,'#332b25')
        timber(u+.5*step,.122,a,.164,.086,H-a-.84,'#73402d')

def _b3court():
    grove=_B3Grove(528433)
    U,C,R=grove.U,grove.C,grove.R
    def plotgarden(x,y,w,d,z,n,lo=6.5,hi=14.0,evergreen=.35):
        # Individual tree pits and low, broken herb edges outside the axial courts.
        c=C(['#63633d','#51562b','#635e3b','#505334','#565933'])
        block(x,y,z-.03,w,d,.068,c,9)
        if n>=6:
            if w>d:
                block(x,y-d*.5,z+.03,w,.29,.137,'#908070',2)
                block(x,y+d*.5,z+.03,w,.29,.137,'#948370',2)
            else:
                block(x-w*.5,y,z+.03,.3,d,.128,'#8a7969',2)
                block(x+w*.5,y,z+.03,.3,d,.128,'#85796a',2)
        for j in range(n):
            if grove.used>=121000:return
            t=(j+U(.16,.84))/n-.5
            u,v=(t,U(-.35,.35)) if w>d else (U(-.35,.35),t)
            X=x+u*w;Y=y+v*d
            grove.tree(X,Y,U(lo,hi),5 if abs(x)<211 else 4,deciduous=R()>evergreen)
            if R()<.52:
                grove.crown(X+U(-1.1,1.1),Y+U(-1.1,1.1),1.06,U(1.24,2.21),U(.92,1.82),tint(c,U(.63,.93)))
    for s in (-1,1):
        G('02 · 拾景 / '+('东' if s==1 else '西')+'庑外侧',1)
        # Behind the screen walls, a richly layered silhouette along the gallery.
        for Y,D in [(74,41),(126,26),(183,37),(244,37),(299,44),(361,61),(421,41),(486,52)]:
            plotgarden(126*s,Y,7,D,.017,max(4,round(D/6.4)),10,18,.37)
        # Inset areas between the private rooms outside the three halls.
        for j in range(4):
            y=192+j*85
            for dy in (-29,29):
                plotgarden(165*s,y+dy,42,5,.104,C([3,4,6]),5,10,.54)
            plotgarden(187*s,y,4.4,35,.104,3,6,10,.53)
        # Supplemental beds around existing side precincts, all clear of drains.
        for y in [58,93,136]:
            for j in range(4):
                plotgarden(s*(162+55*j),y,U(33,46),U(5.1,7.8),.018,C([3,4,6]),7,14.8)
        for X in (223,317):
            for y,d in [(211,43),(288,57),(345,19)]:
                plotgarden(s*X,y,8,d,.104,round(d/6.7),8.6,15.8)
        for y in [375,428,472]:
            for x in (232,281,328):
                plotgarden(x*s,y,U(26,36),7,.018,4,7,14.4)
        # Land behind the study and beyond the great terrace remains visible between trees.
        for x in ((139,158) if s<0 else (139,161,182)):
            for y in (516,553,588):
                plotgarden(x*s,y,11,24,.012,4,8,17,.31)
        for x in (202,243,282,325):
            for y in (625,770):
                plotgarden(x*s,y,29,14,.016,5,9,17,.63)
        for y in (197,271,346,395,472,551,643,725):
            plotgarden((391 if s>0 else -354),y,10,59,.022,7,7,13.7,.35)
        G('02 · 拾景 / '+('东' if s==1 else '西')+'内廷夹道',1)
        # The ground north of the rear hall is broken by staggered side gardens.
        for x in (90,108):
            for y in (522,566):
                plotgarden(x*s,y,9,24,.016,4,9.3,16.7,.4)
        for y in (594,657,696,732):
            plotgarden(40*s,y,7,29,.102,4,7,14.3,.64)
        plotgarden(156*s,753,37,8,.016,5,8,15,.46)
        for x in (83,150,210):
            plotgarden(x*s,788,42,7,.018,6,9,15.4,.7)
    G('02 · 拾景 / 宫外远树',1)
    for s in (-1,1):
        for j in range(59):
            # Keep existing water, open gates, threshold and main road free.
            x=s*U(129,390);y=U(-82,-18)
            if x*s>380:continue
            grove.tree(x,y,U(7,16),3,deciduous=R()<.42)
    for i in range(118):
        x=U(-481,478);y=U(860,866)
        grove.tree(x,y,U(8.5,15.7),3,deciduous=R()<.55)

def center():
    _botany_base_center()
    _b3court()
