import * as THREE from 'three';
import {TTFLoader} from './TTFLoader.js';
import {Font} from 'three/examples/jsm/loaders/FontLoader.js';
import {TextGeometry} from 'three/examples/jsm/geometries/TextGeometry.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {Delaunay} from 'd3-delaunay';
const W=1080,H=1920,C=window.CFG;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), P=(t,a,d)=>cl((t-a)/d);
const out3=k=>1-(1-k)**3, in3=k=>k**3, io=k=>k<.5?4*k**3:1-(-2*k+2)**3/2;
const back=k=>{const s=1.9;return 1+(s+1)*(k-1)**3+s*(k-1)**2};
let sd=7+(C.seed||0)*131;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
const out=document.getElementById('o');out.width=W;out.height=H;const g=out.getContext('2d');
const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,H,false);
R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;R.toneMapping=THREE.NoToneMapping;
const pm=new THREE.PMREMGenerator(R),env=pm.fromScene(new RoomEnvironment(),.04).texture;
const INK=0x0c0d13,GOLD=0xd9930c;
const mInk=[new THREE.MeshLambertMaterial({color:0x0b0c12}),new THREE.MeshStandardMaterial({color:0xb87410,roughness:.4,metalness:.4})];
const mGold=[new THREE.MeshLambertMaterial({color:GOLD}),new THREE.MeshStandardMaterial({color:0x4a2606,roughness:.6,metalness:.2})];
const gold3=new THREE.MeshStandardMaterial({color:0xc47d10,roughness:.3,metalness:.75,envMapIntensity:1.2});
let font;
function mkScene(){const s=new THREE.Scene();s.environment=env;s.environmentIntensity=.5;
 const sun=new THREE.DirectionalLight(0xffe2b8,2.15);sun.position.set(-6,8,11);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.radius=4;sun.shadow.bias=-.0006;sun.shadow.normalBias=.03;
 Object.assign(sun.shadow.camera,{left:-8,right:8,top:9,bottom:-9,near:1,far:40});s.add(sun);s.add(new THREE.HemisphereLight(0xfff4e6,0xe8b98a,.7));s.sun=sun;return s}
const cam=new THREE.PerspectiveCamera(30,W/H,.1,100);
// a word as separate letters, centred, scaled to a width (units; frame is 6.03 wide)
function word(txt,{w=5.1,h=null,mat=mInk,depth=.34,y=0,track=.04}={}){
 const grp=new THREE.Group();let x=0;const S=1;
 for(const ch of txt){ if(ch===' '){x+=.3;continue}
  const ge=new TextGeometry(ch,{font,size:S,depth:.1,curveSegments:8,bevelEnabled:true,bevelThickness:.018,bevelSize:.014,bevelSegments:3});
  ge.computeBoundingBox();const b=ge.boundingBox,cw=b.max.x-b.min.x;ge.translate(-(b.min.x+cw/2),0,0);
  const m=new THREE.Mesh(ge,mat);m.castShadow=m.receiveShadow=true;m.position.x=x+cw/2;m.userData.x0=m.position.x;x+=cw+track;grp.add(m)}
 x-=track;let k=w/x;if(h)k=Math.min(k,h/.86);grp.children.forEach((m,i)=>{m.position.x-=x/2;m.userData.x0=m.position.x;m.userData.r=[rnd()-.5,rnd()-.5,rnd()-.5]});
 grp.scale.set(k,k,depth/.12);grp.position.y=y;grp.userData.y=y;grp.userData.h=k*.86;return grp}
// stack lines so they never touch; returns groups
function stack(lines,top,gap=.2){let y=top;return lines.map(([t,o])=>{const q=word(t,o);const b=new THREE.Box3().setFromObject(q);const hh=b.max.y-b.min.y;q.position.y=y-b.max.y;q.userData.y=q.position.y;y-=hh+gap;q.userData.bottom=y+gap;return q})}
function slam(grp,t,t0,st=.05,from=9){grp.children.forEach((m,i)=>{const k=P(t,t0+i*st,.26),e=in3(k);m.visible=k>0;const r=m.userData.r;
 const imp=t-(t0+i*st+.26);const j=imp>0?Math.exp(-imp*9)*Math.sin(imp*38)*.05:0;
 m.position.z=(1-e)*from/ grp.scale.z*1+Math.abs(j)*1.5;m.position.x=m.userData.x0+(1-e)*r[0]*1.4;m.position.y=(1-e)*r[1]*1.2;m.rotation.set((1-e)*r[1]*2,(1-e)*r[0]*2,(1-e)*r[2]*1.6+j*r[2]*3)})}
function plaster(){const c=document.createElement('canvas');c.width=1024;c.height=2048;const x=c.getContext('2d');x.fillStyle='#f3e3cf';x.fillRect(0,0,1024,2048);
 for(let i=0;i<900;i++){const r=30+rnd()*170,a=rnd()*1024,b=rnd()*2048,q=x.createRadialGradient(a,b,0,a,b,r),d=rnd()<.5;q.addColorStop(0,d?'rgba(205,170,130,.05)':'rgba(255,250,240,.07)');q.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=q;x.fillRect(a-r,b-r,2*r,2*r)}
 for(let i=0;i<9000;i++){x.fillStyle=rnd()<.5?'rgba(140,100,60,.09)':'rgba(255,255,255,.16)';x.fillRect(rnd()*1024,rnd()*2048,1+rnd()*3,1+rnd()*2)}
 for(let i=0;i<240;i++){x.strokeStyle=`rgba(150,110,70,${.03+rnd()*.05})`;x.lineWidth=1+rnd()*2;x.beginPath();const a=rnd()*1024,b=rnd()*2048,q=rnd()*6;x.moveTo(a,b);x.quadraticCurveTo(a+60*Math.cos(q),b+60*Math.sin(q),a+150*Math.cos(q+.5),b+90*Math.sin(q+.4));x.stroke()}
 const T=new THREE.CanvasTexture(c);T.colorSpace=THREE.SRGBColorSpace;T.anisotropy=4;return T}
// palm fronds that only cast shadows
function fronds(s){const mt=new THREE.MeshBasicMaterial({colorWrite:false,depthWrite:false,side:2});const G=new THREE.Group();
 for(const [px,py,rz,sc] of [[-4.7,6.3,-.75,1.25],[-5.3,3.2,-.2,1.05],[-1.2,7.6,-1.5,1.0]]){const f=new THREE.Group();
  for(let i=0;i<15;i++)for(const sg of [1,-1]){const u=i/14,L=1.5*Math.sin(.35+u*2.5)+.25,sh=new THREE.Shape();sh.moveTo(0,0);sh.quadraticCurveTo(L*.45,.13,L,0);sh.quadraticCurveTo(L*.45,-.13,0,0);
   const m=new THREE.Mesh(new THREE.ShapeGeometry(sh,5),mt);m.position.set(u*3.6,-u*u*.7,0);m.rotation.z=sg*(1.05-u*.65)-u*.35;m.castShadow=true;f.add(m)}
  f.position.set(px,py,3.2);f.rotation.z=rz;f.scale.setScalar(sc);f.userData.r=rz;G.add(f)}
 s.add(G);return t=>G.children.forEach((f,i)=>f.rotation.z=f.userData.r+Math.sin(t*1.1+i*1.7)*.05)}
function glints(n){const o=[];for(let i=0;i<n;i++)o.push([rnd()*W,rnd()*H,rnd(),rnd()]);return o}
const GL=glints(46);let photo,skyTex,S1,S2,S3,S4,S5,T;
function shake(t,hits){let a=0;for(const [h,p] of hits)if(t>=h)a+=p*Math.exp(-(t-h)*10);return [Math.sin(t*91)*a,Math.cos(t*77)*a]}
function skyCanvas(){const c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');let q=x.createLinearGradient(0,0,0,H);q.addColorStop(0,'#dfe4ef');q.addColorStop(.35,'#fbe9d6');q.addColorStop(.62,'#ffd9a3');q.addColorStop(1,'#f7c184');x.fillStyle=q;x.fillRect(0,0,W,H);
 q=x.createRadialGradient(760,900,20,760,900,900);q.addColorStop(0,'rgba(255,246,215,1)');q.addColorStop(.25,'rgba(255,226,160,.75)');q.addColorStop(1,'rgba(255,210,140,0)');x.fillStyle=q;x.fillRect(0,0,W,H);return c}
function photoBg(){const c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');x.drawImage(sky,0,0);const y0=1130,sc=(H-y0+30)/438,w=900*sc;const o=document.createElement('canvas');o.width=W;o.height=H-y0+30;const z=o.getContext('2d');z.imageSmoothingQuality='high';z.drawImage(photo,0,880,900,438,-(w-W)*.62,0,w,438*sc);
 z.globalCompositeOperation='destination-in';const q=z.createLinearGradient(0,0,0,260);q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(1,'#000');z.fillStyle=q;z.fillRect(0,0,W,o.height);x.drawImage(o,0,y0-30);return c}
let sky,pbg;
const tex=c=>{const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t};
function build(){const wallT=plaster();
 { // 1: hook on a wall that breaks open to the sunset
  const s=mkScene();s.background=tex(pbg);const sway=fronds(s);const mw=new THREE.MeshStandardMaterial({map:wallT,roughness:.95}),ms=new THREE.MeshStandardMaterial({color:0xe9b45c,roughness:.8,emissive:0xffa52e,emissiveIntensity:.55});
  const imp=[.5,.4],pts=[];for(let i=0;i<150;i++){const a=rnd()*6.283,r=.25+Math.pow(rnd(),1.5)*8.5;pts.push([imp[0]+Math.cos(a)*r*.75,imp[1]+Math.sin(a)*r])}
  const V=Delaunay.from(pts).voronoi([-4.6,-7.4,4.6,7.4]);const cells=[];
  for(let i=0;i<pts.length;i++){const p=V.cellPolygon(i);if(!p)continue;let cx=0,cy=0;p.slice(1).forEach(q=>{cx+=q[0];cy+=q[1]});cx/=p.length-1;cy/=p.length-1;
   const sh=new THREE.Shape(p.slice(1).map(q=>new THREE.Vector2(q[0]-cx,q[1]-cy)));const ge=new THREE.ExtrudeGeometry(sh,{depth:.3,bevelEnabled:false});const uv=ge.attributes.uv,po=ge.attributes.position;for(let k=0;k<uv.count;k++)uv.setXY(k,(po.getX(k)+cx+4.6)/9.2,(po.getY(k)+cy+7.4)/14.8);
   const m=new THREE.Mesh(ge,[mw,ms]);m.position.set(cx,cy,-.3);m.receiveShadow=true;m.userData={cx,cy,d:Math.hypot(cx-imp[0],cy-imp[1]),r:[rnd()-.5,rnd()-.5,rnd()-.5]};s.add(m);cells.push(m)}
  const L=stack(C.hook.map(([x,gd])=>[x,{w:5.25,h:1.05,mat:gd?mGold:mInk}]),0,.24);{const o=.95-L[L.length-1].userData.bottom/2;L.forEach(q=>{q.position.y+=o;q.userData.y+=o})}L.forEach(q=>s.add(q));S1={s,sway,cells,L}}
 if(C.type==='list'){const s=mkScene();s.background=tex(sky);const L=stack(C.top.map(([x,gd,h])=>[x,{w:5.0,h,mat:gd?mGold:mInk}]),3.7,.2);L.forEach(q=>s.add(q));
  const w=new THREE.Mesh(new THREE.PlaneGeometry(30,30),new THREE.ShadowMaterial({opacity:.2,color:0x7a4310}));w.position.z=-.4;w.receiveShadow=true;s.add(w);const y0=L[L.length-1].userData.bottom-.95,I=C.items.map((t,i)=>{const G=new THREE.Group(),sl=new THREE.Mesh(new RoundedBoxGeometry(5.15,1.02,.28,4,.12),new THREE.MeshLambertMaterial({color:0xd8cbc0}));sl.castShadow=sl.receiveShadow=true;G.add(sl);
   const d=new THREE.Mesh(new THREE.CylinderGeometry(.33,.33,.16,40),mGold[0]);d.rotation.x=Math.PI/2;d.position.set(-2.05,0,.2);d.castShadow=true;G.add(d);const bar=(l,x,y,rz)=>{const m=new THREE.Mesh(new RoundedBoxGeometry(l,.085,.08,2,.02),mInk[0]);m.position.set(-2.05+x,y,.31);m.rotation.z=rz;G.add(m)};if(C.cross){bar(.36,0,0,.785);bar(.36,0,0,-.785)}else{bar(.19,-.1,-.05,-.785);bar(.36,.07,.01,.87)}
   const q=word(t,{w:3.75,h:.42,mat:mInk,depth:.12});const b=new THREE.Box3().setFromObject(q);q.position.set(-1.5-b.min.x,-(b.min.y+b.max.y)/2,.16);G.add(q);G.position.y=y0-i*1.22;G.userData.y=G.position.y;s.add(G);return G});S2={s,L,I}}
 else if(C.type==='swap'){const s=mkScene();s.background=tex(sky);const w=new THREE.Mesh(new THREE.PlaneGeometry(30,30),new THREE.ShadowMaterial({opacity:.2,color:0x7a4310}));w.position.z=-.4;w.receiveShadow=true;s.add(w);
  const mk=a=>{const L=stack(a.map(([x,gd])=>[x,{w:4.9,h:1.35,mat:gd?mGold:mInk,depth:.42}]),0,.26);const o=.8-L[L.length-1].userData.bottom/2;L.forEach(q=>{q.position.y+=o;q.userData.bottom+=o;s.add(q)});return L};S2={s,A:mk(C.from),B:mk(C.to)}}
 else { // 2: tower of 100 bricks
  const s=mkScene();s.background=tex(sky);const L=stack(C.top.map(([x,gd,h])=>[x,{w:5.0,h,mat:gd?mGold:mInk}]),4.15,.2);L.forEach(q=>s.add(q));
  const ge=new RoundedBoxGeometry(.43,.3,.6,3,.045),A=[];const y0=L[L.length-1].userData.bottom-.42;
  for(let r=0;r<10;r++)for(let c=0;c<10;c++){const m=new THREE.Mesh(ge,new THREE.MeshLambertMaterial({color:0xd8cbc0}));m.castShadow=m.receiveShadow=true;m.userData={x:(c-4.5)*.46,y:y0-r*.33,r:rnd()-.5,row:r,col:c};s.add(m);A.push(m)}
  const back=new THREE.Mesh(new THREE.PlaneGeometry(30,30),new THREE.ShadowMaterial({opacity:.2,color:0x7a4310}));back.position.z=-.55;back.receiveShadow=true;s.add(back);
  const yb=y0-10*.33-.25;const V=C.steps.map(([a])=>{const q=stack([[a,{w:4.7,h:1.0,mat:mGold}]],yb,.1)[0];s.add(q);return q});S2={s,L,A,V,yb,y0}}
 { // 3: answer
  const s=mkScene();const w=new THREE.Mesh(new THREE.PlaneGeometry(14,18),new THREE.MeshStandardMaterial({map:wallT,roughness:.95}));w.receiveShadow=true;s.add(w);const sway=fronds(s);
  const A=stack(C.ans1.map(([x,gd])=>[x,{w:5.2,h:1.6,mat:gd?mGold:mInk}]),3.0,.26),B=stack(C.ans2.map(([x,gd])=>[x,{w:4.3,h:1.6,mat:gd?mGold:mInk,depth:.45}]),4.0,.22);[...A,...B].forEach(q=>s.add(q));
  const K=new THREE.Group(),add=(ge,x,y,rz=0)=>{const m=new THREE.Mesh(ge,gold3);m.position.set(x,y,0);m.rotation.z=rz;m.castShadow=true;K.add(m);return m};
  add(new THREE.TorusGeometry(.34,.035,12,48),0,-.3);const k=new THREE.Group();const ad=(ge,x,y)=>{const m=new THREE.Mesh(ge,gold3);m.position.set(x,y,0);m.castShadow=true;k.add(m)};
  ad(new THREE.TorusGeometry(.36,.12,16,48),0,-.95);ad(new THREE.CylinderGeometry(.095,.095,1.5,24),0,-2.0);ad(new RoundedBoxGeometry(.36,.16,.15,3,.03),.2,-2.35);ad(new RoundedBoxGeometry(.27,.16,.15,3,.03),.16,-2.62);K.add(k);K.scale.setScalar(.66);K.position.set(.05,B[1].userData.bottom+.42,.75);K.userData.y=1;s.add(K);S3={s,sway,A,B,K,w}}
 { // climax
  const s=mkScene();s.background=tex(sky);const A=stack(C.climax.map(([x,gd])=>[x,{w:5.2,h:.95,mat:gd?mGold:mInk}]),3.5,.24);A.forEach(q=>s.add(q));
  const w=new THREE.Mesh(new THREE.PlaneGeometry(30,30),new THREE.ShadowMaterial({opacity:.2,color:0x7a4310}));w.position.z=-.3;w.receiveShadow=true;s.add(w);
  // a flat's door, slightly open, light behind
  const D=new THREE.Group(),fr=new THREE.MeshLambertMaterial({color:0x4a2606}),dw=1.35,dh=2.35,bx=(a,b,c,x,y,m)=>{const q=new THREE.Mesh(new RoundedBoxGeometry(a,b,c,2,.03),m);q.position.set(x,y,0);q.castShadow=true;return q};
  D.add(bx(.14,dh+.14,.3,-dw/2-.07,0,fr),bx(.14,dh+.14,.3,dw/2+.07,0,fr),bx(dw+.28,.14,.3,0,dh/2+.07,fr));const li=new THREE.Mesh(new THREE.PlaneGeometry(dw,dh),new THREE.MeshBasicMaterial({color:0xfff3cf}));li.position.z=-.1;D.add(li);
  const H0=new THREE.Group();H0.position.set(-dw/2,0,.05);const leaf=bx(dw,dh,.1,dw/2,0,mGold[0]);H0.add(leaf);for(const y of [.55,-.5]){const p=bx(dw*.66,.78,.06,dw/2,y,new THREE.MeshLambertMaterial({color:0xb8770a}));p.position.z=.05;H0.add(p)}const kn=new THREE.Mesh(new THREE.SphereGeometry(.07,20,16),new THREE.MeshLambertMaterial({color:0x2a1504}));kn.position.set(dw-.14,0,.12);H0.add(kn);D.add(H0);
  D.position.set(0,A[A.length-1].userData.bottom-1.62,0);s.add(D);S5={s,A,D,H0}}
 { // 4: brand
  const s=mkScene();s.background=tex(pbg);const G=new THREE.Group();const bar=(x,rz)=>{const m=new THREE.Mesh(new RoundedBoxGeometry(2.35,.2,.3,3,.05),mGold[0]);m.position.set(x,3.55,0);m.rotation.z=rz;m.userData={x,rz};m.castShadow=true;G.add(m);return m};const a=bar(-1.0,.42),b=bar(1.0,-.42);
  const sq=[];for(const i of [-1,1])for(const j of [-1,1]){const m=new THREE.Mesh(new RoundedBoxGeometry(.2,.2,.25,3,.03),mGold[0]);m.position.set(i*.13,3.27+j*.13,0);G.add(m);sq.push(m)}s.add(G);
  const L=stack([['THE PROP',{w:3.6,h:.95}],['NEGOTIATORS',{w:4.9,h:1.05,mat:mGold}]],2.75,.17);L.forEach(q=>s.add(q));
  const w=new THREE.Mesh(new THREE.PlaneGeometry(30,30),new THREE.ShadowMaterial({opacity:.16,color:0x7a4310}));w.position.z=-.3;w.receiveShadow=true;s.add(w);S4={s,a,b,sq,L}}}
function txt(s,y,f,{c='#1a1c26',a=1,x=W/2,al='center',pill=null,px=34,h=76}={}){if(a<=0)return;g.save();g.globalAlpha=a;g.font=f;g.textAlign=al;g.textBaseline='middle';if(pill){const w=g.measureText(s).width+px*2;g.fillStyle=pill;g.beginPath();g.roundRect(x-w/2,y-h/2,w,h,h/2);g.fill()}g.fillStyle=c;g.fillText(s,x,y+3);g.restore()}
const toY=y=>H/2-y*H/(2*20*Math.tan(Math.PI/12));
function draw(s,cx=0,cy=0,z=20,look=[0,0]){cam.position.set(cx,cy,z);cam.lookAt(look[0],look[1],0);R.render(s,cam);g.drawImage(R.domElement,0,0)}
function flash(a){if(a>0){g.fillStyle=`rgba(255,244,220,${a})`;g.fillRect(0,0,W,H)}}
window.frame=t=>{T=C.t;
 if(t<T[0]){const {s,sway,cells,L}=S1;sway(t);const cr=[[.75,2.4],[1.25,4.6],[1.75,12]],B=T[0]-.62;let reach=0,gap=0;for(const [a,r] of cr){reach=Math.max(reach,out3(P(t,a,.16))*r);gap+=out3(P(t,a,.12))*.016}
  const b=Math.max(0,t-B),dust=[];
  for(const m of cells){const u=m.userData,on=cl((reach-u.d)*1.5),k=b>0?Math.max(0,b-u.d*.018):0;const sc=1-gap*on*(1+.6*Math.abs(u.r[0]));m.scale.set(sc,sc,1);const v=(4+9/(1+u.d));m.position.set(u.cx+(u.cx-.5)*k*1.6,u.cy+(u.cy-.4)*k*1.1-9*k*k,-.3+on*gap*u.r[1]*2+v*k*(1+u.r[2]));m.rotation.set(on*gap*u.r[0]*1.5+k*u.r[0]*9,on*gap*u.r[1]*1.5+k*u.r[1]*9,k*u.r[2]*5)}
  L.forEach((q,j)=>q.children.forEach(m=>{const r=m.userData.r;m.position.set(m.userData.x0*(1+b*1.2)+r[0]*b*2,r[1]*b*3-b*b*7,b*(3.5+r[2]*4)*2.2);m.rotation.set(r[0]*b*9,r[1]*b*9,r[2]*b*7)}));
  const [sx,sy]=shake(t,[[.75,.07],[1.25,.09],[1.75,.12],[B,.2]]);draw(s,sx+.35*Math.sin(t*.8),sy,20-t*.5,[sx*.6,sy*.6]);flash(.55*P(t,T[0]-.2,.2));
 }else if(t<T[1]&&C.type==='list'){const u=t-T[0],{s,L,I}=S2;L.forEach((q,i)=>slam(q,u,i*.22,.03));
  I.forEach((G,i)=>{const a=1+i*.75,k=P(u,a,.28),e=in3(k),im=u-a-.28,j=im>0?Math.exp(-im*8)*Math.sin(im*32):0;G.visible=k>0;G.position.set((1-e)*(i%2?7:-7),G.userData.y,(1-e)*3);G.rotation.set(0,(1-e)*(i%2?-1.2:1.2)+j*.12,j*.03);const d=G.children[1],p=back(P(u,a+.25,.25));d.scale.set(Math.max(.001,p),1,Math.max(.001,p));for(let c=2;c<G.children.length-1;c++)G.children[c].visible=u>a+.4});
  const [sx,sy]=shake(u,[[.26,.1],...C.items.map((_,i)=>[1.28+i*.75,.09])]);draw(s,sx-1.2+u*.45,sy+.1,20-u*.12,[sx,sy]);txt(C.note,toY(I[I.length-1].userData.y-.51)+88,'700 46px Pop',{a:P(u,3.1,.25)});flash(.55*(1-P(t,T[0],.25)));
 }else if(t<T[1]&&C.type==='swap'){const u=t-T[0],{s,A,B}=S2,X=2.25,o=P(u,X-.05,.5);A.forEach((q,i)=>{slam(q,u,i*.35,.05);q.visible=u<X+.45;if(o>0)q.children.forEach(m=>{const z=m.userData.r;m.position.set(m.userData.x0+z[0]*o*3,z[1]*o*2-o*o*5,o*(2+z[2]*2)*2);m.rotation.set(z[0]*o*8,z[1]*o*8,z[2]*o*8)})});
  B.forEach((q,i)=>{q.visible=u>X+.1;slam(q,u,X+.15+i*.35,.05)});const [sx,sy]=shake(u,[[.26,.1],[.61,.13],[X,.12],[X+.41,.14],[X+.76,.17]]);draw(s,sx-1.2+u*.45,sy,20-u*.15,[sx,sy]);
  txt(C.fromNote,toY(A[A.length-1].userData.bottom)+90,'600 46px PopM',{a:P(u,.95,.2)*(1-P(u,X-.1,.1))});txt(C.note,toY(B[B.length-1].userData.bottom)+90,'700 46px Pop',{a:P(u,X+1.05,.2)});flash(.55*(1-P(t,T[0],.25)));
 }else if(t<T[1]){const u=t-T[0],{s,L,A,V,yb}=S2;L.forEach((q,i)=>slam(q,u,i*.22,.03));
  const n=C.steps.filter(q=>u>=q[1]).length,left=C.steps.map(q=>q[2]);
  A.forEach((m,i)=>{const d=m.userData,k=P(u,.55+(9-d.row)*.07+d.col*.012,.3),e=k<1?out3(k):1;m.visible=k>0;m.position.set(d.x,d.y+(1-e)*2.5,(1-e)*3);m.rotation.set(0,0,(1-e)*d.r*2);
   let g0=0,st=0;C.steps.forEach((q,j)=>{if(u>=q[1]&&i<q[2]&&!g0){g0=1;st=q[1]+(j?(i-C.steps[j-1][2])*.12:0)}});const p=g0?P(u,st,.35):0;m.material.color.setHex(p>.15?GOLD:0xd8cbc0);m.position.z+=back(p)*(p>0?.55:0);m.rotation.y=p>0?(1-out3(P(u,st,.6)))*3.14:0});
  V.forEach((q,j)=>{const a=C.steps[j][1],e=j+1<C.steps.length?C.steps[j+1][1]:99;q.visible=u>=a+.1&&u<e;slam(q,u,a+.1,.025,6);if(u<a+.1)q.visible=false});
  const hits=[[.26,.1],[.48,.1],...C.steps.map(q=>[q[1]+.4,.07])],[sx,sy]=shake(u,hits);draw(s,sx-1.6+u*.55,sy+.2,20-u*.12,[sx,sy]);
  const cur=C.steps[n-1];const y=toY(yb)+0;
  if(cur){const a=P(u,cur[1]+.35,.2);txt(cur[3],toY(V[n-1].userData.bottom)+82,'700 50px Pop',{a})}else txt(C.gridNote,toY(yb)+30,'600 44px PopM',{a:P(u,1.6,.25)});
  flash(.55*(1-P(t,T[0],.25)));
 }else if(t<T[2]){const u=t-T[1],{s,sway,A,B,K}=S3;sway(t);const X=C.ansSwap,o=P(u,X-.16,.16);A.forEach((q,i)=>{q.visible=u<X;slam(q,u,i*.3,.045);q.position.z=0;if(o>0){q.children.forEach(m=>{m.position.z=in3(o)*9*(1+m.userData.r[0]);m.position.x=m.userData.x0*(1+in3(o)*1.8)})}});
  B.forEach((q,i)=>{q.visible=u>=X;slam(q,u,X+i*.42,.07)});const kt=u-(X+1.0);K.visible=kt>0;const kk=P(kt,0,.22);K.position.z=.75+(1-kk)*4;K.rotation.z=Math.exp(-Math.max(0,kt)*1.1)*Math.sin(kt*6)*.6;K.children[1].rotation.y=Math.sin(kt*3)*.5*Math.exp(-Math.max(0,kt)*.5);
  const [sx,sy]=shake(u,[[.26,.1],[.56,.12],[.9,.05],[X+.26,.16],[X+.68,.2]]);draw(s,sx+.9-u*.4,sy,20-u*.2,[sx,sy]);
  txt(C.ansNote1,toY(A[A.length-1].userData.bottom)+92,'600 46px PopM',{a:u<X-.1?P(u,.95,.2):0});txt(C.ansNote2,toY(-3.05),'700 46px Pop',{a:P(u,X+1.05,.2),pill:'rgba(255,255,255,.88)',h:92});flash(.35*(1-P(u,0,.12)));
 }else if(t<T[3]){const u=t-T[2],{s,A,D,H0}=S5;A.forEach((q,i)=>slam(q,u,i*.25,.035));const k=P(u,.75,.3);D.visible=k>0;D.scale.setScalar(Math.max(.001,back(k)));const op=io(P(u,1.3,.9));H0.rotation.y=-op*1.75;
  const [sx,sy]=shake(u,[[.26,.12],[.51,.14],[1.05,.06]]),z=in3(P(u,T[3]-T[2]-.55,.55));const dy=D.position.y;draw(s,sx+(u*.3-.4)*(1-z),sy+dy*z,20-u*.3-z*16.5,[sx,sy+dy*z]);
  txt(C.climaxNote,toY(D.position.y-1.18)+84,'700 46px Pop',{a:P(u,1.25,.25)*(1-P(u,T[3]-T[2]-.6,.15))});flash(.4*(1-P(u,0,.12)));flash(P(u,T[3]-T[2]-.22,.22));
 }else{const u=t-T[3],{s,a,b,sq,L}=S4;const k=in3(P(u,0,.28));a.position.x=a.userData.x-(1-k)*5;b.position.x=b.userData.x+(1-k)*5;a.rotation.z=a.userData.rz+(1-k)*1.5;b.rotation.z=b.userData.rz-(1-k)*1.5;sq.forEach((m,i)=>{const e=back(P(u,.35+i*.06,.25));m.scale.setScalar(Math.max(.001,e))});
  slam(L[0],u,.4,.03);slam(L[1],u,.65,.03);const [sx,sy]=shake(u,[[.28,.14],[.66,.08],[.95,.1]]);draw(s,sx+Math.sin(u*.9)*.5,sy,20,[sx,sy]);
  txt('RESALE  ·  NEW PROJECTS  ·  NRI',toY(L[1].userData.bottom)+62,'600 36px PopM',{a:P(u,1.2,.25)});
  const y1=1000;txt(C.cta[0],y1,'700 62px Pop',{a:P(u,1.45,.25)});txt(C.cta[1],y1+78,'700 62px Pop',{a:P(u,1.6,.25)});
  const e=P(u,1.95,.28);if(e>0){const tap=u-3.05,sc=back(e)*(1+(tap<0?.018*Math.sin(u*7):0)-(tap>0&&tap<.16?.07*Math.sin(tap/.16*3.14):0));g.save();g.translate(W/2,1245);g.scale(sc,sc);g.shadowColor='rgba(90,50,10,.35)';g.shadowBlur=36;g.shadowOffsetY=14;g.fillStyle='#f0b429';g.beginPath();g.roundRect(-385,-74,770,148,74);g.fill();g.shadowColor='transparent';g.fillStyle='#1a1c26';g.beginPath();g.roundRect(-378,-67,756,134,67);g.fill();g.fillStyle='#fff';g.font='700 '+(C.btnPx||50)+'px Pop';g.textAlign='center';g.textBaseline='middle';g.fillText(C.button,0,4);g.restore();
   if(tap>0&&tap<.6){g.strokeStyle=`rgba(240,171,28,${1-tap/.6})`;g.lineWidth=8;g.beginPath();const o=tap*90;g.roundRect(W/2-385-o,1245-74-o,770+2*o,148+2*o,74+o);g.stroke()}}
  txt('or WhatsApp “'+(C.kw||'HOME')+'” to +91 91754 72027',1385,'700 35px Pop',{a:P(u,2.3,.25),pill:'rgba(255,255,255,.92)',h:74});
  txt(C.rera[0],1470,'600 25px PopM',{a:P(u,2.6,.25),pill:'rgba(255,255,255,.8)',h:48,px:24});
  flash(1-P(u,0,.3))}
 // gold dust floating in the light
 g.save();g.globalCompositeOperation='source-over';for(const [x,y,a,b] of GL){const X=(x+Math.sin(t*(.5+a)+b*6)*40)%W,Y=((y-t*(40+a*70))%H+H)%H,tw=.35+.65*Math.abs(Math.sin(t*2.2+a*9));g.fillStyle=`rgba(${b>.5?'255,250,225':'226,150,20'},${.75*tw})`;const r=2.5+b*4;g.beginPath();g.moveTo(X,Y-r*2);g.lineTo(X+r*.7,Y);g.lineTo(X,Y+r*2);g.lineTo(X-r*.7,Y);g.fill()}
 g.restore();return true};
window.grab=t=>{frame(t);return out.toDataURL('image/jpeg',.94).slice(23)};
window.init=async()=>{for(const [n,f] of [['Pop','Poppins-Bold.ttf'],['PopM','Poppins-Medium.ttf']]){const q=new FontFace(n,`url(${f})`);await q.load();document.fonts.add(q)}
 font=new Font(new TTFLoader().parse(await (await fetch('Anton-Regular.ttf')).arrayBuffer()));photo=new Image();photo.src='sunset-poster.png';await photo.decode();sky=skyCanvas();pbg=photoBg();build();return true};
