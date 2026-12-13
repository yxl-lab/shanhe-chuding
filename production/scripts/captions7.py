"""Conform the approved dialogue to the 150 s cut. Source and destination, ms.
One cut per natural pause. No waveform processing or variable speed.
"""
from pathlib import Path
import re
BASE=Path(__file__).resolve().parents[1]
P=BASE/'assets/audio'
# old start, old end, offset in milliseconds. Used for both subtitle & audio editing.
EDITS=[(0,14900,4000),(14900,21500,5580),(21500,46000,11000),
       (46000,54480,17000),(54480,60750,20900),(60750,94500,23000),
       (94500,102900,25000),(102900,120000,30000)]
def ms(s):
    h,m,t=re.split(':',s);a,b=t.split(',')
    return int(h)*3600000+int(m)*60000+int(a)*1000+int(b)
def srt(t):
    return '%02d:%02d:%02d,%03d'%(t//3600000,t//60000%60,t//1000%60,t%1000)
def frame(t):
    return (t*24+999)//1000
def ass(t):
    ct=max(0,(2*frame(t)-1)*100//48)
    return '%d:%02d:%02d.%02d'%(ct//360000,ct//6000%60,ct//100%60,ct%100)
def cues():
    q=[]
    for block in re.split(r'\n\s*\n',(P/'zh.srt').read_text().strip()):
        n,t,*lines=block.splitlines()
        a,b=map(ms,t.split(' --> '))
        text=''.join(lines)
        off,=[k for m,z,k in EDITS if m<=a<b<=z]
        assert (len(q)==0 or a+off>=q[-1][2]) and b+off<=150000 and len(text)<=24
        q.append((int(n),a+off,b+off,text))
    assert len(q)==25
    return q
def write():
    q=cues()
    (P/'zh7.srt').write_text('\n'.join(f"{n}\n{srt(a)} --> {srt(b)}\n{c}\n" for n,a,b,c in q))
    header=(P/'zh.ass').read_text().split('Dialogue: 0,',1)[0]
    header=re.sub(r'(?m)^Style: Main,.*$', 'Style: Main,Songti SC,100,&H00EAF7FF,&H00EAF7FF,&H2E13100E,&H7215120C,-1,0,0,0,100,100,2.7,0,1,4,3,2,180,180,135,1',header)
    lines=[f'Dialogue: 0,{ass(a)},{ass(b)},Main,,0,0,0,,{{\\blur1.1\\xshad0\\yshad4}}{c}\n' for n,a,b,c in q]
    (P/'zh7.ass').write_text(header+''.join(lines))
    return q
if __name__=='__main__':
    q=write()
    for n,a,b,c in q:print(n,srt(a),srt(b),frame(a),frame(b),c)
    print('24 fps active',sum(frame(b)-frame(a) for _,a,b,_ in q))
