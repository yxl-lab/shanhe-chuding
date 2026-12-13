# Ornamental geometry for the close views. Loaded after detail.py.
# Preserve stock layout and material IDs. No changes to the random sequence.
_cHall,_cCanopy,_cFrame,_cBracket,_cTerrace,_cWumen=hall,canopy,frame,bracket,terrace,wumen
_cCurrent=None
_cBlue='#294c4c';_cJade='#4e7870';_cGreen='#74917b';_cDark='#32231b'
_cBronze='#bd8d4c';_cClay='#b96242';_cRed='#7b2f24'
class _Facade:
 def __init__(self,x,y,z,vector,k=1):
  self.x,self.y,self.z,self.a,self.b,self.k=x,y,z,*vector,k
 def pos(self,u,v,h):
  return (self.x+(u*abs(self.b)+v*self.a)*self.k,self.y+(u*abs(self.a)+v*self.b)*self.k,self.z+h*self.k)
 def box(self,u,v,h,w,d,t,c,kind=1):
  B('',self.pos(u,v,h+t/2),((w if self.b else d)*self.k,(d if self.b else w)*self.k,t*self.k),c,kind)
 def panel(self,x,v,z,w,t,c,kind=1):
  M('',[self.pos(x+a*w,v,z+b*t) for a,b in ((-.50,0),(-.39,-.5),(.39,-.5),(.50,0),(.39,.5),(-.39,.5))],[(0,1,2,3,4,5)],c,kind)
 def boss(self,x,v,z,w,t,c,n=8,kind=1):
  M('',[self.pos(x+w*cos(j*2*pi/n),v,z+t*sin(j*2*pi/n))for j in range(n)]+[self.pos(x,v+min(.05,t*.5),z)],[(j,(j+1)%n,n)for j in range(n)],c,kind)
 def wing(self,v,z,L,c,dep=.28):
  # Hump-shaped tenoned crossarm, progressively stepped up towards either end.
  sec=[(-L,.155),(-L*.8,.112),(-L*.65,.06),(-L*.44,.012),(0,0),(L*.44,.012),(L*.65,.06),(L*.8,.112),(L,.155)]
  vs=[self.pos(u,v+b*dep,z+off) for u,a in sec for b,off in ((-.5,a),(.5,a),(.5,.30),(-.5,.30))]
  fs=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j)for i in range(8)for j in range(4)]
  M('',vs,fs+[(0,1,2,3),(35,34,33,32)],c,1)
 def dou(self,x,v,z,r,c):
  vs=[self.pos(x+a*rr,v+b*rr,z+off)for rr,off in ((r*.64,0),(r,.105),(r,.205)) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
  M('',vs,[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for i in (0,1)for j in range(4)]+[(8,9,10,11)],c,1)
def bracket(x,y,z,s,d,a,intense):
 if not _cCurrent:return _cBracket(x,y,z,s,d,a,intense)
 name,cx,cy,cz,w,dep,H,k=_cCurrent
 upper=z>cz+11*k
 front=d[1]<0 or d[0]>0
 detail=(name=='奉天殿' and front) or (name=='东角门' and d[1])
 f=_Facade(x,y,z,d,k)
 b=f.box
 # Carry all intermediate sets to the same purlin height as the post sets.
 reach=1.46 if not upper else .90
 if upper and name in ('奉天门','午门正楼'):reach=1.08
 b(0,0,-.07,.83,.82,.15,_cDark)
 f.dou(0,0,.05,.39,_cRed)
 b(0,0,.232,.78,.78,.065,_cBronze if detail else _cGreen)
 for j in range(3):
  v=reach*(.10+.415*j);h=.28+j*.485
  L=(.68+.32*j)*(.86 if a<k*.94 else 1)
  c=(_cBlue,_cJade,_cBlue)[j];l=v+.33
  b(0,(l-.7)/2,h-.02,.29,l+.70,.28,_cRed if j==1 else c)
  if detail:
   f.wing(v,h,L,c)
   f.panel(0,v+.147,h+.20,1.28*L,.084,_cGreen)
   f.dou(0,v,h+.29,.23,_cRed)
   f.panel(0,l+.012,h+.12,.25,.215,_cBronze)
   f.boss(0,l+.018,h+.12,.092,.085,_cDark,4)
   f.boss(0,l+.070,h+.12,.041,.035,_cClay,4)
  else:
   b(0,v,h+.04,L*2,.26,.26,c)
   b(0,v,h+.29,.37,.38,.21,_cRed)
  for e in (-1,1):
   if detail:
    f.dou(e*(L-.14),v,h+.29,.196,_cRed)
    b(e*(L-.14),v,h+.425,.407,.41,.047,_cGreen)
    f.boss(e*(L-.14),v+.212,h+.39,.075,.048,_cBronze,6)
   else:b(e*(L-.14),v,h+.29,.39,.35,.205,_cRed)
  if j<2:
   b(0,v+.19,h+.275,.32,.65,.158,_cBlue)
  if j==2:
   b(0,v,1.70,2*L+.22,.43,.225,_cJade)
   b(0,v,1.72,2*L+.25,.45,.049,_cGreen)
   if detail:
    for side in (-1,1):
     T(f.pos(.36*side,-.16,.39),f.pos(1.03*side,v,1.44),.12,_cRed,1,4)
def _paint(f,mid,w,detail):
 # Paired leaf and cloud fields against mineral blue in shallow relief.
 f.panel(mid,.479,9.39,w-.65,.55,_cGreen)
 f.panel(mid,.489,9.39,w-.80,.48,_cBlue)
 f.panel(mid,.508,9.39,w*.42,.372,_cBronze)
 f.panel(mid,.519,9.39,w*.42-.14,.317,_cJade)
 for s in (-1,1):
  p=mid+s*(w*.33-.18)
  f.boss(p,.505,9.39,w*.079,.22,_cJade)
  f.boss(p,.562,9.39,.205,.20,_cBronze)
  f.boss(p,.616,9.39,.149,.145,_cBlue)
  if detail:
   for i in (range(-2,3) if s<0 else ()):
    f.panel(mid+i*w*.071,.531,9.39,w*.058,.135,_cGreen if i%2 else _cBlue)
   for j in range(5):
    a=2*j*pi/5
    f.boss(p+.088*cos(a),.669,9.39+.087*sin(a),.059,.053,_cGreen,6)
   f.boss(p,.705,9.39,.043,.043,_cBronze,6)
   for t in (-1,1):
    # Swept cloud tips.
    for o in (-1,1):
     M('',[f.pos(p+t*ww,.552,9.39+o*ht) for ww,ht in ((.115,.13),(.34,.16),(.505,.08),(.737,.03),(.46,.03),(.32,.09))],[(0,1,5),(1,2,4,5),(2,3,4)],_cGreen,1)
def frame(x,y,z,b,h,face,depth,door=True):
 _cFrame(x,y,z,b,h,face,depth,door)
 if not _cCurrent or _cCurrent[0]!='奉天殿' or face[1]>0:return
 f=_Facade(x,y,z,face)
 for i in range(6):
  p=b*((i+.5)/6-.5)
  # Bevelled skirt boards, gilt rings and transom spandrels.
  for u in (-1,1):f.box(p+u*(b/12-.14),.311,.32,.075,.113,h*.247,_cClay)
  for a in (.25,h*.285):f.box(p,.31,a,b/6-.21,.116,.077,_cClay)
  f.panel(p,.319,h*.157,b/6-.395,h*.19,_cRed)
  f.panel(p,.328,h*.157,b/6-.501,h*.17,'#883725')
  for a in (.345,.921):
   f.panel(p,.329,h*a,b/6-.23,.30,_cDark)
   f.panel(p,.344,h*a,b/6-.34,.19,_cRed)
   f.boss(p,.355,h*a,.093,.083,_cBronze)
  if i in (2,3):
   u=p+(.415 if i==2 else -.415)
   f.boss(u,.358,h*.246,.135,.145,_cBronze)
   for j in range(10):
    def pt(q):return f.pos(u+.103*cos(q*pi/5),.414,h*.246-.122+.103*sin(q*pi/5))
    T(pt(j),pt(j+1),.019,_cBronze,3,5)
def canopy(x,y,z,w,d,h,col,quality,skirt=False):
 if not _cCurrent:return _cCanopy(x,y,z,w,d,h,col,quality,skirt)
 # map the four roof planes into trapezoids; match hip corners exactly
 a=w*.5;b=d*.5;ra=max(a-b,0);rb=max(b-a,0)
 if skirt:ra=a-min(5.6,b*.56);rb=b-min(5.6,b*.56)
 if quality==3 and skirt:ra=35.7;rb=17.85
 s=min(w,d);rise=min(s*.048,h*.46)
 for axis in (0,1):
  for side in (-1,1):
   q,r,t,l=(a,ra,b,rb)if not axis else(b,rb,a,ra)
   if q<=0:continue
   def at(u,v,e=0):
    span=q+(r-q)*v;X=span*u;Y=side*(t+(l-t)*v)
    Z=z+h*(.56*v+.44*v*v)+rise*(abs(u)**max(3,q*.42))*(1-v)**2.2+e
    return (x+X,y+Y,Z) if not axis else(x+Y,y+X,Z)
   nx=[5,12,38,86][quality];ny=[2,4,9,14][quality];vs=[at(2*i/nx-1,j/ny) for j in range(ny+1) for i in range(nx+1)]
   fs=[(k,k+1,k+nx+2,k+nx+1)for k in range(ny*(nx+1))if k%(nx+1)!=nx]
   # Avoid double embossing the real tile field on the two hero pitches.
   physical=quality==3 and ((not axis and side<0) or (axis and side>0))
   M('',vs,fs,col,(23 if physical else 7) if not axis else (24 if physical else 15),True)
   if not quality:continue
   thick=min(.54,s*.023)
   for i in range(nx):
    u=2*i/nx-1;v=u+2/nx
    for z0,z1,c in [(0,-thick*.34,col),(-thick*.34,-thick*.84,red),(-thick*.84,-thick,wood)]:
     M('',[at(u,0,z0),at(v,0,z0),at(v,0,z1),at(u,0,z1)],[(0,1,2,3)],c,1)
   M('',[at(2*i/nx-1,j/ny,-thick) for j in range(ny+1) for i in range(nx+1)],fs,'#583629',1)
   if not axis:
    for sign in (-1,1):
     for j in range(ny):
      v=j/ny;u=(j+1)/ny
      edge(at(sign,v,.10),at(sign,u,.10),min(.26,s*.009),tint(col,.93),7,8)
     if quality>=2:
      for t0 in (.036,.08,.124,.168,.212):
       X,Y,Z=at(sign,t0,.2);T((X,Y,Z),(X,Y,Z+.31),.135,col,7,7,.075)
       T((X,Y,Z+.29),(X+.08*sign,Y+.19*side,Z+.36),.13,gold,7,6,.075)
   if quality>=2:
    focus=quality==3 and ((not axis and side<0) or (axis and side>0))
    f=_Facade(x,y,z,(side*axis,side*(1-axis)))
    def point(u,v,dz,run=0):
     X,Y,Z=at(u,v,dz)
     return (X+axis*side*run,Y+(1-axis)*side*run,Z)
    for i in range(nx):
     u=2*i/nx-1;j=u+2/nx
     # Shadow grooves and a continuous capping below the scalloped eaves.
     for a0,a1,run,c in ((-.10,-.18,.053,'#8e5728'),(-.21,-.255,.025,_cClay),(-.42,-.47,.02,_cDark)):
      M('',[point(U,0,V*thick/.54,run) for U,V in ((u,a0),(j,a0),(j,a1),(u,a1))],[(0,1,2,3)],c,1)
    num=round(2*q/.32)
    for i in range(num):
     u=(2*i+1)/num-1
     if focus:
      origin=y if axis else x
      u=((math.floor((origin-q)/.32+.50)+i+.50)*.32-origin)/q
     T(point(u,0,.025,-.12),point(u,0,.002,.132),.119,'#bd7c2f',1,9 if focus else 6)
     if not focus:continue
     # A hollow rounded tile lip, with a boss and small pendant below.
     p=u*q;H=at(u,0)[2]-z
     f.boss(p,t+.134,H,.107,.107,'#8f5527',10)
     f.boss(p,t+.191,H,.061,.065,'#d59a45',7)
     f.boss(p+.16,t+.039,H-.121,.089,.097,'#bc7b29',4)
     # Half-round tile rows are parallel in plan and meet the hip.
     # Vertex spacing follows the skirt curvature instead of ending at a seam.
     run=min(1,(q-abs(p))/max(.01,q-r))
     if run>.002:
      n=max(2,math.ceil(run*15))
      vs=[]
      for j in range(n+1):
       v=run*j/n
       U=p/max(.01,q-v*(q-r))
       X,Y,Z=at(U,v)
       for m in range(7):
        dz=.097*sin(m*pi/6)-.018
        offset=.1*cos(m*pi/6)
        vs.append((X+offset*(1-axis),Y+offset*axis,Z+dz))
      M('',vs,[(7*j+m,7*j+m+1,7*j+m+8,7*j+m+7)for j in range(n)for m in range(6)],'#ba7b31',21 if not axis else 22,True)
     # Follow the same roof curve so no rafter detaches at the corner.
     end=.32 if skirt else .112
     for v0,v1 in ((0,end*.46),(end*.46,end)):
      T(point(u,v0,-thick+.004,.027 if not v0 else 0),point(u,v1,-thick),.113,('#813427' if i%3 else '#723325'),1,6)
     f.boss(p,t+.031,H-thick,.095,.095,'#523425',8)
     f.boss(p,t+.09,H-thick,.065,.062,'#bb8c54',6)
     if i%3==0:
      T(point(u,end*.67,-thick-.135),point(u,min(.89,end*2.1),-thick-.107),.135,_cRed,1,5)
    for sign in (-1,1):
     for i in range(ny//2):
      if axis:continue
      # Thicken the hip tenon into the corner.
      for dz,c,rad in ((-.62,_cRed,.24),(-.81,_cDark,.13)):
       T(at(sign,i/ny,dz*thick/.54),at(sign,(i+1)/ny,dz*thick/.54),rad*thick/.54,c,1,6)
     if not axis and focus:
      for i in range(25):
       u=i/25;v=(i+1)/25
       T(at(sign,u,.269),at(sign,v,.269),.166,'#b67128',1,8)
      # Ornament the raised ridge in profile.
      for v in (.036,.08,.124,.168,.212):
       X,Y,Z=at(sign,v,.378)
       T((X,Y,Z),(X,Y,Z+.39),.157,'#b67128',1,8,.117)
       T((X,Y,Z+.245),(X+sign*.13,Y+side*.164,Z+.415),.138,'#c68832',1,8,.074)
       T((X,Y,Z+.13),(X-sign*.19,Y-side*.175,Z+.534),.132,'#ab722d',1,6,.042)
 if skirt:return
 if ra+rb>.05:
  ht=min(.84,s*.025)
  block(x,y,z+h-.10,2*ra+ht,2*rb+ht,ht,col,7)
  if quality:
   for dz,a,c in ((-.14,1.13,'#995920'),(.43,1.13,'#aa632b'),(.68,.70,'#ce8d3a')):
    block(x,y,z+h+dz*ht,2*ra+ht*a,2*rb+ht*a,ht*.20,c,1)
   for sign in (-1,1):
    X=x+ra*sign;Y=y+rb*sign;Z=z+h;v=ht
    if quality==3:
     R=X
     # Tapered ridge mouth and the two small curled lips.
     for side in (-1,1):
      Q=_Facade(R,Y,Z,(0,side))
      Q.boss(-sign*.24,.692,.64,.69,.541,'#965b22',12)
      Q.boss(-sign*.24,.751,.64,.54,.39,'#c48a3b',12)
      Q.boss(-sign*.24,.81,.64,.40,.29,'#94511b',12)
      for m in range(9):
       a=m/9;b=(m+1)/9
       def curl(u):return Q.pos(-sign*(.58+u*.77+.245*sin(u*2*pi)),.36,1+.6*u+.33*sin(1.52*pi*u))
       T(curl(a),curl(b),.139-.083*a,'#bf883c',1,8)
    for j in range(7):
     f=j/7
     T((X,Y,Z+v*.44),(X+sign*(.21-.61*f)*v,Y,Z+v*.91),(.84-.55*f)*v,col,7,8,(.8-.56*f)*v)
     X+=sign*(.21-.61*f)*v;Z+=v*.42
 else:
  for j in range(5):T((x,y,z+h+j*.46),(x,y,z+h+(j+1)*.46),[.99,.67,.82,.48,.25][j],gold,3,12,[.72,.85,.48,.24,.06][j])
def hall(name,x,y,z,w,d,h,bays=5,double=False,gate=False,col=roof):
 global _cCurrent
 if name not in ('奉天殿','奉天门','东角门','午门正楼','西角门'):
  return _cHall(name,x,y,z,w,d,h,bays,double,gate,col)
 H=h*(.404 if double else .51);k=H/12
 main=name=='奉天殿'
 _cCurrent=(name,x,y,z,w,d,H,k)
 _cHall(name,x,y,z,w,d,h,bays,double,gate,col)
 _cCurrent=None
 eave=min(w*.13,d*.14,h*.14)
 A,D=(36,19) if main else (w/2-eave,d/2-eave)
 L=5 if main else max(1,round(2*D/6))
 G('05 · '+name+' / 檐下彩画与平棊',1)
 # Unbroken ceiling carried by the outer longitudinal beams.
 block(x,y,z+10.24*k,2*A+.07,2*D+.07,.48*k,'#59291e',1)
 if gate:
  for e in (-1,1):
   # The reveal is panelled in lacquer, the centre clear for the through shot.
   f=_Facade(x+4.8*e,y,z,(-e,0))
   for v,q,t,c in ((.036,0,.38,_cDark),(.025,.38,.11,_cBronze),(.032,8.38,.74,_cRed),(.094,8.39,.17,_cClay)):
    f.box(0,v,q*k,2*D-.99,.14,t*k,c)
   for j in range(1,13):
    p=(D-.53)*(j/6.5-1)
    f.box(p,.067,.43*k,.095,.13,k*7.99,_cRed)
   for j in range(7):
    p=(D-.50)*(j/3-1)
    T(f.pos(p,.05,.03),f.pos(p,.05,k*9.07),.295*k,red,1,18,.278*k)
    T(f.pos(p,.05,.02),f.pos(p,.05,k*.75),.397*k,stone,2,12)
    for h0 in (.81,8.76):T(f.pos(p,.05,h0*k),f.pos(p,.05,(h0+.074)*k),.306*k,_cBronze,3,12)
    f.box(p,.05,9.34*k,.28,.36,.72*k,jade)
    if e<0:continue
    block(x,y+p,z+9.28*k,10.02,.55*k,.91*k,_cRed,1)
    block(x,y+p,z+9.59*k,10.05,.58*k,.42*k,_cBlue,1)
    block(x,y+p,z+9.65*k,10.07,.60*k,.091*k,_cGreen,1)
  for i in range(-7,8):block(x+.61*i,y,z+10.08*k,.14,2*D,.25*k,_cClay,1)
 for axis in (0,1):
  for sign in (-1,1):
   a,b,n=(A,D,bays) if not axis else (D,A,L)
   v=(sign*axis,sign*(1-axis));span=a/k;bay=2*span/n
   X=x+b*v[0];Y=y+b*v[1]
   f=_Facade(X,Y,z,v,k);adorn=main and (v[1]<0 or v[0]>0)
   # Dark drip mouldings, return purlin, flush lintel below the bracket sets.
   for run,ht,t,q,c in ((.465,9.01,.066,.054,_cClay),(.474,9.074,.044,.059,_cGreen),(.464,9.756,.078,.119,_cRed),(.44,9.91,.077,.184,_cGreen),(0,10.01,.31,.81,_cRed),(1.36,11.73,.64,.63,_cRed),(1.61,11.92,.14,.22,_cJade)):
    f.box(0,run,ht,2*span+.46,q,t,c)
   if double:
    base=.581*h/k
    f.box(0,.06,base-.22,2*span+.28,.67,.31,_cJade)
    f.box(0,.076,base-.23,2*span+.36,.69,.054,_cGreen)
    f.box(0,.079,base-1.26,2*span+.24,.51,.16,_cClay)
    f.box(0,.18,base-1.36,2*span+.25,.37,.102,_cBronze)
    f.box(0,.74,base+1.7,2*span+1.32,.49,.417,_cBlue)
    f.box(0,.80,base+1.77,2*span+1.3,.43,.082,_cGreen)
    if main:
     f.box(0,.358,base-2.54,2*span+.66,.26,.19,_cRed)
     f.box(0,.359,base-2.36,2*span+.51,.18,.071,_cGreen)
   for i in range(n):
    p=(i+.5)*bay-span
    _paint(f,p,bay,adorn)
    if main:
     # Secondary beam passing back into the inner line of supports.
     u=p-bay*.5
     f.box(u,-1.83,8.63,.71,3.69,.77,_cRed)
     f.box(u,-1.83,8.78,.74,3.64,.39,_cBlue)
     f.panel(p,.265,base-1.79,bay-.82,.65,_cRed)
     f.panel(p,.283,base-1.79,bay-1.20,.47,_cBlue)
     f.panel(p,.301,base-1.79,bay*.45,.32,_cJade)
     for side in (-1,1):
      f.boss(p+side*bay*.295,.319,base-1.79,.156,.156,_cBronze)
      f.boss(p+side*bay*.295,.379,base-1.79,.112,.102,_cBlue)
    if adorn:
     # Carved braces on the reverse slope avoid a flat rectangular underside.
     for s in (-1,1):
      u=p+s*(bay/2-.47)
      T(f.pos(u,.04,8.04),f.pos(u-s*.88,.04,8.997),.19,_cRed,1,6)
      T(f.pos(u,.04,8.26),f.pos(u-s*.65,.04,8.997),.125,_cBlue,1,6)
      f.box(u-s*.24,.031,8.797,.934,.492,.191,_cRed)
   if main:
    for i in range(n+1):
     if axis and i in (0,n):continue
     p=i*bay-span
     for h0,h1,r,R,c in ((.488,.538,.711,.68,stone),(.54,.61,.642,.662,_cDark),(.64,.70,.615,.611,_cRed),(8.735,8.855,.606,.626,_cRed),(8.818,8.863,.636,.637,_cBronze),(8.964,9.10,.63,.721,_cDark)):
      T(f.pos(p,0,h0),f.pos(p,0,h1),r*k,c,1,36,R*k)
   if gate and not axis:
    for e in (-1,1):
     u=4.8/k*e
     f.box(u,-.33,.07,.51,.57,8.99,_cRed)
     f.box(u,-.19,8.39,.59,.449,.39,_cJade)
     for hh in (.47,1.09,6.9,8.73):f.box(u,-.32,hh,.57,.614,.074,_cBronze)
     for j in range(1,7):
      f.boss(u,.008,.91+j*.932,.106,.103,_cBronze,8,3)
   # Narrow raised stiles up to the bearing plate, with the gap between brackets left in shadow.
   if double:
    for i in range(n+1):
     p=i*bay-span
     f.box(p,.154,base-2.61,.46,.42,2.47,_cRed)
     f.box(p,.292,base-2.57,.11,.167,2.41,_cClay)
 if main:
  # Corner brackets, supporting flying rafters. Both arm ends are mortised 
  # into the perpendicular purlins instead of extending past the eave arris.
  G('05 · 奉天殿 / 转角铺作与角梁',1)
  for sx in (-1,1):
   for sy in (-1,1):
    def hip(u,v,h0):
     return x+sx*(A+u),y+sy*(D+v),z+h0
    for base,reach in ((H-2.13,1.43),(.581*h,.75)):
     for i in range(3):
      u=.3*reach*(i+1);ht=base+.31+i*.49
      T(hip(-.13,-.13,ht+.02),hip(u+.24,u+.24,ht+.054),.209,_cRed,1,4)
      T(hip(u,-.30,ht+.081),hip(u,u+.07,ht+.081),.181,_cBlue,1,4)
      T(hip(-.30,u,ht+.081),hip(u+.058,u,ht+.081),.181,_cJade,1,4)
      X,Y,Z=hip(u,u,ht+.185)
      block(X,Y,Z,.38,.38,.235,_cRed,1)
      block(X,Y,Z+.151,.41,.41,.043,_cGreen,1)
      T(hip(u+.204,u+.204,ht+.047),hip(u+.242,u+.242,ht+.047),.12,_cBronze,1,4)
     for height,r,c in ((1.682,.208,_cRed),(1.813,.173,_cDark)):
      T(hip(-.29,reach,base+height),hip(reach,reach,base+height),r,c,1,6)
      T(hip(reach,-.29,base+height),hip(reach,reach,base+height),r,c,1,6)
    for U,V,W,R in ((1.22,1.22,H-.40,1.0),(1.52,.70,.654*h-.45,.76)):
     # Auxiliary cantilevers splay towards the upturned corner.
     for j in range(7):
      t=(j+1)/8
      upper=R<1
      length=5.51 if upper else 7.29
      pr=1.05 if upper else 2.76
      T(hip(U,V-.44+j*.065,W-.07),hip(U+t*(length-U),V+t*(pr-V),W+.76*t*t-.15),.139*R,_cRed,1,6)
 if name=='奉天门':
  for side in (-1,1):
   for a0,a1,t0 in ((0,.24,.29),(.36,.15,.17),(1.29,.12,.15),(1.48,.26,.31)):
    block(side*20.75,135,a0,13.5,t0*2,a1,stone)
   rails((14.3*side,134.68),(27.5*side,134.68),1.75,True)
   for j in range(11):
    block(7*side,159+4.5*(j+.5)/11,0,13.99,4.5/11,1.75*(11-j)/11,stone)
   T((14*side,159,1.94),(14*side,163.5,.19),.199,stone,2,10)
def wumen(modern=False):
 _cWumen(modern)
 if modern:return
 G('03 · 午门 / 券口石作与城台挑檐',1)
 for side in (-1,1):
  for y0,width,Q in ((14,80,11.95),(21,16,9.86)):
   for x0 in ((0,)if y0==14 else (-48,48)):
    for run,dz,t,c in ((.10,-.96,.11,'#716357'),(.19,-.87,.19,'#ad9f88'),(.28,-.29,.17,'#8f7c64'),(.39,-.14,.14,stone)):
     block(x0,side*y0,Q+dz,width,run*2,t,c)
    for j in range(round(width/2)):
     block(x0-width*.5+1+j*2,side*(y0+.14),Q-.786,1.987,.34,.431,'#b9a990')
  for x,w in ((0,8),(-15,7),(15,7),(-48,6),(48,6)):
   Y=(14 if abs(x)<40 else 21)*side
   r=w*.5
   for e in (-1,1):
    for a,t,c in ((0,.24,'#897a69'),(.24,.19,'#aa9a85'),(4.037,.213,'#a39079')):
     block(x+e*(r+.24),Y,a,.88,.58,t,c)
   for j in range(31):
    a,b=j*pi/31,(j+.989)*pi/31
    for R,K,t,c in ((r+.60,r+.73,.274,'#b5a58b'),(r+.75,r+.88,.188,'#7d6c58')):
     M('',[(x+s*cos(u),Y+side*o,4.25+s*sin(u))for o in(-.02,t)for s,u in ((R,a),(R,b),(K,b),(K,a))],[(0,1,5,4),(4,5,6,7),(5,1,2,6),(6,2,3,7),(3,0,4,7)],c,2)
def _stoneRail(x,y,length,z,full=True):
 n=round(length/2.18);w=length/n
 mid='#b4a891';cloud='#ccbea8';dusk='#928574'
 for j in range(n+1):
  a=x+j*w
  block(a,y,z,.274,.274,1.04,stone)
  for ht,t,d,c in ((.04,.18,.37,mid),(.22,.056,.342,cloud),(.891,.071,.318,mid),(.96,.117,.367,cloud)):
   block(a,y,z+ht,d,d,t,c)
  # Necked head and rounded lotus finial with a stone bead.
  for z0,z1,r0,r1,c in ((1.077,1.147,.128,.103,mid),(1.147,1.247,.106,.181,stone),(1.247,1.324,.179,.136,cloud),(1.324,1.395,.136,.045,stone)):
   T((a,y,z+z0),(a,y,z+z1),r0,c,2,10,r1)
  if not j:continue
  u=a-w*.5
  for h0,t,d,c in ((0,.166,.24,stone),(.165,.076,.192,cloud),(.239,.403,.116,mid),(.641,.063,.18,stone),(.703,.113,.227,cloud)):
   block(u,y,z+h0,w-.236,d,t,c)
  if full:
   for s in (-1,1):
    f=_Facade(u,y,z,(0,s))
    f.panel(0,.064,.446,w-.483,.345,dusk,2)
    f.panel(0,.072,.446,w-.579,.303,stone,2)
    f.boss(0,.083,.446,.174,.166,cloud,10,2)
    f.boss(0,.139,.446,.106,.101,mid,8,2)
    for e in (-1,1):
     f.boss(.356*e,.083,.446,.199,.083,mid,6,2)
     f.boss(.292*e,.131,.446,.104,.056,cloud,6,2)
def _ramp(y,z,run):
 def pt(u,v,h=0):return u,y-run+v*run,z-(1-v)*1.70+h
 def panel(a,b,h,c):
  M('',[pt(u,v,q)for q in(-.11,h)for u,v in ((a,0),(b,0),(b,1),(a,1))],[(0,1,5,4),(4,5,6,7),(5,1,2,6),(6,2,3,7),(3,0,4,7)],c,2)
 panel(-2,2,.147,'#ab9d89')
 for s in (-1,1):
  panel(s*1.77,s*2.08,.223,stone)
  panel(s*1.65,s*1.77,.182,'#c9bca4')
  T(pt(1.81*s,0,.228),pt(1.81*s,1,.228),.042,'#cfbea3',2,7)
  for i in range(4):
   # Stylized carved scrolling cloud rising along both sides of the path.
   for j in range(18):
    def cloud(t):
     a=t*2.56*pi
     return pt(s*(.87+(.92-.81*t)*cos(a)),(.51+i)/4+(.122-.104*t)*sin(a),.153)
    T(cloud(j/18),cloud((j+1)/18),.055,stone,2,7)
   for j in range(6):
    def tip(u):return pt(s*(.34+.67*u),(.26+i+.185*sin(pi*u))/4,.162)
    T(tip(j/6),tip((j+1)/6),.043,'#cdbba4',2,6)
 for m in range(38):
  def winding(t):return pt(.43*sin(t*4*pi),t,.176)
  T(winding(m/38),winding((m+1)/38),.087,'#cfbda4',2,7)
def terrace():
 G('05 · 奉天殿 / 须弥座、花栏、云纹御路',1)
 for j in range(3):
  z=1.7*(j+1);w=61-j*2.5;y=308.25+2.5*j
  run=3.5 if j==0 else 2.5
  for h,o,d,c in [(-1.667,.272,.188,stone),(-1.48,.178,.099,'#b8a98f'),(-1.381,.115,.091,'#9a8d76'),(-.521,.122,.139,'#ad9d84'),(-.38,.204,.091,stone),(-.292,.28,.275,stone)]:
   block(0,346,z+h,2*(w+o),2*(346-y+o),d,c)
  for s in (-1,1):
   for a,b in [(7,21),(29,w)]: 
    _stoneRail(a if s==1 else -b,y-.058,b-a,z,True)
    n=round((b-a)/3)
    for i in range(n):
     u=s*(a+(b-a)*(i+.5)/n)
     f=_Facade(u,y,z,(0,-1))
     f.box(0,.015,-1.285,(b-a)/n-.034,.079,.745,'#b5aa98',2)
     f.panel(0,.061,-.919,(b-a)/n-.302,.568,'#968774',2)
     f.panel(0,.082,-.919,(b-a)/n-.397,.491,stone,2)
     f.boss(0,.090,-.919,.249,.229,'#cabea8',10,2)
   rails((s*w,y),(s*w,377),z,j==2)
   for i in (10,14,18,32,36,40,44,48,52):
    block(s*i,y-.33,z-.45,.42,1.02,.29,stone)
    T((s*i,y-.74,z-.28),(s*i,y-.98,z-.39),.24,stone,2,8,.13)
    T((s*i,y-.98,z-.39),(s*i,y-1.08,z-.408),.129,'#a69580',2,8,.117)
    T((s*i,y-1.08,z-.408),(s*i,y-1.093,z-.414),.076,'#766856',2,8)
   for x,d in ((25,8),(4.5,5)):
    # Each landing meets the previous course. No second ramp stacked in front.
    for m in range(10):
     v=y-run*(1-(m+.5)*.1)
     block(x*s,v,z-1.703,d,run*.1,.17*(m+1),stone)
     block(x*s,v-run*.048,z-1.755+.17*(m+1),d,.048,.056,'#cabda8')
    for e in (-1,1):
     if x<10 and e<0:continue
     u=(x+d*.5*e)*s
     for H,r,c in ((.14,.206,'#b0a18a'),(.34,.108,stone)):
      T((u,y-run,z-1.7+H),(u,y,z+H),r,c,2,8)
     for m in range(4):
      v=y-run*(1-m/3);h=z-1.7*(1-m/3)
      block(u,v,h+.126,.278,.278,.76,stone)
      block(u,v,h+.833,.351,.351,.094,'#d0c1ae')
      T((u,v,h+.926),(u,v,h+1.113),.159,stone,2,9,.086)
     T((u,y-run,z-.924),(u,y,z+.776),.109,stone,2,9)
  _ramp(y,z,run)
