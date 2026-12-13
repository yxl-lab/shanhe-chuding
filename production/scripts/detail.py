# Executed by palace.py after layout is declared. All sizes in metres.
import actors
uniform=random.uniform
choice=random.choice
def tint(c,d):return tuple(min(255,int(d*x)) for x in rgb(c))
def plinth(x,y,z=0,modern=True):
 col='#918670' if modern else '#c6b8a2'
 if modern:
  vs=[];fs=[];n=160
  for j,(r,h) in enumerate([(1,-.1),(1,.27),(.99,.318),(.974,.345),(.93,.36)]):
   for i in range(n):
    a=i*pi*2/n;ca,sa=cos(a),sin(a);w=.9*r/(abs(ca)**22+abs(sa)**22)**(1/22)+uniform(-.007,.007)
    vs.append((x+w*ca,y+w*sa,z+h+(uniform(-.006,.006) if j!=4 else 0)))
    if j:
     k=j*n+i;l=j*n+(i+1)%n;fs.append((k-n,l-n,l,k))
  M('',vs,fs,col,10,True);M('',vs+[(x,y,z+.36)],[(5*n,4*n+i,4*n+(i+1)%n)for i in range(n)],col,10)
  for i in range(7):
   h=[.349,.377,.43,.47,.496,.505,.506,.506][i];e=[.349,.377,.43,.47,.496,.505,.506,.506][i+1]
   T((x,y,z+h),(x,y,z+e),[.764,.75,.737,.728,.708,.69,.68][i],col,10,128,[.75,.737,.728,.708,.69,.68,.67][i])
 else:
  block(x,y,z,1.8,1.8,.34,col)
  T((x,y,z+.34),(x,y,z+.50),.76,col,2,36,.72)
def rails(a,b,z,detail=False):
 x,y=a;dx=b[0]-x;dy=b[1]-y;d=math.hypot(dx,dy);N=round(d/2.16);sx=dx/N;sy=dy/N
 for i in range(N+1):
  X=x+i*sx;Y=y+i*sy
  block(X,Y,z,.26,.26,1.17)
  if detail:
   block(X,Y,z+.95,.36,.36,.12)
   T((X,Y,z+1.07),(X,Y,z+1.33),.21,stone,2,8,.075)
  if i:
   for h,l,w in [(0,.19,.24),(.19,.52,.116),(.71,.13,.21)]:block(X-sx*.5,Y-sy*.5,z+h,abs(sx)+w,abs(sy)+w,l,'#b9ac96' if h==.19 else stone)
def steps(x,y,z,w,d,h,n):
 for j in range(n):
  block(x,y-d*(n-j-.5)/n,z,w,d/n+.01,h*(j+1)/n)
 for s in [-1,1]:
  edge((x+s*w/2,y-d,z+.21),(x+s*w/2,y,z+h+.21),.21,stone,2,8)
def terrace():
 G('05 · 须弥座与栏板 / 奉天殿',1)
 for j in range(3):
  z=1.7*(j+1);w=61-j*2.5;y=308.25+2.5*j
  for h,o,d,c in [(-1.61,.3,.18,stone),(-1.32,.12,.14,'#938471'),(-.45,.12,.13,'#978974'),(-.28,.28,.28,stone)]:
   block(0,346,z+h,2*(w+o),2*(346-y+o),d,c)
  for s in [-1,1]:
   for a,b in [(7,21),(29,w)]:rails((s*a,y-.05),(s*b,y-.05),z,True)
   rails((s*w,y),(s*w,377),z,j==2)
   for i in [10,14,18,32,36,40,44,48,52]:
    block(s*i,y-.33,z-.45,.42,1.02,.29,stone)
    T((s*i,y-.74,z-.28),(s*i,y-.98,z-.39),.24,stone,2,8,.13)
   for x,d in [(25,8),(4.5,5)]: steps(x*s,y,z-1.7,d,3.5 if not j else 2.5,1.7,10)
  for s in [-1,1]:M('',[(-2,y-3.55,z-1.52),(2,y-3.55,z-1.52),(2,y,z+.2),(-2,y,z+.2)],[(0,1,2,3)],stone,2)
def frame(x,y,z,b,h,face,depth,door=True):
 horiz=face[0]==0
 def piece(u,v,H,w,d,ht,c,k=1):
  if horiz:block(x+u,y+face[1]*v,z+H,w,d,ht,c,k)
  else:block(x+face[0]*v,y+u,z+H,d,w,ht,c,k)
 piece(0,0,0,b,.42,h,wood)
 for i in range(6):
  u=b*((i+.5)/6-.5)
  piece(u,.234,.1,b/6-.12,.1,h*.33,red)
  piece(u,.24,h*.38,b/6-.13,.1,h*.49,'#49302a')
  piece(u,.258,h*.89,b/6-.13,.1,h*.095,'#6d3025')
  piece(u-b/12,.32,0,.095,.16,h,red)
  for j in range(-1,2):piece(u+j*b/24,.33,h*.385,.038,.06,h*.48,'#a45130')
 for j in range(15):piece(0,.34,h*(.38+j*.034),b,.06,.049,'#a85b36')
 for j in (.02,.31,.357,.87,.98):piece(0,.32,h*j,b,.18,.12,red)
def bracket(x,y,z,s,d,a,intense):
 def b(u,v,h,w,l,t,c):
  # Apply the local unit to both centres and sections so the joints stay together.
  X=x+a*(u*d[1]+v*d[0]);Y=y+a*(u*d[0]+v*d[1])
  block(X,Y,z+h*a,(w if d[1] else l)*a,(l if d[1] else w)*a,t*a,c,1)
 b(0,0,0,.69,.72,.42,'#376264')
 for j in range(3):
  h=.36+j*.49;v=j*.48;c=['#38635f','#784033','#315358'][j];w=1+j*.53
  b(0,v-.14,h,.28,1.7+.08*j,.28,c);b(0,v,h+.06,w+.32,.30,.21,c)
  for side in (-1,1):
   b(side*w*.50,v,h+.22,.34,.38,.25,'#932f1c')
   if intense:b(side*w*.5,v,h+.18,.4,.39,.07,gold)
  b(0,v+.49,h+.26,.41,.36,.19,'#275058')
  if intense:
   b(0,v+.74,h+.04,.245,.06,.18,'#e2bd76')
   b(0,v+.755,h+.1,.12,.062,.065,'#4a2820')
def canopy(x,y,z,w,d,h,col,quality,skirt=False):
 # map the four roof planes into trapezoids; match hip corners exactly
 a=w*.5;b=d*.5;ra=max(a-b,0);rb=max(b-a,0)
 if skirt:ra=a-min(5.6,b*.56);rb=b-min(5.6,b*.56)
 s=min(w,d);rise=min(s*.048,h*.46)
 for axis in (0,1):
  for side in (-1,1):
   q,r,t,l=(a,ra,b,rb)if not axis else(b,rb,a,ra)
   if q<=0:continue
   def at(u,v,e=0):
    span=q+(r-q)*v;X=span*u;Y=side*(t+(l-t)*v)
    Z=z+h*(.56*v+.44*v*v)+rise*(abs(u)**max(3,q*.42))*(1-v)**2.2+e
    return (x+X,y+Y,Z) if not axis else(x+Y,y+X,Z)
   nx=[5,12,28,52][quality];ny=[2,4,9,14][quality];vs=[at(2*i/nx-1,j/ny) for j in range(ny+1) for i in range(nx+1)]
   fs=[(k,k+1,k+nx+2,k+nx+1)for k in range(ny*(nx+1))if k%(nx+1)!=nx]
   M('',vs,fs,col,7 if not axis else 15,True)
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
    num=round(2*q/.32)
    for i in range(num):
     u=(2*i+1)/num-1
     X,Y,Z=at(u,0,.028)
     v=(X-.23*axis*side,Y-.23*(1-axis)*side,Z+.02)
     T((X,Y,Z),v,.107,tint(col,.79),7,7)
     if quality>=3:
      T((X+.025*axis*side,Y+.025*(1-axis)*side,Z),at(u,.07,.05),.092,tint(col,1.09),7,6)
      T((X,Y,Z-.38),at(u,.26,-thick*.99),.118,red,1,6)
      T((X,Y,Z-.4),(X+.039*axis*side,Y+.039*(1-axis)*side,Z-.40),.09,'#f0d4a2',1,7)
 if skirt:return
 if ra+rb>.05:
  ht=min(.84,s*.025)
  block(x,y,z+h-.10,2*ra+ht,2*rb+ht,ht,col,7)
  if quality:
   for sign in (-1,1):
    X=x+ra*sign;Y=y+rb*sign;Z=z+h;v=ht
    for j in range(7):
     f=j/7
     T((X,Y,Z+v*.44),(X+sign*(.21-.61*f)*v,Y,Z+v*.91),(.84-.55*f)*v,col,7,8,(.8-.56*f)*v)
     X+=sign*(.21-.61*f)*v;Z+=v*.42
 else:
  for j in range(5):T((x,y,z+h+j*.46),(x,y,z+h+(j+1)*.46),[.99,.67,.82,.48,.25][j],gold,3,12,[.72,.85,.48,.24,.06][j])
def hall(name,x,y,z,w,d,h,bays=5,double=False,gate=False,col=roof):
 G('05 · '+name,1)
 close=name in ('奉天殿','东角门','奉天门','午门正楼','午门阙楼','文楼','武楼')
 quality=3 if name=='奉天殿' else 2 if close or name in ('华盖殿','谨身殿','西角门') else 1
 isgal=name in ('东西连廊','门廊','雁翅','内廷院落')
 H=h*(.404 if double else .51);t=min(.61,h*.021);eave=min(w*.13,d*.14,h*.14)
 A=w/2-eave;D=d/2-eave;N=bays if w>=d else max(1,round(2*A/5));L=max(1,round(2*D/6))
 if name=='奉天殿':A=36;D=19;L=5
 if name=='华盖殿':A=D=13;L=N=5
 k=H/12
 if not gate and not isgal:
  block(x,y,z,max(.7,2*A-eave*1.5),max(.7,2*D-eave*1.5),H,wood,1)
 elif gate:
  for s in (-1,1):block(x+s*(A/2+2.4),y,z,A-4.8,max(.5,2*D-1),H,red,1)
 if gate:
  for sign in (-1,1):
   for side in (-1,1):
    U=(A+4.8)/2;Y=y+side*(D-.455);width=A-4.8
    for j in range(1+int(width/1.45)):
     X=x+sign*(4.8+width*j/(1+int(width/1.45)))
     block(X,Y,z,.119,.14,H*.766,'#642820',1)
    for j in range(4):
     block(x+sign*U,Y,z+H*(.07+j*.208),width,.19,.167,red,1)
    if close:
     for j in range(1,round(width/.71)):
      for l in range(7):
       X=x+sign*(4.8+.71*j);Z=z+H*(.13+.078*l)
       T((X,Y,Z),(X,Y+.128*side,Z),.077,'#b7833d',3,7,.041)
 if name=='奉天门':
  steps(0,135,0,28,4.5,1.75,11)
  block(0,147,0,55,24,1.75)
 if name=='奉天殿':terrace();G('05 · 奉天殿外檐',1)
 for axis in (0,1):
  for sign in (-1,1):
   size,offset,num=(A,D,N)if not axis else(D,A,L)
   if isgal and offset>size:continue
   v=(sign*axis,sign*(1-axis));ww=2*size/num
   X=x+offset*v[0];Y=y+offset*v[1]
   def box(z0,depth,height,c,o=0):
    block(X+v[0]*o,Y+v[1]*o,z+z0*k,depth*k if axis else 2*size+t,2*size+t if axis else depth*k,height*k,c,1)
   box(8.95,.84,1.18,red)
   box(9.12,.88,.65,jade)
   box(9.65,.92,.08,gold);box(9.83,.99,.10,'#296061')
   box(11.49,.9,.6,red,k*1.3)
   box(11.68,.94,.12,gold,k*1.3)
   for i in range(num+1):
    u=ww*i-size;xx=X+u*(1-axis);yy=Y+u*axis
    if not(axis and i in (0,num)) and not(gate and not axis and abs(u)<2.4):
     if name=='奉天殿':plinth(xx,yy,z,False)
     T((xx,yy,z+.03),(xx,yy,z+H*.82),t,red,1,28 if close else 9,t*.91)
     T((xx,yy,z),(xx,yy,z+.39*k),t*1.34,stone,2,14 if close else 7)
     if close:
      for zz,c in ((.55,'#733729'),(8.88,gold),(9.03,wood)):T((xx,yy,z+k*zz),(xx,yy,z+k*(zz+.11)),t*1.04,c,3,16)
    if close:
     bracket(xx,yy,z+9.93*k,sign,v,k,quality==3)
     if i<num and ww>4:
      bracket(xx+ww/2*(1-axis),yy+ww/2*axis,z+9.93*k,sign,v,k*.88,False)
    if i<num and not isgal and not gate and (close or name in ('华盖殿','谨身殿')):
     frame(xx+ww/2*(1-axis)-v[0]*eave*.74,yy+ww/2*axis-v[1]*eave*.74,z,ww,H*.76,v,eave)
 if double:
  canopy(x,y,z+H,w,d,h*.125,col,quality,True)
  high=h*.654
  # Recess the square towers’ upper storey so that the bracket arms seat under the 14.5m roof.
  if name=="午门阙楼":A=D=6.08
  block(x,y,z+H,2*A-.52,2*D-.52,high-H,red,1)
  for a,c in [(.50,wood),(.55,jade),(.62,gold),(.64,jade)]:block(x,y,z+h*a,2*A+.28,2*D+.28,h*(.048 if a in (.50,.55) else .013),c,1)
  for axis in (0,1):
   for sign in (-1,1):
    size,offset,num=(A,D,N)if not axis else(D,A,L)
    for i in range(num+1):
     U=-size+2*size*i/num
     xx=x+(U if not axis else offset*sign);yy=y+(U if axis else offset*sign)
     T((xx,yy,z+H),(xx,yy,z+high),t*.76,red,1,10)
     if close:
      bracket(xx,yy,z+h*.581,sign,(sign*axis,sign*(1-axis)),k*.8,quality==3)
      if i<num:
       bay=2*size/num
       for j in range(1,15):
        pos=U+bay*j/15
        X=x+(pos if not axis else (offset+.16)*sign);Y=y+(pos if axis else (offset+.16)*sign)
        block(X,Y,z+h*.55,.087,.087,h*.046,'#905237',1)
       for ht in (.548,.594):
        X=x+(U+bay/2 if not axis else (offset+.18)*sign);Y=y+(U+bay/2 if axis else (offset+.18)*sign)
        block(X,Y,z+h*ht,.095 if axis else bay,bay if axis else .095,.064,gold,3)
  canopy(x,y,z+high,w-3.5,d-3.5,h-high,col,quality)
 else:canopy(x,y,z+H,w,d,h-H,col,quality)
def bridges(modern=False):
 G('08 · 内河桥址' if modern else '04 · 内五龙桥',2 if modern else 1)
 for i in range(-2,3):
  x=i*14;w=9 if not i else 6
  def top(y):return .09+.81*max(0,1-(y/10)**2)
  def arch(y):return -2.06+2.12*math.sqrt(max(0,1-(y/8.5)**2))
  for s in (-1,1):
   xx=x+s*w/2
   for j in range(40):
    a=j*.5-10;b=a+.5
    M('',[(xx,39+a,arch(a)),(xx,39+b,arch(b)),(xx,39+b,top(b)),(xx,39+a,top(a))],[(0,1,2,3)],tint(stone,uniform(.87,1)),2)
    if s==1:
     for f in (top,arch):M('',[(x+o*w/2,39+y,f(y)) for o,y in [(-1,a),(-1,b),(1,b),(1,a)]],[(0,1,2,3)],tint('#beb4a1',uniform(.95,1)),2)
   for j in range(-6,7):
    l=10/6;y=j*l;X=xx-.18*s;Z=top(y)
    block(X,39+y,Z,.32,.32,.94)
    for h,d,r,r1 in [(.91,.07,.25,.25),(.98,.17,.17,.23),(1.15,.12,.23,.16),(1.27,.14,.16,.03)]:
     T((X,39+y,Z+h),(X,39+y,Z+h+d),r,stone,2,12,r1)
    if j<6:
     for h,r in [(.085,.14),(.21,.062),(.59,.053),(.76,.103)]:edge((X,39+y,Z+h),(X,39+y+l,top(y+l)+h),r,stone,2,10)
     for b in range(1,8):
      q=y+b*l/8;block(X,39+q,top(q)+.22,.093,.079,.41)
 for s in(-1,1):
  block(0,39+s*9.02,-2.75,199,1,2.83,'#827b72',4)
  if not modern:
   for i in (-1,1):rails((i*31.5,39+s*9.41),(i*105,39+s*9.41),.08)
oldgate=wumen
def wumen(modern=False):
 oldgate(modern)
 G('08 · 午门残券' if modern else '03 · 午门券石',2 if modern else 1)
 for x,w in [(0,8),(-15,7),(15,7)]+([] if modern else [(-48,6),(48,6)]):
  h=4.25;r=w*.5;D=14 if abs(x)<40 else 21
  for side in (-1,1):
   y=side*D
   for s in (-1,1):
    for j in range(11):
     block(x+s*(r+.267),y,j*h/11,.62,.35,h/11-.011,tint('#867e71',uniform(.86,1.14)))
    if not modern:
     X=x+s*(r-.19)
     block(X,y*.69,0,.36,5,5.21,'#692b1e',1)
     for j in range(9):
      for i in range(8):
       T((X,y*.69-2.11+.6*i,.36+.55*j),(X-.267*s,y*.69-2.11+.6*i,.36+.55*j),.086,'#ac813b',3,8,.046)
     for z0 in (.1,5.09):block(X,y*.69,z0,.42,5.05,.088,'#a67836',3)
   for j in range(23):
    u=j*pi/23;v=(j+.986)*pi/23;rad=r-.06
    M('',[(x+R*cos(q),y+side*t,h+R*sin(q)) for t in (-.06,.21) for R,q in [(rad,u),(rad,v),(r+.62,v),(r+.62,u)]],[(0,1,5,4),(4,5,6,7),(5,1,2,6),(6,2,3,7),(3,0,4,7)],tint('#9d9485',uniform(.85,1.08)),2)
 for s in(-1,1):
  block(0,s*13.8,11.42,80,.8,.74,stone if not modern else brick,2)
  if not modern:
   rails((-40,s*13.73),(40,s*13.73),12.08)
   block(58*s,-39,10.5,12,95,.54,stone)
   block(48*s,0,9.74,10,42,.33,stone)
   for j in range(6):block(s*(41+j*1.4),-20.68,10,1,.67,.8,brick,4)
def tree(x,y,size):
 T((x,y,0),(x,y,size*.74),size*.039,'#423728',1,5,size*.026)
 for j in range(3):
  X=x+uniform(-.2,.2)*size;Y=y+uniform(-.2,.2)*size;z=size*uniform(.53,.83);r=size*uniform(.18,.33)
  c=choice(['#495537','#5a613a','#52563a','#374630','#686b3f'])
  vs=[(X+r*cos(i*1.047)*uniform(.72,1.2),Y+r*sin(i*1.047),z+r*uniform(-.44,.34))for i in range(6)]+[(X,Y,z+r),(X,Y,z-r)]
  M('',vs,[(i,(i+1)%6,6)for i in range(6)]+[((i+1)%6,i,7)for i in range(6)],c,16,True)
def hut(x,y,w,d,z,h,c,level=0):
 block(x,y,z,w-.7,d-.7,h*.7,'#8e7760' if level else '#a49a88',11)
 canopy(x,y,z+.69*h,w,d,h*.31,c,0)
def estate(x,y,w,d,count):
 G('05 · 禁内院落',1)
 block(x,y,.01,w,d,.09,'#a9957c',5)
 for s in (-1,1):
  block(x+s*w*.5,y,.02,1.5,d,4,red,11)
  block(x+s*w*.5,y,4.02,2,d,.42,ink,7)
  block(x,y+s*d*.5,.02,w,1.5,4,red,11)
  block(x,y+s*d*.5,4.02,w,2,.42,ink,7)
  if count>0:
   for j in range(count):
    xx=x+s*(w/2-12);yy=y+(j-(count-1)/2)*d*.75/count
    hut(xx,yy,14,min(43,d*.63/count),.13,9,choice([ink,roof,'#59544b']),1)
    tree(xx-13*s,yy+14,uniform(6,12))
 for i in range(8):
  xx=x+choice([-1,1])*uniform(w*.5+4,w*.5+16)
  yy=y+uniform(-d*.55,d*.55)
  if 125<abs(xx)<133 and 605<yy<748:xx=math.copysign(72,xx)
  tree(xx,yy,uniform(5,14))
oldcenter=center
def center():
 oldcenter()
 G('02 · 甬道与城垣',1)
 for s in (-1,1):
  block(0,39+s*15,.005,184,6,.047,stone,6)
  block(64*s,102,.01,5,88,.04,stone,6)
  block(64*s,181,.01,5,67,.04,stone,6)
  for x,y,w,d in [(s*409,403,10,806),(s*235,0,345,10),(s*66,804,640,10)]:block(x,y,9.85,w,d,.4,'#726960',4)
 for s in (-1,1):
  estate(s*270,264,146,190,3)
  estate(s*270,710,131,98,1)
  estate(s*135,673,105,141,0)
  for j in range(4):
   estate(s*165,192+j*85,52,72,0)
   for l in (-1,1):hut(s*165,192+j*85+15*l,32,14,.12,8,ink)
  for i in range(4):
   for j in range(3):
    x=s*(162+55*i);y=32+44*j
    if j==0:continue
    hut(x,y,38,19,.1,9,'#535150')
  for j in range(8):hut(372 if s>0 else -391,193+72*j,19,48,.1,9,ink)
  for j in range(3):
   x=s*(234+j*47);hut(x,409,39,19,.1,10,roof);hut(x,451,37,21,.1,11,ink)
  for i in range(108):
   tree(s*uniform(140,358),choice([uniform(477,485),uniform(619,632),uniform(776,790)]),uniform(6,14))
 estate(270,553,153,123,2);estate(0,654,137,229,2)
 for x in (-300,-244,-190):estate(x,552,47,112,0);hut(x,561,34,19,.1,11,ink)
 for s in (-1,1):
  hall('阙角',s*408,803,10,19,19,14,3,True)
  hall('阙角',s*408,0,10,19,19,14,3,True)
  estate(256*s,-255,242,297,4)
  for i in range(3):hall('皇城外朝配殿',256*s,-172-i*73,0,54,27,16,7)
  for j in range(2):
   G('02 · 皇城景深 / 绵延坊巷',1)
   for i in range(35):
    for q in range(14):
     x=s*(495+j*407+q*29+uniform(-4,4));y=i*39-306+uniform(-3,3)
     if i%10==0 or q%6==0:tree(x,y,uniform(7,17));continue
     hut(x,y,uniform(14,25),uniform(9,14),-.21,uniform(5,10),choice([ink,'#635c51','#525553']))
     hut(x,y+16,uniform(12,21),10,-.21,uniform(4,6),ink)
 G('02 · 北郊山麓',1)
 for j in range(7):
  for i in range(49):
   x=-938+39*i+5*sin(i*93.7+j*71.5);y=889+j*37+6*cos(i*66.1+j*85.5)
   w=uniform(19,34);h=uniform(7,13)
   if cos(i*127.31+j*56.28)>.13:hut(x,y,w,15,0,h,ink)
   elif cos(i*33.42)<.38:hut(x,y,16,24,0,h*.64,'#645744')
   tree(x+12*cos(i*183.37+j),y+14,uniform(8,19))
 # Slow courtyards, groves and off-axis gardens. No trees on the ceremonial centre line.
 G('02 · 坊间林木',1)
 for i in range(1090):
  X=choice([-1,1])*uniform(478,1360);Y=uniform(-330,1140)
  tree(X,Y,uniform(7,17))
 for i in range(290):
  X=uniform(-1060,1120);Y=uniform(878,1360)
  tree(X,Y,uniform(9,19))
 for sign in (-1,1):
  G('02 · 东西苑木与仪道',1)
  for i in range(136):
   X=sign*choice([131,135,350,357,389 if sign>0 else 354])+uniform(-3,3);Y=uniform(70,795)
   if abs(Y-156)>12 and abs(Y-108)>15:tree(X,Y,uniform(6,14))
  for X in (134,357):
   block(sign*X,389,.025,15,700,.074,'#66704a',9)
  for i in range(10):
   X=sign*(155+i*20)
   for j in (57,70):tree(X,j,uniform(6,12))
  for X in (42,91):
   block(sign*X,228,.02,3,145,.041,stone,6)
  for Y in (346,462):block(sign*86,Y,.01,57,5,.052,stone,6)
  for Y in (202,297):block(sign*59,Y,.01,106,4,.054,stone,6)
  for Y in (345,462):
   for X in (65,96):block(sign*X,Y,.01,11,2,4.3,red,1)
  for Y in (318,371,437,487):
   for X in (67,96):
    hut(sign*X,Y,14,13,.12,7,ink)
def today():
 G('07 · 首尾 / 石础',2);plinth(*track.S);wumen(True);bridges(True)
 import park;park.modern(g)
paths=[]
def people():
 def add(v,x,y,z=0,r=0,mode='still',scale=1):
  i=len(paths)
  G('06 · '+('早朝主角' if not i else ('执事' if v==4 else '班列')+str(v)),1,i)
  actors.build(g,v,int(i>0));paths.append((x,y,z,r,mode,scale,uniform(0,2*pi)))
 add(0,48,-36.30,.054,0,'hero')
 for s in (-1,1):
  for x,y,r in [(48+s*2.25,-22,-s*pi/4),(48+s*2.27,22,-s*2.3),(64+s*3,136,-s*1.8),(25+s*3,302,-s*pi/5),(s*7,303,pi)]:
   add(4,x,y,0,r,scale=uniform(.94,1.04))
  for i in range(6):
   for j in range(4):add((i//2),s*(9.3+1.85*j)+uniform(-.12,.12),284-i*2.34+uniform(-.23,.23),.01,uniform(-.03,.03),'queue',uniform(.936,1.045))
  for j in range(5):add(1,49.53*s+uniform(-.17,.17),-17+5.6*j,.055,0,'early')
  for j in range(5):add(1 if s==1 else (2,0,1,2,0)[j],(28 if s==1 else 14)+uniform(-1,1),(34 if s==1 else 39.85)+2.6*j,0,0,'bridge')
  for j in range(7):add(choice([2,1,0]),64*s+uniform(-1.3,1.3),92+j*3.16,.06,0,'late')
def animate(ids,path):
 actors.animate(ids,path,paths)

exec(open('scripts/carving.py').read())
exec(open('scripts/craft.py').read())
exec(open('scripts/land.py').read())
exec(open('scripts/atelier.py').read())
exec(open('scripts/botany.py').read())
