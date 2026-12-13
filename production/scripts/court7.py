"""V7. Static distant court ranks in metres. +Y is north; see research/court7.md."""
from math import cos, sin, pi
import random

# Each wing leaves clear lines for the central route, walking officials and lateral passage.
# xs, northern limit, distance between ranks, number of ranks, inward rotation
BLOCKS = (
    ((9.3,11.34,13.,14.7),290.90,2.50,2,.042),
    ((18.7,20.5,22.3,24.1,25.9),291.,2.54,6,.084),
    ((29.4,31.2,33.,34.8,36.6),286.8,2.58,12,.135),
)
ROBES = (('#842222','#651d1e'),('#782725','#5d1b1e'),
         ('#263f50','#172f3f'),('#244d45','#16322a'))
BLACK = '#17181b'


def build(scope):
    g = scope['g']
    rng = random.Random(13957)
    u = rng.uniform
    for side,label in ((-1,'西'),(1,'东')):
        for block,(xs,yn,dy,n,yaw) in enumerate(BLOCKS):
            for rank in range(n):
                g.group(f'06 · 侍班 / {label} {block+1} 列 {rank+1:02d}',period=1)
                for col,x0 in enumerate(xs):
                    x = side*(x0+u(-.052,.052))
                    y = yn-rank*dy+u(-.086,.086)
                    z = .043 if 11 < abs(x) < 15 else 0.
                    v = rng.choice((0,0,1,1)) if block == 0 or rank < 2 else (
                        rng.choice((1,2,2)) if rank < 4 else (2 if (rank+block)%4 < 2 else 3))
                    _figure(g,rng,x,y,z,side*yaw+u(-.064,.064),u(.946,1.044),v)


def _figure(g,rng,x,y,z,yaw,size,v):
    u = rng.uniform
    robe,trim = ROBES[v]
    skin = rng.choice(('#ba805f','#a77050','#bb8765','#c48d6c'))
    c,s = size*cos(yaw),size*sin(yaw)
    bow,lean = u(.038,.115),u(-.03,.03)
    phase = u(0,2*pi)
    def point(X,Y,Z):
        t = max(0.,Z-.91)
        X,Y = X+t*lean,Y+t*bow
        return x+c*X-s*Y,y+s*X+c*Y,z+size*Z

    def loft(col,rows,n=8,k=0,flat=False,drape=False):
        verts,faces = [],[]
        for i,(h,rx,ry,cx,cy) in enumerate(rows):
            j = n*i
            for a in range(n):
                angle = a*2*pi/n
                w = 1+.037*sin(4*angle+phase)*max(0,1-h) if drape else 1
                verts.append(point(cx+w*rx*cos(angle),cy+w*ry*sin(angle),h))
                if i:
                    b,d = j+a,j+(a+1)%n
                    faces.append((b-n,d-n,d,b))
        faces.extend((tuple(reversed(range(n))),tuple(range(j,j+n))))
        g.mesh('court',verts,faces,col,k,not flat)

    def bar(col,rows,k=0):
        # Tapered, inclining rectangular section; rows run from foot to crown.
        verts,faces = [],[(3,2,1,0)]
        for i,(h,a,b,cx,cy) in enumerate(rows):
            j = i*4
            verts.extend(point(cx+A*a,cy+B*b,h) for A,B in ((-1,-1),(1,-1),(1,1),(-1,1)))
            if i:
                for a in range(4):
                    b,d = j+a,j+(a+1)%4
                    faces.append((b-4,d-4,d,b))
        faces.append(tuple(range(j,j+4)))
        g.mesh('court',verts,faces,col,k)

    # A loose, lightly shaped skirt. Feet settle on the actual paving, including raised lanes.
    for sign in (-1,1):
        dx,dy = .091*sign,u(-.043,.043)
        loft(BLACK,[(0,.056,.128,dx,dy+.062),(.052,.056,.134,dx,dy+.062),
                    (.112,.056,.081,dx,dy+.01),(.228,.054,.061,dx,dy)],8)
    loft(robe,[(.105,.274,.213,0,0),(.165,.27,.207,0,0),(.46,.234,.185,0,0),
               (.845,.193,.157,0,0),(.985,.163,.132,0,0),(1.103,.189,.149,0,0),
               (1.314,.224,.126,0,0),(1.393,.196,.105,0,0),(1.442,.084,.082,0,0)],14,17,drape=True)
    loft('#242527',[(.963,.184,.151,0,0),(1.032,.184,.151,0,0)],12,17)
    for j in range(12):
        a = j*pi/6
        verts = [point(.187*cos(a+t),.154*sin(a+t),h) for t,h in
                 ((-.14,.978),(.14,.978),(.14,1.019),(-.14,1.019))]
        g.mesh('plaque',verts,[(0,1,2,3)],'#a17a42' if v<2 else '#39302a',3 if v<2 else 0)

    # Sleeves sweep forward towards clasped hands. The tablet follows individual hand height.
    h = u(1.132,1.215)
    for sign in (-1,1):
        p = sign
        q = h+u(-.017,.017)
        low = u(.59,.705)
        loft(robe,[(low,.041,.066,p*.216,.144),(low+.047,.075,.114,p*.215,.139),
                   (.89,.111,.141,p*.225,.133),(q-.081,.149,.189,p*.196,.134),
                   (q+.027,.128,.175,p*.186,.118),(1.323,.098,.107,p*.205,.025),
                   (1.391,.058,.071,p*.171,.005)],10,17)
        loft(trim,[(q-.115,.082,.078,p*.102,.241),(q+.038,.089,.078,p*.103,.244)],8,17)
        loft('#d6cbb1',[(q-.054,.062,.061,p*.074,.265),(q+.032,.069,.06,p*.077,.262)],8,17)
        loft(skin,[(q-.038,.03,.031,p*.042,.291),(q,.058,.042,p*.042,.297),
                   (q+.045,.032,.027,p*.046,.29)],8)
    tilt = u(.067,.128)
    bar('#e1d1b0' if v<2 else '#ac7950',[(h-.121,.032,.008,0,.261),
        (h+.253,.038,.008,0,.261+tilt),(h+.264,.029,.007,0,.265+tilt)])
    loft('#d6cbb1',[(1.399,.092,.089,0,.003),(1.465,.07,.069,0,.009)],10,17)
    loft(skin,[(1.428,.058,.059,0,.01),(1.472,.062,.079,0,.032),
               (1.546,.085,.103,0,.02),(1.633,.081,.093,0,.009)],10)
    loft(BLACK,[(1.483,.063,.056,0,-.032),(1.546,.086,.065,0,-.03),
                (1.634,.085,.079,0,-.023)],10)
    for p in (-1,1):
        loft(skin,[(1.514,.009,.012,p*.082,.005),(1.556,.016,.022,p*.081,.007),
                   (1.575,.01,.012,p*.083,.005)],6)
    loft(BLACK,[(1.602,.098,.116,0,.005),(1.68,.097,.115,0,.003),
                (1.717,.083,.093,0,.001)],12)
    loft('#191a1d',[(1.632,.099,.071,0,-.054),(1.773,.091,.066,0,-.049),
                     (1.804,.073,.053,0,-.045)],10)
    for p in (-1,1):
        # Thin projecting black gauze wings with upswept tips.
        verts,faces = [],[]
        for i,(a,b,f,w) in enumerate(((.055,-.069,1.639,.015),(.21,-.096,1.636,.021),
                                       (.37,-.136,1.662,.026),(.399,-.142,1.666,.013))):
            verts.extend(point(p*a,b+p*d,f+e*w) for d,e in ((-.006,-1),(.006,-1),(.006,1),(-.006,1)))
            if i:
                for m in range(4):
                    j,k = i*4+m,i*4+(m+1)%4
                    faces.append((j-4,k-4,k,j))
        faces.extend(((3,2,1,0),(12,13,14,15)))
        g.mesh('wing',verts,faces,BLACK)
