"""Resample each 3D FLIP surface to fixed topology. Relative heights in metres."""
import numpy as np,sys,os,json,time,ctypes,gzip,subprocess
from pathlib import Path
from scipy import ndimage as nd
target=Path('assets/flow');target.mkdir(exist_ok=True)
src=Path('scripts/capture.c')
lib=Path('bin/capture.dylib')
if not lib.exists()or src.stat().st_mtime>lib.stat().st_mtime:
 subprocess.run(['clang','-shared','-O3','-fPIC',str(src),'-o',str(lib)],check=True)
fn=ctypes.CDLL(str(lib.absolute())).extract
I=ctypes.c_int;F=ctypes.c_float;P=ctypes.c_void_p
fn.argtypes=[P,I,P,I,P,I,I,F,F];fn.restype=None
def surface(path,w,h,L,pool=False):
 data=gzip.open(path,'rb').read()
 if len(data)<12:raise EOFError("waiting for mesh")
 a=np.frombuffer(data,'i');n=int(a[0]);t=int(a[2+6*n]);assert n>0 and a[1+3*n]==n and len(a)==3+6*n+t*3
 vs=a[1:1+n*3].view('f').copy();idx=a[3+6*n:];z=np.full((h,w),-10,'f')
 fn(vs.ctypes.data,n,idx.ctypes.data,t,z.ctypes.data,w,h,L,.038 if pool else .48)
 mask=z<(-.035 if pool else -.32)
 if mask.any():
  near=nd.distance_transform_edt(mask,return_distances=False,return_indices=True)
  z[mask]=z[near[0][mask],near[1][mask]]
 mean=np.median(z[h//6:-h//6,w//6:-w//6])
 z-=mean
 if pool:
  # Shrink the vertical scale to a film of water on a millimetre-deep, weathered crown.
  z=nd.gaussian_filter(z,1.2)
  z*=.205
  z=.0024*np.tanh(z/.0024)
 else:
  # remove FLIP particle reconstruction noise smaller than one solver cell
  z=nd.gaussian_filter(z,1.66)
  z=.122*np.tanh(z/.122)
  # avoid a visible seam at the boundary of neighbouring out-of-shot repeats
  y,x=np.ogrid[-.5:.5:h*1j,-.5:.5:w*1j]
  z*=np.clip((.5-np.abs(x))/.101,0,1)*np.clip((.5-np.abs(y))/.064,0,1)
 return z,(n,t,mean,np.min(z),np.max(z),np.std(z),np.mean(mask))
def process(which,folder,watch=True):
 cfg=json.loads((folder/'domain.json').read_text())
 pool=which=='pool';w,h=(224,224)if pool else (384,288)
 log=[];out=target/(which+'.f16')
 f=out.open('wb')
 last=None
 N=cfg['frames']
 for i in range(1,N+1):
  name=folder/'cache'/'mesh'/('fluid_mesh_%04d.bobj.gz'%i)
  while True:
   try:z,row=surface(name,w,h,cfg['dims'][0],pool);break
   except (FileNotFoundError,EOFError,OSError) as err:
    if not watch:raise
    time.sleep(2)
  assert np.isfinite(z).all()
  delta=np.sqrt(np.mean((z-last)**2))if last is not None else 0
  log.append((i,*row,delta));last=z
  z.astype('<f2').tofile(f);f.flush()
  if i%8==0 or i in [1,N]:
   print(which,i,N,'sd and step RMS mm',round(1000*row[5],5),round(1000*delta,5),flush=True)
   np.savetxt('qa/'+which+'-surface.csv',log,fmt=['%d','%d','%d']+['%.9f']*6,delimiter=',',header='frame,raw_vertices,raw_faces,datum_m,min_m,max_m,sd_m,border_and_holes,step_RMS_m')
 f.close()
 print(which,'COMPLETE',len(log),'frames',out.stat().st_size,'bytes')
if __name__=='__main__':
 k=sys.argv[1]
 if k not in ('pool','river'):raise ValueError('expected pool or river')
 process(k,Path('blender/sim')/k,watch=False)
