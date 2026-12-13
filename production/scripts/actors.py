"""Hongwu court dress, in metres. Local forward is +Y. See research/clothes.md.

Silk, woven ornament and seam material index 17. No external assets.
12 deformation matrices per character. See scripts/rig4.py and scripts/skin4.metal.
"""
import numpy as np
from math import pi, cos, sin, floor, exp, sqrt

TAU = 2*pi


def _rig(x=0., y=0., z=0., rx=0., ry=0., rz=0., pivot=None):
    a,b,c,d,e,f = cos(rx),sin(rx),cos(ry),sin(ry),cos(rz),sin(rz)
    m=np.array([[e*c,e*d*b-f*a,e*d*a+f*b,x],
                [f*c,f*d*b+e*a,f*d*a-e*b,y],
                [-d,c*b,c*a,z],
                [0.,0.,0.,1.]])
    if pivot is not None:
        m[:3,3] += np.asarray(pivot)-m[:3,:3]@pivot
    return m


def smooth(u):
    u=max(0.,min(1.,u))
    return u*u*(3-2*u)


class Walk:
    """Footprints fixed in scene metres. +Y is forward. No speed term in a planted foot."""
    def __init__(self,i,path):
        x,y,z,r,mode,scale,p=path
        self.mode=mode
        self.p=p
        self.scale=scale
        self.x=x; self.y=y; self.z=z; self.r=r
        self.id=i
        if mode=='early':
            # Keep the nearest file clear of the guard at x = 50.25 m.
            self.x=(1 if x>0 else -1)*(49.12+.47*(abs(x)-49.53))
        self.offset=.097 if i==0 else .036 if sin(p)>.11 else .536
        if mode=='hero':
            a,b=17.538,35.75
            d0,d1=0.,.918*(b-18-.462)
        elif mode=='queue':
            row=round((284-y)/2.34)
            col=round((abs(x)-9.3)/1.85)
            b=64.61+row*1.152+.094*col+.245*sin(p)+.12*cos(2*p)
            a=b-12.92-.255*sin(2*p+.3)
            d0,d1=-9.84,0.
        elif mode in ('early','late','bridge'):
            a=10.3+1.6*cos(p)
            t0={'early':29,'bridge':43,'late':49}[mode]
            b={'early':38,'bridge':59,'late':59}[mode]+.6*sin(p)
            speed=.902+.021*sin(p)
            d0=(a+.45-t0)*speed; d1=(b-.45-t0)*speed
        else:
            a,b,d0,d1=0.,1.,0.,0.
        self.a=a;self.b=b;self.d0=d0;self.travel=d1-d0
        stride=(1.079 if not i else 1.046+.042*cos(2*p))*scale
        self.cycles=max(2.,.5*round(2*((d1-d0)/stride+.8)))
        self.ramp=(.927 if i==0 else 1.106+.089*sin(p))*self.cycles/(b-a) if mode!='still' else .5
        self.style=1. if not i else .93+.099*sin(2*p)+.046*sin(.69*p)
        self.length=self.travel/(self.cycles-self.ramp)
        self.stride=self.length/scale

    def distance(self,q):
        # Integrate a smooth speed ramp. A small long-period drift changes
        # the timing of each contact without changing its world position.
        k=self.ramp
        j=min(self.cycles,max(0.,q-self.offset))
        def intspeed(u):
            if u>=k:return u-.5*k
            w=u/k
            return k*w**3*(1.-.5*w)
        dist=intspeed(j) if j<self.cycles/2 else self.cycles-k-intspeed(self.cycles-j)
        return self.d0+self.length*dist

    def timing(self,t):
        q=(t-self.a)*self.cycles/(self.b-self.a)
        w=0 if self.mode=='still' else smooth(q/self.ramp)*smooth((self.cycles-q)/self.ramp)
        # Small, slowly varying cadence differences. The lead follows the
        # heel-strike positions of the existing score. Cadence drift here
        # must not produce a periodic acceleration of the camera.
        if self.mode=='hero':
            cue=(t-18.)*1.7
            q+=w*(.0091*cos(pi*cue/25.)-.0066*sin(.78*cue)
                  +.0078*sin(1.62*t+self.p)+.0043*sin(.849*t))
        else:
            q+=w*(.016*sin(1.79*t+self.p)+.011*cos(.89*t+2.*self.p))
        return max(0.,min(self.cycles,q))+self.offset,w

    def foundation(self,d):
        # The arch centreline uses the same generating curve as atelier.py.
        y=self.y+d
        if self.mode=='bridge':
            e=y-39
            if abs(e)<10: return .098+.81*(1.-.01*e*e),-.0162*e
            f=min(1.,(abs(e)-10.)/.7284)
            return .039+.059*(1.-f)**2,-.0162*(10 if e>0 else -10)*(1.-f)
        return self.z,0.

    def anchor(self,k):
        if k<=self.offset:return self.d0
        if k>=self.cycles+self.offset-.55:return self.d0+self.travel
        # Slightly offset footprints. The mark depends on contact index, not time.
        return self.distance(k+.269+.006*cos(2.3*k+self.p)+.004*cos(TAU*k))

    @staticmethod
    def transfer(u):
        # Integral of a smooth-ramped velocity, with a short cruise at
        # midswing. Lower peak footwear speed than the former quintic.
        a=.373
        k=min(1.,max(0.,(u-.566)/.434))
        h=min(k,1.-k)
        b=(h/a)**3*a*(1-.5*h/a) if h<a else h-.5*a
        return b/(1.-a) if k<.5 else 1.-b/(1.-a)

    def step(self,q,side):
        lead=0. if side>0 else .5
        at=lead+floor(q-lead)
        u=q-at
        old=self.anchor(at);new=self.anchor(at+1.)
        blend=self.transfer(u)
        y=old+blend*(new-old)
        gain=min(1.,(new-old)/(self.scale*.681))*smooth((q-self.offset)/.125)
        prev=min(1.,(old-self.anchor(at-1.))/(self.scale*.681))
        heel=prev*smooth((.099-u)/.099)
        push=smooth((u-.428)/.181)*(1.-smooth((u-.619)/.222))
        toe=smooth((u-.755)/.219)
        pitch=(.119*heel+gain*(.119*toe-.272*push))*smooth((self.cycles+self.offset-q)/.228)
        swing=max(0.,(u-.566)/.434)
        rise=gain*(.0337+.0019*side+.0022*sin(1.66*at+self.p))*sin(pi*swing)**2
        return u,y,rise,pitch,gain

    def pose(self,t):
        q,w=self.timing(t)
        d=self.distance(q)
        z,slope=self.foundation(d)
        p=TAU*q
        s=sin(p-.24)*w;c=cos(p)*w
        # Quietly move the centre of pressure towards the first support
        # leg before the opposite foot leaves the ground. Recover at rest.
        prep=smooth((t-self.a+.39)/.39)*smooth((self.a+.47-t)/.47) if self.travel else 0.
        settle=smooth((t-self.b+.59)/.54)*smooth((self.b+.58-t)/.63) if self.travel else 0.
        lead=1. if self.offset<.5 else -1.
        # The common carrier frame follows the paving. The feet do not inherit
        # its bobbing, sway or secondary rotations.
        world=_rig(x=self.x-sin(self.r)*d,y=self.y+cos(self.r)*d,z=z,rz=self.r)
        world[:3,:3]*=self.scale
        ad=0.
        if self.mode=='hero':
            ad=smooth((t-15.66)/1.13)*smooth((18.30-t)/1.42)
        elif self.mode=='queue':
            ad=.39*smooth((t-self.b+.15)/.84)*smooth((self.b+2.08-t)/1.41)
        # Individual weight shift at rest, chest breathing and a momentary
        # downward look while checking the tablet.
        a=self.p
        breath=sin((1.77+.23*cos(a))*t+a+.22*sin(.81*t+a))
        still=(1-w)*(.0062*sin(.953*t+a)+.0035*sin(1.277*t+2*a))
        force=.5-.5*cos(2*p-.67)-.010*sin(4*p-1.33)
        # Pelvis rides the loading response, shoulders absorb some of it.
        # A small unequal loading of the feet survives the steady-state walk.
        shift=(.0265*s-.00056*w*sin(3*p-.58))*self.style+still+.016*lead*prep
        lift=.025*w*force*self.style+.00155*breath-.005*prep-.005*settle
        drift=.0038*w*sin(2*p-.52)+.008*prep+.011*settle
        nod=.008*sin(.93*t+a)+.005*sin(.61*t-.89*a)
        yaw=.017*sin(1.06*t+3*a)+.021*sin(.52*t-a)
        if self.mode=='hero':
            yaw+=.114*smooth((t-19.61)/1.41)*smooth((23.86-t)/2.10)
            nod+=.026*smooth((t-23.78)/1.05)*smooth((26.11-t)/1.31)
            # Set the gaze on the passage before disappearing into shadow.
            yaw-=.051*smooth((t-27.7)/1.43)*smooth((31.5-t)/1.87)
        hip=_rig(x=shift,y=drift,z=lift,
                 rx=.005*w*sin(2*p)-.006*ad-.008*prep,
                 ry=-.035*s+.53*still-.016*prep*lead,
                 rz=.063*w*cos(p-.076)*self.style+.0065*breath,pivot=(0.,0.,.955))
        back=_rig(x=.75*shift,y=.53*drift,z=.745*lift+.0026*breath,
                  rx=-.027*w-.053*ad-.58*slope+.0046*w*sin(2*p-.74)+.0038*breath-.032*prep-.009*settle,
                  ry=.0125*s+.003*w*sin(p-.59)+.31*still,
                  rz=-.050*w*cos(p-.406)*self.style+.010*breath-.039*ad,pivot=(0.,.003,1.099))
        head=back@_rig(z=-.0037*w*force,
                       rx=-.018-.144*ad+.004*w*sin(p-.58)+.0038*w*sin(2*p-.92)+nod+.015*prep,
                       rz=yaw+.041*w*cos(p-.65)-.039*ad,ry=-.020*s-.39*still,pivot=(0.,.03,1.478))
        clasp=back@_rig(z=.025*ad-.0041*w*sin(2*p-1.08),
                       rx=.177*ad+.008*w*cos(2*p-1.36)+.004*breath,
                       ry=-.033*ad-.019*w*sin(p-.61),rz=.039*ad+.022*c,
                       pivot=(0.,.012,1.364))
        out=[None,None,hip,back,clasp,head]+[None]*6
        for side,j in ((-1,0),(1,1)):
            # Anchored heel or toe. During transfer the foot rolls around
            # that contact before releasing. Yaw is constant across support.
            u,foot,rise,angle,gain=self.step(q,side)
            fwd=(foot-d)/self.scale
            h,m=self.foundation(foot)
            x=side*.088
            # Place successive shoes nearer the midline. During stance
            # the lateral mark is exactly stationary, even when accelerating.
            def lateral(k):
                spread=smooth((k-self.offset)/.45)*smooth((self.offset+self.cycles-.54-k)/.42)
                return -.025*spread+.0027*spread*sin(1.38*k+a)
            strike=q-u
            f=self.transfer(u)
            lane=(1.-f)*lateral(strike)+f*lateral(strike+1.)
            sideout=lane+.0115*sin(pi*max(0.,(u-.566)/.434))**2*gain
            # While airborne, interpolate between toe and heel pivot so no
            # velocity step occurs as the shoe returns to neutral pitch.
            rocker=-.062+.246*smooth((u-.14)/.23)*(1.-smooth((u-.735)/.141))
            sole=_rig(y=fwd,z=(h-z)/self.scale,rx=m)@_rig(x=side*sideout,rz=-.055*side,
                       pivot=(x,0.,0.))@_rig(z=rise,rx=angle,pivot=(x,rocker,0.))
            out[j]=sole
            # Sagittal two-link solve, with flexion in the forward direction.
            ankle=(sole@np.array((x,0.,.098,1.)))[:3]
            socket=(hip@np.array((x,0.,.937,1.)))[:3]
            axis=socket-ankle
            span=np.linalg.norm(axis)
            up=axis/span
            horizontal=np.hypot(up[0],up[2])
            ahead=np.array((-up[0]*up[1]/horizontal,horizontal,-up[2]*up[1]/horizontal))
            knee=ankle+axis*.5+sqrt(max(.00012,.458**2-.25*span**2))*ahead
            shin=knee-ankle;shin/=np.linalg.norm(shin)
            col=np.cross((0.,1.,0.),shin);col/=np.linalg.norm(col)
            lower=np.eye(4)
            lower[:3,:3]=np.column_stack((col,np.cross(shin,col),shin))
            lower[:3,3]=ankle-lower[:3,:3]@np.array((x,0.,.098))
            out[10+j]=lower
            # Swinging silk is deliberately not part of the boot IK. Gentle
            # asymmetric ripples delay full reversal until after weight shift.
            # The knee pushes the fabric through the first part of swing.
            # Follow the motion of the leg, then relax to a weak residual fold.
            slip=side*w*cos(p-.51)
            knee_lead=knee[1]-.125
            push=.081*slip+.039*fwd+.008*w*knee_lead
            kick=.5+.5*side*cos(p-.94)
            cloth=_rig(x=.64*shift+side*.0065*sin(2*p+side*.47)*w,
                   y=push-.006*w+.004*breath*(1.-w),
                   z=.34*lift+.022*kick*w+.112*abs(slope)+.11*rise,
                   rx=.013*slip-.012*w*cos(2*p-1.01)+.002*breath+.90*slope,
                   ry=.029*sin(p-1.13)*w,rz=.058*cos(p-.98)*w+.008*breath,
                   pivot=(side*.13,.0,.364))
            out[6+j]=cloth
            # The tablet stays with the hands. The silk beneath the elbow
            # trails torso rotation and is damped by the arm against the body.
            sleeve=back@_rig(x=side*.014*ad+.0036*w*sin(p-.72),z=.010*ad-.0064*w*sin(2*p-1.09+side*.19),
                     rx=.096*ad+.056*side*w*cos(p-1.12)*self.style+.006*sin(1.32*t+side*a),
                     ry=-.045*side*ad-.027*sin(p-1.04)*w+.0041*sin(.94*t+a),
                     rz=-.027*side*ad+.018*c,pivot=(side*.209,.015,1.371))
            out[8+j]=sleeve
        return world@np.asarray(out)


def animate(ids,path,paths):
    assert len(paths)==93
    expected=['left','right','skirt','body','arms','head']
    assert list(ids)==[(i,part) for i in range(len(paths)) for part in expected]
    half=len(ids)
    A=np.empty((3600,half*2+1,4,4),dtype='f')
    A[:,0]=np.eye(4)
    for i,pt in enumerate(paths):
        walk=Walk(i,pt)
        # Breathe through the handles of each live tracking shot.
        mode=walk.mode
        if mode=='hero':a,b=350,864
        elif mode in ('early','late','bridge'):a,b=340,1416
        elif mode=='still':a,b=350,2000
        else:a,b=1230,2000
        cols=np.r_[6*i+1:6*i+7,half+6*i+1:half+6*i+7]
        poses=np.array([walk.pose(f/24.) for f in range(a,b)],dtype='f')
        shift=24*({'queue':23,'late':17}.get(mode,11))
        a,b=a+shift,b+shift
        A[a:b,cols]=poses
        A[:a,cols]=poses[0]
        A[b:,cols]=poses[-1]
    A.transpose(0,1,3,2).tofile(path+'.ani')
    import json
    with open(path+'.walk.json','w') as out:json.dump(paths,out,indent=1)
    print('motion',len(paths),A.shape,'pelvis, chest, hands, head and bilateral feet, tibias, skirt and sleeves')


def build(g,variant=0,lod=0):
    """0 red lead, 1 red, 2 blue, 3 green, 4 attendant. 0/1 near/far detail."""
    v=variant%5
    guard=v==4
    hi=lod==0
    # Three repeatable cuts within each rank. Variation stays attached to an
    # individual without consuming any random values from the rest of the city.
    cut=0 if hi else (int(getattr(g,'a',0))+v*2)%3-1
    cloth=17
    def dye(rgb,k):
        return tuple(int(x*k) for x in bytes.fromhex(rgb[1:]))
    main=dye(('#842222','#782725','#263f50','#244d45','#633334')[v],1+cut*.061)
    seam=dye(('#651d1e','#5d1b1e','#172f3f','#16322a','#482428')[v],1+cut*.061)
    highlight=dye(('#952d29','#89312d','#35536a','#396359','#774441')[v],1+cut*.061)
    skin=('#ba805f','#a77050','#bb8765','#c48d6c','#a46b4d')[v]
    black='#17181b'
    hair=('#25201f','#38312f','#211c1b','#241e1c','#211d1a')[v]
    gold='#a17a42' if v<2 else '#39302a'
    ivory='#e1d1b0' if v<2 else '#ac7950'
    metal=3 if v<2 else 0
    linen='#d6cbb1'
    def sheet(name,rows,color,part='body',kind=0,cap=True,flip=False,smooth=True):
        n=len(rows[0])
        verts=[tuple(p) for row in rows for p in row]
        faces=[(i+j,i+(j+1)%n,i+(j+1)%n+n,i+j+n)
               for i in range(0,len(verts)-n,n) for j in range(n)]
        if cap:
            for k in (0,len(verts)-n):
                center=len(verts)
                verts.append(tuple(sum(p[c] for p in verts[k:k+n])/n for c in range(3)))
                faces.extend([(center,k+(j+1)%n,k+j) if k==0
                              else (center,k+j,k+(j+1)%n) for j in range(n)])
        if flip: faces=[tuple(reversed(f)) for f in faces]
        g.mesh(name,verts,faces,color,kind=kind,smooth=smooth,part=part)

    def loft(name,profile,color,part='body',n=None,shape=None,kind=0,cap=True):
        # profile columns z, half-width, half-depth, y offset, x offset
        n=n or (32 if hi else 10)
        rows=[]
        for k,r in enumerate(profile):
            z,rx,ry,cy,cx=tuple(r)+(0.,)*(5-len(r))
            row=[]
            for j in range(n):
                a=TAU*j/n
                x=rx*cos(a); y=ry*sin(a)
                xx,yy,zz=shape(x,y,z,a,k) if shape else (x,y,z)
                row.append((xx+cx,yy+cy,zz))
            rows.append(row)
        sheet(name,rows,color,part,kind,cap)
        return rows

    def oval(name,center,radii,color,part='head',n=12,m=6,kind=0):
        x,y,z=center
        a,b,c=radii
        p=[(z+c*sin(t),a*cos(t),b*cos(t),y,x)
           for t in [-1.49+2.98*k/(m-1) for k in range(m)]]
        loft(name,p,color,part,n,kind=kind)

    def cord(name,points,r,color,part='body',n=5,kind=0):
        ps=np.asarray(points,dtype=float)
        base=np.eye(3)[np.argmin(np.abs(ps[-1]-ps[0]))]
        rows=[]
        for k,p in enumerate(ps):
            d=ps[min(k+1,len(ps)-1)]-ps[max(k-1,0)]
            d/=np.linalg.norm(d)
            u=base-d*np.dot(base,d)
            u/=np.linalg.norm(u)
            z=np.cross(d,u)
            rows.append([tuple(p+r*(u*cos(j*TAU/n)+z*sin(j*TAU/n))) for j in range(n)])
            base=u
        sheet(name,rows,color,part,kind)

    def weave(rows,part,counts,nrows,meridian):
        # Dark-on-dark woven blossoms follow the actual triangulated cloth.
        ns=len(rows[0]); rr=np.asarray(rows)
        def on(a,k):
            q=a*ns/TAU
            j=floor(q); u=q-j; i=floor(k); f=k-i
            j%=ns; b=(j+1)%ns
            p=(rr[i,j]*(1-max(u,f))+rr[i+1,b]*min(u,f)+
               rr[i,b]*max(0,u-f)+rr[i+1,j]*max(0,f-u))
            return (p[0]+.00087*cos(a),p[1]+.00087*sin(a),p[2])
        # Small curving six-petal florets. Dark seed centres, a pair of
        # countercurving leaves and a central bud follow the local drape.
        petals=[]; petalf=[]; leaves=[]; leaff=[]
        for k in range(nrows):
            t=(k+.5)/nrows
            iz,rad,scale=meridian(t)
            for j in range(counts):
                a=TAU*(j+.5*(k%2))/counts
                if sin(a)>.43:continue
                rot=.24+.49*sin(k*5.1+j*1.9)
                def stamp(x,y):
                    return on(a+x/rad,iz+y/scale)
                for l in range(6):
                    b=TAU*l/6+rot
                    q=cos(b);r=sin(b)
                    m=len(petals)
                    for x,y in ((.002,0),(.008,-.0024),(.012,-.0043),(.016,-.0026),(.015,.0013),(.0115,.0034),(.007,.002)):
                        petals.append(stamp(q*x-r*y,r*x+q*y))
                    petalf.append(tuple(range(m,m+7)))
                for sign in [-1,1]:
                    m=len(leaves)
                    for x,y in ((.005,-.016),(.012,-.018),(.018,-.012),(.021,-.004),(.014,-.008)):
                        leaves.append(stamp(sign*x,sign*y))
                    leaff.append(tuple(range(m,m+5)))
                m=len(leaves)
                for l in range(7):leaves.append(stamp(.0032*cos(l*TAU/7),.0032*sin(l*TAU/7)))
                leaff.append(tuple(range(m,m+7)))
        g.mesh('暗织 · 杂花',petals,petalf,tuple((x*2+y)//3 for x,y in zip(main,highlight)),kind=cloth,smooth=True,part=part)
        g.mesh('暗织 · 芽叶',leaves,leaff,tuple((x+y)//2 for x,y in zip(main,highlight)),kind=cloth,smooth=True,part=part)

    # Soft-soled black boots, ankle and toe independently pitched per step.
    for d,side in ((-1,'left'),(1,'right')):
        x=d*.088
        if hi:
            sole=[(0,.048,.123,.061,x),(.009,.055,.133,.061,x),
                  (.018,.056,.132,.061,x),(.023,.054,.132,.061,x)]
            loft('软底履',sole,'#413831',side,20)
        boot=[(.019 if hi else 0,.054,.131,.061,x),
              (.061,.054,.128,.063,x),(.084,.049,.104,.041,x),
              (.101,.048,.064,.011,x),(.151,.039,.045,.000,x),
              (.162,.039,.049,-.002,x),(.176,.043,.048,-.002,x),
              (.195,.040,.046,-.005,x),(.222,.044,.053,-.008,x),(.243,.043,.043,-.009,x)]
        if hi:
            for z,r in [(.101,.056),(.164,.047),(.181,.048)]:
                loft('靴筒 · 软折',[(z,.042,r,.001,x),(z+.006,.044,r+.002,.001,x),
                      (z+.011,.040,r,.001,x)],'#262227',side,20,cap=False)
        loft('皂靴',boot if hi else boot[::2],black,side,20 if hi else 7)
        if hi:
            cord('履沿',[(x+.052*cos(a),.061+.131*sin(a),.024) for a in np.linspace(.001,TAU,29)],.0026,'#312c29',side)
    # The rear part of the hem springs over the boots and drops at the
    # sides. Narrow pleats below the belt widen and cross on the bias.
    def skirt(x,y,z,a,i):
        f=(1.-z)/.95
        bias=.21*cut+.12*v
        q=a+.029*f*cos(3*a+v)+.063*f*f+.013*f*sin(5*z+2*a)
        back=max(-sin(a),0)
        # Broad channels drawn from the belt. Avoid a radial corrugation;
        # on the back only a pair of softly curving valleys survives.
        def fold(center,width):
            return exp(-((2*sin((q-center)*.5))/width)**2)
        dent=-(.0126*fold(4.235+.064*f,.170)+.013*fold(5.195-.068*f,.174))
        dent-=.006*fold(3.532+.051*f,.15)+.008*fold(5.848+.065*f,.19)
        dent+=.0052*fold(4.61-.03*f,.31)+.0058*fold(5.43,.26)
        dent+=(1.-back**2)*(.0045*sin(6*q+bias+.36*sin(3*a))+.0033*cos(4*q+.54))
        dent*=.49+.66*f
        dent+=.0036*f*back*sin(5*q+8*z)
        zz=z+f**2*(.007*cos(q*4)+.0044*sin(5*q-.48)+.009*cut)
        rise=.136 if hi else .016 if guard else .082
        zz+=f**3*(rise*back**4+.068*max(0,sin(a))**3+.026*cos(a)*back)
        stride=exp(-((z-.214)/.225)**2)
        extra=stride*(.058+.023*sin(a))
        return x+cos(a)*dent,y+sin(a)*(dent+extra)-.014*f*f,zz
    hem=.162 if guard else .116 if hi else .112
    def skirtline(z):
        f=(1.005-z)/.96
        return z,.151+.106*f**.80+.059*f**3.5,.117+.145*f+.093*f**2
    rings=41 if hi else 11
    profile=[skirtline(hem+(.999-hem)*i/rings) for i in range(rings+1)]
    rs=loft('袍身 · 下摆',profile,main,'skirt',136 if hi else 38,skirt,kind=cloth,cap=False)
    # Return the silk to the inside along the actual edge, not a copy of the
    # lower loop extruded vertically through the back folds.
    def return_edge(idx,scale):
        return [(x*scale,y*scale,z) for x,y,z in rs[idx]]
    sheet('下摆 · 回折',[rs[0],return_edge(0,.977),return_edge(1,.973),return_edge(2,.966)],
          '#39181b' if v<2 else '#1b242b','skirt',cap=False,flip=True)
    return0=return_edge(0,1.002)
    return1=return_edge(1,1.002)
    bias=.225 if hi else .09
    hemline=[tuple((1.-bias)*a+bias*b for a,b in zip(v0,v1))for v0,v1 in zip(return0,return1)]
    sheet('下摆 · 折边',[return0,hemline],seam,'skirt',kind=cloth,cap=False)
    if hi:
        cord('下摆 · 绲线',hemline+hemline[:1],.00155,highlight,'skirt',5,cloth)
        # A contrasting folded facing, with a doubled seam on the inside hem.
        inside=return_edge(0,.953)
        inner=[(x*.945,y*.945,z+.0065) for x,y,z in inside]
        sheet('下摆 · 绢里',[return_edge(0,.977),inside,inner],'#451822','skirt',kind=cloth,cap=False,flip=True)
        cord('下摆 · 里缘',inner+inner[:1],.0021,'#6f2424','skirt',5,cloth)
        if v<=2:
            weave(rs,'skirt',19,11,lambda t:(t*37.2+1.5,.325-.16*t,(.999-hem)/rings))
        for j in (0,68,102):
            cord('袍裾 · 合缝',[(r[j][0]*1.002,r[j][1]*1.002,r[j][2]) for r in rs],
                 .00113,seam,'skirt',5,cloth)
    loft('袍身 · 里衬',[(.21,.119,.179),(.267,.152,.199),(.443,.165,.168)],
         '#291e21' if v<2 else '#15232b','skirt',28 if hi else 12)

    def chest(x,y,z,a,i):
        # Half-tones come from the shoulder blades, not engraved pleats.
        # Tension radiates gently from the two armholes into a broad back.
        h=max(0.,min(1.,(z-1.)/.446))
        edge=abs(cos(a));back=max(0.,-sin(a))
        ax=abs(x)
        bias=.004*cut
        tuck=exp(-((ax-.107-.031*h-bias)/.023)**2)
        d=-.0078*tuck*exp(-((z-1.107)/.107)**2)
        d+=back*(.0037*exp(-((ax-.084)/.067)**2-((z-1.298)/.098)**2)
                 -.0022*exp(-(x/.051)**2-((z-1.29)/.14)**2))
        # Two tapered stress lines at the armhole run out smoothly over
        # the shoulder blade. No periodic displacement down the spine.
        d-=back*.0056*exp(-((ax-.089-.232*(z-1.09))/.019)**2-((z-1.234)/.117)**2)
        d+=back*.0029*exp(-((ax-.069-.211*(z-1.09))/.024)**2-((z-1.237)/.13)**2)
        d-=.0049*edge*exp(-((z-1.262-.53*(ax-.145))/.037)**2)
        d+=.0027*edge*exp(-((z-1.145+.28*x)/.08)**2)
        return x+cos(a)*d,y+sin(a)*d,z-.037*edge**2*(z-1.)
    coat=[(.972,.15,.119,0.),(.994,.151,.119,0.),(1.029,.156,.122,0.),
          (1.056,.164,.126,.001),(1.092,.168,.129,.002),(1.135,.17,.13,.003),
          (1.188,.174,.13,.004),(1.24,.183,.13,.007),(1.296,.197,.127,.009),
          (1.338,.209,.12,.009),(1.376,.219,.111,.006),(1.399,.217,.099,.003),
          (1.419,.191,.089,.002),(1.443,.134,.078,.003),(1.465,.069,.069,.005)]
    if hi:
        knots=np.asarray(coat);coat=[]
        for i in range(len(knots)-1):
            a,b,c,d=knots[max(0,i-1)],knots[i],knots[i+1],knots[min(len(knots)-1,i+2)]
            for u in (0.,.333333,.666666):
                coat.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*(b-c)+d-a)*u*u*u))
        coat.append(knots[-1])
    rb=loft('盘领公服 · 背',coat if hi else [coat[i] for i in (0,1,3,4,6,8,10,11,13,14)],main,
            n=112 if hi else 26,shape=chest,kind=cloth)
    if hi and v<=2:
        weave(rb,'body',11,4,lambda t:(10.5+22.8*t,.167,.0145))
        mid=tuple((x+3*y)//4 for x,y in zip(seam,main))
        cord('袍背 · 中缝',[(r[84][0],r[84][1]-.0004,r[84][2]) for r in rb],.00072,mid,kind=cloth)
    # Round collar and a thin visible inner layer.
    loft('项颈',[(1.422,.066,.062,.012),(1.55,.059,.061,.016)],skin,'body',20 if hi else 8)
    def collar(x,y,z,a,i): return x,y,z-.031*sin(a)
    loft('领里',[(1.446,.089,.089,.008),(1.474,.073,.074,.008)],linen,
         n=36 if hi else 9,shape=collar,cap=False)
    loft('领缘',[(1.433,.106,.101,.007),(1.461,.089,.087,.007)],seam,
         n=36 if hi else 9,shape=collar,cap=False)
    if hi:
        for z,rx,ry in ((1.435,.106,.101),(1.459,.091,.09)):
            loft('圆领 · 绲边',[(z,rx,ry,.007),(z+.0028,rx,ry,.007)],highlight,
                 n=36,shape=collar,cap=False)
        oval('右衽 · 盘扣',(.097,.058,1.43),(.012,.010,.008),highlight,'body')
        cord('右衽 · 搭襟',[(.101,.058,1.43),(.15,.064,1.405),(.18,.066,1.377),(.191,.061,1.316)],.002,seam)
    # Belt plates are tangentially fitted around a slightly flattened ellipse.
    loft('腰带 · 青革',[(.969,.172,.141),(1.032,.172,.141)],'#242527',
         n=48 if hi else 16,cap=False)
    if hi:
        for z in (.969,1.028):
            loft('腰带 · 压边',[(z,.173,.142),(z+.004,.173,.142)],'#574436',n=48,cap=False)
    num=14 if hi else 12
    for j in range(num):
        a=TAU*j/num+pi/2
        px=.173*cos(a); py=.142*sin(a)
        tangent=np.array([-.173*sin(a),.142*cos(a)])
        tx,ty=tangent/np.linalg.norm(tangent)
        nx=ty; ny=-tx
        def local(u,h,z): return px+tx*u+nx*h,py+ty*u+ny*h,1.001+z
        w=.028 if hi else .034
        if hi:
            loop=[(-w+.005,-.021),(w-.005,-.021),(w,-.015),(w,.014),(w-.006,.021),
                  (-w+.006,.021),(-w,.015),(-w,-.015)]
            sheet('荔枝带 · 銙',[[local(u*scale,h,z*scale) for u,z in loop]
                  for scale,h in ((1.,-.002),(.99,.003),(.86,.006))],gold,'body',metal,smooth=False)
            for sign in (-1,1):
                oval('带钉',local(sign*.018,.006,0),(.0027,)*3,'#bf9552','body',6,4,3)
            rows=[]
            for h,rad in ((.006,.012),(.009,.008)):
                rows.append([local(cos(t)*rad*(1+.18*cos(6*t)),h,sin(t)*rad*(1+.18*cos(6*t)))
                             for t in (TAU*l/12 for l in range(12))])
            sheet('荔枝带 · 浮纹',rows,'#b79551','body',3)
        else:
            loop=[(-w+.005,-.021),(w-.005,-.021),(w,-.015),(w,.015),(w-.005,.021),
                  (-w+.005,.021),(-w,.015),(-w,-.015)]
            sheet('带銙',[[local(u,h,z) for u,z in loop] for h in (-.003,.004)],gold,'body',metal,smooth=False)
    if hi:
        loft('腰带 · 挞尾',[(.734,.021,.005,.079,.231),(.766,.023,.006,.081,.224),
             (.85,.022,.006,.100,.191),(.956,.024,.006,.091,.157),(1.017,.024,.006,.084,.144)],
             '#292827','skirt',12)
        loft('带尾 · 铜缘',[(.73,.022,.006,.079,.232),(.746,.023,.006,.08,.229)],gold,'skirt',12,kind=metal)

    # Shoulder-to-cuff loft. Each end of the section has its own path.
    # Top follows the forearm, underside hangs under its own weight.
    arm=[
    # top X Y Z    hanging X Y Z         depth   section rotation
    (.132,.000,1.439, .13,.009,1.13,    .074,0.),
    (.177,.001,1.432, .172,.008,.963,  .091,.12),
    (.218,.006,1.409, .216,.007,.786,  .092,.57),
    (.239,.014,1.358, .246,.008,.675,  .091,1.21),
    (.246,.027,1.258, .258,.014,.588,  .086,1.50),
    (.243,.056,1.200, .262,.052,.536,  .089,1.64),
    (.233,.102,1.177, .247,.097,.515,  .093,1.78),
    (.213,.147,1.189, .226,.149,.51,   .086,1.94),
    (.184,.197,1.21,  .204,.199,.522,  .079,2.15),
    (.145,.239,1.226, .166,.243,.532,  .072,2.32),
    (.109,.265,1.241, .133,.264,.547,  .066,2.58),
    (.078,.284,1.25,  .104,.278,.568,  .061,2.66),
    (.054,.292,1.248, .065,.293,.58,   .058,2.84),
    (.039,.295,1.247, .052,.297,.586,  .059,2.96)]
    # The widest vertical drop is at the elbow. Moving the lower edge
    # away from the chest reveals a distinct inner edge in the rear view.
    basearm=np.array(arm)
    if hi:
        dense=[]
        for i in range(len(arm)-1):
            a,b,c,d=basearm[max(i-1,0)],basearm[i],basearm[i+1],basearm[min(i+2,len(arm)-1)]
            for u in (0.,.333333,.666666):
                dense.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*(b-c)+d-a)*u*u*u))
        dense.append(basearm[-1]);arm=dense
    else:arm=[arm[i] for i in (0,1,2,3,4,5,6,7,8,10,12,13)]
    for s in (-1,1):
        rows=[]; n=72 if hi else 24
        for k,(x,y,z,bx,by,bz,r,phi) in enumerate(arm):
            t=k/(len(arm)-1)
            flare=sin(pi*t)**.84
            if guard:
                bz=z-.21
                bx=x; by=y
                r*=.74
            else:
                # One continuous shoulder-to-elbow fall and a shallow cuff.
                # Preserve ample drape below the elbows without the old
                # inflated silhouette and repeated scallops.
                bx+=flare*(.078+s*.008+cut*.004)
                by-=flare*(.093+.011*s)
                bz+=.012*s*flare-.027*exp(-((t-.621)/.24)**2)
                z-=.019*exp(-((t-.123)/.158)**2)
                r*=.715
            row=[]
            for j in range(n):
                a=j*TAU/n
                w=.5+.5*sin(a)
                tuck=.0062*exp(-((t-.485-.084*w)/.128)**2)
                fold=-tuck+.0034*sin(9.1*t+1.5*w+.27*s)*flare
                side=cos(a)*(r+fold+.0031*sin(3*a+2.7*t))
                # Broad, non-periodic turn of the silk where the elbow bends.
                if not guard:
                    side-=cos(a)*(.0118*exp(-((t-.345-.186*w-.025*s)/.119)**2)
                                 +.0055*exp(-((t-.715-.083*w)/.120)**2))*(1.-.48*w)
                q=w if guard else w**1.24
                xx=x*q+bx*(1-q)+side*sin(phi)
                yy=y*q+by*(1-q)-side*cos(phi)
                zz=z*w+bz*(1-w)+fold*.18
                if not guard:
                    xx+=.0038*sin(a*2-3.5*t)*flare
                    xx-=.013*exp(-((w-.475-.097*sin(a+.29*s))/.15)**2)*flare
                    yy+=.0034*sin(7*t+2*a+.37*s)*flare
                    yy-=.011*exp(-((w-.68+.148*cos(a+.44*s))/.171)**2)*flare
                    zz+=.0028*sin(a*3+3*t)*flare
                row.append((s*xx,yy,zz))
            rows.append(row)
        sheet('公服 · 垂袖',rows,main,'arms',kind=cloth,cap=False,flip=s>0)
        if hi:
            # The cuff joins and narrow underside seam are tucked close to the sleeve.
            cord('垂袖 · 折缝',[(row[n*3//4][0],row[n*3//4][1],row[n*3//4][2]-.00075)
                 for row in rows],.0015,seam,'arms',5,cloth)
            for j in (6,16):
                cord('垂袖 · 肩线',[(x+s*.0007,y-.0009,z) for x,y,z in rows[j][:n//2+1]],
                     .00067,tuple((x+2*y)//3 for x,y in zip(seam,main)),'arms',5,cloth)
        # Rolled cuff with a dark opening around the wrist and a pale inner edge.
        def cuff(u,m):
            return [(x-u*s,(y-.291)*m+.291,(z-.91)*m+.91) for x,y,z in rows[-1]]
        sheet('袖口 · 缘',[cuff(0,1.002),cuff(.009,.996),cuff(.012,.98)],seam,'arms',cap=False,flip=s>0)
        sheet('袖里',[cuff(.012,.98),cuff(.013,.97),cuff(-.013,.91)],
              '#64332a' if v<2 else '#26282a','arms',flip=s>0)
        if hi:
            sheet('袖口 · 内缘',[cuff(.012,.972),cuff(.013,.964)],linen,'arms',cap=False,flip=s>0)
            oval('内衫 · 袖',(.071*s,.294,1.193),(.055,.042,.032),linen,'arms')
            oval('手',(.036*s,.304,1.201+.011*s),(.041,.035,.035),skin,'arms',14,8)
            for j in range(4):
                h=1.217-j*.013+.018*s
                # Individual grip arcs curl around opposite edges of the tablet.
                tone=tuple(int(c*(1.-.022*j)) for c in bytes.fromhex(skin[1:]))
                cord('屈指',[(.054*s,.309,h),(.042*s,.333,h+.002),(.025*s,.344,h+.001),
                       (.007*s,.346,h-.001),(-.006*s,.341,h-.007)],.0076-.00048*j,tone,'arms',10)
                oval('指节',(.025*s,.344,h+.001),(.010,.0082,.0082),tone,'arms',10,5)
                oval('指甲',(-.002*s,.346,h-.004),(.005,.002,.004),'#bc8977','arms',8,4)
            oval('拇指',(.019*s,.295,1.222+.018*s),(.016,.017,.026),skin,'arms')
        else:
            oval('手',(.029*s,.311,1.201+.014*s),(.048,.035,.036),skin,'arms',7,4)
    if not guard:
        rows=[]
        for h,w,y in ((1.076,.021,.339),(1.17,.024,.32),(1.33,.028,.302),
                      (1.483,.03,.28),(1.50,.024,.275),(1.502,.016,.275)):
            row=[(-w+.002,y-.005,h),(w-.002,y-.005,h),(w,y-.003,h),(w,y+.003,h),
                 (w-.002,y+.005,h),(-w+.002,y+.005,h),(-w,y+.003,h),(-w,y-.003,h)]
            rows.append(row)
        sheet('笏',rows,ivory,'arms',0 if v<2 else 1,smooth=False)

    # A portrait assembled with sculpted ring profiles. The forward half of
    # the face has a flatter section and orbital hollows, the back is round.
    skull=[(1.486,.019,.025,.078),(1.494,.039,.052,.056),(1.512,.057,.066,.043),
           (1.535,.068,.075,.033),(1.558,.076,.083,.022),(1.578,.079,.087,.02),
           (1.594,.079,.092,.017),(1.608,.078,.093,.017),(1.619,.078,.094,.016),
           (1.642,.079,.094,.014),(1.671,.072,.086,.012),(1.705,.045,.06,.008)]
    def features(x,y,z,a,i):
        if y>0:
            y+=.009*sin(2*a)**2
            y-=.008*exp(-((abs(x)-.033)/.024)**2-((z-1.591)/.012)**2)
            y+=.0064*exp(-((abs(x)-.043)/.014)**2-((z-1.567)/.012)**2)
            y+=.0042*exp(-((abs(x)-.033)/.022)**2-((z-1.603)/.009)**2)
            y-=.0033*exp(-((abs(x)-.020-(1.558-z)*.39)/.007)**2-((z-1.542)/.016)**2)
            y-=.0014*exp(-((abs(x)-.031)/.019)**2-((z-1.578)/.003)**2)
            y+=.0034*exp(-((x)/.026)**2-((z-1.526)/.006)**2)
            y+=.0036*exp(-((x)/.013)**2-((z-1.578)/.021)**2)
        return x,y,z
    if hi:
        base=np.array(skull)
        dense=[]
        for i in range(len(base)-1):
            a,b,c,d=base[max(0,i-1)],base[i],base[i+1],base[min(len(base)-1,i+2)]
            for u in (0.,.25,.5,.75):
                dense.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*(b-c)+d-a)*u*u*u))
        dense.append(base[-1])
    loft('面部',dense if hi else [skull[k] for k in (0,2,4,6,9,11)],skin,'head',
         76 if hi else 16,features)
    nose=[(1.548,.008,.011,.109),(1.553,.016,.015,.112),(1.561,.014,.018,.114),
          (1.569,.012,.014,.111),(1.595,.008,.01,.108),(1.611,.008,.008,.105)]
    loft('鼻梁',nose if hi else nose[::2],skin,'head',14 if hi else 6)
    loft('发际',[(1.502,.046,.033,-.012),(1.527,.063,.049,-.015),
         (1.571,.077,.069,-.013),(1.617,.084,.087,-.005),(1.674,.084,.10,.005)],
         hair,'head',30 if hi else 12)
    for s in (-1,1):
        oval('耳廓',(.077*s,.009,1.565),(.015,.021,.032),skin,'head',12 if hi else 6,7 if hi else 4)
        if hi:
            oval('耳',(.089*s,.008,1.566),(.004,.014,.021),'#9b604b','head',9,5)
            cord('耳轮',[(.090*s,.009+.014*cos(x),1.567+.022*sin(x)) for x in np.linspace(.14,4.84,10)],
                 .0034,skin,'head',6)
            loft('鬓角',[(1.539,.004,.005,.028,.07*s),(1.571,.005,.014,.032,.075*s),
                 (1.618,.010,.024,.026,.077*s)],hair,'head',10)
            oval('眼',(.031*s,.102,1.588),(.016,.0027,.004),'#aa896d','head',12,5)
            oval('瞳',(.030*s,.105,1.587),(.0039,.0015,.0036),'#241712','head',10,5)
            oval('眼光',(.030*s+.0015,.1065,1.5885),(.00065,.00034,.00065),'#bed1c0','head',6,3)
            cord('下睑',[(.017*s,.106,1.586),(.024*s,.107,1.584),(.033*s,.105,1.583),
                  (.044*s,.098,1.584),(.047*s,.096,1.586)],.00149,'#995d47','head')
            cord('眼窝',[(.017*s,.105,1.594),(.028*s,.106,1.596),(.038*s,.102,1.594),
                  (.047*s,.097,1.593)],.00112,'#905842','head')
            cord('上睑',[(.016*s,.106,1.587),(.024*s,.107,1.591),(.034*s,.105,1.591),
                 (.044*s,.099,1.589),(.05*s,.092,1.589)],.0018,'#694134','head')
            cord('眉',[(.012*s,.111,1.602),(.023*s,.111,1.607),(.039*s,.107,1.609),
                 (.05*s,.099,1.608),(.059*s,.088,1.602)],.0036,hair,'head')
            oval('鼻翼',(.012*s,.116,1.555),(.007,.009,.007),skin,'head',10,6)
            oval('鼻孔',(.009*s,.121,1.551),(.004,.003,.0018),'#5b3c30','head',8,4)
            if v in (0,1,2):
                for j in range(6):
                    cord('须',[(s*.004,.111,1.545-.001*j),(s*.020,.111,1.541-.001*j),
                         (s*.030,.107,1.530-.002*j),(s*.037,.102,1.496-.002*j)],
                         .0018,hair,'head')
        else:
            cord('眉',[(.017*s,.108,1.597),(.046*s,.102,1.6)],.0036,hair,'head',4)
    if hi:
        oval('唇',(0,.110,1.528),(.024,.004,.005),'#975447','head')
        cord('口角',[(-.021,.11,1.526),(0,.114,1.528),(.021,.11,1.526)],.001,'#562f29','head')
    if v in (0,1,2):
        beard=[(1.381+.021*v,.008,.006,.136),(1.411+.012*v,.017,.012,.128),
               (1.465,.029,.016,.113),(1.494,.037,.021,.087),(1.514,.028,.014,.099)]
        loft('髯',beard,hair,'head',26 if hi else 7)
        if hi:
            for j in range(43):
                th=TAU*j/43
                rr=[]
                h=.003*sin(j*9.41)-.009
                for k,(z,a,b,m) in enumerate(beard):
                    phi=th+.17*sin(2.16*k+.56*j)
                    rr.append((a*cos(phi),m+b*sin(phi)+.0008*sin(2.95*j),z+h*(1.-k/5.)**2))
                c=('#211e19','#302620','#4c3b31','#29211c','#2c211a')[j%5]
                cord('髯须',rr,.00081+.00022*cos(j*2.17),c,'head',5)

    if not hi and not guard:
        # Short moustache and two dark lines at the temple.
        for sign in (-1,1):
            cord('眉须',[(sign*.004,.112,1.545),(sign*.019,.112,1.539),(sign*.031,.104,1.519)],
                 .0034,hair,'head',4)
            loft('鬓角',[(1.544,.006,.008,.028,.071*sign),(1.616,.009,.015,.032,.075*sign)],
                 hair,'head',6)
        # More profile definition on the bridge and in the near files.
        for sign in (-1,1):
            oval('眼窝',(.031*sign,.104,1.587),(.016,.003,.0036),'#4c322f','head',6,4)
            oval('耳郭',(.087*sign,.013,1.565),(.003,.012,.018),'#95503b','head',6,4)
    # Pace the cap edge below the occiput, above the brow.
    def capline(x,y,z,a,i):
        return x,y,z+.018*sin(a)
    if guard:
        loft('巾',[(1.606,.086,.106,.009),(1.653,.093,.115,.009),
            (1.703,.081,.094,.008),(1.725,.047,.055,.002),
            (1.75,.034,.036,-.009)],'#272328','head',16 if hi else 10,capline)
        loft('巾 · 折边',[(1.600,.09,.11,.009),(1.632,.095,.115,.009)],'#373137',
             'head',18 if hi else 10,capline,cap=False)
        return
    cap=[(1.602,.090,.111,.009),(1.613,.094,.115,.009),
         (1.677,.095,.116,.009),(1.697,.094,.114,.009),
         (1.713,.09,.11,.008),(1.721,.076,.09,.009)]
    loft('展脚幞头 · 前额',cap if hi else cap[::2],black,'head',36 if hi else 12,capline)
    def square(x,y,z,a,i):
        return x*(1+.23*sin(a)**2),y*(1+.23*cos(a)**2),z
    crown=[(1.641,.091,.07,-.039),(1.70,.095,.071,-.039),
           (1.786,.092,.069,-.042),(1.806,.091,.068,-.042),
           (1.812,.088,.063,-.043),(1.814,.080,.052,-.045)]
    loft('幞头 · 后山',crown if hi else crown[::2],'#191a1d','head',36 if hi else 12,square)
    if hi:
        loft('纱缘',[(1.601,.091,.112,.009),(1.61,.095,.116,.009)],
             '#2b2a29','head',36,capline,cap=False)
        loft('幞头 · 牙边',[(1.795,.092,.069,-.042),(1.799,.092,.069,-.042)],
             '#2d2d2f','head',36,square,cap=False)
        for s in (-1,1):
            cord('纱缝',[(.057*s,-.099,1.675),(.056*s,-.105,1.734),(.055*s,-.105,1.791),
                (.053*s,-.102,1.805)],.0019,'#282729','head')
            cord('结带',[(0,-.107,1.616),(.031*s,-.106,1.644),
                (.065*s,-.099,1.664),(.088*s,-.079,1.681)],.0046,'#282729','head')
        oval('后结',(0,-.11,1.622),(.022,.009,.014),'#242323','head')
    if not hi:
        for sign in [-1,1]:
            cord('后山 · 结带',[(0,-.107,1.616),(.031*sign,-.106,1.644),
                (.065*sign,-.099,1.664),(.088*sign,-.079,1.681)],.0044,'#282729','head',4)
        loft('幞头 · 合边',[(1.606,.092,.114,.009),(1.618,.095,.116,.009)],
             '#2d2a2c','head',12,capline,cap=False)
    for s in (-1,1):
        path=[(.041,-.095,1.631,.009),(.108,-.105,1.629,.007),
              (.231,-.112,1.627,.008),(.334,-.117,1.630,.010),
              (.397,-.119,1.638,.012),(.426,-.118,1.648,.013),
              (.430,-.118,1.649,.011)]
        rows=[]
        for x,y,z,r in (path if hi else (path[0],path[1],path[3],path[4],path[6])):
            rows.append([(s*x,y+.0036*cos(t),z+r*sin(t)) for t in [i*TAU/(10 if hi else 5)
                         for i in range(10 if hi else 5)]])
        sheet('幞头 · 展角',rows,'#1b1b1e','head',flip=s<0)
        if hi:
            for sign in (-1,1):
                cord('展脚 · 缘',[(s*x,y-.001,z+r*sign) for x,y,z,r in path],.0013,'#302e2e','head')
