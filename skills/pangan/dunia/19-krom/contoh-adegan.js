// Contoh adegan: dua benda krom melebur menjadi satu, lalu dua gelombang.
// Bahan di _bin/gerak/aset/: tidak ada (bendanya dimodelkan di kode). Kertas, alas, dan butir film diambil otomatis dari _gerak/tekstur/.
import * as THREE from 'three';
mulai({dari:92.35,sampai:105.75,logoOp:.8},()=>{
 window.MUSIK={f:'<folder lagu>/<berkas>.wav',db:-19,mulai:30};
 const besar={b:800,ls:-.055},keci={b:600,ls:-.03,px:56};latar('kertas-krem.jpg');
 const kisi=el({x:140,y:300,w:800,h:900,css:{backgroundImage:'linear-gradient(rgba(40,69,147,.16) 2px,transparent 2px),linear-gradient(90deg,rgba(40,69,147,.16) 2px,transparent 2px)',backgroundSize:'80px 80px',WebkitMaskImage:'radial-gradient(circle,#000,transparent 70%)'}});
 const blk=el({w:1080,h:1920});                       // teks raksasa di belakang benda
 // ——— panggung three.js: krom nyata, bayangan jatuh ke dinding
 const w=innerWidth,h=innerHeight,R=new THREE.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true});R.setPixelRatio(2);R.setSize(w,h,false);R.shadowMap.enabled=true;R.shadowMap.type=THREE.VSMShadowMap;R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=1.12;
 const cw=el({w:1080,h:1920});Object.assign(R.domElement.style,{width:'1080px',height:'1920px',display:'block'});cw.appendChild(R.domElement);
 const S=new THREE.Scene(),cam=new THREE.PerspectiveCamera(26,1080/1920,.1,100);cam.position.set(0,0,24);
 // lingkungan studio: kotak lampu putih, satu bidang biru dan satu kuning merek terpantul di logam
 const E=new THREE.Scene();E.background=new THREE.Color('#3a3f4d');const lampu=(c,k,x,y,z,a,b)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(a,b),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(k),side:2}));m.position.set(x,y,z);m.lookAt(0,0,0);E.add(m)};
 lampu('#ffffff',7,-7,8,4,5,9);lampu('#ffffff',4,8,4,6,3,12);lampu('#ffffff',2.2,0,-9,3,14,3);lampu('#284593',3.2,9,-3,-2,8,10);lampu('#F8C715',4.5,-9,-4,3,3,9);lampu('#05070d',1,0,0,-10,22,22);lampu('#05070d',1,-3,3,9,2.2,12);lampu('#05070d',1,4,-6,8,7,2);
 const env=new THREE.PMREMGenerator(R).fromScene(E,.015).texture;
 const krom=new THREE.MeshPhysicalMaterial({color:'#d9dde6',metalness:1,roughness:.1,envMap:env,envMapIntensity:1.15,side:2,transparent:true}),gelap=new THREE.MeshPhysicalMaterial({color:'#0a0f22',metalness:.9,roughness:.32,envMap:env,envMapIntensity:.6,side:2,transparent:true}),emas=new THREE.MeshPhysicalMaterial({color:'#F8C715',metalness:1,roughness:.16,envMap:env,envMapIntensity:1.5,transparent:true});
 const L=new THREE.DirectionalLight('#fff',2.4);L.position.set(-6,9,13);L.castShadow=true;L.shadow.mapSize.set(2048,2048);Object.assign(L.shadow.camera,{left:-9,right:9,top:13,bottom:-13,far:50});L.shadow.radius=11;L.shadow.blurSamples=22;S.add(L);
 const dd=new THREE.Mesh(new THREE.PlaneGeometry(40,60),new THREE.ShadowMaterial({opacity:.3,color:'#2a2413'}));dd.position.z=-3.1;dd.receiveShadow=true;S.add(dd);
 // sangkakala: tanduk melengkung yang membesar ke corongnya
 const kv=new THREE.CatmullRomCurve3([[-3.1,-1.9,.2],[-2.1,-2.15,.1],[-.9,-1.75,0],[.35,-.85,0],[1.35,.45,.1],[2.05,1.95,.3]].map(p=>new THREE.Vector3(...p)));const rj=u=>.10+.17*u+1.02*Math.pow(u,6.2);
 const NU=220,NV=72,pos=[],ix=[],fr=kv.computeFrenetFrames(NU,false);for(let i=0;i<=NU;i++){const u=i/NU,p=kv.getPointAt(u),n=fr.normals[i],b=fr.binormals[i],r=rj(u)*(1+.012*Math.sin(u*150)*(u<.72?1:0));for(let j=0;j<=NV;j++){const a=j/NV*6.28318;pos.push(p.x+(Math.cos(a)*n.x+Math.sin(a)*b.x)*r,p.y+(Math.cos(a)*n.y+Math.sin(a)*b.y)*r,p.z+(Math.cos(a)*n.z+Math.sin(a)*b.z)*r)}}for(let i=0;i<NU;i++)for(let j=0;j<NV;j++){const a=i*(NV+1)+j,b=a+NV+1;ix.push(a,b,a+1,b,b+1,a+1)}
 const gt=new THREE.BufferGeometry();gt.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));gt.setIndex(ix);gt.computeVertexNormals();
 const cincin=(u,k,m)=>{const t=new THREE.Mesh(new THREE.TorusGeometry(rj(u)*1.0+k*.4,k,20,90),m);t.position.copy(kv.getPointAt(u));t.quaternion.setFromUnitVectors(new THREE.Vector3(0,0,1),kv.getTangentAt(u));t.castShadow=true;return t};
 const ujung=kv.getPointAt(1),arah=kv.getTangentAt(1);
 const buat=()=>{const g=new THREE.Group(),m=k=>k.clone();const a=m(krom),b=m(emas),c=m(gelap);const t=new THREE.Mesh(gt,a);t.castShadow=true;g.add(t,cincin(1,.075,a),cincin(.02,.07,b),cincin(.42,.06,b),cincin(.72,.075,b));const dl=new THREE.Mesh(new THREE.CircleGeometry(rj(.93)*.98,60),c);dl.position.copy(kv.getPointAt(.93));dl.quaternion.setFromUnitVectors(new THREE.Vector3(0,0,1),arah);g.add(dl);g.mat=[a,b,c];S.add(g);return g};
 const A=buat(),B=buat();const set=(g,o)=>{tl.set(g.position,{x:o.x,y:o.y,z:o.z||0},o.t);tl.set(g.rotation,{x:o.rx||0,y:o.ry||0,z:o.rz||0},o.t);tl.set(g.scale,{x:o.s,y:o.s,z:o.s},o.t)};
 const ke=(g,t,d,o,e='power3.inOut')=>{const q={duration:d,ease:e};tl.to(g.position,{x:o.x,y:o.y,z:o.z||0,...q},t);tl.to(g.rotation,{x:o.rx||0,y:o.ry||0,z:o.rz||0,...q},t);tl.to(g.scale,{x:o.s,y:o.s,z:o.s,...q},t)};
 const tS=W('Syekh',92.6),tC=W('menciptakan',94.9),tD=W('dua',95.6),tK=W('sangkakala.',96),tA=W("Asy-Sya'bi",96.8),tM=W('menegur,',99.1),tB=W('"Bertakwalah',99.7),tSg=W('Sangkakala',101.3),tH=W('hanya',102.3),tSt=W('satu,',102.7),tY=W('dan',103.4),tDu=W('dua',103.8),tT=W('tiupannya."',104.6);
 // 1 sangkakala pertama melesat diagonal, yang kedua menyusul pada kata "dua"
 set(A,{t:0,x:-9,y:-9,s:.95,rx:.3,ry:-1.2,rz:-.5});set(B,{t:0,x:11,y:3,s:.95,rx:.3,ry:2.2,rz:.3});
 ke(A,.06,.85,{x:.02,y:-.9,s:.9,ry:-.15,rz:.05},'expo.out');bunyi('wus',.05,{dur:.7,db:-20});ke(A,tD-.32,.6,{x:-.92,y:.95,s:.64,ry:-.1,rz:.1});ke(B,tD-.3,.62,{x:.92,y:-2.15,s:.64,ry:.12,rz:.02},'expo.out');bunyi('wus',tD-.3,{dur:.6,db:-19});bunyi('logam',tD+.12,{db:-20});
 const x1=[teks('Syekh itu membawakan hadis',{x:540,y:276,...keci,al:'tengah',kira:92.6}),teks('bahwa Allah menciptakan',{x:540,y:346,...keci,al:'tengah',kira:94.2})];const x2=teks('dua',{p:blk,x:540,y:392,px:430,...besar,ls:-.075,al:'tengah',kira:95.6,gaya:'besar',grad:'linear-gradient(#a9b2c9,#5f6b8e)'}),x3=teks('sangkakala.',{x:540,y:1600,px:128,...besar,al:'tengah',kira:96});
 // 2 teguran: benda mundur dan kabur, kata yang berbicara
 [...x1,x3].forEach(e=>tutup(e,tA-.13,{d:.14}));tutup(x2,tA-.13,{d:.16});ke(A,tA-.12,.7,{x:-1.9,y:2.6,z:-1.2,s:.5,ry:-.6,rz:.4});ke(B,tA-.12,.7,{x:1.9,y:-4.3,z:-1.2,s:.5,ry:.5,rz:-.3});tl.to(cw,{filter:'blur(9px)',opacity:.55,duration:.5},tA-.1);
 const y1=[teks('Asy-Sya’bi',{x:540,y:730,px:104,...besar,al:'tengah',t:tA}),teks('mempercepat salatnya,',{x:540,y:850,...keci,al:'tengah',kira:97.6}),teks('lalu menegur,',{x:540,y:930,px:104,...besar,al:'tengah',kira:98.7,warna:{menegur:WARNA.merah}})];y1.forEach(e=>tutup(e,tB-.12,{d:.14}));
 const z1=[teks('“Bertakwalah',{x:540,y:760,px:138,...besar,al:'tengah',t:tB}),teks('kepada Allah.',{x:540,y:908,px:104,...besar,al:'tengah',kira:100.5})];z1.forEach(e=>tutup(e,tSg-.13,{d:.14}));
 // 3 "hanya satu": dua melebur menjadi satu, kata dua dicoret
 tl.to(cw,{filter:'blur(0px)',opacity:1,duration:.35},tSg-.2);ke(A,tSg-.22,.55,{x:-.92,y:.75,s:.64,ry:-.1,rz:.1});ke(B,tSg-.22,.55,{x:.92,y:-2.35,s:.64,ry:.12,rz:.02});
 const d1=teks('Sangkakala itu',{x:540,y:286,...keci,al:'tengah',kira:101.3});const dk=el({p:blk,w:1080,h:1920});teks('dua',{p:dk,x:540,y:392,px:430,...besar,ls:-.075,al:'tengah',t:tSg-.1,grad:'linear-gradient(#a9b2c9,#5f6b8e)'});const co=svg(`<path id="co" d="M130 690 C 380 640 680 640 960 596" fill="none" stroke="${WARNA.merah}" stroke-width="30" stroke-linecap="round"/>`,{p:dk});tl.fromTo('#co',{drawSVG:'0%'},{drawSVG:'100%',duration:.22,ease:'power2.inOut'},tH-.06);bunyi('coret',tH-.06,{dur:.25,db:-15});tutup(dk,tSt-.2,{d:.14});
 ke(A,tSt-.34,.62,{x:.02,y:-1.3,s:.92,ry:-.05,rz:.04});ke(B,tSt-.34,.4,{x:.02,y:-1.3,s:.92,ry:-.05,rz:.04},'power3.in');tl.set(B,{visible:false},tSt+.07);tl.to(A.scale,{x:.985,y:.985,z:.985,duration:.07},tSt+.28).to(A.scale,{x:.92,y:.92,z:.92,duration:.4,ease:'power2.out'},tSt+.35);bunyi('logam',tSt+.05,{db:-13});
 const e1=teks('hanya satu,',{x:540,y:352,px:166,...besar,al:'tengah',kira:102.3});[d1,e1].forEach(e=>tutup(e,tY-.12,{d:.14}));
 ke(A,tY-.2,.6,{x:.75,y:-2.75,s:.88,ry:-.62,rx:.12,rz:.6});
 // 4 dua tiupan: dua gelombang keluar dari corong yang sama
 teks('dan yang dua adalah',{x:540,y:270,...keci,al:'tengah',kira:103.4});teks('tiupannya.”',{x:540,y:336,px:166,...besar,al:'tengah',t:tT});
 const q0=new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,0,1),arah);const gel=[];for(let k=0;k<2;k++)for(let i=0;i<3;i++){const m=new THREE.MeshBasicMaterial({color:k?WARNA.biru:WARNA.kuning,transparent:true,opacity:0});const t=new THREE.Mesh(new THREE.TorusGeometry(1.12,.05,14,120),m);t.quaternion.copy(q0);A.add(t);gel.push([t,(k?tT-.02:tDu-.02)+i*.13])}
 bunyi('tiup',tDu-.02,{db:-14});bunyi('tiup',tT-.02,{db:-13});for(const t of [tDu,tT]){tl.to(A.position,{y:-2.95,duration:.09,ease:'power2.out'},t-.02).to(A.position,{y:-2.75,duration:.4},t+.07)}
 kait.push(t=>{for(const [m,a] of gel){const u=(t-a)/1.3;m.visible=u>0&&u<1;if(m.visible){const e=1-Math.pow(1-u,2);m.position.copy(ujung).addScaledVector(arah,-.05+e*7.2);m.scale.setScalar(1+e*1.9);m.material.opacity=Math.pow(1-u,1.3)*.95}}
  A.rotation.y+=0;const g=Math.sin(t*1.1)*.05;S.rotation.y=g;S.rotation.x=Math.cos(t*.9)*.02;R.render(S,cam)});
 vinyet(.55,'74,64,38',42);butir(.14,12);
});
