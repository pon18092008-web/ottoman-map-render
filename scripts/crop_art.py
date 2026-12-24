"""Кадрирование старых картин (build/pd) под рамки видео → assets/gen. Доли: cx, верх, ширина."""
import pathlib
from PIL import Image, ImageOps, ImageEnhance
R=pathlib.Path(__file__).resolve().parent.parent
# имя: (исходник, левый край, верх, ширина) — всё в долях; высота по формату
I={'i_aristotle':('',.02,.12,.96),'i_babylon':('',.06,.06,.90),'i_bucephalus':('',.13,.10,.74),'i_chariots':('',.03,.04,.94),
'i_cleitus':('',.04,.30,.92),'i_council':('',.03,.18,.94),'i_death':('',.05,.05,.90),'i_egypt':('',.05,.40,.90),
'i_elephants':('i_phalanx',.04,.05,.92),'i_phalanx':('i_phalanx',.03,.53,.94),'i_family':('',.02,.08,.96),
'i_gedrosia':('',.03,.60,.94),'i_gordian':('',.05,.30,.90),'i_granicus':('',.05,.28,.90),'i_mallian':('',.04,.20,.92),
'i_persepolis':('',.12,.0,.70),'i_rock':('',.03,.10,.94),'i_spear':('',.33,.11,.52),'i_tyre':('',.02,.36,.96),
'i_wedding':('',.03,.06,.92),'i_hindukush':('',.03,.22,.94),'i_sages':('',.03,.22,.94),'i_thebes':('x_thebes',.0,.02,1),
'i_opis':('x_opis',.06,.33,.88),'i_fleet':('x_fleet',.03,.05,.94)}
K={'i_bucephalus':.86,'i_cleitus':1.2,'i_gordian':1.45,'i_mallian':1.0}
P={'p_alexander':('x_mosaic',.20,.0,.45),'p_philip':('',.10,.02,.80),'p_aristotle':('',.10,.05,.80),'p_darius':('',.33,.12,.52),
'p_ptolemy':('',.0,.0,1),'p_roxana':('',.08,.18,.34),'p_porus':('x_porus',.10,.10,.30)}
def go(n,s,asp,size):
    src,x,y,w=s; im=ImageOps.exif_transpose(Image.open(R/'build/pd'/((src or n)+'.jpg'))).convert('RGB'); W,H=im.size
    cw=w*W; ch=cw/asp
    if ch>H*.995-0: ch=H*.99; cw=ch*asp
    x0=min(x*W,W-cw); y0=min(y*H,H-ch)
    c=im.crop((int(x0),int(y0),int(x0+cw),int(y0+ch))).resize(size,Image.LANCZOS)
    r,g,b=c.resize((60,60)).split(); d=sum(abs(a-e) for a,e in zip(r.get_flattened_data(),b.get_flattened_data()))/3600
    if d<8:  # чёрно-белая гравюра: ровный контраст + лёгкая сепия
        gr=ImageOps.autocontrast(c.convert('L'),cutoff=1); m=sum(gr.resize((50,50)).get_flattened_data())/2500
        if m<95: gr=gr.point(lambda v:int(255*(v/255)**(.72 if m>60 else .55)))
        c=ImageOps.colorize(gr,(24,16,10),(250,238,212),mid=(142,116,86))
    if n=='i_persepolis': c=ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(c).enhance(.86)).enhance(1.4)).enhance(1.35)
    c.save(R/'assets/gen'/(n+'.jpg'),quality=92); return c
if __name__=='__main__':
    ims=[(n,go(n,s,16/9,(1120,630)) if n not in K else go(n,s,K[n],(int(1000*K[n]**.5),int(1000/K[n]**.5)))) for n,s in I.items()]+[(n,go(n,s,.75,(990,1320))) for n,s in P.items()]
    sh=Image.new('RGB',(6*330,-(-len(ims)//6)*250))
    for i,(n,c) in enumerate(ims):
        c=c.copy(); c.thumbnail((326,246)); sh.paste(c,(i%6*330,i//6*250))
    sh.save(R/'build/art.jpg',quality=90); print([n for n,_ in ims])
