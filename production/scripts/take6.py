"""All lens motion is evaluated in continuous time. Each joined shot has its own handles.
A shot is a station Bezier and a separate angular Bezier in degrees. No retiming of footage.
"""
from geo import *
S=(-36,327)
def ease(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def soft(t):return t*t*t*(10+t*(-15+6*t))
def curve(p,u):
 v=1-u
 if len(p)==2:return v*np.asarray(p[0])+u*np.asarray(p[1])
 a,b,c,d=np.asarray(p,dtype=float);return v**3*a+3*u*v*v*b+3*u*u*v*c+u**3*d
def polar(e,yaw,pitch,lens,D=20):
 yaw,pitch=map(math.radians,(yaw,pitch))
 d=np.array([sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),sin(pitch)])
 return np.r_[e,e+D*d,lens]
def look(e,target,fov):return np.r_[e,target,fov]
starts=[0,15,33,40,47,55,64,72,81,86,97,112,120]
handles=[0,0,.44,.28,.32,.36,.27,.37,.30,.4,.57,0,0]
def take(i,t):
 a,b=starts[i:i+2];u=(t-a)/(b-a)
 v=u-.39*sin(2*pi*u)/(2*pi)
 if i==0:
  e=curve([(-36.80,323.61,1.33),(-36.14,323.95,1.14),(-35.65,324.76,1.145),(-35.31,325.28,1.46)],v)
  lift=5.1 if t>=10.5 else 0
  e[2]+=lift
  return look(e,(-35.89,326.89,.485+lift+2.22*ease((t-10.7)/4.6)),47+2*ease(u))
 if i==1:
  dt=t-18
  # continuous smoothed ramp from standing to walking
  ey=-44.95+.918*(math.log1p(math.exp(dt*1.1))/1.1)+3.42*ease((t-15)/13)
  ex=50.95-3.16*ease(u)
  return polar((ex,ey,1.14+.26*ease(u)), -34+33*ease((t-15)/16),10.2-12.4*ease((t-15)/13),67-20*ease((t-15)/17))
 if i==2:
  return polar(curve([(15.41,-1.6,1.72),(15.30,13.9,2.07)],v),-2.5-4.4*v,6.3-6.0*v,64-14*v)
 if i==3:
  return polar(curve([(42.80,31.87,.38),(41.82,32.5,.53),(39.45,33.68,1.21),(37.68,34.37,1.63)],v),-55.9-1.9*v,-2.72-1.13*v,65.6-6.1*v)
 if i==4:
  return polar(curve([(62.8,129.6,1.53),(63.1,133,1.53),(64.25,143.8,1.6),(64.1,149.2,1.67)],v),-10.5+8.25*v-14.8*ease((t-50.1)/5.55),6.9-3.0*v,61-6*v)
 if i==5:
  return look(curve([(56,173,1.92),(35,204,2.53)],v),(0,338,15.1+v*1.5),46-6.3*v)
 if i==6:
  return polar(curve([(19.1,261,1.39),(17.92,272,2.55)],v),-16+3.6*v,3.1+5.5*v,54+3*v)
 if i==7:
  return polar(curve([(41,321.9,11.76),(38.48,323.43,12.78),(35,324.9,13.12),(30.62,324.92,14.12)],v),-101+24*v,-2.05+13.3*v,63+2*v)
 if i==8:
  return polar(curve([(49,312,20.1),(50.7,313.3,30.8)],v),-52-1.8*v,6.8-13.5*v,53+3*v)
 if i==9:
  return look(curve([(79,264,48),(78,249,61),(54,216,86),(14,176,97)],v),(0,377,19.6),55+1.1*v)
 if i==10:
  w=u-.56*sin(2*pi*u)/(2*pi)
  return look(curve([(19,-102,117),(34,-168,158),(55,-322,260),(66,-400,334)],w),(0,369,12),53+3*w)
 return look(curve([(-35.42,325.18,1.23),(-35.04,324.12,1.37)],v),(-35.89,326.98,.58+.15*v),42)
def idx(t):
 return max(0,min(len(starts)-2,sum(a<=t for a in starts)-1))
def camera(t):return take(idx(t),t)
import joinery4
joinery4.install(globals())
handles[-2]=.75 # Two continuous perspective views, no solid-white frame.
def present(t):return int(t<10.5 or t>=108)
def record(prefix):
 cams=[];alt=[]
 for j in range(2880):
  t=j/24; i=idx(t);cur=camera(t);cams.append(cur)
  k=min([i,i+1],key=lambda k:abs(starts[k]-t));h=handles[k]
  z=0;other=cur
  if h and abs(starts[k]-t)<h:
   z=.5*ease(1-abs(starts[k]-t)/h)
   other=take(k if k>i else k-1,t)
  alt.append([*other,z])
 np.asarray(cams,'f').tofile(prefix+'.cam');np.asarray(alt,'f').tofile(prefix+'.alt')
if __name__=='__main__':record('assets/city')
