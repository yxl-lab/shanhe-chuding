"""Recreate or verify the 24-slice RGBA8 input for lens.mm using local scans only."""
from materials import ids,D
from pathlib import Path
from PIL import Image
import hashlib,sys

def records():
    for name in ids:
        with Image.open(D/(name+'_Rough.jpg')) as rough:
            alpha=rough.convert('L')
        for kind in ('Diffuse','nor_gl'):
            with Image.open(D/(name+'_'+kind+'.jpg')) as src:
                im=src.convert('RGB')
            assert alpha.size==im.size==(1024,1024)
            im.putalpha(alpha)
            yield im.tobytes()

if __name__=='__main__':
    path=Path('assets/pbr.bin')
    h=hashlib.sha256()
    verify='--verify' in sys.argv
    with (path.open('rb') if verify else path.with_suffix('.partial').open('wb')) as f:
        for i,data in enumerate(records()):
            if verify:assert f.read(len(data))==data,i
            else:f.write(data)
            h.update(data)
        assert i==23
        if verify:assert not f.read(1)
    if not verify:path.with_suffix('.partial').replace(path)
    print('24 RGBA8 layers',h.hexdigest(),'verified' if verify else 'packed')
