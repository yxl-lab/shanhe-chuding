"""MP4 presentation order and exact packet cadence, independent of B-frame order."""
from fractions import Fraction
import os,subprocess as sp
from qa7 import OUT,CLEAN,FRAMES,FPS
for required in (CLEAN,):
    assert required.is_file(),required
for src in (CLEAN,):
    if '.partial.' in src.name:continue
    r=sp.check_output([os.environ['FF'],'-nostdin','-loglevel','error','-i',src,'-map','0:v:0','-c:v','copy','-f','framecrc','-']).decode().splitlines()
    base=Fraction(next(line.split(': ')[-1]for line in r if line.startswith('#tb')))
    rows=[row.split(',') for row in r if row and row[0]!='#']
    pts=sorted(int(row[2])*base for row in rows)
    steps=set(t2-t1 for t1,t2 in zip(pts,pts[1:]))
    print(src,len(rows),'frames, first',pts[0],'last',float(pts[-1]),'steps',steps,flush=True)
    expected=FRAMES
    assert len(pts)==expected and pts[0]==0 and steps=={Fraction(1,FPS)},src
