"""Narrow glistening leaf blades along the park plinth. Metres."""
from math import pi,sin,cos
from random import Random
def build(g):
    g.group('07 · 石础旁的垂露',2)
    r=Random(573); U=r.uniform
    for x0,y0,N in ((.974,-.72,19),(.947,-.26,9),(.788,-1.01,10),(-.973,-.92,18),(-.82,-1.03,7),(-.105,-1.04,5),(1.11,.42,19)):
        for _ in range(N):
            x=x0+U(-.061,.061)-36;y=y0+U(-.047,.047)+327
            h0=U(.19,.545);w0=U(.002,.008)
            for k in range(8):
                u=U(-pi,pi);a,b=cos(u),sin(u)
                h=h0*U(.48,1.1);w=w0*U(.77,1.22)
                bend=U(.1,.84);roll=U(-2,2);tilt=U(.37,1.35)
                def xyz(t,l):
                    v=t*t*bend*h
                    d=w*(1-t**3)
                    return (x+v*a+sin(u+roll*t)*d*l,y+v*b-cos(u+roll*t)*d*l,h*t*(1.45-t*.77*tilt)-.014+(.72-abs(l))*d*.35)
                pts=[xyz(j/8,l)for j in range(9)for l in [-1,0,1]]
                fs=[(j+i,j+1+i,j+4+i,j+3+i) for j in range(0,24,3) for i in (0,1)]
                color=r.choice(['#696f28','#7c8737','#586b2b','#596e27','#687739','#997934','#475321'])
                g.mesh('',pts,fs,color,14,True)
                if r.random()<.37:
                    xx,yy,zz=xyz(U(.52,.96),0);s=U(.0006,.0023)
                    p=[(xx,yy,zz+1.46*s),(xx,yy,zz-.5*s)]+[(xx+s*cos(i*pi/3),yy+s*sin(i*pi/3),zz+.56*s)for i in range(6)]
                    g.mesh('',p,[(a,2+j,2+(j+1)%6)for j in range(6)for a in (0,1)],'#e6e6be',3,True)
