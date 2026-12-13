"""Render original titles using local macOS typefaces. No font distribution."""
from PIL import Image,ImageDraw,ImageFont
im=Image.new('L',(3840,2160));d=ImageDraw.Draw(im)
def text(x,y,string,size,space,font='Songti',variant=6,anchor='mid'):
 f=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+font+'.ttc',size,index=variant)
 if anchor=='mid':x-=(sum(f.getlength(ch)for ch in string)+space*(len(string)-1))/2
 for char in string:
  d.text((round(x),y),char,anchor='lm',font=f,fill=255)
  x+=f.getlength(char)+space
text(1920,955,'山河初定',262,64)
text(1920,1242,'The Dawn of a Dynasty',76,12,'Baskerville',0)
d.line((1844,1140,1996,1140),fill=210,width=3)
# Lower-left locational caption, separate region of the matte.
text(327,1640,'应天府',90,14,anchor='left')
text(333,1755,'洪武二十八年  ·  一三九五年',42,7,anchor='left')
d.line((282,1605,282,1780),fill=245,width=4)
open('assets/titles.raw','wb').write(im.tobytes())
