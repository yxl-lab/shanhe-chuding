"""Canopy branch clusters with offset shoulders. Draw in metres, once at build time."""
def leafy_boughs():
    rng=random.Random(198709)
    U=rng.uniform
    batches=defaultdict(list)
    # Select points on full-size trees only. Fewer centres than V5; spend the
    # equivalent budget on unequal shoulders rather than pyramid-shaped tips.
    for name,era,m,group in g.groups:
        if m>=0 or era!=1:continue
        for (_,smooth),(v,f,c,_) in group.items():
            if not smooth:continue
            for j,tri in enumerate(f):
                if c[j][-1]!=16:continue
                a,b,d=(v[i] for i in tri)
                x,y,z=a
                if z<2.2 or abs(x)>470 or y>835:continue
                r=math.dist(a,b)
                if r<.1:continue
                # Slightly denser at the shoulders facing the low oblique view.
                facing=abs(x)<199 and 184<y<459
                rate=(.77 if facing else .585)*min(.52,.112*r*r)
                if U(0,1)>rate:continue
                f0=math.sqrt(U(0,1));f1=U(0,1)
                p=[a[i]*(1.-f0)+f0*((1-f1)*b[i]+f1*d[i]) for i in range(3)]
                batches[int(x//185),int(y//180)].append((p,min(1.28,r*.516),c[j][:3]))
    # Two rotated lobes around the bough axis, broad top, shallow underside.
    shell=[q for i in range(4) for q in ((0,2+(i+1)%4,2+i),(1,i+6,6+(i+1)%4),
                                       (2+i,2+(i+1)%4,6+i),(2+(i+1)%4,6+(i+1)%4,6+i))]
    spray=random.Random(99534)
    edges=random.Random(2001395)
    R=spray.uniform
    small=[q for i in range(4)for q in ((0,2+(i+1)%4,2+i),(1,2+i,2+(i+1)%4))]
    for ij,items in batches.items():
        G('02 · 林冠 / 枝头 %d %d'%ij,1)
        for (x,y,z),s,c in items:
            a=U(-pi,pi);h=U(.43,.82)*s
            p=[(x-.17*s*cos(a),y-.17*s*sin(a),z-.72*h),(x+.28*s*cos(a),y+.28*s*sin(a),z+h)]
            for t in range(2):
                for l in range(4):
                    v=a+l*pi*.5+.66*t+U(-.13,.13)
                    r=U(.61,1.22)*s*(1.-.13*t)
                    p.append((x+r*cos(v),y+r*sin(v),z+h*((-.22 if not t else .52)+U(-.20,.25))))
            # Broad clumps receive a common tint to avoid salt-and-pepper noise.
            value=1.01+.121*sin(.97*x+.47*y+.88*z)+.086*cos(1.6*y-z)+U(-.083,.102)
            M('',p,shell,tint(c,value),16,True)
            # Lateral light catches upper branches crossed at roof level.
            # Shape the top-facing clusters in the gardens and outer flanks.
            # This separate seeded stream leaves old trunk positions alone.
            if 54<abs(x)<244 and 342<y<808 and z>7.7 and s>.32 and edges.random()<.59:
                for i in range(2):
                    X0,Y0,Z0=p[6+(i*2+int(a*8))%4]
                    w=s*edges.uniform(.30,.57)
                    _t8lob(X0,Y0,Z0,w,w*edges.uniform(.83,1.22),a+i*1.7,_t8tint(c,edges.uniform(.91,1.18)))
            if not (-220<x<-88 and 206<y<440 or 103<x<191 and 227<y<385) or z<6:continue
            # Short green sprays growing from an upper shoulder. Match the
            # narrow strip of tree silhouettes seen past the terrace rail.
            for j in range(1+(spray.random()<.23)):
                X,Y,Z=p[spray.randrange(6,10)]
                r=min(.49,s*R(.33,.52))
                b=R(-pi,pi)
                q=[(X,Y,Z-r*.28),(X+r*cos(b)*.53,Y+r*sin(b)*.53,Z+r*.96)]
                for l in range(4):
                    v=b+l*pi*.5
                    q.append((X+R(.68,1.23)*r*cos(v),Y+R(.68,1.23)*r*sin(v),Z+r*R(.08,.63)))
                C=tint(c,R(.93,1.215))
                M('',q,small,(int(C[0]*.91),min(255,int(C[1]*1.084)),C[2]),16,True)
leafy_boughs()
