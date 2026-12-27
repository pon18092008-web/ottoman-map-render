"""Обзор границ по годам: листы 2×3 → out_check/lt*.jpg (запускается в облаке)."""
import sys,types,pathlib,math
sys.path.insert(0,'scripts')
import layers
m=types.ModuleType('scenes'); m.CITY={}; m.LAYERS_SPEC=layers.LAYERS_SPEC; m.SCENES=[]; m.TRACKS={}; m.COUNTRY_NAMES=[]; m.BATTLES={}
sys.modules['scenes']=m
import render as R, geo
from PIL import Image,ImageDraw
d=geo.load()
La=R.cached_layers(d)
import os,re
os.makedirs('out_check',exist_ok=True)
only=sys.argv[1:]
EARLY=lambda n:n.startswith('-') and int(re.match(r'-?\d+',n).group())<=-241
camW,camI=R.Cam(18,42.5,6600),R.Cam(12.5,41.3,1500)
ims=[]
for n in (only or La):
    cam=camI if EARLY(n) else camW
    im=Image.new('RGB',(1920*2,1080*2),R.OCEAN); dr=ImageDraw.Draw(im); v=cam.view()
    R.draw_geom(dr,cam,d['land'].intersection(v),fill=R.LAND)
    for k,g in La[n]['polities']: R.draw_geom(dr,cam,g.intersection(v),fill=R.COLORS[k],outline=(236,236,236),width=2)
    for k,g in La[n]['hatch']:
        mk=Image.new('L',im.size,0); R.draw_geom(ImageDraw.Draw(mk),cam,g.intersection(v),fill=255)
        st=R.stripes(R.COLORS[k],235); im.paste(st.convert('RGB'),(0,0),R.ImageChops.multiply(mk,st.getchannel('A')))
    im=im.resize((960,540)); ImageDraw.Draw(im).text((10,8),n,fill='white',font=R._font("Arial Bold.ttf",40)); ims.append(im)
for q in range(0,len(ims),6):
    s=Image.new('RGB',(1920,1620))
    for i,im in enumerate(ims[q:q+6]): s.paste(im,((i%2)*960,(i//2)*540))
    s.save(f'out_check/lt{q//6}.jpg',quality=88)
print(len(ims))
