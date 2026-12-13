_plainBridges=bridges
def bridges(modern=False):
 _plainBridges(modern)
 G('08 · 桥额石券' if modern else '04 · 五桥 / 锁口石与覆莲',2 if modern else 1)
 rng=random.Random(392)
 for i in range(-2,3):
  w=9 if i==0 else 6
  def top(y):return .09+.81*max(0,1-(y/10)**2)
  for s in [-1,1]:
   x=i*14+s*w/2
   for j in range(39):
    a=pi*j/39;b=pi*(j+.984)/39
    def vous(t,h,u):return (x+u*s,39+(8.5+h)*cos(t),-2.06+(2.12+h)*sin(t))
    M('',[vous(t,h,u)for u in (-.076,.092 if j!=19 else .161)for h,t in [(-.04,a),(-.04,b),(.39,b),(.39,a)]],[(0,1,5,4),(4,5,6,7),(5,1,2,6),(6,2,3,7),(3,0,4,7)],tint('#908675',rng.uniform(.83,1.08)),2)
   for j in range(-12,12):
    a=j*10/12;b=(j+.99)*10/12
    M('',[(x+u*s,39+t,top(t)+h)for u in (-.155,.119) for h,t in [(-.15,a),(-.15,b),(-.022,b),(-.022,a)]],[(0,1,5,4),(4,5,6,7),(5,1,2,6),(6,2,3,7),(3,0,4,7)],tint('#b6a68f',rng.uniform(.89,1.07)),2)
   if abs(i)<=2:
    for j in range(-6,7):
     a=j*10/6;X=x-s*.18;Y=39+a;Z=top(a)
     for h,r,h1,r1 in [(.065,.237,.12,.233),(.137,.23,.18,.19),(.835,.184,.902,.218),(.977,.206,1.034,.176),(1.22,.189,1.26,.184)]:
      T((X,Y,Z+h),(X,Y,Z+h1),r,'#998a77',2,8,r1)
     for k in range(10):
      t=2*pi*k/10
      M('',[(X+r*cos(t+b),Y+r*sin(t+b),Z+h)for r,b,h in [(.167,0,1.021),(.238,-.29,1.14),(.194,0,1.269),(.238,.29,1.14),(.26,0,1.139)]],[(l,(l+1)%4,4)for l in range(4)],tint('#baa993',rng.uniform(.86,1.07)),2,True)
     if j==6:continue
     for k in range(1,8):
      q=a+k*10/48
      T((X,39+q,top(q)+.305),(X,39+q,top(q)+.429),.066,'#988d80',2,6,.089)
      T((X,39+q,top(q)+.429),(X,39+q,top(q)+.51),.089,'#b0a493',2,6,.056)
