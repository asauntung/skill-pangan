// Contoh adegan: sewa dihitung: 30 keping dibagi enam kepala, ditambah dua orang, menjadi 40.
// Bahan di _bin/gerak/aset/: dirham1-perak.png, dirham2-perak.png, boneka1.png–boneka6.png, boneka-merah-a.png, boneka-merah-b.png, karung.png, tangan.png. Kertas, alas, dan butir film diambil otomatis dari _gerak/tekstur/.
mulai({dari:55.75,sampai:70.7,logoOp:.8},()=>{
 window.MUSIK={f:'<folder lagu>/<berkas>.wav',db:-20};
 const rn=i=>{const v=Math.sin(i*127.1+311.7)*43758.5453;return v-Math.floor(v)};
 const kam=el({w:1080,h:1920,css:{transformOrigin:'540px 900px'}});
 el({p:kam,x:-400,y:-400,w:1900,h:2800,css:{background:'url(/aset/alas.jpg) 0 0/1080px 1920px'}});
 el({p:kam,x:-400,y:-400,w:1900,h:2800,css:{backgroundImage:'linear-gradient(rgba(255,220,60,.55) 3px,transparent 3px),linear-gradient(90deg,rgba(255,220,60,.55) 3px,transparent 3px),linear-gradient(rgba(255,255,255,.17) 1.6px,transparent 1.6px),linear-gradient(90deg,rgba(255,255,255,.17) 1.6px,transparent 1.6px)',backgroundSize:'400px 400px,400px 400px,80px 80px,80px 80px'}});
 const byg='drop-shadow(12px 20px 12px rgba(3,8,30,.55))';
 const tM=W('menghitung.',57),tR=W('"Rumahmu',57.9),tT=W('tiga',58.6),tK=W('Kalian',60),tB=W('berenam,',60.4),tJ=W('jadi',60.9),tL=W('lima',61.9),tS=W('Sekarang',62.7),tD=W('dua',64),tMk=W('maka',64.9),tE=W('empat',67.2),tMb=W("Ma'bad",68.7),tX=W('terima.',69.5);
 // properti pinggir meja
 const kr=gb('karung.png',{p:kam,cx:985,cy:1840,h:560,imgcss:{filter:byg+' brightness(.8)'}});tl.set(kr,{rotation:-16},0);
 const sr=el({p:kam,x:-150,y:1440,w:560,h:640,css:{background:'url(/aset/kertas-krem.jpg)',boxShadow:'14px 22px 26px rgba(3,8,30,.5)',transform:'rotate(-14deg)',direction:'rtl',font:'400 40px/2 Amiri',padding:'40px 46px',color:'rgba(20,24,42,.85)'},html:'إن دارك بثلاثين درهما، وأنتم ستة، لكل رأس خمسة، فإذا قد زدت رجلين، فلا بد من زيادة خمستين. فالدار عليك من يومك هذا بأربعين'});
 // dirham: 30 keping + 10 tambahan
 const kol6=i=>165+i*150,kol8=i=>112+i*122.5;const kp=[];
 const heap=el({p:kam,w:1080,h:1920});
 for(let i=0;i<40;i++){const e=gb(i%3?'dirham2-perak.png':'dirham1-perak.png',{p:heap,cx:0,cy:0,w:132,imgcss:{filter:byg}});kp.push(e);tl.set(e,{rotation:rn(i)*360},0)}
 const pos=(e,x,y,s=1)=>({x,y,scale:s});const tum=i=>{const a=i*2.39996,r=Math.sqrt((i+.4)/30)*212;return [540+Math.cos(a)*r,1010+Math.sin(a)*r*.92]};
 // A: tangan menebar dirham
 const tg=gb('tangan.png',{p:kam,cx:120,cy:1010,w:980,imgcss:{filter:byg}});tl.fromTo(tg,{x:-1100,y:80,rotation:8},{x:170,y:0,rotation:-2,duration:.6,ease:'power3.out'},0.05);tl.to(tg,{x:60,y:-30,duration:.7,ease:'sine.inOut'},.7);tl.to(tg,{x:-1200,y:140,rotation:9,duration:.55,ease:'power3.in'},tR-.42);
 for(let i=0;i<30;i++){const [x,y]=tum(i),t=.42+rn(i+7)*.62;tl.fromTo(kp[i],{x:x-250-rn(i)*120,y:y-60,scale:1.7,opacity:0,rotation:rn(i)*360-160},{x,y,scale:1,opacity:1,rotation:rn(i)*360,duration:.34,ease:'power2.in'},t)}
 bunyi('koin',.62,{db:-13});bunyi('koin',1.0,{db:-19});
 // angka besar di kertas
 const kartu=(s,c,bg,px)=>el({html:s,p:kam,css:{font:`800 ${px}px/1 PJS`,letterSpacing:'-.07em',color:c,background:bg,padding:'8px 46px 30px 34px',boxShadow:'16px 26px 26px rgba(3,8,30,.55)',whiteSpace:'nowrap'}});
 const k30=kartu('30',WARNA.tinta,'url(/aset/kertas-krem.jpg)',330);Object.assign(k30.style,{left:'290px',top:'300px'});tl.fromTo(k30,{autoAlpha:0,scale:1.7,rotation:-16,filter:'blur(12px)'},{autoAlpha:1,scale:1,rotation:-4,filter:'blur(0px)',duration:.26,ease:'power3.in'},tT-.2);bunyi('kertas',tT+.03,{db:-15});tl.to(kam,{scale:1.03,duration:.06},tT+.05).to(kam,{scale:1.0,duration:.4},tT+.11);
 const dr=el({p:kam,x:700,y:640,html:'dirham',css:{font:'800 58px PJS',letterSpacing:'-.04em',background:WARNA.kuning,color:WARNA.tinta,padding:'6px 24px 12px',boxShadow:'10px 14px 16px rgba(3,8,30,.45)'}});tl.fromTo(dr,{autoAlpha:0,x:60,rotation:9},{autoAlpha:1,x:0,rotation:3,duration:.24},W('dirham.',59.3)-.06);
 // B: enam penyewa, lima dirham per kepala
 const bn=[];for(let i=0;i<8;i++){const e=gb(i>5?`boneka-merah-${i>6?'b':'a'}.png`:`boneka${[1,2,4,5,6,1][i]}.png`,{p:kam,cx:0,cy:0,h:250,imgcss:{filter:byg}});bn.push(e)}
 const yB=800,yK=j=>985+j*92;
 tl.to(k30,{x:-215,y:-70,scale:.62,rotation:-7,duration:.5,ease:'power3.inOut'},tK-.25);tl.to(dr,{x:-420,y:-150,scale:.8,duration:.5,ease:'power3.inOut'},tK-.25);
 for(let i=0;i<30;i++){const c=i%6,j=Math.floor(i/6);tl.to(kp[i],{x:kol6(c),y:yK(j),rotation:`+=${rn(i+3)*80-40}`,duration:.42,ease:'power2.inOut'},tJ-.12+c*.07+j*.07)}
 for(let i=0;i<6;i++){const t=tB-.34+i*.085;tl.fromTo(bn[i],{x:kol6(i),y:-300,opacity:1},{x:kol6(i),y:yB,duration:.4,ease:'power3.out'},t);bunyi('ketuk',t+.2,{db:-22})}for(let i=6;i<8;i++)tl.set(bn[i],{x:1500,y:yB},0);
 bunyi('koin',tJ+.2,{db:-16});
 const rum=el({p:kam,x:560,y:330,html:'6 × 5',css:{font:'800 178px/1 PJS',letterSpacing:'-.07em',color:'#fff',textShadow:'0 5px 0 #c9d3f3,0 10px 0 #97a8dd,0 16px 22px rgba(3,8,30,.6)',whiteSpace:'nowrap'}});tl.fromTo(rum,{autoAlpha:0,scale:1.5,filter:'blur(12px)'},{autoAlpha:1,scale:1,filter:'blur(0px)',duration:.32,ease:'expo.out'},tL-.1);tutup(rum,tS-.1,{d:.2});
 // C: dua orang lagi, lajur dirapatkan
 const s8=.8;for(let i=0;i<30;i++){const c=i%6,j=Math.floor(i/6);tl.to(kp[i],{x:kol8(c),y:yK(j)-j*10,scale:s8,duration:.45,ease:'power3.inOut'},tD-.42)}for(let i=0;i<6;i++)tl.to(bn[i],{x:kol8(i),scale:.86,duration:.45,ease:'power3.inOut'},tD-.42);
 const tg2w=el({p:kam,w:1080,h:1920,css:{transform:'scaleX(-1)'}}),tg2=gb('tangan.png',{p:tg2w,cx:120,cy:700,w:900,imgcss:{filter:'drop-shadow(-12px 20px 12px rgba(3,8,30,.55))'}});tl.fromTo(tg2,{x:-1050},{x:-150,duration:.5,ease:'power3.out'},tD-.3);tl.to(tg2,{x:-1100,duration:.45,ease:'power3.in'},tD+.45);
 for(const i of [6,7]){tl.fromTo(bn[i],{x:1300+(i-6)*122},{x:kol8(i),duration:.5,ease:'power3.out',immediateRender:false},tD-.3);tl.set(bn[i],{scale:.86},0)}bunyi('gesek',tD-.25,{dur:.5,db:-18});bunyi('ketuk',tD+.16,{db:-18});
 // D: sepuluh dirham baru, kartu 40 menampar kartu 30
 for(let i=30;i<40;i++){const n=i-30,c=6+n%2,j=Math.floor(n/2),t=tMk+.15+n*.13;tl.fromTo(kp[i],{x:1350,y:yK(j)-j*10-160,scale:1.2,opacity:0},{x:kol8(c),y:yK(j)-j*10,scale:s8,opacity:1,duration:.36,ease:'power2.out'},t);kp[i].style.zIndex=2;bunyi('ketuk',t+.3,{db:-26})}bunyi('koin',tMk+.5,{db:-17});
 for(let i=0;i<30;i++)tl.set(kp[i],{opacity:1},tR);
 const k40=kartu('40','#fff',WARNA.merah,330);Object.assign(k40.style,{left:'310px',top:'250px'});tl.fromTo(k40,{autoAlpha:0,scale:2,rotation:20,filter:'blur(14px)'},{autoAlpha:1,scale:1,rotation:5,filter:'blur(0px)',duration:.24,ease:'power3.in'},tE-.2);bunyi('kertas',tE+.02,{db:-11});tl.to(kam,{scale:1.045,duration:.06},tE+.03).to(kam,{scale:1,duration:.45},tE+.09);tl.to([k30,dr],{autoAlpha:0,duration:.05},tE+.02);
 const dr2=el({p:kam,x:730,y:590,html:'dirham',css:{font:'800 58px PJS',letterSpacing:'-.04em',background:WARNA.kuning,color:WARNA.tinta,padding:'6px 24px 12px',boxShadow:'10px 14px 16px rgba(3,8,30,.45)'}});tl.fromTo(dr2,{autoAlpha:0,x:60},{autoAlpha:1,x:0,rotation:-3,duration:.24},W('dirham."',68)-.06);
 // E: Ma'bad menyapu tambahan itu
 const tg3w=el({p:kam,w:1080,h:1920}),tg3=gb('tangan.png',{p:tg3w,cx:150,cy:1200,w:1560,imgcss:{filter:byg}});tl.fromTo(tg3,{x:-1500,rotation:-5},{x:-130,rotation:0,duration:.55,ease:'power3.inOut'},tMb-.05);tl.to(tg3,{x:520,rotation:4,duration:.5,ease:'power2.inOut'},tX-.12);
 for(let i=30;i<40;i++){tl.to(kp[i],{x:`+=${330+rn(i)*260}`,y:`+=${(rn(i+4)-.5)*420}`,rotation:`+=${rn(i)*300}`,duration:.55,ease:'power2.out'},tX-.04+rn(i)*.05)}for(const i of [6,7])tl.to(bn[i],{x:`+=${300+i*20}`,rotation:70+i*8,y:'+=60',duration:.55,ease:'power2.out'},tX-.02);bunyi('koin',tX+.02,{db:-11});
 // lampu kerja
 vinyet(.78,'4,9,32',34);el({css:{inset:'0',width:'1080px',height:'1920px',background:'radial-gradient(ellipse 60% 42% at 42% 36%,rgba(255,240,190,.20),transparent 70%)',mixBlendMode:'screen'}});butir(.2,12);
 // kaca pembesar menyapu saat bab berganti
 const lp=(t,cy)=>{const e=el({x:-200,y:cy-640,w:1280,h:1280,css:{borderRadius:'50%',boxShadow:'0 0 0 46px #0a0f22,0 0 0 54px #2c3a6d,0 0 0 1700px rgba(5,9,24,.0)',backdropFilter:'blur(0px) brightness(1.12)'}});tl.set(e,{autoAlpha:0},0);tl.set(e,{autoAlpha:1},t);tl.fromTo(e,{x:1500},{x:-1700,duration:.62,ease:'power2.inOut'},t);tl.set(e,{autoAlpha:0},t+.63);bunyi('wus',t,{dur:.6,db:-19})};lp(tS-.36,960);
 tl.fromTo(kam,{rotation:-1.6},{rotation:1.2,duration:DUR,ease:'none'},0);
 // subtitle tetap (acuan ini memakainya)
 const sb=(s,a,b)=>{const e=el({y:1610,w:1080,css:{textAlign:'center'}});el({p:e,tag:'span',html:s,css:{position:'relative',display:'inline-block',background:'rgba(8,12,30,.82)',color:'#fff',font:'700 54px/1.15 PJS',letterSpacing:'-.03em',padding:'12px 28px 18px',borderRadius:'16px'}});tampil(e,a,b)};
 const bt=[['Al-Kindi langsung menghitung.',0.02,tR-.03],['“Rumahmu tiga puluh dirham.',tR-.03,tK-.03],['Kalian berenam,',tK-.03,tJ-.03],['jadi tiap kepala lima dirham.',tJ-.03,tS-.03],['Sekarang kamu menambah dua orang,',tS-.03,tMk-.03],['maka mulai hari ini sewanya',tMk-.03,tE-.03],['empat puluh dirham.”',tE-.03,tMb-.03],['Ma’bad tidak terima.',tMb-.03,DUR+1]];bt.forEach(b=>sb(...b));
});
