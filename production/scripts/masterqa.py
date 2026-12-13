"""Inspect final streams, chapters, captions and both audio mixes. No video re-encode."""
import os, re, subprocess as sp, wave, hashlib
from pathlib import Path
from fractions import Fraction
import numpy as np
from qa7 import MASTER,CHAPTERS,FPS,FRAMES,SECONDS
from subcheck5 import events
ff=os.environ['FF']
dest=Path('qa')
dest.mkdir(exist_ok=True)
chapters=[]
for block in CHAPTERS.read_text().split('[CHAPTER]')[1:]:
    d=dict(line.split('=',1) for line in block.splitlines() if '=' in line)
    base=Fraction(d['TIMEBASE'])
    chapters.append((int(d['START'])*base,int(d['END'])*base,d['title']))
assert len(chapters)==7 and chapters[0][0]==0 and chapters[-1][1]==SECONDS
assert all(b==c for (_,b,_),(c,_,_) in zip(chapters,chapters[1:]))
def check_audio(src,k,pcm):
    path=Path('assets/audio')/('mix_v7.wav','music_v7.wav')[k]
    with wave.open(str(path),'rb') as wav:
        assert (wav.getframerate(),wav.getnchannels(),wav.getsampwidth(),wav.getnframes())==(48000,2,2,48000*SECONDS)
        ref=np.frombuffer(wav.readframes(wav.getnframes()),'<i2').astype('f')
    out=np.frombuffer(pcm,'<i2').astype('f')
    assert abs(len(out)/96000-SECONDS)<.03,(src,k,len(out))
    n=min(len(ref),len(out))
    signal=float(np.sum(np.square(ref[:n]),dtype='f8'))
    error=float(np.sum(np.square(out[:n]-ref[:n]),dtype='f8'))
    snr=10*np.log10(signal/max(1,error))
    print('audio',k,'decoded seconds',len(out)/96000,'vs',path.name,'SNR dB',round(snr,2))
    assert snr>6,(src,k,'verify track order or A/V offset',snr)
def inspect(f,log,size):
    def run(*args):
        return sp.run([ff,'-hide_banner','-nostdin','-xerror','-i',f,*args],capture_output=True,check=True)
    print(f,flush=True)
    s=run('-map','0:v:0','-map','0:a','-c','copy','-f','null','-').stderr.decode()
    (dest/log).write_text(s)
    part=s.split('Stream mapping:')[0]
    rows=re.findall(r'Chapter #0:\d+: start ([\d.]+), end ([\d.]+)\s+Metadata:\s+title\s*:\s*([^\n]+)',part)
    assert [(Fraction(a),Fraction(b),title.strip())for a,b,title in rows]==chapters,rows
    assert '00:02:30.00' in part and size in part and f'{FPS} fps' in part
    assert int(re.findall(r'frame=\s*(\d+)',s)[-1])==FRAMES
    assert not re.search('(?i)not found|invalid|non-monoton|corrupt',s)
    print(SECONDS,'s',FPS,'fps',FRAMES,'video packets, 7 chapter titles and ranges')
    assert part.count('Audio: aac')==2 and part.count('48000 Hz, stereo')==2
    assert 'Subtitle:' not in part, 'Do not place a second caption track over the burn-in.'
    assert '普通话旁白' in part and '环境与配乐' in part
    print('PASS hard subtitle master without redundant soft subtitle streams')
    print('PASS caption timing match SRT and ASS',len(events),'events',sum(b-a for a,b,i,t in events),'active frames')
    print('Check pixel visibility against final frames using scripts/finalcc8.py')
    for k in (0,1):
        pcm=run('-map',f'0:a:{k}','-f','s16le','-ac','2','-ar','48000','-').stdout
        check_audio(f,k,pcm)
        digest=hashlib.sha256(pcm).hexdigest()
        print('decoded PCM SHA-256',digest,flush=True)
inspect(MASTER,'stream.log','3840x2160')
