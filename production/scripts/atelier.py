"""Third pass, executed after land.py. Close stonework and woodwork.
All coordinates in metres. Keep the original bridge and actor datum unchanged.
"""
_Abridge,_Agate,_Ahall=bridges,wumen,hall
_Abrick='#6f665c';_Ashade='#685e50';_Alight='#baad98';_Astone='#9e9482'
_Astonepalette=['#a59b8b','#a89d8b','#aea38e','#ac9f88','#b4a591','#b3a891','#9b917d','#aa9f8e']
_Apatina=['#918774','#918371','#948871','#837862','#88816c','#918674','#837969']
_Abronze='#926737';_Arusset='#773021';_Aoxide='#362216';_Aleaf='#486560'
_Aclosed=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
_Abelt=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]

# Turned moulding with a profiled shoulder. Repeated rings use shared vertices.
def _Aturn(x,y,z,profile,c,k=2,n=16,flutes=0):
    vs=[];fs=[]
    for j,(h,r) in enumerate(profile):
        for i in range(n):
            a=2*pi*i/n;R=r*(1+.055*cos(flutes*a) if flutes else 1)
            vs.append((x+R*cos(a),y+R*sin(a),z+h))
            if j:
                u=j*n+i;v=j*n+(i+1)%n;fs.append((u-n,v-n,v,u))
    M('',vs,fs,c,k,True)
    M('',vs[:n]+vs[-n:],[tuple(reversed(range(n))),tuple(range(n,2*n))],c,k)

def _Astonebox(x,y,z,w,d,h,c,lip=.018,k=2):
    bs=min(lip,.35*h,.22*w,.22*d)
    vs=[(x+(w*.5-e)*sx,y+(d*.5-e)*sy,z+t) for e,t in ((0,0),(0,h-bs),(bs,h)) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))]
    M('',vs,[(3,2,1,0),*_Abelt,*[tuple(a+4 for a in f)for f in _Abelt],(8,9,10,11)],c,k)

def _Acap(x,y,z,delta,near=True):
    # Recessed shaft. A bowl of overlapping, raised petals grows out from the drum.
    a=delta
    def b(h,w,d,c):_Astonebox(x,y,z+h*a,w*a,w*a,d*a,c)
    b(.00,.45,.148,_Astone);b(.126,.394,.093,_Alight)
    b(.174,.314,.675,'#b1a691');b(.759,.363,.083,_Astone)
    b(.842,.395,.075,_Alight)
    p=[(.91,.127),(.938,.155),(.98,.127),(1.013,.112),(1.049,.144),(1.064,.153)]
    _Aturn(x,y,z,[(h*a,r*a) for h,r in p],_Astone,n=14)
    p=[(1.05,.128),(1.105,.172),(1.16,.179),(1.222,.151),(1.276,.094),(1.319,.054),(1.342,.012)]
    _Aturn(x,y,z,[(h*a,r*a) for h,r in p],_Alight,n=(24 if near else 12),flutes=8)
    for j in range(8):
        t=pi*j/4
        vs=[(x+r*a*cos(t+u),y+r*a*sin(t+u),z+a*h)for u,r,h in ((0,.137,1.046),(-.396,.196,1.149),(-.198,.177,1.23),(0,.129,1.283),(.198,.177,1.23),(.396,.196,1.149),(0,.208,1.153))]
        M('',vs,[(k,(k+1)%6,6)for k in range(6)],'#b6aa93' if j%2 else '#aa9e87',2,True)
    if near:
        for side in (-1,1):
            f=_Facade(x,y,z,(side,0),a)
            f.panel(0,.158,.493,.235,.486,_Astone,2)
            f.panel(0,.162,.493,.196,.453,_Alight,2)
            for sign in (-1,1):
                f.boss(0,.169,.493+.104*sign,.054,.084,'#a29885',8,2)
            f.boss(0,.168,.493,.078,.062,_Astone,8,2)

def _Arail(x,ya,yb,za,zb,side,near):
    # Inset stone panels, stepped string course, and a shallow opening below the handrail.
    length=yb-ya
    def pt(v,w,h):return (x+side*w,ya+length*v,za+(zb-za)*v+h)
    def plank(v0,v1,h,H,d,c):
        M('',[pt(v,p*d,q)for q in(h,H)for v,p in ((v0,-1),(v1,-1),(v1,1),(v0,1))],_Aclosed,c,2)
    plank(.092,.908,.018,.16,.147,_Astone)
    plank(.097,.903,.16,.216,.125,_Alight)
    plank(.098,.902,.216,.482,.079,'#9e927f')
    plank(.096,.904,.486,.537,.114,_Alight)
    plank(.095,.905,.69,.74,.127,_Astone)
    T(pt(.096,0,.736),pt(.904,0,.736),.124,'#b7a993',2,12)
    for v in [.228,.5,.772]:
        p=pt(v,0,.524)
        _Aturn(*p,[(.0,.115),(.042,.106),(.082,.078),(.124,.083),(.187,.127)],'#b1a38a',n=8)
    for f in (1,-1):
        if not near and f<0:continue
        for q,r,c in ((.125,.085,_Apatina[3]),(.137,.093,_Alight)):
            M('',[pt(v,r*f,h)for v,h in ((q,.332),(q+.052,.248),(1-q-.052,.248),(1-q,.332),(1-q-.052,.45),(q+.052,.45))],[(0,1,2,3,4,5)],c,2)
        if near:
            for v in [.267,.5,.733]:
                M('',[pt(v+.086*cos(2*pi*j/12),.094*f,.35+.088*sin(2*pi*j/12))for j in range(12)]+[pt(v,.136*f,.35)],[(j,(j+1)%12,12)for j in range(12)],'#a39780',2,True)
            for v in [-1,1]:
                for o in [-1,1]:
                    M('',[pt(.5+v*u,.117*f,.35+o*h)for u,h in [(.03,.032),(.067,.071),(.151,.051),(.212,.008),(.127,.031),(.067,.027)]],[(0,1,5),(1,2,4,5),(2,3,4)],'#b2a388',2)

def _Aarch(cx,w,near,rng):
    import bridge7 as sculpt
    G('04 · 五龙桥 / '+str(cx)+' 法券、地栿与望柱',1)
    top=lambda y:.09+.81*max(0,1-y*y*.01)
    # A continuous dark backing closes real joints. Segment a single elliptical intrados
    # by equal chord distance for the stone courses, instead of equal angular steps.
    theta=np.linspace(0,pi,2049)
    dist=np.r_[0,np.cumsum(np.hypot(np.diff(8.5*np.cos(theta)),np.diff(2.12*np.sin(theta))))]
    n=41;angles=np.interp(np.linspace(0,dist[-1],n+1),dist,theta)
    def at(x,a,h=0):return (cx+x,39+(8.5+h)*cos(a),-2.06+(2.12+h)*sin(a))
    def xy(a):return 8.5*cos(a)
    def course(a,b,x,X,inner,outer,c):
        M('',[at(u,t,h)for u in(x,X) for t,h in ((a,inner),(b,inner),(b,outer),(a,outer))],_Aclosed,c,2)
    for i in range(n):
        A=angles[i];B=angles[i+1]
        a=A+.012*(B-A);b=B-.012*(B-A)
        U=w/2
        course(A,B,-U,U,.032,.13,_Ashade)
        # Stagger joints from one arch stone to the next through the barrel.
        m=6 if w<8 else 9
        cuts=[-U]+[(j+.5*(i%2))*w/m-U for j in range(m) if 0<j+.5*(i%2)<m]+[U]
        for u,v in zip(cuts,cuts[1:]):
            course(a,b,u+.006,v-.006,rng.uniform(-.024,-.01),.18,rng.choice(_Apatina))
        for sign in (-1,1):
            x=sign*U
            # Keystone projects from both faces, with a second reveal.
            proj=rng.uniform(.114,.137)+(.049 if i==n//2 else 0)
            hero=(cx==28 and sign==1)
            sculpt.archstone(M,at,x,sign,a,b,-.045,.362,proj,rng.choice(_Astonepalette),hero)
            if i==n//2 and hero:
                sculpt.keystone(M,cx+x,sign)
            course(A,B,x-.073*sign,x+.059*sign,.31,.413,'#746650')
            course(a,b,x-.018*sign,x+.15*sign,.393,.458,'#b7a68c')
            vs=[at(x,t,.10) for t in(A,B)]+[(cx+x,39+xy(t),top(xy(t))-.095)for t in(B,A)]
            M('',vs,[(0,1,2,3)],'#92856f',2)
    # Stepped rubble abutments and weathering toward the waterline.
    for side in (-1,1):
        _Astonebox(cx,39+side*9.25,-2.39,w,1.5,2.29,'#797262')
    for sign in (-1,1):
        x=cx+sign*w*.5
        for j in range(-18,18):
            v=j*10/18;V=(j+1)*10/18
            for e,H,h,o,c in [(0,-.227,-.108,.046,'#928572'),(.011,-.14,-.049,.112,rng.choice(_Astonepalette)),(.01,-.053,.017,.136,'#ac9c86')]:
                M('',[(x+q*sign,39+y,top(y)+t)for q in(-.211,o) for y,t in ((v+e,H),(V-e,H),(V-e,h),(v+e,h))],_Aclosed,c,2)
        # Pier buttresses within the original abutment line, foundations under water.
        for e in (-1,1):
            for j in range(7):
                z=-2.36+.333*j
                _Astonebox(x+.029*sign,39+e*9.08,z,.398,1.42,.321,rng.choice(_Apatina if j<4 else _Astonepalette))
        x-=.159*sign
        hero=cx==28 and sign==1
        G('04 · 五龙桥 / '+str(cx)+ (' 东外缘' if sign==1 else ' 西外缘')+' · 莲瓣望柱与卷草栏板',1)
        for j in range(-6,7):
            y=j*10/6;z=top(y)
            sculpt.finial(M,_Aturn,_Astonebox,x,39+y,z,1.045 if abs(j)==6 else 1,sign,hero)
            if j<6:
                v=(j+1)*10/6
                sculpt.rail(M,T,_Aturn,x,39+y,39+v,z,top(v),sign,hero)
            else:continue
        for e in (-1,1):
            _Astonebox(x,39+e*10.34,.005,.459,.715,.216,_Astone)
            _Aturn(x,39+e*10.506,.221,[(0,.17),(.124,.156),(.231,.13),(.317,.058),(.33,.018)],_Alight,n=12,flutes=5)
    G('04 · 五龙桥 / '+str(cx)+' 逐块桥面石',1)
    # Separate stone flags follow the longitudinal camber; purposefully dark recesses.
    for j in range(-20,20):
        a=j*.5;b=a+.5
        M('',[(cx+q,39+v,top(v)-.026)for q,v in ((-w*.5,a),(w*.5,a),(w*.5,b),(-w*.5,b))],[(0,1,2,3)],'#5b5144',2)
        n=round(w/.986);step=w/n
        for i in range(n):
            u=-w/2+step*i;v=u+step
            h=rng.uniform(.002,.011)
            M('',[(cx+p,39+t,top(t)+z)for z in(-.084,h) for p,t in ((u+.005,a+.006),(v-.005,a+.006),(v-.005,b-.006),(u+.005,b-.006))],_Aclosed,rng.choice(_Astonepalette),2)

def bridges(modern=False):
    if modern:return _Abridge(True)
    # Keep exactly the stock random sequence, without adding its old arch or rails.
    index=len(g.groups)
    _Abridge(False)
    del g.groups[index:]
    rng=random.Random(138982)
    for i in [-2,-1,0,1,2]:_Aarch(i*14,9 if not i else 6,i>=0,rng)
    G('04 · 五桥 / 驳岸、压顶与拦水石',1)
    for s in (-1,1):
        block(0,39+s*9.03,-2.75,199,1,2.81,'#695f52',4)
        for j in range(-46,46):
            x=1.68*j+.84
            for m in range(6):
                _Astonebox(x+(.84 if m%2 else 0),39+s*8.541,-2.28+.366*m,1.665,.18,.352,rng.choice(_Apatina if m<4 else _Astonepalette),.015)
            _Astonebox(x,39+s*8.564,-.116,1.661,.46,.207,'#a5977e')
        for i in (-1,1):rails((i*31.5,39+s*9.41),(i*105,39+s*9.41),.08)
        for x1,x2 in ((-25,-17),(-11,-4.5),(4.5,11),(17,25)):
            for j in range(5):
                x=x1+(x2-x1)*(j+.5)/5
                _Astonebox(x,39+s*8.8,.006,(x2-x1)/5-.011,.764,.113,'#a4977f')

# Real joints between the shot-side paving flags. The slight edge crown catches
# the dawn before the rough faces; course widths use the local processional lane.
def _Aflags(x0,x1,y0,y1,z,w,d,seed,shade=1):
    rng=random.Random(seed)
    nx=round((x1-x0)/w);w=(x1-x0)/nx
    ny=round((y1-y0)/d);d=(y1-y0)/ny
    colors=['#978e7e','#8b8579','#817a6f','#9f9584','#9a9081','#918a79','#9a907c'] if shade==1 else _Astonepalette
    for j in range(ny):
        cuts=([x0+(i+.5)*w for i in range(nx)] if j%2 else [x0+i*w for i in range(1,nx)])
        cuts=[x0]+cuts+[x1];v=y0+d*j
        for a,b in zip(cuts,cuts[1:]):
            Z=z+rng.uniform(.0065,.011)
            margin=rng.uniform(.003,.0053)
            h=rng.uniform(.004,.007)
            vs=[(u,e,zs) for e0,zs in ((margin,z-.008),(margin+.007,Z))for u,e in ((a+e0,v+e0),(b-e0,v+e0),(b-e0,v+d-e0),(a+e0,v+d-e0))]
            # Worn corners differ in plan by up to 2.2 millimetres. Do not advance the placement RNG.
            wear=random.Random(seed*10000+round(a*80)+j*541)
            vs=[(u+wear.uniform(-.0022,.0022),e+wear.uniform(-.0022,.0022),v0+wear.uniform(-.00065,.00065)) for u,e,v0 in vs]
            M('',vs,[*_Abelt,(4,5,6,7)],rng.choice(colors),6)

def _Aloop(f,x,h,d,r,rad,n=18,k=3,c=_Abronze):
    # Bronze ring in a plane parallel to the door, darkened on the inner return.
    vs=[];fs=[];s=7
    for j in range(n):
        a=j*2*pi/n
        for i in range(s):
            b=i*2*pi/s
            vs.append(f.pos(x+(r+rad*cos(b))*cos(a),d+rad*sin(b),h+(r+rad*cos(b))*sin(a)))
            fs.append((j*s+i,j*s+(i+1)%s,((j+1)%n)*s+(i+1)%s,((j+1)%n)*s+i))
    M('',vs,fs,c,k,True)

def _Aleafdoor(f):
    for i in range(9):
        # Recess seats and crown bosses in the same grid as the actual gate studs.
        for j in range(8):
            u=-2.11+.60*j;h=.36+.55*i
            T(f.pos(u,.179,h),f.pos(u,.203,h),.118,'#4d2b1f',1,10,.108)
            T(f.pos(u,.197,h),f.pos(u,.221,h),.104,'#8e6133',3,10,.092)
            T(f.pos(u,.251,h),f.pos(u,.289,h),.062,'#bc8f51',3,10,.027)
    for j in range(-4,5):
        u=j*.599-.011
        f.box(u,.179,.142,.033,.018,4.918,_Aoxide)
    for sign in (-1,1):
        f.box(sign*2.433,.164,.114,.134,.124,4.947,_Aoxide)
        f.box(sign*2.427,.233,.116,.097,.027,4.943,_Abronze,3)
        for h in (.365,2.024,4.756):
            f.panel(sign*2.175,.218,h,.524,.13,_Abronze,3)
            T(f.pos(sign*2.351,.223,h),f.pos(sign*2.351,.276,h),.052,'#a57843',3,8,.037)
        for h in (.201,4.99):
            for s in (-1,1):
                f.panel(sign*1.889,.199,h,.833,.096,_Abronze,3)
                f.boss(sign*(1.672+.156*s),.226,h,.042,.042,'#906238',8,3)
    for h in (.052,.123,5.056,5.12):
        f.box(0,.212,h,4.91,.073,.038,_Abronze if h<.2 else _Aoxide,3 if h<.2 else 1)
    # Relief, backplate, rivet and cast hanging ring between stud rows.
    u=-1.806;z=1.779
    f.boss(u,.188,z,.219,.225,'#482a1c',12,1)
    f.boss(u,.24,z,.181,.182,'#85683c',12,3)
    for j in range(8):
        a=j*pi*.25
        f.boss(u+.122*cos(a),.284,z+.131*sin(a),.061,.051,'#a07443',7,3)
    f.boss(u,.314,z,.098,.095,'#594329',10,3)
    T(f.pos(u,.308,z),f.pos(u,.429,z),.054,'#a9753f',3,10,.067)
    _Aloop(f,u,z-.142,.376,.149,.025,20,3,'#b08346')

def wumen(modern=False):
    _Agate(modern)
    if modern:return
    G('03 · 午门 / 甬道铺石与行路界栏',1)
    _Aflags(45.5,50.5,-53,19,.043,1.02,.664,1102)
    # A worn shoulder under the lean-to. The paving to the left remains a common forecourt.
    _Aflags(50.505,52.19,-53,-21.12,.026,.845,.664,8110)
    _Aflags(9.,28.,27.008,28.68,.026,.844,.56,8111)
    block(16,8.5,0,2,25,.043,_Ashade,6)
    block(18.5,24,0,19,6,.052,_Ashade,6)
    _Aflags(11,17,-4,21,.043,1.12,.67,1103)
    _Aflags(9,28,21,27,.052,1.06,.67,1105)
    for sign in (-1,1):
        # Keep thresholds and the guard positions clear. Terminate before the gate reveal.
        x=45.16*sign
        for j in range(10):
            y=-45.86+2.34*j
            import bridge7
            bridge7.finial(M,_Aturn,_Astonebox,x,y,.014,1.,sign,sign>0)
            if j<9:bridge7.rail(M,T,_Aturn,x,y,y+2.34,.014,.014,sign,sign>0)
        for m in range(16):
            y=-46.12+1.42*m
            _Astonebox(x,y,.0,.532,1.407,.069,'#817763')
        for m in range(14):
            v=-45.8+m*1.74
            for k in range(3):
                _Astonebox(sign*52.404,v,.321*k,.254,1.725,.315,_Astonepalette[(k+2*m)%8])
            _Astonebox(sign*52.351,v,.936,.357,1.731,.115,_Alight)
    G('03 · 午门 / 门枕、门钉与铺首衔环',1)
    for x,w in [(48,6),(15,7)]:
        D=21 if x==48 else 14;r=w*.5
        side=-1 if x==48 else 1;Y=side*D
        for e in (-1,1):
            X=x+e*(r-.19)
            f=_Facade(X,Y*.69,0,(-e,0))
            _Aleafdoor(f)
            _Astonebox(X-.079*e,Y*.69-.056,.007,.525,5.165,.152,'#908878')
            for j in (-1,1):
                X0=x+e*(r-.102)
                y0=Y*.69+j*2.489
                _Astonebox(X0,y0,0,.713,.757,.161,'#827665')
                _Astonebox(X0,y0,.162,.548,.633,.146,'#ab9d87')
                T((X0,y0,.285),(X0,y0,5.159),.135,'#54291d',1,16)
                for h0 in (.304,.508,4.871,5.091):
                    _Aturn(X0,y0,h0,[(.0,.176),(.051,.181),(.097,.165)],'#876134',3,14)
            # New toe courses and an impost at the spring of the vault.
            for j in range(12):
                H=j*.33
                u=x+e*(r-.032)
                _Astonebox(u,Y+side*.021,H+.268,.168,.427,.316,_Astonepalette[(j+e)%8])
            for j in range(12):
                a=Y-side*(j+.5)*1.51
                _Astonebox(x+e*(r-.055),a,.051,.173,1.496,.324,'#847763')
                _Astonebox(x+e*(r-.029),a,4.098,.148,1.497,.145,'#8c7c6a')
        # Each inner band is radial to the crown. A stone belt under each joint
        # gives the long tunnel depth even when held in silhouette.
        for d in (.013,1.62,6.25,10.82,15.4,20.):
            if d>D+3:continue
            y0=Y-side*d
            for j in range(33):
                A=pi*j/33;B=pi*(j+.982)/33;R=r-(.097 if d<.03 else .077)
                pts=[(x+radius*cos(a),y0+side*v,4.25+radius*sin(a))for v in(-.269,.165)for a,radius in ((A,R),(B,R),(B,r+.024),(A,r+.024))]
                M('',pts,_Aclosed,(_Astonepalette if d<.03 else _Apatina)[(3*j+2)%(8 if d<.03 else 7)],2)
    G('03 · 午门 / 外券壁脚与排水',1)
    for cx,Y,W in ((0,-14,8),(15,-14,7),(48,-21,6),(-15,-14,7),(-48,-21,6)):
        for side in (-1,1):
            L=(5.68 if abs(cx)==15 and side*cx<0 else 12.71 if abs(cx)==15 else 3.33 if not cx else 3.81 if side*cx<0 else .83)
            n=math.ceil(L/1.3)
            for j in range(n):
                p=cx+side*(W/2+.55+L*(j+.5)/n)
                for m,(z,d,h,c) in enumerate([(0,.38,.11,'#786e5f'),(.11,.312,.266,'#948775'),(.391,.214,.36,'#a69583'),(.754,.252,.105,'#a79a82')]):
                    _Astonebox(p,Y-.028,z,L/n-.014,d,h,c)

_Acanopy=canopy
_Apaint=_paint
_Abracket=bracket
def _paint(f,mid,w,detail):
    _Apaint(f,mid,w,detail)
    if not detail:return
    # Long, tapering painted tendrils instead of uniform stamped bars.
    for s in (-1,1):
        for h in (-1,1):
            pts=[]
            for j in range(18):
                t=j/17
                u=mid+s*w*(.011+.218*t)
                height=9.39+h*(.128-.105*t*t+.033*sin(t*3.5*pi))
                thick=.009+.02*sin(t*pi)
                pts.extend([f.pos(u,.546,height-thick),f.pos(u,.546,height+thick)])
            M('',pts,[(j*2,j*2+1,j*2+3,j*2+2)for j in range(17)],'#ac9768',1)
    for i in range(7):
        u=mid+(i-3)*w*.114
        f.panel(u,.498,9.694,w*.084,.052,'#8f7045')
    for sign in (-1,1):
        u=mid+sign*(w*.5-.42)
        for h in [9.053,9.127,9.721]:
            f.box(u,.513,h,.297,.036,.04,'#9a7348')

def bracket(x,y,z,s,d,a,intense):
    _Abracket(x,y,z,s,d,a,intense)
    if not _cCurrent or _cCurrent[0]!='奉天殿':return
    if d[1]>=0 and d[0]<=0:return
    _,cx,cy,cz,w,dep,H,k=_cCurrent
    top=z>cz+11*k
    F=_Facade(x,y,z,d,k)
    v=.90 if top else 1.46
    # Concave-ended timber tenons, with a visible dark end grain below each head.
    for i in range(3):
        depth=v*(.10+.415*i)+.335;h=.28+.485*i
        seq=[(-.21,-.17),(-.122,-.173),(-.08,-.155),(-.046,-.12),(-.029,-.086),(-.021,-.049),(.0,-.04),(.056,-.013),(.086,.01),(.089,.061),(-.21,.061)]
        vs=[F.pos(side*.152,depth+t,h+H0)for side in(-1,1)for t,H0 in seq]
        n=len(seq);fs=[(j,(j+1)%n,n+(j+1)%n,j+n)for j in range(n)]
        fs.extend([(n+j,n+j+1,2*n-1) for j in range(n-2)])
        fs.extend([(j+1,j,n-1) for j in range(n-2)])
        M('',vs,fs,'#563528' if i==1 else '#3e5b57',1)
        F.box(0,depth+.093,h+.016,.291,.023,.041,'#987950')
        F.box(0,depth+.104,h+.025,.193,.011,.024,'#643422')
        for side in [-1,1]:
            span=(.68+.32*i)*(.86 if a<k*.94 else 1)
            pos=side*(span-.14)
            F.box(pos,depth-.332,h+.286,.421,.433,.056,'#582d24')
            F.box(pos,depth-.343,h+.332,.427,.422,.034,_Aleaf)
            F.panel(pos,depth-.101,h+.368,.224,.038,'#a3824b')
    if not top:
        for e in [-1,1]:
            T(F.pos(e*.22,.245,.426),F.pos(e*.22,1.592,1.368),.087,'#5c3323',1,6)
            T(F.pos(e*.218,1.51,1.33),F.pos(e*.218,1.722,1.436),.117,'#785138',1,6,.091)
        F.box(0,.0,-.106,1.15,.87,.092,_Aoxide)
        F.box(0,.0,-.053,1.13,.86,.074,_Aleaf)

def canopy(x,y,z,w,d,h,col,quality,skirt=False):
    if col==roof and quality>=1:col='#a47034'
    _Acanopy(x,y,z,w,d,h,col,quality,skirt)
    if not _cCurrent:return
    name=_cCurrent[0]
    if name not in ('奉天殿','奉天门','东角门','午门正楼'):return
    a=w/2;b=d/2;rise=min(min(w,d)*.048,h*.46)
    main=name=='奉天殿'
    # Turned end tiles and slightly convex triangular drip aprons beneath the lip.
    for axis in (0,1):
        if axis and not main:continue
        side=1 if axis else -1
        q=(a,b)[axis];s=(b,a)[axis]
        num=round(2*q/.32)
        f=_Facade(x,y,z,(axis*side,(1-axis)*side))
        for j in range(num):
            p=(2*j+1)*q/num-q
            if main:p=(math.floor(-q/.32+.50)+j+.50)*.32
            Z=rise*abs(p/q)**max(3,q*.42)
            if main:
                # A ring and a raised centre rosette on the visible eave.
                rr=.086
                vs=[f.pos(p+r*cos(v*pi/6),s+.183+o,Z+r*sin(v*pi/6))for r,o in ((rr+.016,-.012),(rr,.004),(rr-.016,-.009)) for v in range(12)]
                M('',vs,[(l+i,l+(i+1)%12,l+(i+1)%12+12,l+i+12)for l in [0,12]for i in range(12)],'#bc873e',1,True)
                f.boss(p,s+.227,Z,.034,.038,'#825323',6)
            if j==num-1:continue
            u=p+.16
            Z=rise*abs(u/q)**max(3,q*.42)
            pts=[(-.142,-.017),(-.126,-.086),(-.096,-.134),(0,-.207),(.096,-.134),(.126,-.086),(.142,-.017)]
            vs=[f.pos(u+du,s+.088,Z+dh)for du,dh in pts]+[f.pos(u,s+.133,Z-.085)]
            M('',vs,[(i,i+1,7)for i in range(6)]+[(6,0,7)],'#af7432',1,True)
            if main:f.boss(u,s+.135,Z-.091,.052,.055,'#875827',6)
    if skirt:return
    # Moulded tile ridge, alternating shallow relief on both faces.
    L=max(0,a-b)
    if L<1:return
    ht=min(.84,min(w,d)*.025)
    for s in (-1,1):
        f=_Facade(x,y,z+h,(0,s))
        n=max(3,round(L*2/.73))
        for i in range(n):
            u=L*(2*i+1)/n-L
            f.panel(u,ht*.515,ht*.215,L*1.86/n,.44*ht,'#8e5d2d')
            f.panel(u,ht*.537,ht*.215,L*1.46/n,.367*ht,'#b07a35')
            f.boss(u,ht*.563,ht*.215,ht*.139,ht*.142,'#97612d',8)
        if main:
            # Raised lip of the paired ridge ornaments. Relief kept below the V2 crown.
            for sign in (-1,1):
                def pt(q,h0,depth):return f.pos(sign*(L+q),depth,h0)
                for j in range(3):
                    pts=[]
                    for m in range(13):
                        t=m/12
                        for off in (0,.095):
                            u=.19-.11*j-t*.82+.19*sin(t*pi)-off
                            hh=.08+.21*j+t*1.78
                            pts.append(pt(u,hh,.646-.223*t))
                    M('',pts,[(m*2,m*2+1,m*2+3,m*2+2)for m in range(12)],'#c99047',1)
                for v in (-1,1):
                    x0=sign*(L-.23+.236*v)
                    f.boss(x0,.794,.729,.107,.083,'#c38333',10)
                    f.boss(x0,.837,.729,.047,.044,'#694224',10)
    T((x-L,y,z+h+ht*.825),(x+L,y,z+h+ht*.825),ht*.178,'#ad7738',1,12)

def _Abrace(f,p,e):
    # A stepped, scalloped bracket under the beam, toward the next column.
    path=[(.393,-.04),(1.777,-.04),(1.747,-.16),(1.672,-.195),(1.615,-.195),(1.55,-.233),(1.44,-.35),(1.29,-.424),(1.19,-.438),(1.083,-.413),(.966,-.38),(.855,-.403),(.841,-.484),(.913,-.574),(.899,-.69),(.815,-.782),(.75,-.778),(.684,-.702),(.62,-.72),(.601,-.834),(.56,-.949),(.391,-.966)]
    n=len(path)
    vs=[f.pos(p+e*u,dep,8.997+h)for dep in (-.246,.272)for u,h in path]
    fs=[(i,(i+1)%n,n+(i+1)%n,n+i)for i in range(n)]
    # Triangulate along the two sloping edges, with the origin on the shoulder.
    for k in (0,n):
        for i in range(1,n-1):fs.append((k,k+i,k+i+1))
    M('',vs,fs,'#6f3427',1)
    f.boss(p+e*.762,.282,8.735,.147,.139,'#95683c',10)
    f.boss(p+e*.762,.336,8.735,.082,.079,'#415f58',10)
    for u,h,w in [(1.115,8.747,.147),(1.33,8.793,.106),(.706,8.489,.067)]:
        f.boss(p+e*u,.275,h,w,w*.556,'#4c6658',8)
    for m in (1,2):
        f.panel(p+e*1.1,.284,8.925-.039*m,1.12,.029,'#9e8155' if m==1 else '#633023')

def _Apost(x,y,z,k,near):
    def turn(seq,c,stone=True):
        _Aturn(x,y,z,[(h*k,r*k)for h,r in seq],c,(2 if stone else 1),36 if near else 18)
    _Astonebox(x,y,z+.021*k,1.916*k,1.916*k,.098*k,'#978e7d')
    _Astonebox(x,y,z+.129*k,1.865*k,1.865*k,.116*k,'#ad9d85')
    turn([(.332,.81),(.354,.828),(.387,.819),(.421,.785),(.47,.768),(.504,.744),(.514,.69)],'#aea18b')
    turn([(.513,.719),(.536,.724),(.573,.706),(.59,.682)],'#867860')
    turn([(.579,.684),(.61,.696),(.659,.682),(.701,.65),(.758,.626)],'#653124',False)
    if not near:return
    for j in range(20):
        a=2*pi*j/20
        vs=[(x+k*r*cos(a+t),y+k*r*sin(a+t),z+k*hh)for r,t,hh in ((.756,0,.503),(.794,-.134,.433),(.831,-.107,.386),(.838,0,.364),(.831,.107,.386),(.794,.134,.433),(.813,0,.446))]
        M('',vs,[(i,(i+1)%6,6)for i in range(6)],'#b6a98f',2,True)
    # The brass fillet is narrow; the beam's load rests on a carved timber collar.
    turn([(8.631,.57),(8.702,.631),(8.777,.643),(8.814,.628)],'#71301e',False)
    turn([(8.861,.652),(8.882,.652),(8.968,.658),(9.011,.692)],'#6d3328',False)
    for j in range(23):
        a=2*pi*j/23
        pts=[(x+k*r*cos(a+t),y+k*r*sin(a+t),z+k*hh)for r,t,hh in ((.591,0,8.615),(.624,-.128,8.697),(.645,-.107,8.753),(.649,0,8.779),(.645,.107,8.753),(.624,.128,8.697),(.654,0,8.719))]
        M('',pts,[(m,(m+1)%6,6)for m in range(6)],'#885333',1,True)

def hall(name,x,y,z,w,d,h,bays=5,double=False,gate=False,col=roof):
    _Ahall(name,x,y,z,w,d,h,bays,double,gate,col)
    if name=='奉天殿':
        G('05 · 奉天殿 / 墀面、柱座及花牙',1)
        k=h*.404/12
        _Aflags(-53,53,313.84,326.3,5.10,1.18,.78,5339,2)
        for e in (-1,1):
            for j in range(10):
                p=-36+j*8
                _Apost(p,y+19*e,z,k,e==-1)
                if e<0:
                    f=_Facade(p,y+19*e,z,(0,e),k)
                    for side in (-1,1):
                        if 0<=j+side*.5<=9:_Abrace(f,0,side)
            for j in range(1,5):_Apost(e*36,y-19+7.6*j,z,k,e>0)
    if name=='东角门':
        G('03 · 东角门 / 石铺及花牙',1)
        block(64,146.75,0,5,1.5,.05,stone,6)
        _Aflags(61.5,66.5,127,164,.05,.95,.64,7923,2)
        for e in (-1,1):
            for j in range(1,5):
                f=_Facade(x-12.32+j*4.928,y+7.32*e,z,(0,e),.51)
                for side in (-1,1):_Abrace(f,0,side)
    if name in ('华盖殿','谨身殿'):
        G('05 · '+name+' / 叠台侧阑',1)
        W,D=(35.5,29)if name=='华盖殿' else (58,30.5)
        for e in (-1,1):
            for j in range(3):
                X=e*(W-j*2.5);Y=(D-j*2.5);Z=1.7*(j+1)
                block(X,y,Z-.22,.49,Y*2,.215,_Astone)
                rails((X,y-Y),(X,y+Y),Z,True)
