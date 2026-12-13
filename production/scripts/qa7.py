"""V8 screening constants. The shot list always follows the current camera track."""
from pathlib import Path

FPS=24
SECONDS=150
F=(0,480,1056,1536,1872,2208,2616,3048,3600)
FRAMES=SECONDS*FPS
assert F[-1]==FRAMES
LENGTHS=(FRAMES,*(b-a for a,b in zip(F,F[1:])))
OUT=Path('deliverables')
MASTER=OUT/'山河初定_V8_中文字幕_3840x2160.mp4'
CLEAN=MASTER  # compatibility alias for review scripts. V8 has burnt-in captions.
CHAPTERS=Path('assets/chapters.ffmeta')
SRT=Path('assets/audio/zh7.srt')
ASS=Path('assets/audio/zh7.ass')

def shots():
    from track import starts,labels
    assert len(labels)==len(starts)-1 and starts[0]==0 and starts[-1]==SECONDS
    return list(zip(starts,starts[1:],labels))

def steady(t,a,b):
    # Keep transitions and era changes out of the per-shot ranking, never out of the raw CSV.
    return ((t>a+.8)&(t<b-.8)&~((t>14.25)&(t<16.75))&~((t>135.5)&(t<140.5)))

if __name__=='__main__':
    print(*F)
