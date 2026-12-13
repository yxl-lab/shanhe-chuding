"""Pack CC0 Pink Sunrise, sky hemisphere only, into a half-float texture."""
import numpy as np,subprocess,os
a=subprocess.check_output([os.environ['FF'],'-v','error','-i','assets/sky/pink_sunrise.hdr','-pix_fmt','gbrpf32le','-f','rawvideo','-'])
src=np.frombuffer(a,'<f4').reshape(3,2048,4096)
out=np.ones((1024,4096,4),'<f2')
out[:,:,:3]=src[[2,0,1],:1024,:].transpose(1,2,0)
out.tofile('assets/daybreak.rgba16')
