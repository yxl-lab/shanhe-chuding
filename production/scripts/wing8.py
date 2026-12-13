"""Partial timber facing on the west face of the east return wall. Units in metres."""
from math import cos,sin,pi
def build(g):
    red='#993b24'; cinnabar='#ad4929'; ox='#652c21'; pine='#2a4942'
    blue='#336363'; green='#457772'; gilt='#c09651'; dark='#3d2720'
    granite='#a69982'; stone='#bcae94'; tile='#916231'; clay='#ae7635'
    C=51.76
    A=-59.52;B=-22.72
    def box(x,y,z,w,d,h,col,k=1):
        g.box('',(x,y,z),(w,d,h),col,k)
    def tube(a,b,r,c,k=1,n=16,r2=None):g.tube(a,b,r,c,k,n,r2)
    def disk(x,y,z,r,d,c,k=3,n=12):
        tube((x,y,z),(x-d,y,z),r,c,k,n)
    def roundbase(y,prof,c,k):
        n=24
        v=[(C+r*cos(i*pi*2/n),y+r*sin(i*pi*2/n),z) for z,r in prof for i in range(n)]
        faces=[(j+i,j+(i+1)%n,j+n+(i+1)%n,j+n+i) for j in range(0,len(v)-n,n) for i in range(n)]
        g.mesh('',v,faces,c,k,True)
        g.mesh('',v,[tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))],c,k)
    # A continuous facing seats above the existing plinth top at 1.051.
    g.group('03 · 东掖门 / 雁翅墙面与石脚',1)
    box(52.407,(A+B)/2,2.862, .18,B-A,3.62,'#a5482f',1)
    box(52.395,(A+B)/2,4.908,.187,B-A,.467,ox)
    # Complete only the gap immediately south of the original ashlar run.
    gap=-46.666-A
    for j in range(8):
        y=A+gap*(j+.5)/8
        for k in range(3):
            box(52.375,y,.158+k*.321,.244,gap/8-.009,.315,(granite,'#9f9281','#b3a489')[(j+2*k)%3],2)
        box(52.332,y,.998,.32,gap/8-.009,.105,stone,2)
    box(52.286,(A+B)/2,1.087,.19,B-A,.069,ox)
    box(52.239,(A+B)/2,1.127,.09,B-A,.018,red)
    g.group('03 · 东掖门 / 倚柱与柱础',1)
    for i in range(9):
        y=A+4.6*i
        for z,r,h,c in [(.061,.375,.122,granite),(.142,.352,.04,stone),(.18,.326,.036,granite)]:
            box(C,y,z,r*2,r*2,h,c,2)
        roundbase(y,[(.197,.301),(.216,.317),(.229,.317),(.25,.279),(.274,.271),(.315,.289),(.339,.28),(.362,.252)],stone,2)
        roundbase(y,[(.363,.242),(.394,.246),(.438,.237),(.641,.235),(1.71,.227),(3.25,.213),(3.49,.221)],cinnabar if i%3==1 else red,1)
        for z,r,h,c in [(.372,.247,.023,ox),(.396,.247,.013,gilt),(3.246,.225,.044,ox),(3.287,.222,.018,gilt)]:
            tube((C,y,z),(C,y,z+h),r,c,3 if c==gilt else 1,28)
        box(52.109,y,2.243,.427,.244,2.197,ox)
        box(52.096,y,3.491,.433,.395,.232,red)
    g.group('03 · 东掖门 / 额枋与彩画',1)
    for x,z,w,h,c,k in [(C,3.468,.348,.314,red,1),(C,3.659,.457,.085,ox,1),
            (51.569,3.471,.051,.243,pine,0),(51.53,3.493,.038,.146,blue,0),
            (51.534,3.37,.043,.018,gilt,3),(51.515,3.589,.051,.017,gilt,3),
            (51.75,3.727,.46,.061,green,0),(51.27,4.063,.242,.118,blue,0),
            (50.912,4.297,.184,.128,pine,0),(50.79,4.397,.22,.077,ox,1)]:
        box(x,(A+B)*.5,z,w,B-A+.46,h,c,k)
    for i in range(8):
        y=A+4.6*(i+.5)
        for j in (-1,0,1):
            p=y+j*1.51
            disk(51.515,p,3.476,.099,.025,green,0,20)
            disk(51.491,p,3.476,.056,.018,gilt)
            disk(51.475,p,3.476,.031,.016,ox,1)
            for s in (-1,1):
                for a in (-1,1):
                    tube((51.502,p+s*.086,3.477+a*.014),(51.502,p+s*.322,3.477+a*.061),.011,gilt,3,6)
                    tube((51.502,p+s*.322,3.477+a*.061),(51.502,p+s*.655,3.477+a*.011),.011,gilt,3,6)
    # Three successive timbers advance under the eave. Ends of each arm
    # sweep up under the next block. Profiles are mirrored along the wall.
    def arm(x,y,z,w,depth,height,colour):
        seq=[(-.5,.49),(-.49,.10),(-.42,-.06),(-.31,-.14),(-.22,-.47),(.22,-.47),(.31,-.14),(.42,-.06),(.49,.10),(.5,.49)]
        v=[(x+d*depth,y+t*w,z+s*height) for d in (-.5,.5) for t,s in seq]
        n=len(seq)
        f=[(i,(i+1)%n,(i+1)%n+n,n+i) for i in range(n)]
        # Triangulate the concave bottom as a strip.
        for j in range(4):
            q=(j,j+1,n-2-j,n-1-j)
            f.extend([tuple(reversed(q)),tuple(n+r for r in q)])
        g.mesh('',v,f,colour,0)
    g.group('03 · 东掖门 / 柱头与补间铺作',1)
    for i in range(25):
        y=A+(B-A)*i/24
        length=.69 if i%3==0 else .58
        for j in range(3):
            x=C-.352*j; z=3.846+.219*j
            box(x+.007,y,z-.042,.258,.256,.119,ox)
            arm(x-.037,y,z+.021,length,.197,.163,green if j!=1 else blue)
            for s in (-1,1):
                box(x-.037,y+s*length*.337,z+.151,.17,.138,.108,blue if j!=1 else pine,0)
                disk(x-.119,y+s*length*.337,z+.151,.024,.011,gilt,3,8)
            box(x-.161,y,z+.143,.604,.127,.134,pine,0)
            box(x-.465,y,z+.144,.021,.105,.096,'#967242',3)
    # Curved single-pitch cover. The longitudinal endpoints curl upward.
    g.group('03 · 东掖门 / 翼角与底椽',1)
    a=-59.84;b=-22.40
    def surface(t,y):
        end=max(0.,(abs(y-(a+b)*.5)-16.76)/1.96)
        return (50.29+2.204*t-.095*end**2*(1-t),y,4.588+.181*t+.467*t*t+.34*end**2*(1.-t*.91))
    def pt(t,y,dz):
        x,_,z=surface(t,y)
        return x,y,z+dz
    count=117
    v=[pt(t/8,a+j*.32,dz) for dz in (-.103,0) for j in range(count+1) for t in range(9)]
    stride=(count+1)*9
    faces=[]
    for j in range(count):
        for i in range(8):
            k=9*j+i;f=(k,k+1,k+10,k+9)
            faces.extend([tuple(reversed(f)),tuple(l+stride for l in f)])
        k=j*9;faces.append((k,k+stride,k+stride+9,k+9))
        k+=8;faces.append((k,k+9,k+9+stride,k+stride))
    for i in range(8):
        k=count*9+i;faces.extend([(i,i+1,i+1+stride,i+stride),(k,k+stride,k+stride+1,k+1)])
    g.mesh('',v,faces,dark,1)
    for j in range(count):
        y=a+(j+.5)*.32
        tube(pt(.012,y,-.142),pt(.52,y,-.211),.066,ox,1,10)
        tube(pt(.52,y,-.211),pt(.96,y,-.15),.066,dark,1,10)
        x,_,z=pt(.012,y,-.142)
        disk(x,y,z,.056,.025,green,0)
        disk(x-.024,y,z,.028,.009,gilt,3,8)
    # Matching tapered corner blocks carry the lifted fascia at either end.
    for side in (-1,1):
        for i in range(5):
            y=.5*(a+b)+side*(17.12+.32*i)
            z=pt(.234,y,-.157)[2]
            h=max(.044,z-4.425)
            box(50.784,y,4.425+.5*h,.206,.304,h,red)
    g.group('03 · 东掖门 / 瓦头与滴水',1)
    for j in range(count):
        y=a+(j+.5)*.32
        # West-facing rolls. The larger lower lip has a recessed circle.
        for k in range(6):
            tube(pt(k*.975/6,y,.005),pt((k+1)*.975/6,y,.005),.087,tile,15,10)
        x,_,z=pt(0.,y,0.)
        disk(x,y,z,.102,.048,clay,18,20)
        disk(x-.043,y,z,.083,.016,'#784523',18,20)
        disk(x-.057,y,z,.067,.013,clay,18,16)
        disk(x-.069,y,z,.029,.009,'#c08b4b',18,12)
        if not j:continue
        Y=y-.16
        v=[pt(k/6,Y+q,.021+.025*(q/.106)**2) for k in range(7) for q in (-.106,0,.106)]
        g.mesh('',v,[(k,k+3,k+4,k+1) for k in range(18) if k%3!=2],tile,15,True)
        x,_,z=pt(0,Y,.028)
        g.mesh('',[(x-.031,Y-.087,z),(x-.031,Y,z-.117),(x-.031,Y+.087,z)],[(0,2,1)],clay,18)
