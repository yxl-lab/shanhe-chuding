"""V8 physical camera paths. All times here are presentation seconds."""
from geo import *
import take6 as old
from take6 import S,ease,soft,curve,polar,look
starts=[0,20,26,44,51,58,64,72,78,87,92,96,100,104,109,120,127,142,150]
handles=[0,0,.28,.44,.28,.18,.26,.16,0,.18,.135,.15,.16,.14,.22,.39,.45,.75,0]
labels=['石础入明','晨光过午门','东掖门','门内见五桥','桥下水光','莲瓣望柱','穿东角门','班列之间','奉天殿初现','殿前列班','云龙望柱','柱廊','柱头铺作','瓦当与滴水','外朝与内廷','御道留白','南京中轴','石上余晖']
def idx(t):return max(0,min(len(starts)-2,sum(a<=t for a in starts)-1))
def present(t):return int(t<15.5 or t>=138)
def light(i,t):
 i+=1
 if i<2:return t-5
 if i==2:return 15.12+.13*(t-20)
 if i<=5:return t-11
 if i==6:return 42.2+.67*(t-58)
 if i==7:return t-17
 if i==8:return 55.1+.80*(t-72)
 if i<=15:return t-23
 if i==16:return 96.04+.11*(t-120)
 return t-30
def take(i,t):
 a,b=starts[i:i+2];u=(t-a)/(b-a)
 i+=1
 v=u-.29*sin(2*pi*u)/(2*pi)
 if i==1:
  # Continuous dolly in plinth coordinates. Each era has its own ground datum.
  w=t/20
  ang=-.46+1.02*w
  rad=3.32-1.96*w+.18*w*w
  rise=5.1 if t>=15.5 else 0.
  e=(-36+rad*sin(ang),327-rad*cos(ang),rise+.997+.24*w+.29*w*w)
  aim=(-35.84-.155*w,326.56+.37*w,.485+rise+.064*w+1.71*ease((t-15.26)/5.38))
  return look(e,aim,48.5+1.6*ease(w))
 if i==2:
  eye=curve([(19.3,-83.5,2.4),(15.6,-77.4,2.82),(9.9,-70.5,3.07),(5.6,-65.2,3.34)],v)
  return look(eye,(-2,-.75,18.5-2.9*v),77.-5.5*v)
 if i==6:
  e=curve([(32.77,36.65,1.24),(32.45,37.11,1.30),(32.21,37.84,1.61),(32.14,38.18,1.89)],v)
  return look(e,curve([(30.94,38.24,1.36),(30.84,39.08,2.06)],v),42.-1.5*v)
 if i==7:
  e=curve([(62.8,129.6,1.53),(63.1,133,1.57),(64.25,144.2,1.62),(64.55,151.42,1.68)],v)
  return polar(e,-10.5+12.*ease(u),6.55-9.2*ease(u),61.-14*v)
 if i==8:
  e=curve([(13.35,254.61,.35),(13.27,256.52,.44),(12.69,258.78,1.18),(12.46,260.01,1.39)],v)
  return polar(e,-5.2+3.19*v,1.55-.94*sin(pi*u)+1.25*v,38.-5*v,7.4)
 if i==9:
  # Low entrance into the ranks, moving upward into the light. Never shear the roof.
  e=curve([(0.,247.2,.37),(0.,250.9,.61),(0.,257.4,10.55),(0.,259.6,14.94)],v)
  return look(e,(0.,342.,15.66+1.03*v),67.38+4.02*v)
 if i==16:
  e=curve([(15.,236.,105.),(11.,240.,111.),(4.,245.,120.),(.4,249.,128.)],v)
  return look(e,(.08,310.-v*13,2.1),68-4.*v)
 if i==3:
  # East file, framed by the stone curb and the return of the eaves.
  dt=t-29
  y=-43.65+.918*math.log1p(math.exp(dt*1.1))/1.1+3.01*ease((t-26)/15.8)
  x=48.39-1.39*ease((t-26.)/11.6)+.58*ease((t-37.6)/6.6)
  return polar((x,y,1.45+.14*ease(u)),-14.7+20.1*ease((t-26)/13.),6.1-7.8*ease((t-26)/15.6),78.-24.*ease((t-26)/18.))
 if i==4:
  # Look through an actual vault, pass between door leaves, sidestep at the bridgehead.
  e=curve([(15.68,1.02,1.82),(15.86,8.43,1.71),(14.93,20.87,1.58),(20.46,27.68,2.46)],u)
  return polar(e,-3.5-17.*ease(u),6.05-10.06*ease(u),70.1-9.1*ease(u))
 if i==5:return old.take(3,t-11)
 if i<=15:return old.take(i-4,t-23)
 return old.take(i-5,t-30)
def camera(t):return take(idx(t),t)
def record(prefix):
 cams=[];alt=[];times=[]
 for j in range(3600):
  t=j/24;i=idx(t);cur=camera(t);cams.append(cur)
  k=min([i,i+1],key=lambda k:abs(starts[k]-t));h=handles[k];other=cur;z=0
  code=light(i,t);aux=code
  if h and abs(starts[k]-t)<h:
   z=.5*ease(1-abs(starts[k]-t)/h)
   jx=k if k>i else k-1;other=take(jx,t)
   aux=light(jx,min(starts[jx+1]-.006,max(starts[jx]+.006,t)))
  alt.append([*other,z]);times.append([code,aux,i])
 for ext,table in [('cam',cams),('alt',alt),('tim',times)]:np.asarray(table,'f').tofile(prefix+'.'+ext)
if __name__=='__main__':record('assets/city')
