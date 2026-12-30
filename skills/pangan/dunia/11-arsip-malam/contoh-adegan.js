// Contoh adegan: penulis kitab tentang badan dan jiwa: tahun mundur, halaman distabilo, lingkaran cahaya, rel contoh.
// Bahan di _bin/gerak/aset/: lelaki-hp.png, termometer.png, gelas.png. Kertas, alas, dan butir film diambil otomatis dari _gerak/tekstur/.
mulai({dari:5.35,sampai:29.1},()=>{
 window.MUSIK={f:'<folder lagu>/<berkas>.wav',db:-19};
 const A=el({w:1080,h:1920}),H=el({w:1080,h:1920}),M=el({w:1080,h:1920});
 const tS=W('Seorang',5.5),tN=W('Abu',7),tU=W('sudah',8.4),tB=W('seribu',10.4),tL=W('lebih',11.2),tD=W('dan',12.2),tK=W('Kitabnya',14.4),tM=W('Beliau',17.8),tG=W('dan',21.7),tBd=W('Badan',24),tDm=W('demam,',25),tJ=W('jiwa',26.2),tSd=W('sedih',27.2),tMl=W('meluap.',28);
 // ——— babak kertas arsip
 latar('kertas-abu.jpg',{});A.appendChild(P.lastChild);
 const sil=gb('lelaki-hp.png',{p:A,cx:700,y:330,h:3500,imgcss:{filter:'brightness(0) blur(30px)',opacity:.62}});
 tl.fromTo(sil,{opacity:.55,scale:1.06},{opacity:1,scale:1,duration:.6,ease:'power2.out'},0);tl.to(sil,{x:-26,duration:tU-tS,ease:'none'},tS);
 const s1=teks('Seorang penulis bernama',{p:A,x:540,y:676,px:58,b:600,al:'tengah',kira:5.5});
 const nm=el({p:A,w:1080,h:1920});const n1=teks('Abu Zaid',{p:nm,x:540,y:760,px:250,b:400,fam:'Serif',ls:-.045,al:'tengah',kira:7,gaya:'besar',c:'#fbf8f0',css:{textShadow:'0 10px 40px rgba(10,14,30,.35)'}}),n2=teks('al-Balkhi',{p:nm,x:540,y:975,px:250,b:400,fam:'Serif',ls:-.045,al:'tengah',kira:7.7,gaya:'besar',c:'#fbf8f0',css:{textShadow:'0 10px 40px rgba(10,14,30,.35)'}});
 const kil=el({p:A,x:-500,y:700,w:260,h:620,css:{background:'linear-gradient(90deg,transparent,rgba(255,236,150,.75),transparent)',transform:'skewX(-24deg)',mixBlendMode:'screen',filter:'blur(18px)'}});tl.fromTo(kil,{x:-300},{x:1900,duration:.9,ease:'power2.inOut'},tN+.75);
 bunyi('wus',tN-.1,{dur:.6,db:-22});
 [s1,nm,sil].forEach(e=>tutup(e,tU-.2,{d:.22}));
 // tahun bergulir mundur
 const u1=teks('sudah membahas sakit seperti ini',{p:A,x:540,y:700,px:58,b:600,al:'tengah',kira:8.4});
 const th=[2026,1950,1840,1717,1603,1498,1392,1271,1150,1040,934];const gl=gulir({p:A,x:540,y:790,px:270,nilai:th,t:tU-.05,d:tB-tU-.05,e:'power2.inOut',beda:0});buka(gl,tU-.12,{s:1.04,b:14,d:.25});const mw=teks('Masehi',{p:A,x:540,y:1095,px:40,b:500,al:'tengah',t:tU+.05,c:'#6d6a62'});bunyi('gulir',tU,{dur:tB-tU,db:-24});
 [u1,gl,mw].forEach(e=>tutup(e,tB-.16,{d:.16,b:26}));
 // seribu: angka memenuhi layar lalu larut menjadi sosok
 const ak=el({p:A,x:-40,y:120,w:1160,h:1500});const at=el({p:ak,html:'1000',css:{fontFamily:'Serif',fontSize:'592px',lineHeight:'.8',letterSpacing:'-.075em',color:WARNA.malam,transform:'scale(1.02,2.55)',transformOrigin:'0 0',whiteSpace:'nowrap',WebkitMaskImage:'linear-gradient(#000 46%,transparent 104%)'}});
 tl.fromTo(ak,{opacity:0,scale:1.28,filter:'blur(34px)'},{opacity:1,scale:1,filter:'blur(1.6px)',duration:.5,ease:'expo.out'},tB-.1);bunyi('debum',tB-.02,{db:-15});
 const u2=teks('tahun lebih yang lalu,',{p:A,x:540,y:1500,px:58,b:700,al:'tengah',kira:10.9});
 const sil2=gb('lelaki-hp.png',{p:A,cx:640,y:380,h:3300,imgcss:{filter:'brightness(0) blur(26px)',opacity:.6}});tl.fromTo(sil2,{opacity:0},{opacity:1,duration:1.0,ease:'power1.inOut'},tD-.35);tl.to(ak,{opacity:0,filter:'blur(26px)',duration:1.0,ease:'power1.inOut'},tD-.3);tutup(u2,tD-.15);
 const u3=teks('dan penjelasannya',{p:A,x:540,y:800,px:58,b:600,al:'tengah',kira:12.2}),u4=teks('berbeda.',{p:A,x:540,y:868,px:150,b:800,ls:-.055,al:'tengah',kira:13.1,c:'#fbf8f0'});
 A.appendChild(vinyet(.5,'60,56,46',44));
 // ——— halaman kitab, kamera ikut membaca
 const kil2=(t,p)=>{const e=el({p:P,y:-900,w:1080,h:3800,css:{background:'radial-gradient(circle at 30% 60%,#fff 0,#ffe27a 20%,#f0a41c 40%,#d4122a 66%,rgba(120,8,22,.2) 92%)',mixBlendMode:'screen'}});tl.set(e,{opacity:0},0);tl.fromTo(e,{opacity:0,y:700},{opacity:1,y:0,duration:.1,ease:'none'},t-.1).to(e,{opacity:0,y:-600,duration:.26,ease:'power1.out'},t+.02);bunyi('kilat',t-.12,{db:-22})};
 latar('#1a1b20');H.appendChild(P.lastChild);const pr=el({p:H,w:1080,h:1920,css:{perspective:'1500px'}});const hl=el({p:pr,x:-330,y:-260,w:1750,h:3300,css:{background:'url(/aset/kertas-krem.jpg)',padding:'150px 170px',direction:'rtl',fontFamily:'Amiri',fontSize:'69px',lineHeight:'1.92',textAlign:'justify',color:'#17181c'}});
 const st=(s,id)=>`<span id="${id}" style="background:linear-gradient(${WARNA.kuning},${WARNA.kuning}) 100% 58%/0% 62% no-repeat">${s}</span>`;
 hl.innerHTML=`<div style="text-align:center;font-size:104px;line-height:1.7;margin-bottom:34px">${st('مصالح الأبدان والأنفس','jd')}</div><div style="text-align:center;font-size:58px;margin-bottom:50px">الباب الأول في الإخبار عن مبلغ الحاجة إلى تدبير مصالح الأنفس</div><p style="margin:0">ونحن نقصد في هذه المقالة للإخبار بوجه تدبير مصالح الأنفس، وحفظ قواها على سبيل الصلاح والاعتدال، وجهة التدبير في نفي الأعراض النفسانيّة التي تعرض لها. ونبدأ فنقول:</p><p style="margin:0">إنّ ${st('الإنسان لمّا كان مركّبا من بدن ونفس','ks')}، صار يوجد له من قبل كلّ منهما ${st('صلاح وفساد، وصحّة ومرض وسقم','kt')}، وأعراض تعرض له في صحّتها، فتفسدها عليه، وينسب إليه خصوصا.</p><p style="margin:0">فالأعراض التي تعرض للبدن فتفسد صحّته هي مثل: الحمّى، والصداع، وسائر الأوجاع التي تعرض له في كلّ من أعضائه، والأعراض النفسانيّة هي مثل: الغضب، والغمّ، والخوف، والجزع، وما أشبهها.</p><p style="margin:0">وهذه الأعراض النفسانيّة هي ألزم للإنسان، وأكثر اعتراء له من الأعراض البدنيّة؛ وذلك أنّ الأعراض البدنيّة قد يسلم الواحد بعد الواحد منها حتى لا يكاد يعرض له في أكثر أيّام عمره منها أو من عامّتها شيء.</p>`;
 tl.set(hl,{rotationX:24,rotationZ:-8,rotationY:9,transformOrigin:'50% 20%'},0);tl.fromTo(hl,{x:120,y:560,z:60},{x:60,y:500,z:120,duration:tM-tK+.5,ease:'sine.inOut'},tK-.5);tl.to(hl,{y:-150,x:150,z:250,duration:1.15,ease:'power3.inOut'},tM-.35);tl.to(hl,{y:-190,x:60,duration:tG-tM-.8,ease:'none'},tM+.8);
 const sap=(id,t,d)=>tl.fromTo('#'+id,{backgroundSize:'0% 62%'},{backgroundSize:'100% 62%',duration:d,ease:'none'},t);sap('jd',W('Mashalih',15.5),1.7);sap('ks',W('manusia',18.8),2.3);sap('kt',W('jiwa,',21)-.05,.7);bunyi('stabilo',W('Mashalih',15.5),{dur:1.7,db:-23});bunyi('stabilo',W('manusia',18.8),{dur:2.3,db:-23});
 // kedalaman bidang: atas dan bawah halaman kabur, tepi gelap
 for(const [a,b] of [['#000 0,#000 9%,transparent 21%',1],['transparent 66%,#000 88%',1]])el({p:H,w:1080,h:1920,css:{backdropFilter:'blur(9px)',WebkitMaskImage:`linear-gradient(${a})`}});
 H.appendChild(vinyet(.93,'10,12,22',22));el({p:H,x:0,y:1180,w:1080,h:740,css:{background:'linear-gradient(transparent,rgba(8,11,24,.93) 48%)'}});
 const h1=teks('Kitabnya berjudul',{p:H,x:108,y:1490,px:56,b:600,c:'#e9e6dc',kira:14.4}),h2=teks('Mashalih al-Abdan',{p:H,x:104,y:1558,px:86,b:400,fam:'Serif',it:1,ls:-.025,c:'#fff',kira:15.5}),h3=teks('wa al-Anfus.',{p:H,x:104,y:1645,px:86,b:400,fam:'Serif',it:1,ls:-.025,c:'#fff',kira:16.7});[h1,h2,h3].forEach(e=>tutup(e,tM-.15));
 const h4=teks('Beliau menulis bahwa manusia',{p:H,x:108,y:1490,px:56,b:600,c:'#e9e6dc',kira:17.8}),h5=teks('tersusun dari badan dan jiwa,',{p:H,x:104,y:1562,px:58,b:800,ls:-.045,c:'#fff',kira:19.4,warna:{badan:WARNA.kuning,jiwa:WARNA.kuning}});
 tampil(A,0,tK-.42);tampil(H,tK-.42,tG-.06);kil2(tK-.42);kil2(tG-.06);
 // ——— babak ruang malam: garis cahaya
 latar(`radial-gradient(ellipse 80% 60% at 50% 45%,${WARNA.malam2},${WARNA.malam} 70%)`);M.appendChild(P.lastChild);tampil(M,tG-.06);
 const lk=svg(`<g fill="none" stroke-width="5" style="filter:drop-shadow(0 0 9px rgba(255,236,170,.9)) drop-shadow(0 0 26px rgba(248,199,21,.55))"><g id="gb1"><circle id="r1" cx="400" cy="860" r="215" stroke="#fff"/></g><g id="gb2"><circle id="r2" cx="680" cy="860" r="215" stroke="#fff"/></g><circle id="d1" cx="400" cy="860" r="215" stroke="#fff" opacity="0"/><circle id="d2" cx="680" cy="860" r="215" stroke="#fff" opacity="0"/><path id="rel" d="M-60 990 C 160 930 330 940 540 985 S 930 1050 1150 960" stroke="#fff"/></g>`,{p:M,w:1080,h:1920});
 tl.fromTo('#r1',{drawSVG:'62% 62%'},{drawSVG:'62% 162%',duration:.75,ease:'power2.inOut'},tG-.02);tl.fromTo('#r2',{drawSVG:'12% 12%'},{drawSVG:'12% 112%',duration:.75,ease:'power2.inOut'},tG+.1);
 const lb1=teks('badan',{p:M,x:330,y:826,px:58,b:700,c:'#fff',al:'tengah',t:tG+.2,gaya:'acak'}),lb2=teks('jiwa',{p:M,x:752,y:826,px:58,b:700,c:'#fff',al:'tengah',t:tG+.32,gaya:'acak'});
 const m1=teks('dan dua-duanya',{p:M,x:540,y:1220,px:54,b:500,c:'#dfe4f5',al:'tengah',kira:21.7}),m2=teks('bisa sakit.',{p:M,x:540,y:1288,px:104,b:800,ls:-.05,c:'#fff',al:'tengah',kira:22.9});
 const tSk=W('sakit.',23.3);for(const [d,r] of [['#d1','#r1'],['#d2','#r2']]){tl.set(d,{opacity:0},0);for(const k of [0,.42]){tl.fromTo(d,{opacity:.9,attr:{r:215}},{opacity:0,attr:{r:290},duration:.5,ease:'power2.out',immediateRender:false},tSk-.12+k)}tl.to(r,{stroke:'#ff5a63',duration:.16},tSk-.1);tl.to(r,{stroke:'#fff',duration:.3},tSk+.75)}
 tl.to([lb1,lb2],{color:'#ff8a8f',duration:.15},tSk-.1);bunyi('denyut',tSk-.1,{db:-17});bunyi('denyut',tSk+.32,{db:-20});
 const tR=tBd-.16;[m1,m2,lb1,lb2].forEach(e=>tutup(e,tR-.06,{d:.18}));tl.to('#gb2',{opacity:0,duration:.25},tR-.05);tl.to('#gb1',{opacity:0,scale:1.25,transformOrigin:'400px 860px',duration:.3},tR);
 // rel cahaya: contoh lewat bergiliran
 tl.fromTo('#rel',{drawSVG:'0% 0%'},{drawSVG:'0% 100%',duration:.6,ease:'power2.out'},tR);tl.set('#rel',{opacity:0},0);tl.set('#rel',{opacity:1},tR);
 const s1g=el({p:M,w:1080,h:1920}),s2g=el({p:M,w:1080,h:1920});const tm=gb('termometer.png',{p:s1g,cx:540,cy:930,h:820});
 const rk=el({p:tm,x:0,y:0,w:228,h:820});tl.fromTo(s1g,{x:1050,rotation:5},{x:0,rotation:0,duration:.6,ease:'expo.out'},tR+.02);
 const mr=svg(`<path id="raksa" d="M80 637 L258 153" stroke="${WARNA.merah}" stroke-width="12" stroke-linecap="round" fill="none"/>`,{p:tm,w:352,h:820});tl.fromTo('#raksa',{drawSVG:'0% 4%'},{drawSVG:'0% 96%',duration:.62,ease:'power2.inOut'},tDm-.28);bunyi('wus',tR,{dur:.5,db:-22});bunyi('naik',tDm-.25,{dur:.6,db:-25});
 const g1=teks('Badan bisa terkena',{p:s1g,x:540,y:350,px:58,b:600,c:'#dfe4f5',al:'tengah',kira:24}),g2=teks('demam,',{p:s1g,x:540,y:410,px:120,b:800,ls:-.05,c:'#fff',al:'tengah',kira:25});
 const tQ=W('sedangkan',25.6)-.1;tl.to(s1g,{x:-1150,duration:.6,ease:'power3.inOut'},tQ);tl.fromTo(s2g,{x:1150},{x:0,duration:.6,ease:'power3.inOut'},tQ);tl.to('#rel',{x:-34,duration:.6,ease:'power3.inOut'},tQ);bunyi('wus',tQ+.05,{dur:.6,db:-22});
 const gw=el({p:s2g,x:150,y:520,w:780,h:1000,css:{WebkitMaskImage:'radial-gradient(ellipse 48% 50% at 50% 52%,#000 62%,transparent 100%)',overflow:'hidden'}});const gi=gb('gelas.png',{p:gw,cx:372,cy:470,h:1230});tl.fromTo(gi,{scale:1.05},{scale:1.0,duration:3,ease:'none'},tQ);
 // meluap: air tumpah dari bibir gelas ke rel
 const lu=el({p:s2g,w:1080,h:1920});const c=document.createElement('canvas');c.width=1080;c.height=1920;Object.assign(c.style,{position:'absolute',left:0,top:0,mixBlendMode:'screen'});lu.appendChild(c);const x=c.getContext('2d');const rn=i=>{const v=Math.sin(i*127.1+11.7)*43758.5453;return v-Math.floor(v)};
 kait.push(t=>{x.clearRect(0,0,1080,1920);const q=t-(tMl-.62);if(q<=0)return;for(let i=0;i<900;i++){const t0=rn(i)*1.15,u=q-t0;if(u<=0)continue;const sisi=rn(i+400)<.5?-1:1,bx=540+sisi*(158+rn(i+9)*8),v=sisi*(26+rn(i+70)*95);let X=bx+v*u,Y=862+240*u*u*(1.4+rn(i+30))+30*u;const dasar=1296+rn(i+8)*26;if(Y>dasar){X+=v*(u)*.9;Y=dasar}const r=1.6+rn(i+5)*3.4;x.fillStyle=`rgba(${205+rn(i)*50},${222+rn(i+1)*33},255,${.35+rn(i+2)*.4})`;x.beginPath();x.ellipse(X,Y,r*(Y>=dasar?2.4:1),r*(Y>=dasar?.6:3.4),0,0,7);x.fill()}
  const w=Math.min(1,q/.9);const g=x.createRadialGradient(540,1308,0,540,1308,470*w+1);g.addColorStop(0,'rgba(120,165,255,.5)');g.addColorStop(1,'rgba(120,165,255,0)');x.save();x.translate(0,1308*.86);x.scale(1,.14);x.fillStyle=g;x.fillRect(0,1308-500,1080,1000);x.restore()});
 const k1=teks('sedangkan jiwa bisa terkena',{p:s2g,x:540,y:350,px:58,b:600,c:'#dfe4f5',al:'tengah',kira:25.7}),k2=teks('sedih yang meluap.',{p:s2g,x:540,y:414,px:96,b:800,ls:-.05,c:'#fff',al:'tengah',kira:27.2,warna:{meluap:WARNA.kuning}});bunyi('tuang',tMl-.4,{dur:1.2,db:-22});
 M.appendChild(vinyet(.6,'3,6,18',50));butir(.12,12);
});
