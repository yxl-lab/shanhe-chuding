import os,subprocess,sys,math
from PIL import Image,ImageDraw
def sheet(path,ts,w=640,scale=400,cols=3,s=2048,era=0):
 h=w*9//16;little=(scale,scale*9//16)
 cmd=['bin/lens',path,str(w),'0','1','1',str(s),str(era),','.join(str(round(t*24))for t in ts)]
 p=subprocess.Popen(cmd,stdout=subprocess.PIPE)
 out='previews/'+sys.argv[1];os.makedirs(out,exist_ok=True)
 tiles=Image.new('RGB',(cols*scale,math.ceil(len(ts)/cols)*(little[1]+20)),(15,14,14));d=ImageDraw.Draw(tiles)
 for i,t in enumerate(ts):
  buf=p.stdout.read(h*w*4)
  if len(buf)<h*w*4:raise RuntimeError(p.wait())
  im=Image.frombytes('RGBA',(w,h),buf,'raw','BGRA').convert('RGB')
  im.save(out+'/%05d.jpg'%round(t*24),quality=96,subsampling=0)
  x=i%cols*scale;y=i//cols*(little[1]+20);tiles.paste(im.resize(little),(x,y));d.text((x+5,y+little[1]+3),'%05.2f s'%t)
 tiles.save(out+'/contact.jpg',quality=92)
 assert p.wait()==0
if __name__=='__main__':sheet('tmp/gray' if 'gray' in sys.argv[1] else 'assets/city',list(map(float,sys.argv[2].split(','))),*map(int,sys.argv[3:]))
