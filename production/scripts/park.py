"""Today's Nanjing. The street widths, park plantings, tree shapes and buildings
are artistic massing, not a cadastral survey. track.S is the control point.
The main column base, gate, Wulong bridges and landforms are supplied by palace.py.
"""
from math import sin,cos,pi,exp,hypot
import random

def modern(g):
    rng=random.Random(6122026)
    U,C,R,A=rng.uniform,rng.choice,rng.random,lambda:rng.random()*2*pi
    B,M,T=g.box,g.mesh,g.tube
    def group(n):g.group('07 · 现代 / '+n,2)
    def box(x,y,z,w,d,h,c,k=0):B('',(x,y,z+h*.5),(w,d,h),c,k)
    def quad(x,y,z,w,d,c,k=0):
        a,b=w*.5,d*.5
        M('',[(x-a,y-b,z),(x+a,y-b,z),(x+a,y+b,z),(x-a,y+b,z)],[(0,1,2,3)],c,k)
    def rect(x,y,z,w,d,t,c,k=0):
        for sign in (-1,1):
            quad(x+sign*(w-t)*.5,y,z,t,d,c,k)
            quad(x,y+sign*(d-t)*.5,z,w-2*t,t,c,k)
    green=['#788541','#94a452','#5e792e','#889945','#577644','#6e823b','#a99f58']
    tree=['#5e803e','#69743b','#6c803a','#557048','#4c693d','#819043','#70793d','#717c3d','#707c36','#8e904e','#a2813d','#b79b44']
    trunk=['#584a38','#514438','#685540','#554836']
    stone=['#8f8777','#9b9585','#807767','#928b78','#a09986']
    # Irregular ellipsoids from staggered 5-fold rings, with shared smooth normals.
    faces=[]
    for j in range(5):
        n=(j+1)%5
        faces.extend([(10,n,j),(j,n,j+5),(n,n+5,j+5),(j+5,n+5,11)])
    def clump(x,y,z,w,d,h,c,k=13,jit=.16):
        angle=A()
        v=[]
        for sign in [-1,1]:
            a=angle+sign*pi*.1
            for j in range(5):
                ra=U(.894-jit,.894+jit)
                v.append((x+w*ra*cos(a),y+d*ra*sin(a),z+h*(sign*.447+U(-jit,jit))))
                a+=pi*.4
        v.extend([(x+w*.08,y,z-h),(x,y+d*.06,z+h)])
        M('',v,faces,c,k,True)
    group('草坪 · 旧址边界与内河')
    grass='#707645'
    quad(0,-712,-.02,5700,1484,grass,9)
    quad(0,1124,-.02,5700,2152,grass,9)
    for side in [-1,1]:
        quad(side*1454,39,-.02,2792,18,grass,9)
        box(side*58.24,39,-1.9,.5,18,1.99,stone[2],2)
        box(0,39+side*9.07,-1.9,116,.21,1.99,stone[1],2)
    box(0,39,-1.64,116,18,.04,'#476763',8)
    # Distinct planted strips, traces, axial walks. Do not run a path under the camera.
    for y,d in [(-5.5,71),(123,150),(455,434)]:
        quad(0,y,-.0185,118,d,'#778046',9)
        for s in (-1,1):
            quad(s*53,y,-.012,2.8,d,'#a39c87',6)
            quad(s*45,y,-.015,10,d,'#617045',9)
    for y,d in [(-.5,59),(123,149),(455,434)]:
        quad(0,y,-.008,9,d,'#a29b8b',6)
        for s in (-1,1):
            if y<200:quad(s*14,y,-.007,4,d,'#918b74',6)
    for y in [-24,22,54,121,171,191,255,295,380,439,493,565,632,653]:
        quad(0,y,-.005,106,3,'#928f76',6)
    for y,w,d in [(146,67,28),(346,94,52),(409,49,43),(466,88,41),(580,71,47),(622,61,31)]:
        rect(0,y,-.001,w,d,.73,stone[0],2)
        rect(0,y,-.001,w-4,d-4,.45,stone[2],2)
    # Preserved stone bases and fragments; only low records survive.
    group('柱础群 · 残石')
    for v in range(5):
        y=327+v*9.5
        for j in range(-4,5):
            x=9*j
            if not j or (j==-4 and v==0) or R()<.21:continue
            h=U(.13,.34)
            c=C(stone)
            box(x,y,-.055,1.72,1.72,h+.055,c,10)
            T((x,y,h),(x,y,h+.125),.727,c,10,20,.684)
    for y in [142,150,397,421,454,478,576,612,629]:
        for j in [-4,-3,-2,-1,1,2,3,4]:
            if R()<.45:continue
            x=j*(5 if 395<y<425 else 8)
            box(x,y,-.1,1.5,1.5,U(.22,.49),C(stone),10)
    group('一叶 · 银杏')
    # A folded bilobed fan, fine radiating veins and dew. The stem lies flatter than the tips.
    def gingko(x,y,z,rot,size,hero=False):
        n=58 if hero else 9
        rows=39 if hero else 1
        def point(f,t):
            a=rot+f*.86
            r=size*t*(.951+.012*cos(11*f)+.007*sin(28*f)-.166*exp(-222*f*f)-.183*abs(f)**3)
            dx=r*cos(a);dy=r*sin(a)
            xx=x+dx;yy=y+dy
            zz=z+size*t*(.073*abs(f)+.043*cos(f*12)+.017*sin(f*32)+.027*t)
            if hero:
                # Undulating margin and folds flatten towards the petiole.
                radius=hypot(xx+36,yy-327)
                zz=z+size*t*(.024*abs(f)+.008*cos(8*f)+.032*t+(.007*sin(23*f)+.0031*sin(59*f+.7))*(.5+.5*t*t)+.009*cos(6*t+f*8))-max(0,radius-.694)*.58-max(0,radius-.707)*.76
            return (xx,yy,zz)
        gold=['#d49114','#efb427','#f3bc30','#ebb127','#f1c24a','#fac83c']
        color=C(['#c39536','#98602e','#b3782e','#a46a35','#9e6f27'])
        if hero:
            T((x-.106*cos(rot),y-.106*sin(rot),z+.003),(x,y,z),.00125,'#db9023',0,7,.0018)
        for i in range(n):
            f=2*i/n-1
            v=[point(f,k/rows) for k in range(1,rows+1)]+[point(f+2/n,k/rows) for k in range(1,rows+1)]+[(x,y,z)]
            M('',v,[(2*rows,0,rows)]+[(j,j+1,rows+j+1,rows+j) for j in range(rows-1)],C(gold[2:4]) if hero else color,0,True)
            if hero and i%3==0:
                for j in range(1,rows):
                    a,b=v[j-1:j+1]
                    T(a,b,.00016,'#f2bf51',0,5,.000115)
                    if j>=17:
                        u=(j-17)/22
                        for sign in (-1,1):
                            aa=point(f+sign*.023*u,(j+1)/rows);bb=point(f+sign*.023*max(0,u-1/22),j/rows)
                            T(aa,bb,.000095,'#efbc51',0,4,.000073)
        if hero:
            for _ in range(13):
                x1,y1,z1=point(U(-.84,.84),U(.19,.91))
                r=U(.00065,.0021)
                clump(x1,y1,z1+.0004,r,r,.74*r,'#f7d998',3,.05)
    gingko(-35.85,326.43,.508,-1.01,.151,True)
    group('地被 · 枯叶与卵石')
    for i in range(740):
        a=A();r=U(.90,5.5)
        x,y=-36+cos(a)*r,327+sin(a)*r
        if abs(x+36)<.914 and abs(y-327)<.914:continue
        if i<204:
            s=U(.011,.061)
            clump(x,y,-.021,s,s*.84,s*.5,C(stone+trunk),10)
        else:gingko(x,y,U(-.014,.003),A(),U(.042,.137))
    group('草间 · 麦冬与三叶草')
    # Bent blades grow in tufts, first ring hugs the stone.
    for i in range(3300):
        if i<1000:
            side=C([-1,1])
            x,y=side*U(.903,1.82),U(-1.34,1.34)
            if R()<.5:x,y=y,x
        else:
            x,y=U(-5.4,10.9),U(-2,10.4)
        if abs(x)<.902 and abs(y)<.902:continue
        near=hypot(x,y)<3.1
        x-=36;y+=327
        scale=U(.043,.17) if near else U(.11,.23)
        base=A()
        for k in range(5 if near else 4):
            h=scale*U(.55,1.27)
            w=U(.003,.010) if near else U(.012,.028)
            a=base+2*pi*k/5+U(-.6,.6)
            ca,sa=cos(a),sin(a)
            dx,dy=-sa*w,ca*w
            s=x+ca*w*2;t=y+sa*w*2
            q=U(.16,1.04)*h
            m=s+ca*q*.25;n=t+sa*q*.25
            M('',[(s-dx,t-dy,-.025),(s+dx,t+dy,-.025),(m+dx*.61,n+dy*.61,h*.68-.021),(m-dx*.61,n-dy*.61,h*.68-.021),(s+ca*q,t+sa*q,h-q*.34-.021)],[(0,1,2,3),(3,2,4)],C(green),14,True)
        if i<250:
            for j in range(3):
                a=base+j*2*pi/3
                size=U(.023,.052)
                u,v=cos(a)*size,sin(a)*size
                z=scale*.55
                M('',[(x,y,-.02),(x+.006,y,-.02),(x,y,z),(x+.003,y,z)],[(0,1,3,2)],green[2],14)
                M('',[(x,y,z),(x+u*.5-v*.34,y+v*.5+u*.34,z+size*.46),(x+u*.96-v*.22,y+v*.96+u*.22,z+size*.44),(x+u,y+v,z+size*.39),(x+u*.96+v*.22,y+v*.96-u*.22,z+size*.44),(x+u*.5+v*.34,y+v*.5-u*.34,z+size*.46),(x+u*.55,y+v*.55,z+size*.35)],[(6,j,(j+1)%6) for j in range(6)],C(green[:5]),14,True)
    state=rng.getstate()
    group('草间 · 细叶')
    # A fine scattering of taller, wind-bent hairs between the tufts.
    for i in range(15500):
        x,y=U(-3.89,7.11),U(-1.91,7.17)
        if abs(x)<.916 and abs(y)<.916:continue
        z=U(.034,.128)
        w=U(.003,.011)
        dx,dy=z*U(-.9,.95),z*U(-.61,.83)
        a=A();u=w*cos(a);v=w*sin(a)
        x-=36;y+=327
        M('',[(x-u,y-v,-.022),(x+u,y+v,-.022),(x+dx,y+dy,z)],[(0,1,2)],C(green),14)
    rng.setstate(state)
    # Mature plane trees, with interleaved trunk ribbons that suggest mottled bark.
    def plane(x,y,size,lod):
        group('梧桐 · 近树 %d %d'%(x,y))
        bark=C(trunk)
        def rod(a,b,r,e,n):
            T(a,b,r,bark,0,n,e)
        def off(pt,a,r,z):
            return (pt[0]+r*cos(a),pt[1]+r*sin(a),pt[2]+z)
        lean=A()
        base=(x,y,-.13)
        radius=.39*size
        p=[base]
        for j,(height,w) in enumerate([(.24,1.19),(1.3,1.04),(2.23,.90),(3.52,.66)]):
            p.append(off((x,y,0),lean,(height**1.55)*.068*size,height*size))
        factors=[2.,1.19,1.04,.90,.66]
        for j in range(4):
            a=p[j];b=p[j+1];ra=radius*factors[j];rb=radius*factors[j+1]
            rod(a,b,ra,rb,18 if lod else 11)
            for k in range(17 if lod else 6):
                angle=A()
                u=U(.03,.83)
                length=U(.08,.38)
                width=U(.04,.34)
                def patch(offset,theta):
                    f=min(.998,u+offset*length)
                    c=tuple(a[t]*(1-f)+b[t]*f for t in range(3))
                    return off(c,angle+theta*width,ra*(1-f)+rb*f+.0018,0)
                M('',[patch(0,.13),patch(.3,-.13),patch(.93,.03),patch(.97,.41),patch(.76,.55),patch(.59,.93),patch(.08,.71)],[(0,1,2,3,4,5,6)],C(['#ac9c7b','#7a7054','#75654e','#41382e','#756952']),0)
        for j in range(9):
            a=A();root=off(base,a,U(.79,1.56)*size,.117)
            rod(p[1],root,.145*size,.027*size,7)
        hue=C(tree[:8])
        def leaves(q,w,count):
            for _ in range(count):
                leaf=off(q,A(),w*R(),w*U(-.68,.67))
                a=A();s=U(.063,.156)
                u,v=s*cos(a),s*sin(a)
                incline=U(-.89,.14)
                x,y,z=leaf
                shape=[(-.86,-.23),(-.45,-.48),(-.57,-.93),(.21,-.51),(1,0),(.28,.47),(-.31,.87),(-.47,.51),(-.86,.22)]
                points=[(x,y,z+s*.087)]+[(x+u*du-v*dv,y+v*du+u*dv,z+incline*s*du+.38*s*dv) for du,dv in shape]
                M('',points,[(0,j+1,1+(j+1)%9) for j in range(9)],C([hue,C(tree),C(tree[6:])]),13,True)
        for j in range(7):
            origin=p[3+(j%2)]
            a=2*pi*j/7+lean
            hinge=off(origin,a,size*U(1.3,2.55),size*U(1.,2.54))
            rod(origin,hinge,size*U(.125,.19),.077*size,8)
            for k in (-1,1):
                b=a+k*U(.17,.77)
                tip=off(hinge,b,U(1.48,2.78)*size,U(.3,2.4)*size)
                rod(hinge,tip,.084*size,.031*size,7)
                for l in range(3):
                    c=b+U(-.86,.86)
                    q=off(tip,c,size*U(.6,1.74),size*U(.34,1.6))
                    rod(tip,q,.037*size,.009*size,5)
                    clump(*q,1.76*size,1.62*size,1.44*size,C([hue,C(tree)]),13,.22)
                    if lod:leaves((q[0],q[1],q[2]-size*1.23),1.14*size,8)
            # Down-swept fringes provide close articulated silhouettes at the top of the frame.
            if lod:
                toward= -1.25 if y>329 else 1.45
                e=off(hinge,toward+U(-.83,.83),U(.94,1.72),-U(.5,1.23))
                rod(hinge,e,.041,.021,6)
                for l in range(3):
                    q=off(e,A(),U(.34,1.),-U(.23,.64))
                    rod(e,q,.021,.006,5)
                    leaves(q,.46,19)
        # Lower boughs behind the hero stone, visible in the shallow tilt.
        if lod:
            end=(x+(.94 if x<-36 else -1.12),y-.18,2.43)
            rod(p[3],end,.06,.033,8)
            for j in range(8):
                a=A()
                q=off(end,a,U(.34,1.09),-U(.29,.77))
                rod(end,q,.021,.007,5)
                leaves(q,.37,24)
        if lod and x<-37:
            state=rng.getstate()
            # A naturally swept limb crossing the grass above the plinth.
            q=(x+1.14,y-.51,1.53)
            rod(p[2],q,.065,.036,7)
            for i in range(3):
                end=off(q,-.74+i*.67,U(.89,1.66),U(-.43,.07))
                rod(q,end,.026,.012,6)
                for j in range(4):
                    tip=off(end,A(),U(.17,.66),U(-.27,.12))
                    rod(end,tip,.013,.004,5);leaves(tip,.21,26)
            rng.setstate(state)
        if lod and -34<x<-30:
            state=rng.getstate()
            low=(x-.35,y-.43,1.55)
            rod(p[2],low,.062,.038,7)
            for i in (-1,0,1):
                end=off(low,-1.72+i*.95,U(.79,1.25),U(-.42,-.18))
                rod(low,end,.042,.019,6)
                for j in range(5):
                    tip=off(end,A(),U(.19,.47),U(-.26,.02))
                    rod(end,tip,.012,.004,5);leaves(tip,.18,22)
            rng.setstate(state)
    for x,y,s,lod in [(-38.8,330.7,1.12,1),(-31.18,330.22,.97,1),(-43.8,337.4,1.11,0),(-24.3,335.29,1.37,1),(-16.4,330.4,1.03,0),(-48,328,1,0),(-19.45,343.5,1.35,0)]:
        plane(x,y,s,lod)
    # Canopy clusters of different heights and species. More detail near the low camera's sightline.
    def canopy(x,y,h,level=0):
        color=C(tree)
        w=h*U(.25,.48)
        if level:
            T((x,y,-.2),(x+.21,y,h*.71),.023*h,C(trunk),0,6,.012*h)
        clump(x,y,h*.71,w,w*.88,h*.33,color)
        for i in range((1,3,8)[level]):
            a=A();d=U(.51,.93)*w
            px,py,pz=x+cos(a)*d,y+sin(a)*d,h*U(.49,.84)
            if level==2 and i<4:
                T((x,y,.23*h),(px,py,pz),h*.013,trunk[1],0,4,h*.005)
            clump(px,py,pz,w*.69,w*.71,h*.22,C([color,color,C(tree)]))
    group('林下 · 背景林带')
    for i in range(50):
        x=U(-52,51)
        y=U(349,395) if x<0 else U(286,384)
        if abs(x)<8:continue
        canopy(x,y,U(9.,17.),2)
    group('行道树 · 南北林荫')
    for side in (-1,1):
        for x in [48,57,79]:
            for j in range(-3,70):
                y=j*10.5+U(-2.8,2.8)
                if abs(y-218)<23 or abs(y-39)<9 or (x==48 and abs(y-330)<11):continue
                canopy(side*(x+U(-1.4,1.4)),y,U(10,17),1 if x!=48 else 0)
    for j in range(-67,68):
        if abs(j)<2 or abs(j)==6:continue
        for sign in [-1,1]:
            canopy(11*j+U(-2,2),218+sign*U(21.3,24.7),U(10,16),1 if abs(j)<20 else 0)
    # Urban grain is authored as individual compounds with perimeter planted streets.
    # The historical markers remain unobstructed from above.
    group('中山东路 · 明故宫路')
    ash='#55595a';curb='#988f83';line='#dfd3b3'
    quad(0,218,.002,3500,40,ash)
    for s in (-1,1):
        quad(s*68,343,.004,18,1345,ash)
        quad(0,218+s*20,.007,3200,2.75,curb)
        for x in [59,77]:quad(s*x,343,.006,1.75,1345,curb)
        for x in [-68,68]:
            for j in range(-92,136):
                if abs(j*7-218)<25:continue
                quad(x+s*4.3,j*7,.012,.18,3.5,line)
            quad(x,343,.011,.18,1345,'#e1b979')
        for k in [4.5,8.,11.5,15.]:
            for j in range(-80,81):
                if abs(j)==7 or abs(j)==8:continue
                quad(9*j,218+k*s,.012,4,.21,line)
        for x in [-82,-54,54,82]:
            for i in range(10):
                quad(x,218+s*(1.1+1.8*i),.013,4,.71,line)
        for k in range(-15,16):
            x=35*k+8
            if abs(abs(x)-68)<15:continue
            box(x,218+s*18.32,-.03,.21,.21,10.61,'#696763')
            box(x,218+s*17.01,10.36,.27,2.84,.22,'#696763')
    for a,b in [(-970,-77),(-56,56),(77,970)]:
        box((a+b)/2,218,.02,b-a,1.27,.37,'#62723c',9)
    for j in range(98):
        east=R()<.68
        x,y=(U(-645,645),218+C([-1,1])*C([3,7,10,13])) if east else (C([-1,1])*68+C([-1,1])*3,U(-72,784))
        if abs(y-218)<25 and abs(abs(x)-68)<12:continue
        c=C(['#f4f3ea','#b9bfc2','#494b4f','#e9e0d8','#573831','#c3c5be','#606875'])
        box(x,y,.14,4.6 if east else 1.85,1.85 if east else 4.6,.85,c)
        box(x+.13,y,.97,2.86 if east else 1.73,1.73 if east else 2.86,.54,'#39404a')
        box(x+.13,y,1.51,2.21 if east else 1.56,1.56 if east else 2.21,.09,c)
    group('城东 · 居住与院落')
    wall=['#e4d7bf','#c9c7bd','#babcb7','#d8d4c8','#cdc8b5','#c8bdb1','#c2bcb0','#bcb1a3','#c9c3b6']
    lid=['#988f89','#787577','#958879','#757675','#7e8083','#a89e89','#9e968a']
    tile=['#654e44','#986247','#72584a','#524c4a','#6e6560','#524e49','#755147']
    # Alternate pitch roofs, flat walkable roofs with mechanical penthouses and recessed top floor.
    def apartment(x,y,w,d,h,col,style,rich):
        top=C(lid)
        box(x,y,-.09,w,d,h+.09,col,12)
        if style==0:
            a,b=w*.5+.44,d*.5+.44
            span=min(3.8,d*.18)
            V=[(x-a,y-b,h),(x+a,y-b,h),(x+a,y+b,h),(x-a,y+b,h),(x-a+2,y,h+span),(x+a-2,y,h+span)]
            M('',V,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],C(tile))
            if rich:
                box(x,y,h+span,w-3.84,.32,.32,'#544844')
        else:
            box(x,y,h,w+.43,d+.43,.53,top)
            if rich:
                if style==2:
                    box(x,y,h+.53,w*.76,d*.81,2.95,col,12)
                    box(x,y,h+3.48,w*.77,d*.82,.37,top)
                elif style==3:
                    box(x,y,h+.53,w*.72,d*.71,1.12,'#585d61')
                else:
                    for sign in [-1,1]:
                        box(x+sign*.274*w,y+.16*d,h+.53,.126*w,d*.38,U(1.3,2.8),C(wall))
            if rich and w>27:
                for sign in [-1,1]:
                    box(x+sign*w*.287,y-d*.5-.55,0,w*.134,1.12,h-.4,col,12)
        if rich and R()<.67:
            box(x,y-d*.5-.58,0,4.32,1.22,3.8,top)
    for j in range(-4,6):
        y=218+j*132+66
        if j:quad(0,y-66,-.01,3420,11 if j%2 else 19,ash)
    for sign in [-1,1]:
        for i in range(11):
            x=sign*(77+128*i+64)
            if i:quad(sign*(abs(x)-64),364,-.009,15 if i%2 else 9,1360,ash)
            for j in range(-4,6):
                y=218+j*132+66
                near=i<6 and j>-3
                rich=i<5 and j in range(-2,5)
                if j==-1:y-=6.5
                if j==0:y+=6.5
                sty=C([0,0,0,1,1,1,2,3])
                # Taller buildings set back from the site.
                floors=C([4,5,6,6,7] if i<2 else [5,6,6,7,8,11,14,18,22])
                hue=C(wall)
                courtyards=R()<.17
                if courtyards:floors=4
                quad(x,y,-.015,110,96 if j in [-1,0] else 111,C(['#8d8c71','#788157','#a29d8c','#8e896c','#7c8152','#808462']),9)
                if courtyards:
                    for s in [-1,1]:
                        apartment(x+s*40,y,14,77,floors*3.22,hue,1,rich)
                        apartment(x,y+s*30,63,17,(floors+1)*3.22,hue,sty,rich)
                    quad(x,y,-.005,52,35,'#617650' if R()<.7 else '#927361',9)
                else:
                    for k in [-1,1]:
                        wx=U(35,47) if floors<11 else U(24,36)
                        dep=U(12,18) if floors<11 else U(16,24)
                        xo=k*U(24.6,27)
                        block_h=(floors+C([0,0,0,1,2]))*3.11
                        for m in [-1,0,1]:
                            apartment(x+xo,y+m*32+U(-1.5,1.5),wx,dep,block_h,hue,sty,rich)
                # Pockets of trees between the blocks.
                if near:
                    for k in range(7):
                        ex=x+U(-44,44)
                        ey=y+C([-16,16])+U(-2,2)
                        if courtyards:ex=x+U(-25,25)
                        canopy(ex,ey,U(7,15),0)
                for k in range(3 if near else 2):
                    canopy(x+U(-49,49),y+C([-1,1])*U(43,48),U(10,18),0)
    group('远景 · 城东天际线')
    for row in range(4):
        for i in range(-44,45):
            x=i*36+U(-3,3);y=970+row*52+U(-4,4)
            if x>575 and row>0 and R()<.9:continue
            h=U(17,52) if x>0 else U(24,81)
            if x<-180 and R()<.11:h=U(80,132)
            box(x,y,-1,U(17,31),U(15,34),h,C(wall),12)
    for y in [-233,-187,-113,-73,734,780,852,918]:
        for x in [-37,4,42]:
            apartment(x,y,U(26,34),18,U(12,23),C(wall),C([0,1]),True)
        for i in range(7):
            canopy(U(-52,52),y+U(13,21),U(11,16))
    group('树篱 · 园中灌木')
    for x0,y0,dx,dy in [(-48,333,2,41),(-14,345,1.6,23),(14,302,1.85,77),(-36,355,22,2),(27,380,28,3)]:
        for j in range(25):
            r=U(.27,1.03)
            x,y=x0+U(0,dx),y0+U(0,dy)
            clump(x,y,r*.49,r,r*.84,r*.8,C(tree[:8]),13,.31)
            for k in range(10):
                a=A()
                u=x+r*U(.51,1.1)*cos(a);v=y+r*U(.51,1.1)*sin(a)
                z=r*U(.38,1.03)
                clump(u,v,z,.33*r,.37*r,.39*r,C(tree[:8]),13,.26)
    group('城东 · 侧巷树冠')
    for i in range(512):
        x=C([-1,1])*U(87,850)
        y=218+C([-1,1])*C([31,125,139,258,271,391,405,524,537,658,669])+U(-5,5)
        canopy(x,y,U(11.5,21.4),0)
