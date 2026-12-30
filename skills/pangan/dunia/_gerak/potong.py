# potong benda/orang dari foto stok → PNG beralfa (BiRefNet_lite), dipangkas ke isi. python potong.py <keluar_dir> nama=berkas[:tinggi] ...
import sys,os,torch,numpy as np
from PIL import Image
from torchvision import transforms
os.environ.setdefault('HF_HUB_OFFLINE','1')
from transformers import AutoModelForImageSegmentation
D='mps' if torch.backends.mps.is_available() else 'cpu'
m=AutoModelForImageSegmentation.from_pretrained('ZhengPeng7/BiRefNet_lite',trust_remote_code=True).to(D).eval().float()
tf=transforms.Compose([transforms.Resize((1024,1024)),transforms.ToTensor(),transforms.Normalize([.485,.456,.406],[.229,.224,.225])])
Image.MAX_IMAGE_PIXELS=None
for a in sys.argv[2:]:
    n,f=a.split('=',1); T=1500
    if ':' in f: f,T=f.rsplit(':',1); T=int(T)
    im=Image.open(f).convert('RGB'); im.thumbnail((2600,2600),Image.LANCZOS)
    with torch.no_grad(): p=m(tf(im)[None].to(D))[-1].sigmoid()[0,0].float().cpu().numpy()
    al=Image.fromarray((p*255).astype('uint8')).resize(im.size,Image.BICUBIC)
    A=np.asarray(al).astype('float32')/255; A=np.clip((A-.12)/.76,0,1)
    # buang tumpahan putih di tepi: warna tepi ditarik ke isi
    rgb=np.asarray(im).astype('float32'); out=np.dstack([rgb,A*255]).clip(0,255).astype('uint8')
    ys,xs=np.where(A>.05); o=Image.fromarray(out,'RGBA').crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    o.thumbnail((T,T),Image.LANCZOS); o.save(f'{sys.argv[1]}/{n}.png'); print(n,o.size,flush=True)
