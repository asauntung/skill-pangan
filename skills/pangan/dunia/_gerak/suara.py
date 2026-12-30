# SUARA dunia gerak (11–19): narasi + musik + bunyi tepat pada geraknya → mp4 (−14 LUFS, puncak ≤ −1,5 dBTP).
# $V suara.py <folder proyek> <keluar.mp4> [--final]      ($V = python venv sketsa; --final: ukuran dijaga ≤ 95 MB)
# Bunyi per proyek: <folder>/_bin/gerak/bunyi/<jenis>.wav|flac menggantikan atau menambah jenis di bawah.
import sys,json,os,subprocess,glob,numpy as np
F=os.path.abspath(sys.argv[1]);o=os.path.abspath(sys.argv[2]);W=F+'/_bin/gerak';K=W+'/keluar';P=os.path.expanduser('~/Video-Pamitnya/Pustaka/');D=json.load(open(K+'/bunyi.json'));SR=48000
def g(p):
    r=sorted(glob.glob(p,recursive=True))
    if not r: sys.exit('berkas tidak ada: '+p)
    return r[0]
def muat(f,ss=0,t=None):
    c=['ffmpeg','-v','error']+(['-ss',str(ss)] if ss else [])+(['-t',str(t)] if t else [])+['-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'];return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
# jenis: (folder pustaka, olahan): laju<1 = lebih rendah dan lambat, rendah = lolos bawah (Hz)
B={'wus':('010',{}),'gesek':('115',{}),'berat':('002',{'rendah':420}),'debum':('002',{}),'denyut':('002',{'laju':1.25,'rendah':900}),'langkah':('128',{'laju':.75,'rendah':1800}),'ketuk':('127',{'rendah':3800}),'kilat':('203',{}),'potong':('202',{'rendah':5000}),'kertas':('202',{}),'stabilo':('108',{}),'coret':('108',{'laju':.9}),'naik':('086',{}),'gulir':('128',{'laju':1.29}),'sobek':('220',{}),'koin':('219',{}),'patah':('221',{}),'tempayan':('222',{}),'tuang':('223',{}),'logam':('219',{'laju':.62}),'tiup':('010',{'laju':.69,'rendah':2600})}
C={}
def bun(j):
    if j not in C:
        s=[x for e in ('wav','flac','mp3') for x in glob.glob(f'{W}/bunyi/{j}.{e}')]
        if not s and j not in B: sys.exit(f'jenis bunyi tidak dikenal: {j}')
        f,k=(s[0],{}) if s else (g(f'{P}sfx/{B[j][0]}*/**/*.flac'),B[j][1]);x=muat(f)
        if not len(x): sys.exit(f'bunyi kosong: {j} {f}')
        if 'laju' in k: i=np.arange(0,len(x)-1,k['laju']);x=np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in (0,1)],-1)
        if 'rendah' in k:
            from scipy.signal import butter,sosfilt
            x=sosfilt(butter(2,k['rendah'],fs=SR,output='sos'),x,axis=0)
        e=np.abs(x).max(1);on=int(np.argmax(e>e.max()*.12));x=x[max(0,on-240):];C[j]=x/np.abs(x).max()
    return C[j]
n=int((D['dur']+.02)*SR);nar=muat(F+'/_bin/publik/narasi.wav',D['dari'],D['dur'])[:n];nar=np.pad(nar,((0,n-len(nar)),(0,0)));fd=int(.03*SR);nar[-fd:]*=np.linspace(1,0,fd)[:,None]
rms=lambda x:np.sqrt((x**2).mean()+1e-12);ak=nar[np.abs(nar).max(1)>.02];nr=rms(ak);out=nar.copy()
m=D.get('musik')
if m and not glob.glob(P+'musik/'+m['f']): print('PERINGATAN: lagu tidak ada di pustaka musik ('+m['f']+'), dirender tanpa musik'); m=None
if m:
    x=muat(g(P+'musik/'+m['f']),m.get('mulai',0),D['dur']);x=np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n];x*=nr/rms(x)*10**(m['db']/20);a=int(.5*SR);b=int(.9*SR);x[:a]*=np.linspace(0,1,a)[:,None];x[-b:]*=np.linspace(1,0,b)[:,None];out+=x
for b in D['bunyi']:
    L=[(b['t'],b)]
    if b['jenis']=='gulir':L=[(b['t']+b.get('dur',1)*(1-(1-u)**2),b) for u in np.linspace(0,1,11)]
    for t,q in L:
        x=bun(b['jenis']).copy();d=b.get('dur')
        if d and b['jenis']!='gulir':
            k=int((d+.22)*SR);x=x[:k];h=min(len(x),int(.2*SR));x[-h:]*=np.linspace(1,0,h)[:,None]
        i=int(max(0,t)*SR);x=x[:max(0,n-i)];out[i:i+len(x)]+=x*nr*10**((b.get('db',-20)+15)/20)
w=K+'/campur.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af','alimiter=limit=0.85,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.8:level=false','-ar',str(SR),w],input=out.astype(np.float32).tobytes(),check=True)
os.makedirs(os.path.dirname(o),exist_ok=True)
v=['-c:v','copy']
if '--final' in sys.argv:
    kb=min(14000,int(92e6*8/D['dur']/1000-192));v=['-c:v','libx264','-preset','medium','-b:v',f'{kb}k','-maxrate',f'{int(kb*1.5)}k','-bufsize',f'{kb*2}k','-pix_fmt','yuv420p']
subprocess.run(['ffmpeg','-v','error','-y','-i',K+'/gambar.mp4','-i',w,'-map','0:v','-map','1:a']+v+['-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',o],check=True)
r=subprocess.run(['ffmpeg','-hide_banner','-i',o,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;q=[l.strip() for l in r.splitlines() if l.strip().startswith(('I:','Peak:'))][-2:];print(o,' '.join(' '.join(q).split()),f"{os.path.getsize(o)/1e6:.1f} MB",len(D['bunyi']),'bunyi')
