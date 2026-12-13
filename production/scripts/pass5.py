"""Display diagnostics from the actual geometry, camera, materials and shadow renderer.
Works on a temporary copy of light.metal. These are isolated RGB probes, not additive EXRs."""
from pathlib import Path
import os, tempfile, subprocess as sp
root=Path.cwd()
frames=[684,1070,1210,1308,1464,1980,2748,3216]
modes={
 'normal':'saturate(.5f+.5f*normalize(n))',
 'sun':'float3(saturate(lit*nl))',
 'shine':'saturate(4.f*(glint+edgeLight))',
 'solid':'float3(.215f,.254f,.269f)*cavity+.67f*lit*saturate(dot(oldn,sun))',
}
d=root/'previews'/'passes'; d.mkdir(exist_ok=True,parents=True)
(root/'tmp').mkdir(exist_ok=True)
base=(root/'scripts/light.metal').read_text()
pt=' c=c*sqrt((indirect+bounce)'
q='float4 raw=src.sample(s,uv);'
assert base.count(pt)==base.count(q)==1
ff=os.environ['FF']
with tempfile.TemporaryDirectory(dir=root/'tmp') as temp:
 wd=Path(temp);(wd/'scripts').mkdir()
 (wd/'assets').symlink_to(root/'assets',target_is_directory=True)
 (wd/'scripts/skin4.metal').symlink_to(root/'scripts/skin4.metal')
 for name,expr in modes.items():
  print('Render',name,flush=True)
  s=base.replace(pt,f' return float4({expr},1.f);\n'+pt)
  s=s.replace(q,q+'return raw.a==0.f ? float4(.035f,.042f,.044f,1.f) : float4(raw.rgb,1.f);')
  (wd/'scripts/light.metal').write_text(s)
  proc=sp.Popen([str(root/'bin/lens'),'assets/city','1920','0','3600','1','6144','0',','.join(map(str,frames))],cwd=wd,stdout=sp.PIPE)
  try:
   sp.run([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','1920x1080','-r','24','-i','-','-pix_fmt','rgb24','-threads','1','-compression_level','2',str(d/(name+'_%02d.png'))],stdin=proc.stdout,check=True)
  finally:proc.stdout.close()
  assert proc.wait()==0 and (d/(name+'_08.png')).is_file()
