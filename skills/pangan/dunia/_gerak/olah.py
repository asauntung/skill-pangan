# OLAH potongan (hasil potong.py) menjadi bahan dunia gerak. $V olah.py <folder aset> <perintah> <nama> [opsi]   → <folder aset>/…png
#   hp <nama> [--kontras 1.2 --terang 1.0]     hitam-putih                       → <nama>-hp.png
#   siluet <nama> [--warna 0C1633]             bidang satu warna                 → <nama>-siluet.png
#   warnai <nama> [--warna D4122A]             cat ulang mengikuti terang-gelap  → <nama>-warnai.png
#   perak <nama> [--lebar 420]                 keping logam gelap jadi perak     → <nama>-perak.png
#   stiker <nama> [--lebar 820 --tepi 30 --kasar 9 --benih 1]  cetakan raster bertepi sobek → stiker-<nama>.png
#   tembus <nama.jpg> [--ambang .045]          benda bercahaya di latar hitam jadi beralfa  → <nama>.png
#   hem <nama>                                 tepi bawah kain yang terpotong lurus dilengkungkan (menimpa)
import sys,os,numpy as np
from PIL import Image,ImageEnhance
from scipy import ndimage as nd
A=sys.argv;D=A[1]+'/';cmd,n=A[2],A[3];op=lambda k,d:type(d)(A[A.index(k)+1]) if k in A else d
rgb=lambda s:np.array([int(s[i:i+2],16) for i in (0,2,4)],'float32')
buka=lambda f:np.asarray(Image.open(D+f).convert('RGBA')).astype('float32')
def simpan(a,f): Image.fromarray(a.clip(0,255).astype('uint8')).save(D+f);print(f,a.shape[1],a.shape[0])
def bising(h,w,s,b=0):
    g=np.random.default_rng(b).standard_normal((max(2,int(h/s)+3),max(2,int(w/s)+3)));z=nd.zoom(g,(h/(g.shape[0]-2),w/(g.shape[1]-2)),order=3)[:h,:w];return (z-z.mean())/z.std()
if cmd=='hp':
    im=Image.open(D+n+'.png').convert('RGBA');g=ImageEnhance.Brightness(ImageEnhance.Contrast(im.convert('RGB').convert('L')).enhance(op('--kontras',1.2))).enhance(op('--terang',1.0));Image.merge('RGBA',(g,g,g,im.getchannel('A'))).save(D+n+'-hp.png')
elif cmd=='siluet': a=buka(n+'.png');a[...,:3]=rgb(op('--warna','0C1633'));simpan(a,n+'-siluet.png')
elif cmd=='warnai': a=buka(n+'.png');g=a[...,:3].mean(-1)/235;c=rgb(op('--warna','D4122A'));a[...,:3]=g[...,None]*c+((g-.9).clip(0,1)*300)[...,None];simpan(a,n+'-warnai.png')
elif cmd=='perak':
    a=buka(n+'.png');g=a[...,:3].mean(-1);m=a[...,3]>120;lo,hi=np.percentile(g[m],[1,99.5]);t=((g-lo)/(hi-lo)).clip(0,1)**.82;a[...,:3]=np.stack([70+t*182,74+t*178,84+t*168],-1);simpan(a,n+'-perak.png');L=op('--lebar',420);im=Image.open(D+n+'-perak.png');im.thumbnail((L,L*2),Image.LANCZOS);im.save(D+n+'-perak.png')
elif cmd=='tembus':
    g=np.asarray(Image.open(D+n).convert('L')).astype('float32')/255;al=((g-op('--ambang',.045))/.75).clip(0,1)**.85;simpan(np.dstack([150+g*105,186+g*69,np.full_like(g,255),al*255]),os.path.splitext(n)[0]+'.png')
elif cmd=='hem':
    a=buka(n+'.png');h,w=a.shape[:2];xs=np.where(a[-30,:,3]>60)[0];c,q=(xs.min()+xs.max())/2,(xs.max()-xs.min())/2;u=(np.arange(w)-c)/q;e=h-14-70*np.abs(u).clip(0,1.2)**2.4-8*np.sin(u*9);a[...,3]*=((e[None]-np.arange(h)[:,None])/3).clip(0,1);simpan(a,n+'.png')
elif cmd=='stiker':
    L,tepi,kasar,b=op('--lebar',820),op('--tepi',30),op('--kasar',9.0),op('--benih',1);im=Image.open(D+n+'.png').convert('RGBA');s=L/max(im.size);im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS);p=tepi+46;C=Image.new('RGBA',(im.width+2*p,im.height+2*p),(0,0,0,0));C.paste(im,(p,p),im)
    a=np.asarray(C).astype('float32');al=a[...,3]/255;g=a[...,:3]@[.3,.59,.11];m=al>.6;lo,hi=np.percentile(g[m],[2,97]);g=((g-lo)/(hi-lo)).clip(0,1);g=g+(g-nd.gaussian_filter(g,7))*1.5;h,w=g.shape;Y,X=np.mgrid[0:h,0:w]
    r=(np.sin((X*.62+Y*.78)*1.02)+np.sin((X*-.78+Y*.62)*1.02))*.115;g=g+r*(1-abs(g*2-1)).clip(.15,1)+np.random.default_rng(b).standard_normal((h,w))*.05;k=nd.gaussian_filter(1/(1+np.exp(-(g-.47)*15)),.55);t=np.stack([18+k*226,24+k*218,42+k*194],-1)
    d=nd.distance_transform_edt(al<.5);z=bising(h,w,52,b+3)*kasar+bising(h,w,15,b+5)*kasar*.36+bising(h,w,5,b+6)*kasar*.07;luar=np.maximum(((tepi+z-d)/1.4).clip(0,1),al);kt=np.array((244,240,229))+bising(h,w,3,b+8)[...,None]*3.2-((d>tepi+z-7)*13)[...,None]
    simpan(np.dstack([kt*(1-al[...,None])+t*al[...,None],luar*255]),f'stiker-{n}.png')
else: sys.exit('perintah tidak dikenal: '+cmd)
