"""Read the actual published MP4 once. Check every caption crop against its
pre-mux fingerprint and the declared cue interval. Produce 25 labelled film crops.
Run after all 8 subcheck5 passes, including any replaced reels.
"""
import csv,hashlib,os,subprocess as sp,tempfile
from pathlib import Path
from PIL import Image,ImageDraw
from qa7 import MASTER,F,FPS,FRAMES
from subcheck5 import events,FILTER

def command(movie,preview,picks):
    select='+'.join('eq(n,%d)'%i for i in picks)
    crop='crop=1920:240:960:1860,scale=960:120:flags=area:in_color_matrix=bt709,format=rgb24'
    graph=f"[0:v:0]split=2[scan][proof];[scan]{FILTER}[y];[proof]select='{select}',{crop}[rgb]"
    return [os.environ['FF'],'-nostdin','-hide_banner','-v','error','-xerror','-threads','3','-i',str(movie),
            '-filter_complex_threads','1','-filter_complex',graph,'-map','[rgb]','-fps_mode','passthrough',
            '-threads','1','-f','rawvideo',str(preview),'-map','[y]','-threads','1','-fps_mode','passthrough','-f','rawvideo','-']

def timeline(frame):
    s=frame//FPS
    return '%02d:%02d:%02d'%(s//60,s%60,frame%FPS)

def sheet(proof,picks):
    w,h=704,88
    board=Image.new('RGB',(2*(w+10)+10,13*(h+28)+10),'#101615')
    d=ImageDraw.Draw(board)
    with proof.open('rb') as stream:
        for j,((a,b,k,_),f) in enumerate(zip(events,picks)):
            x=10+(j%2)*(w+10)
            y=7+(j//2)*(h+28)
            d.text((x+3,y+3),f'{k:02d}     {timeline(a)}   -   {timeline(b-1)}        F{f:04d}',fill='#dec496')
            raw=stream.read(960*120*3)
            assert len(raw)==960*120*3
            im=Image.frombytes('RGB',(960,120),raw).resize((w,h),Image.Resampling.LANCZOS)
            board.paste(im,(x,y+21))
        assert not stream.read(1)
    d.text((w+33,y+50),'4K    /    V8    /    25 CUES    /    24 FPS    /    MM:SS:FF',fill='#dec496')
    board.save('qa/finalcc8.jpg',quality=97,subsampling=0)

def verify():
    assert MASTER.is_file()
    data=[]
    for i,(a,b) in enumerate(zip(F,F[1:]),1):
        with open(f'qa/cc-roi{i}.csv') as fp:
            reel=list(csv.DictReader(fp))
        with open(f'qa/cues{i}.csv') as fp:
            pixels=list(csv.DictReader(fp))
        assert len(reel)==len(pixels)==b-a,(i,'reel length')
        for f,(r,p) in enumerate(zip(reel,pixels),a):
            assert int(r['frame0'])==int(p['frame0'])==f
            assert r['cue']==p['cue']
            assert bool(int(r['cue']))==(int(p['count_absdiff_over45'])>145),(f,'burn-in not matched by clean difference')
        data.extend(reel)
    assert len(data)==FRAMES
    picks=[{5:552,14:1884,25:3504}.get(k,(a+b)//2) for a,b,k,_ in events]
    assert all(a<=f<b for (a,b,_,_),f in zip(events,picks))
    active=0
    bad=[]
    with tempfile.TemporaryDirectory(dir='tmp') as folder:
        preview=Path(folder)/'proof.rgb'
        with sp.Popen(command(MASTER,preview,picks),stdout=sp.PIPE) as p:
            for f,row in enumerate(data):
                buf=p.stdout.read(960*120)
                if len(buf)!=960*120:raise IOError(f'Missing frame {f}')
                expected=next((k for a,b,k,_ in events if a<=f<b),0)
                if expected:active+=1
                if int(row['cue'])!=expected or hashlib.sha256(buf).hexdigest()!=row['sha256_gray_roi']:
                    bad.append(f)
                if (f+1)%480==0: print('Decoded',f+1,flush=True)
            assert not p.stdout.read(1) and p.wait()==0
        assert not bad,(len(bad),'ROI or timing mismatches',bad[:20])
        assert active==2155 and len(events)==25
        sheet(preview,picks)
    with open('qa/finalcc8.csv','w') as stream:
        out=csv.writer(stream)
        out.writerow(['cue','start0','end0_exclusive','frames','proof_frame0','min_stroke_fraction','min_edge_fraction','min_contrast','text'])
        for (a,b,k,text),f in zip(events,picks):
            stats=[min(float(r[key]) for r in data[a:b]) for key in ('stroke_fraction','edge_fraction','contrast')]
            assert min(stats[:2])>=.95 and stats[2]>=120,(k,stats)
            out.writerow([k,a,b,b-a,f,*stats,text])
            print('%02d  %04d .. %04d   %s'%(k,a,b-1,text))
    print('PASS 3600 decoded subtitle-region SHA-256 matches, 25 cues, 2155 active frames, 1445 clear frames')
    print('PASS all cue intervals, glyph cores and edges verified against the hard-caption reels')
if __name__=='__main__':verify()
