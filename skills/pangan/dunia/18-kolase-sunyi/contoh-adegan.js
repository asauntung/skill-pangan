// Contoh adegan: satu tokoh yang yakin ada tempayan di kepalanya.
// Bahan di _bin/gerak/aset/: lelaki-hp.png, tempayan.png, tempayan-hp.png, tangan-hp.png, atap.jpg. Kertas, alas, dan butir film diambil otomatis dari _gerak/tekstur/.
mulai({dari:62.75,sampai:80.0},()=>{
 window.MUSIK={f:'<folder lagu>/<berkas>.wav',db:-19};
 latar('kertas-krem.jpg');
 const kam=el({css:{width:'1080px',height:'1920px'}});tl.fromTo(kam,{scale:1},{scale:1.035,duration:DUR,ease:'none'},0);
 const besar=(s,x,y,px,kira,al,o={})=>teks(s,{p:kam,x,y,px,b:800,ls:-.055,kira,al,grad:true,...o});
 // ——— tokoh: satu sosok yang sama sepanjang adegan
 const tA=W('Pasien',63),tY=W('yakin',67.5),tT=W('tempayan',68),tH=W('menghindari',72.2),tJ=W('berjalan',74),tM=W('melarang',75.5),tK=W('karena',77.2),tR=W('jatuh.',78.9);
 const bay=gb('lelaki-hp.png',{p:kam,cx:640,by:1720,h:1080,imgcss:{filter:'brightness(0) blur(16px)',opacity:.2}});
 const orang=el({p:kam,x:0,y:0,w:1080,h:1920});const badan=gb('lelaki-hp.png',{p:orang,cx:540,by:1690,h:1060});
 const jar=el({p:orang,w:1080,h:1920});const jb=gb('tempayan-hp.png',{p:jar,cx:648,by:700,h:330,imgcss:{filter:'brightness(0) blur(16px)',opacity:.17}});tl.fromTo(jb,{opacity:0},{opacity:1,duration:.4},W('tempayan',68)+.2);const tj=gb('tempayan.png',{p:jar,cx:548,by:676,h:330,imgcss:{filter:'saturate(1.55) hue-rotate(17deg) brightness(1.22) contrast(1.05)'}});tl.set(jar,{transformOrigin:'548px 668px'},0);
 buka(orang,tA-.25,{s:1.07,b:26,d:.5});buka(bay,tA-.1,{s:1.02,d:.6});
 // A: melankolia
 const a1=teks('Pasien ini terkena penyakit',{p:kam,x:540,y:286,px:56,b:600,al:'tengah',kira:63});
 const a2=teks('yang waktu itu disebut',{p:kam,x:540,y:360,px:56,b:600,al:'tengah',kira:64.8});
 const gm=el({p:kam,w:1080,h:1920});kam.insertBefore(gm,orang);const a3=besar('melankolia.',540,430,158,66,'tengah',{p:gm});
 const tB=W('Ia',67.3)-.12;[a1,a2,gm].forEach(e=>tutup(e,tB-.12));
 tl.to([orang,bay],{x:210,duration:.75,ease:'power3.inOut'},tB-.1);
 // B: tempayan raksasa menyusut dan mendarat di kepala
 tl.fromTo(jar,{opacity:0},{opacity:1,duration:.08},tT-.12);tl.fromTo(tj,{scale:7.5,y:900,x:-160,filter:'blur(30px)'},{scale:1,y:0,x:0,filter:'blur(0px)',duration:.62,ease:'expo.out'},tT-.12);
 tl.to(badan,{scaleY:.985,transformOrigin:'50% 100%',duration:.1,ease:'power2.out'},tT+.2);tl.to(badan,{scaleY:1,duration:.35},tT+.3);
 bunyi('wus',tT-.2,{dur:.6,db:-20});bunyi('tempayan',tT+.28,{db:-13});
 const b1=teks('Ia yakin ada',{p:kam,x:112,y:560,px:56,b:600,kira:67.4}),b2=teks('tempayan',{p:kam,x:106,y:622,px:104,b:800,ls:-.055,kira:68.1}),b3=teks('di atas kepalanya',{p:kam,x:112,y:744,px:56,b:600,kira:68.7}),b4=teks('yang',{p:kam,x:112,y:872,px:56,b:600,kira:69.9}),b5=besar('tidak',104,928,132,70.2),b6=besar('pernah',104,1056,132,70.5),b7=besar('lepas.',104,1184,132,71);
 // tangan menarik tempayan; ia bergeming
 const tg=gb('tangan-hp.png',{p:kam,cx:250,cy:520,w:760});const tP=W('pernah',70.5);tl.fromTo(tg,{x:-900,rotation:4,filter:'blur(10px)'},{x:30,rotation:-3,filter:'blur(0px)',duration:.42,ease:'power3.out'},tP-.28);
 tl.to(jar,{rotation:-5,duration:.16,ease:'power2.out'},tP+.12).to(jar,{rotation:3,duration:.16,ease:'sine.inOut'},tP+.3).to(jar,{rotation:0,duration:.4,ease:'power2.out'},tP+.46);tl.to(tg,{x:-1000,filter:'blur(12px)',duration:.32,ease:'power3.in'},tP+.42);
 bunyi('gesek',tP+.1,{dur:.4,db:-24});
 const tC=W('Ia',71.7)-.1;[b1,b2,b3,b4,b5,b6,b7].forEach(e=>tutup(e,tC-.14,{d:.16}));
 // C: atap rendah turun, ia menyingkir
 tl.to([orang,bay],{x:150,duration:.5,ease:'power2.inOut'},tC-.05);
 const atap=el({p:kam,x:430,y:-40,w:760,h:560,css:{background:'url(/aset/atap.jpg) 40% 0/1500px auto',boxShadow:'0 46px 60px rgba(40,34,20,.42)',filter:'contrast(1.1)'}});el({p:atap,x:0,y:520,w:760,h:40,css:{background:'linear-gradient(#5b574c,#23211c)'}});
 tl.fromTo(atap,{y:-640},{y:0,duration:.95,ease:'power3.inOut'},tC+.12);bunyi('berat',tC+.3,{dur:.8,db:-17});
 tl.to([orang,bay],{x:-300,duration:.62,ease:'power3.inOut'},tH+.02);tl.to(jar,{rotation:7,duration:.3,ease:'power2.out'},tH+.05).to(jar,{rotation:-3,duration:.35,ease:'sine.inOut'},tH+.4).to(jar,{rotation:0,duration:.35},tH+.75);
 const c1=teks('Ia selalu',{p:kam,x:560,y:640,px:56,b:600,kira:71.7}),c2=teks('menghindari',{p:kam,x:554,y:706,px:78,b:800,ls:-.055,kira:72.2}),c3=teks('atap yang',{p:kam,x:560,y:800,px:56,b:600,kira:72.8}),c4=besar('rendah.',552,850,122,73.2);
 const tD=W('Ia',73.6)-.1;[c1,c2,c3,c4].forEach(e=>tutup(e,tD-.12,{d:.16}));tl.to(atap,{y:-760,duration:.55,ease:'power3.in'},tD-.2);
 // D: langkah pelan, tempayan diseimbangkan
 const L=[-300,-215,-120,-20,60];for(let i=1;i<5;i++){const t=tD+.12+(i-1)*.5;tl.to([orang,bay],{x:L[i],duration:.36,ease:'sine.inOut'},t);tl.to(orang,{y:-9,rotation:i%2?.9:-.9,transformOrigin:'540px 1690px',duration:.18,ease:'sine.out'},t).to(orang,{y:0,rotation:0,duration:.2,ease:'sine.in'},t+.18);tl.to(jar,{rotation:i%2?-2.6:2.6,duration:.3,ease:'sine.inOut'},t+.05);bunyi('langkah',t+.36,{db:-24})}tl.to(jar,{rotation:0,duration:.3},tD+2.2);
 const gm2=el({p:kam,w:1080,h:1920});kam.insertBefore(gm2,orang);const d1=teks('Ia berjalan',{p:kam,x:540,y:226,px:56,b:600,al:'tengah',kira:73.6}),d2=besar('pelan-pelan',540,282,132,74.6,'tengah',{p:gm2});const tE=W('dan',75.4);[d1,d2].forEach(e=>tutup(e,tE-.05,{d:.16}));
 // melarang mendekat: tangan-tangan maju lalu surut
 const g1=gb('tangan-hp.png',{p:kam,cx:120,cy:840,w:700}),g2=el({p:kam,w:1080,h:1920,css:{transform:'scaleX(-1)'}}),g2i=gb('tangan-hp.png',{p:g2,cx:120,cy:1080,w:760});
 tl.fromTo(g1,{x:-760,filter:'blur(12px)'},{x:10,filter:'blur(0px)',duration:.5},tM-.12);tl.fromTo(g2i,{x:-800,filter:'blur(12px)'},{x:20,filter:'blur(0px)',duration:.5},tM+.04);const tN=W('mendekat,',76.4);tl.to([g1,g2i],{x:-860,filter:'blur(14px)',duration:.4,ease:'power3.in',stagger:.05},tN+.16);bunyi('wus',tM-.1,{dur:.5,db:-25});bunyi('wus',tN+.2,{dur:.5,db:-25});
 const e1=teks('dan melarang orang',{p:kam,x:540,y:226,px:56,b:600,al:'tengah',kira:75.4}),e2=teks('mendekat,',{p:kam,x:540,y:284,px:104,b:800,ls:-.055,al:'tengah',kira:76.4});[e1,e2].forEach(e=>tutup(e,tK-.12,{d:.16}));
 // E: yang ditakutkan (bayangan tempayan jatuh), tempayan aslinya tetap di kepala
 const h=gb('tempayan.png',{p:kam,cx:612,by:676,h:330,imgcss:{filter:'brightness(0)',opacity:.42}});tl.set(h,{opacity:0},0);tl.fromTo(h,{opacity:0,x:0,y:0,rotation:0,filter:'blur(8px)'},{opacity:1,duration:.12},tR-.12);tl.to(h,{x:235,y:1000,rotation:128,filter:'blur(3px)',duration:.62,ease:'power2.in'},tR-.1);tl.to(h,{y:985,duration:1.2,ease:'power1.out'},tR+.52);
 tl.to(jar,{rotation:9,duration:.28,ease:'power2.out'},tR-.14).to(jar,{rotation:0,duration:.6,ease:'power2.inOut'},tR+.2);bunyi('berat',tR+.42,{dur:.5,db:-15});
 const f1=teks('karena takut tempayan itu',{p:kam,x:540,y:226,px:56,b:600,al:'tengah',kira:77.2});const f2=teks('jatuh.',{p:kam,x:262,y:300,px:150,b:800,ls:-.055,al:'tengah',kira:78.9});tl.to(f2,{y:58,x:16,rotation:9,transformOrigin:'0% 60%',duration:.5,ease:'power2.in'},tR+.16);
 el({x:64,y:1826,html:'ilustrasi',css:{font:'500 26px PJS',color:'rgba(20,24,42,.6)'}});vinyet(.62,'74,64,38',40);butir(.16,12);
});
