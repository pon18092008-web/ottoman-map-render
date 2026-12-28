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
C={'W':(74,42,12500),'E':(108,41,5600),'M':(52,38,5000),'S':(42,48,4600),'I':(76,28,3600)}
def cams(n):
    if n in('1160','1202','1203','1204','1206','1209','1215','1276'): return 'EW'
    if n in('1218','1221','1227','1256','1258','1260','1261','1235'): return 'WM'
    if n in('1240','1241','1243','1450'): return 'WS'
    if n in('1526','1700'): return 'I'
    return 'WE' if n!='1994' else 'E'
ims=[]
for n,cam in [(n,R.Cam(*C[c])) for n in (only or layers.LAYERS_SPEC) for c in cams(n)]:
    im=Image.new('RGB',(1920*2,1080*2),R.OCEAN); dr=ImageDraw.Draw(im); v=cam.view()
    R.draw_geom(dr,cam,d['land'].intersection(v),fill=R.LAND)
    for k,g in La[n]['polities']: R.draw_geom(dr,cam,g.intersection(v),fill=R.COLORS[k],outline=(236,236,236),width=2)
    for k,g in La[n]['hatch']:
        mk=Image.new('L',im.size,0); R.draw_geom(ImageDraw.Draw(mk),cam,g.intersection(v),fill=255)
        st=R.stripes(R.COLORS[k],235); im.paste(st.convert('RGB'),(0,0),R.ImageChops.multiply(mk,st.getchannel('A')))
    lk=R.unary_union([La[n]['lakes'],geo._clean(geo._project(geo.natural_lakes().intersection(geo.CLIP)))]).intersection(v)
    R.draw_geom(dr,cam,lk,fill=R.OCEAN)
    im=im.resize((960,540)); ImageDraw.Draw(im).text((10,8),n,fill='white',font=R._font("Arial Bold.ttf",40)); ims.append(im)
for q in range(0,len(ims),6):
    s=Image.new('RGB',(1920,1620))
    for i,im in enumerate(ims[q:q+6]): s.paste(im,((i%2)*960,(i//2)*540))
    s.save(f'out_check/lt{q//6}.jpg',quality=88)
print(len(ims))
