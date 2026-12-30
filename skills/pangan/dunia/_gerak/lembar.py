# LEMBAR kontak: python lembar.py <keluar.jpg> <mp4 | folder still> [--fps 1] [--lebar 120] [--dari a --sampai b]
import subprocess,sys,glob,os,numpy as np
from PIL import Image
A=sys.argv;op=lambda n,d:A[A.index(n)+1] if n in A else d
w=int(op('--lebar',120));h=round(w*16/9);h+=h%2
if os.path.isdir(A[2]): B=[np.asarray(Image.open(f).convert('RGB').resize((w,h))) for f in sorted(glob.glob(A[2]+'/*.jpg'))]
else:
    c=['ffmpeg','-v','error']+(['-ss',op('--dari','0')] if '--dari' in A else [])+(['-to',op('--sampai','0')] if '--sampai' in A else [])+['-i',A[2],'-vf',f"fps={op('--fps','1')},scale={w}:{h}",'-f','rawvideo','-pix_fmt','rgb24','-']
    B=list(np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.uint8).reshape(-1,h,w,3))
k=max(1,2040//(w+2));S=Image.new('RGB',(min(k,len(B))*(w+2),((len(B)-1)//k+1)*(h+4)))
for i,x in enumerate(B): S.paste(Image.fromarray(x),(i%k*(w+2),i//k*(h+4)))
S.save(A[1],quality=88);print(A[1],S.size,len(B),'bingkai')
