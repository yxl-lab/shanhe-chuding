exec(open('scripts/grove.py').read())
# Replace V2 sheet geometry. The regular grids use each baked FLIP height sample.
def build_water():
 for name,era,m,buckets in g.groups:
  for (piece,sm),(pts,tri,cols,_)in buckets.items():
   if not any(c[3]==8 for c in cols):continue
   keep=[i for i,c in enumerate(cols)if c[3]!=8]
   tri[:]=[tri[i]for i in keep];cols[:]=[cols[i]for i in keep]
 def surface(name,era,x,y,z,w,h,n,m):
  G('09 · '+name,era)
  rows=[(x+w*(i/n-.5),y+h*(j/m-.5),z)for j in range(m+1)for i in range(n+1)]
  faces=[(i,i+1,i+n+2,i+n+1)for i in range(m*(n+1))if i%(n+1)<n]
  if z>0:
   # A wet interior of the circular crown. Keep 25 mm away from its eroded edge.
   faces=[face for face in faces if all((rows[j][0]-x)**2+(rows[j][1]-y)**2<.643**2 for j in face)]
  M('',rows,faces,'#708181' if z>0 else '#355a50',8,True)
 surface('石洼 FLIP',2,-36,327,.5012,1.29,1.29,160,160)
 surface('内河 FLIP',1,33,39,-1.80,24,18,384,288)
 surface('内河西',1,-202,39,-1.80,446,18,540,22)
 surface('内河东',1,235,39,-1.80,380,18,430,22)
 for i,(x,y,w,h) in enumerate([(-371,430,9,780),(-440,399,28,920),(440,399,28,920),(0,841,920,30)]):
  surface('宫濠 %d'%i,1,x,y,-1.80,w,h,round(w*.65),round(h*.65))
 surface('桥址内河',2,0,39,-1.60,116,18,210,36)
build_water()
