"""Pixel test of burn-ins vs matching clean frames. Decode both full streams, compare type against its timing."""
from pathlib import Path
import re, sys, subprocess as sp, os, csv, hashlib
from PIL import Image
import numpy as np
from qa7 import F,SRT,ASS,FRAMES
ff=os.environ['FF']
def pts(string):
 h,m,s=string.split(':')
 v,ms=s.split(',')
 return (3600000*int(h)+60000*int(m)+1000*int(v)+int(ms))*24
events=[]
for block in SRT.read_text().strip().split('\n\n'):
 i,t,*c=block.splitlines()
 a,b=map(pts,t.split(' --> '))
 events.append(((a+999)//1000,(b+999)//1000,int(i),''.join(c)))
# ASS is centisecond-quantized, SRT is millisecond-quantized. Check exact frame equivalence.
def assframe(s):
 h,m,sec=s.split(':')
 v,cs=sec.split('.')
 return ((360000*int(h)+6000*int(m)+100*int(v)+int(cs))*24+99)//100
burn=[]
for row in ASS.read_text().splitlines():
 if row.startswith('Dialogue:'):
    f=row.split(',',9)
    burn.append((assframe(f[1]),assframe(f[2]),len(burn)+1,re.sub(r'\{[^}]*\}','',f[9])))
assert len(events)==25 and burn==events
assert all(0<=a<b<=FRAMES and (j==0 or events[j-1][1]<=a) for j,(a,b,_,_) in enumerate(events))
FILTER='crop=1920:240:960:1860,scale=960:120:flags=area,format=gray'
def mask_for(i):
 # Render on black and white through the same YUV conversion as the film.
 # Bright cores must remain bright and dark edging must remain dark regardless of plate.
 a,b,_,_=events[i-1]
 masks=[]
 for color in ['black','white']:
    p=sp.run([ff,'-hide_banner','-nostdin','-v','info','-xerror','-threads','1','-f','lavfi','-i','color=c='+color+':s=3840x2160:r=24','-an','-filter_threads','1','-vf',f'setpts=PTS+{(a+b)//2},ass={ASS},'+FILTER,'-frames:v','1','-f','rawvideo','-'],capture_output=True,check=True)
    assert b'failed to find any fallback' not in p.stderr,(i,p.stderr.decode())
    X=np.frombuffer(p.stdout,'B').reshape(120,960)
    mask=(X>215) if color=='black' else (X<70)
    ys,xs=np.where(mask)
    assert len(xs)>250 and 4<xs.min()<xs.max()<955 and 4<ys.min()<ys.max()<115,(i,color)
    masks.append(np.flatnonzero(mask))
 return masks

def caption_scores(frame,masks):
 bright,dark=masks
 gray=frame.ravel()
 white=gray[bright]
 edge=gray[dark]
 return [round(float((white>195).mean()),6),round(float((edge<95).mean()),6),round(float(white.mean()-edge.mean()),3)]

def scan(part):
 assert 1<=part<len(F)
 start,end=F[part-1:part+1]
 Path('qa').mkdir(exist_ok=True)
 prefix=f'renders/3840/part{part}'
 dest=Path('previews/dialogue');dest.mkdir(parents=True,exist_ok=True)
 masks={i:mask_for(i) for a,b,i,_ in events if a<end and b>start}
 processes=[sp.Popen([ff,'-nostdin','-v','error','-xerror','-threads','2','-i',prefix+suf+'.mp4','-an','-filter_threads','1','-vf',FILTER,'-fps_mode','passthrough','-f','rawvideo','-'],stdout=sp.PIPE) for suf in ('','.hard')]
 scores=[]; bad=[]; total=0; fingerprints=[]
 for f in range(start,end):
    a,b=[np.frombuffer(p.stdout.read(960*120),'B').reshape(120,960)for p in processes]
    e=next((i for t0,t1,i,c in events if t0<=f<t1),0)
    delta=np.abs(a.astype('i2')-b)
    px=np.count_nonzero(delta>45)
    white,edge,contrast=caption_scores(b,masks[e]) if e else [0,0,0]
    fingerprints.append([f,e,hashlib.sha256(b).hexdigest(),white,edge,contrast])
    if bool(e)!=(px>145) or (e and (min(white,edge)<.95 or contrast<120)):bad.append(f)
    total+=int(bool(e))
    scores.append([f,e,px,round(delta.mean(),3)])
    if any(f==(t0+t1)//2 for t0,t1,i,c in events):
        Image.fromarray(b).save(dest/f'{e:02d}.png')
 for p in processes:
    assert not p.stdout.read(1) and p.wait()==0
 with open(f'qa/cues{part}.csv','w') as out:
    w=csv.writer(out);w.writerow(['frame0','cue','count_absdiff_over45','avg_absdiff']);w.writerows(scores)
 with open(f'qa/cc-roi{part}.csv','w') as out:
    w=csv.writer(out);w.writerow(['frame0','cue','sha256_gray_roi','stroke_fraction','edge_fraction','contrast']);w.writerows(fingerprints)
 print('Reel',part,end-start,'frames. Expected dialogue',total,'mismatch',len(bad),bad[:25],flush=True)
 if part==len(F)-1 and all((dest/f'{i:02d}.png').exists() for _,_,i,_ in events):
    board=Image.new('L',(960,120*len(events)))
    for j,(_,_,i,_) in enumerate(events):board.paste(Image.open(dest/f'{i:02d}.png'),(0,j*120))
    board.save('qa/dialogue.png')
 assert not bad,bad[:30]
if __name__=='__main__':scan(int(sys.argv[1]))
