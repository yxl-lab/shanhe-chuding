from geo import *
import track, time
from track import ease
random.seed(1395)
gray='--gray' in sys.argv
g=Geometry()
B=g.box;M=g.mesh;T=g.tube;G=g.group
stone='#c1b9a7';red='#973e2a';brick='#706761';roof='#b87930';jade='#32595a';wood='#53251d';gold='#dfb363';ink='#3a3d3d';cornice='#713424'
def block(x,y,z,w,d,h,c=stone,k=2):
 B('',(x,y,z+h*.5),(w,d,h),c,k)
def edge(a,b,r,c=stone,k=2,n=7):
 T(a,b,r,c,k,n)
def terrain():
 G('01 · 地貌 / 宫城外')
 block(0,400,-8,12000,11000,4,'#5f6548',9)
 for x,y,w,d in [(0,-1200,4000,2300),(0,1850,4000,2000),(-1260,400,1600,940),(1260,400,1600,940)]:block(x,y,-4,w,d,3.78,'#687047',9)
 for j in range(4):
  nx=150;ny=21;vs=[]
  for b in range(ny):
   for i in range(nx):
    x=-6500+90*i;y=1020+j*860+b*46+160*cos(x*.0019+j)
    h=(45+340*math.exp(-((x-1610-j*520)/1650)**2)+37*cos(x*.002+j)+30*sin(x*.005-j)+9*sin(b+i*.8))
    vs.append((x,y,-8+h*math.sin(pi*b/(ny-1))**1.9*(.51+j*.18)))
  M('',vs,[(i,i+1,i+nx+1,i+nx) for i in range(nx*(ny-1))if (i+1)%nx],['#526246','#465a48','#3a534c','#344849'][j],9,True)
def plot():
 G('02 · 皇城 / 丹墀与铺墁',1)
 block(0,-536,-3,813,1133,3,'#998b7d',5);block(20,433,-3,773,770,3,'#988e7f',5)
 block(-394,437,-3,38,781,3,'#696b49',9)
 for x,w in ((0,7),(-13,4),(13,4),(-48,5),(48,5)):
  for y,d in [(-220,500),(191,286)]:block(x,y,0,w,d,.043,stone,6)
 for s in (-1,1):
  block(s*409,403,0,8,806,10,brick,4);block(s*235,0,0,345,10,10,brick,4)
 block(0,804,0,826,9,10,brick,4)
 for x,y,w,d in [(0,39,850,18),(-371,430,9,780),(0,-31,956,22),(-440,399,28,920),(440,399,28,920),(0,841,920,30)]:
  if y==-31:continue
  block(x,y,-3.9,w,d,2.1,'#447273',8)
def plinth(x,y,z=0,modern=True):
 block(x,y,z-.15,1.8,1.8,.51,'#8e8876',10)
 T((x,y,z+.36),(x,y,z+.5),.76,'#a19a85',10,48,.72)
 if not modern:T((x,y,z+.50),(x,y,z+10),.63,red,1,40)
def wumen(modern=False):
 G('07 · 午门 / 遗址' if modern else '03 · 午门与两掖',2 if modern else 1)
 for x,w in [(0,8),(-15,7),(15,7)]+([] if modern else [(-48,6),(48,6)]):
  top=12 if abs(x)<40 else 10
  d=28 if abs(x)<40 else 42
  r=w/2;h=4.25;N=16
  for j in range(N):
   def arch(i,a):return x+a*cos(i*pi/N),h+a*sin(i*pi/N)
   u,v=arch(j,r);l,m=arch(j+1,r)
   M('',[(u,-d/2,v),(l,-d/2,m),(l,d/2,m),(u,d/2,v)],[(0,1,2,3)],'#4a4239',4)
   for s in [-1,1]:
    q=s*d/2
    M('',[(u,q,v),(l,q,m),(l,q,top),(u,q,top)],[(0,1,2,3)],brick,4)
 for a,b in [(-40,-18.5),(-11.5,-4),(4,11.5),(18.5,40)]+([] if modern else [(-58,-51),(-45,-40),(40,45),(51,58)]):
  side=abs(a+b)>80
  block((a+b)/2,0,0,b-a,42 if side else 28,10 if side else 12,brick,4)
 block(0,0,11.88,80,28,.25,brick,4)
 if modern:return
 hall('午门正楼',0,0,12,66,23,18,9,True)
 for s in (-1,1):
  block(s*58,-39,0,11,95,11,brick,4)
  for y in (0,-74):hall('午门阙楼',s*58,y,11,18,18,13,3,True)
  hall('雁翅',s*58,-37,11,10,56,6,3)
def bridges(modern=False):
 G('08 · 内河桥址' if modern else '04 · 内五龙桥',2 if modern else 1)
 for i in range(-2,3):
  x=i*14;w=9 if not i else 6
  for j in range(-10,10):
   y=39+j;z=.85-.0085*j*j
   block(x,y+.5,z-.58,w,1,.59)
   for s in (-1,1):block(x+s*(w/2-.18),y+.5,z,.27,1,.8)
def hall(name,x,y,z,w,d,h,bays=5,double=False,gate=False,col=roof):
 G('05 · '+name,1)
 if gate:
  for s in (-1,1):block(x+s*(w/4+1.5),y,z,w/2-3,d*.72,h*.56,red)
 else:block(x,y,z,.83*w,.76*d,h*.58,red)
 for i in range(1+double):
  a=w/2-i*2;b=d/2-i*2;v=z+h*(.48+.24*i);q=z+h*(.72 if double and not i else 1)
  r=max(a-b,0);l=max(b-a,0)
  M('',[(x-a,y-b,v),(x+a,y-b,v),(x+a,y+b,v),(x-a,y+b,v),(x-r,y-l,q),(x+r,y+l,q)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],col,7)
def center():
 for x,y,w,d in [(0,346,122,75.5),(0,409,71,58),(0,462,116,61)]:
  G('05 · 三殿工字台基',1)
  for j in range(3):block(x,y,j*1.7,w-5*j,d-5*j,1.7)
 if gray:plinth(*track.S,5.1,False)
 hall('奉天殿',0,346,5.1,87,44,30,9,True)
 hall('华盖殿',0,409,5.1,34,34,21,5)
 hall('谨身殿',0,462,5.1,78,40,26,9,True)
 for s in (-1,1):
  hall('文楼' if s==1 else '武楼',s*110,237,0,24,48,23,3,True)
  hall('文华殿' if s==1 else '武英殿',s*270,270,0,55,31,18,7,True)
  hall('文华门' if s==1 else '武英门',s*270,156,0,31,18,10,5,False,True)
  for y,d in ((42,84),(148,104),(309,90),(397,63),(478,48)):
   hall('东西连廊',s*114,y,0,8,d,6,3,False,False,ink)
  for y in (346,462):hall('中门' if y==346 else '后门',s*80,y,0,25,20,12,3,False,True)
  hall('顺门',s*113,79,0,13,25,11,3)
  hall('华门',s*407,108,10,17,44,13,5)
  hall('东角门' if s==1 else '西角门',s*64,147,0,28,18,12,5,False,True)
  for x,w in ((s*40,22),(s*96,37)):hall('门廊',x,147,0,w,8,6,5,False,False,ink)
  G('05 · 禁垣',1);block(s*260,156,0,290,2,5,red,11)
 hall('奉天门',0,147,0,61,30,21,7,True,True)
 for name,y,w,d,h in [('乾清门',557,43,19,13),('乾清宫',657,61,34,22),('坤宁宫',720,54,28,18),('玄武门',804,41,15,13)]:
  hall(name,0,y,10 if y==804 else 0,w,d,h,7,h>17)
 for name,x,y in [('春和殿',-270,720),('柔仪殿',270,720),('奉先殿',270,560)]:hall(name,x,y,0,51,28,17,7)
 for s in (-1,1):
  for x in (107,158):
   for y in (636,674,712):hall('内廷院落',s*x,y,0,36,18,11,5)
 hall('端门',0,-280,0,66,29,26,5,True,True)
def today():
 G('07 · 遗址公园 / 现代',2)
 block(0,300,-2.9,962,1200,2.88,'#516337',9)
 block(0,218,-.02,1600,40,.06,ink,6)
 plinth(*track.S);wumen(True);bridges(True)
 G('08 · 中山东路 / 街廓',2)
 for i in range(400):
  x,y=random.choice([-1,1])*random.uniform(120,990),random.uniform(-500,1190)
  if abs(y-218)>46:block(x,y,0,37,30,random.uniform(15,80),'#c5beb0',12)
def people():
 G('06 · 东掖门 / 行进',1,0);T((0,0,0),(0,0,1.82),.27,red,0,10,.18)
 G('06 · 班列',1)
 for s in (-1,1):
  for i in range(7):
   for j in range(4):
    x=s*(10+1.8*j);y=285-2.2*i
    T((x,y,0),(x,y,1.8),.26,red,0,8,.17)
def run():
 terrain();plot();wumen();bridges();center();today();people()
 path='tmp/gray' if gray else os.getenv('CITY_PREFIX','assets/city')
 if not gray:exec(open('scripts/watermesh.py').read(),globals())
 if not gray:
  import joinery4, dew
  dew.build(g);joinery4.build(g)
  import court7;court7.build(globals())
  import wing8;wing8.build(g)
  import west8;west8.build(g)
 ids=g.save(path,[],gray);track.record(path)
 if gray:
  with open(path+'.ani','wb')as f:
   for i in range(3600):np.array([I,tr(48,min(-9,-36.3+max(0,i/24-18)*.918),.06)],'f').transpose(0,2,1).tofile(f)
 else:animate(ids,path)
if not gray:
 exec(open('scripts/detail.py').read())
run()
