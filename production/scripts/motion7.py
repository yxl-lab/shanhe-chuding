"""24 fps linear and angular speeds for the actual camera positions within each uninterrupted take."""
import csv,numpy as np
from pathlib import Path
from qa7 import FPS,FRAMES,shots
from track import camera
P=np.fromfile('assets/city.cam','f').reshape(FRAMES,7)
calc=np.array([camera(i/FPS) for i in range(FRAMES)])
assert np.array_equal(P,calc.astype('f'))
def test(arr):
 v=arr[:,3:6]-arr[:,:3]
 v/=np.linalg.norm(v,axis=1)[:,None]
 speed=np.linalg.norm(np.diff(arr[:,:3],axis=0),axis=1)*FPS
 angle=np.degrees(np.arccos(np.clip((v[1:]*v[:-1]).sum(1),-1.,1.)))*FPS
 da=np.linalg.norm(np.diff(arr[:,:3],n=2,axis=0),axis=1)*FPS**2
 zoom=abs(np.diff(arr[:,6]))*FPS
 return [round(x,5) for x in (speed.mean(),speed.max(),angle.mean(),angle.max(),da.max(),zoom.max())]
with open('qa/motion7.csv','w') as f:
 writer=csv.writer(f);writer.writerow(['start','end','shot','speed_m_s','max_m_s','angle_deg_s','max_deg_s','max_m_s2','max_fov_deg_s'])
 frames=0
 for a,b,l in shots():
  edges=[a]+[t for t in (15.5,138)if a<t<b]+[b]
  for c,d in zip(edges,edges[1:]):
   r=calc[int(c*FPS):int(d*FPS)]
   frames+=len(r)
   writer.writerow([c,d,l,*test(r)])
 print('PASS',frames,'frames. No cross-edit or cross-era derivatives.')
 assert frames==FRAMES
