"""Stone railing and archivolt profiles for the 1395 sequence. All dimensions in metres.
The form of lotus finials and foliate carving is an artistic interpretation.
"""
from math import pi, sin, cos, hypot
from functools import lru_cache

stone='#ad9f89'
lit='#c2b39a'
aged='#968a77'
groove='#847663'
leaf='#b7aa92'
@lru_cache(None)
def grid(U,V,close=False):
    return [(a*V+b,a*V+(b+1)%V,(a+1)*V+(b+1)%V,(a+1)*V+b)
            for a in range(U-1) for b in range(V if close else V-1)]

def rings(M,rows,c,smooth=False,cap=True):
    n=len(rows[0]);a=len(rows)
    v=sum(rows,[])
    M('',v,grid(a,n,True),c,2,smooth)
    if cap:M('',rows[0]+rows[-1],[tuple(reversed(range(n))),tuple(range(n,n+n))],c,2)

def oblong(w,h,e):
    return [(-w,-h+e),(-w+e,-h),(w-e,-h),(w,-h+e),(w,h-e),(w-e,h),(-w+e,h),(-w,h-e)]

def panel(M,p,u,z,w,h,r,c,cut=.015,back=.059,lip=.006):
    # Successive profiles give the recessed fields a true bevel around every edge.
    rows=[ [p(u+x,z+y,d) for x,y in oblong(w*.5-b,h*.5-b,cut)] for d,b in ((back,0.),(r-lip,0.),(r,lip))]
    rings(M,rows,c)

def subdivision(points,n):
    buf=[points[0],*points,points[-1]]
    for i in range(1,len(points)):
        for j in range(n):
            u=j/n
            yield tuple(b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*b-3*c+d-a))) for a,b,c,d in zip(*buf[i-1:i+3]))
    yield points[-1]

def vine(M,p,path,c,w=.017,h=.013):
    path=list(subdivision(path,2 if len(path)>8 else 3))
    rows=[]
    # Arc-length independent tapered leaf-flute profile. Both edges tuck into the panel.
    for j,(u,z,d,scale) in enumerate(path):
        a=path[max(j-1,0)];b=path[min(j+1,len(path)-1)]
        x=a[1]-b[1];y=b[0]-a[0];l=hypot(x,y)
        size=scale*w/max(.00001,l)
        rows.append([p(u+x*r*size,z+y*r*size,d+height*h*scale-.0015)for r,height in ((-1,0),(-.66,.63),(-.14,1.),(.5,.81),(1,0))])
    M('',sum(rows,[]),grid(len(rows),5),c,2,True)

def florets(M,p,u,z,r,base,c=leaf,n=8):
    # Lenticular lobes, with a raised central vein on each petal.
    for i in range(n):
        a=i*2*pi/n
        path=[(u+cos(a)*R*r,z+sin(a)*R*r,base,scale)for R,scale in ((.08,.12),(.42,.7),(.72,1),(.91,.60),(1.,.12))]
        vine(M,p,path,c,r*.286,r*.29)
    rings(M,[[p(u+r*R*cos(j*pi/7),z+r*R*sin(j*pi/7),base+h*r)for j in range(14)]
        for h,R in ((-.04,.29),(.25,.251),(.38,.145))],lit,True)

def relief(M,p,fancy):
    panel(M,p,0,.35,1.19,.238,.090,groove,.061)
    panel(M,p,0,.35,1.16,.215,.104,leaf,.057,.083)
    panel(M,p,0,.35,1.118,.182,.109,aged,.049,.096,.004)
    if not fancy:
        for u in (-.36,0,.36):
            rings(M,[[p(u+r*cos(j*pi/6),.35+r*sin(j*pi/6),d)for j in range(12)]
                  for r,d in ((.072,.107),(.060,.124),(.042,.132))],leaf,True)
        return
    florets(M,p,0,.35,.081,.109)
    for s in (-1,1):
        # Two opposite-handed C scrolls growing from a central flower.
        for j in range(2):
            zsign=s*(1-2*j)
            path=[]
            for l in range(19):
                t=l/18; a=pi+.22+2.58*pi*t
                x=.187+j*.229+(.136-.114*t)*cos(a)
                y=.35+zsign*(.072-.054*t)*sin(a)
                path.append((x*s,y,.109, .91-.39*t))
            vine(M,p,path,lit,.017,.020)
            for k in (-1,1):
                a=[(.093,.015,.03),(.147,.059,.64),(.19,.068,1.00),(.23,.065,.85),(.263,.054,.5),(.304,.004,.03)]
                vine(M,p,[((x+j*.216)*s,.35+k*zsign*y,.109,m)for x,y,m in a],leaf,.014,.018)
        for k in (-1,1):
            vine(M,p,[(s*u,.35+k*v,.109,r)for u,v,r in ((.017,.061,.05),(.072,.073,.59),(.091,.049,.82),(.142,.037,.49),(.161,.055,.03))],leaf,.014,.016)

def rail(M,T,turn,x,ya,yb,za,zb,side,fancy):
    L=yb-ya
    def pt(u,h,d=0):
        return (x+side*d,(ya+yb)/2+u,(za+zb)/2+h+u*(zb-za)/L)
    def beam(width,z,H,r,c,b):
        # Symmetric section with chamfered shoulders; no floating decoration.
        d=L*.5-width
        rings(M,[[pt(u,z+H/2+v,q) for q,v in oblong(r,H/2,b)]for u in (-d,d)],c)
    beam(.19,.018,.139,.151,aged,.014)
    beam(.165,.156,.075,.129,lit,.011)
    beam(.153,.211,.287,.081,stone,.014)
    beam(.162,.486,.075,.117,lit,.011)
    beam(.151,.682,.074,.132,stone,.013)
    T(pt(-L/2+.155,.749),pt(L/2-.155,.749),.118,leaf,2,28 if fancy else 16)
    for a in (-.45,0,.45):
        prof=[(0,.106),(.028,.108),(.043,.094),(.057,.073),(.09,.069),(.126,.087),(.153,.114),(.171,.116)]
        turn(*pt(a,.536),prof,leaf,n=16 if fancy else 9)
    relief(M,pt,fancy)
    if fancy:
        relief(M,lambda u,z,d:pt(u,z,-d),False)
        for k in (-1,1):
            for v in (.175,.509,.701):
                a=.132 if v<.2 else .119 if v<.6 else .134
                T(pt(-.668,v,k*a),pt(.668,v,k*a),.0075,leaf,2,9)

def finial(M,turn,box,x,y,z,scale,side,fancy):
    def b(t,w,h,c,bev):
        rings(M, [[(x+u*scale,y+v*scale,z+s*scale) for u,v in oblong(w*.5-off,w*.5-off,bev)]
                  for off,s in ((.009,t),(0,t+.011),(0,t+h-.012),(.012,t+h))],c)
    b(0,.445,.144,aged,.031)
    b(.128,.397,.069,lit,.027)
    b(.18,.315,.629,leaf,.022)
    b(.771,.36,.067,aged,.022)
    b(.829,.394,.078,lit,.026)
    prof=[(.90,.162),(.928,.168),(.955,.134),(.974,.130),(.996,.118),(1.021,.129),(1.052,.159),(1.071,.156)]
    turn(x,y,z,[(a*scale,b*scale)for a,b in prof],stone,n=48 if fancy else 16)
    # A continuous carved bud. Two alternating whorls grow from a single
    # radial profile, so no polygonal petal tips intersect or hover above its core.
    prof=[(1.045,.137,0,0),(1.069,.141,.010,0),(1.089,.157,.020,0),
          (1.128,.167,.030,0),(1.157,.166,.027,.001),(1.19,.160,.017,.006),
          (1.217,.146,.011,.013),(1.24,.129,.009,.014),(1.269,.106,.002,.014),
          (1.292,.087,0,.011),(1.322,.053,0,.004),(1.343,.024,0,.002),(1.347,.008,0,0)]
    rows=[]
    n=96 if fancy else 32
    for h,r,t,u in subdivision(prof,4 if fancy else 1):
        row=[]
        for j in range(n):
            a=j*2*pi/n
            def lobe(a,k):
                f=(cos(8*a)+1)/2
                return .68*f**(.45+k)+.32*f**(4+2*k)
            R=r+t*lobe(a,max(0,(h-1.14)*43))+u*lobe(a+pi/8,max(0,(h-1.255)*36))
            row.append((x+scale*R*cos(a),y+scale*R*sin(a),z+scale*h))
        rows.append(row)
    rings(M,rows,leaf,True)
    if fancy:
        band=[(.924,.156),(.928,.171),(.937,.171),(.944,.151),(.950,.138)]
        turn(x,y,z,[(a*scale,b*scale)for a,b in band],leaf,n=40)
        band=[(1.043,.145),(1.050,.163),(1.061,.165),(1.073,.153),(1.076,.129)]
        turn(x,y,z,[(a*scale,b*scale)for a,b in band],lit,n=40)
    def p(u,h,d):return (x+side*d*scale,y+u*scale,z+h*scale)
    panel(M,p,0,.477,.257,.493,.164,aged,.026,.142,.004)
    panel(M,p,0,.477,.22,.459,.175,leaf,.024,.158,.005)
    panel(M,p,0,.477,.177,.41,.179,aged,.028,.166,.004)
    if fancy:
        florets(M,p,0,.477,.077,.179)
        for s in (-1,1):
            for k in (-1,1):
                vine(M,p,[(k*u,.477+s*v,.179,r) for u,v,r in ((0,.063,.23),(.039,.083,.97),(.055,.126,1),(.027,.157,.92),(0,.19,.23))],lit,.017,.019)
            vine(M,p,[(0,.477+s*v,.179,r)for v,r in ((.082,.15),(.11,1.),(.156,.10))],leaf,.015,.014)

def archstone(M,at,x,sign,a,b,inner,outer,projection,shade,high):
    # Outer arris is bevelled and pushed slightly back, leaving a narrow V joint.
    n=5 if high else 2
    def ring(X,t,g):
        return [at(X,ang,h) for h,d in ((inner+g,1),(outer-g,-1))
            for i in range(n+1) for ang in [a+t+(b-a-2*t)*(i/n if d==1 else 1-i/n)]]
    rows=[ring(x-.136*sign,0,0),ring(x+sign*(projection-.013),0,0),ring(x+sign*projection,(b-a)*.031,.014)]
    rings(M,rows,shade,False,False)
    # A fan cap would cut across the concave intrados.
    Q=[(j,j+1,2*n-j,2*n+1-j)for j in range(n)]
    M('',rows[-1],Q,shade,2)
    M('',rows[0],[u[::-1]for u in Q],shade,2)

def keystone(M,x,side):
    def p(u,h,d):return (x+side*d,39+u,h)
    panel(M,p,0,.216,.272,.237,.199,aged,.043,.174,.006)
    panel(M,p,0,.216,.258,.223,.208,lit,.041,.192,.007)
    panel(M,p,0,.216,.214,.193,.212,stone,.036,.20,.004)
    florets(M,p,0,.216,.084,.212,n=8)
