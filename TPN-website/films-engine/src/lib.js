import * as THREE from 'three';
import {TTFLoader} from './TTFLoader.js';
import {Font} from 'three/examples/jsm/loaders/FontLoader.js';
import {TextGeometry} from 'three/examples/jsm/geometries/TextGeometry.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
export {THREE,RoundedBoxGeometry};
export const W=1080,H=1920;
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),P=(t,a,d)=>cl((t-a)/d),mix=(a,b,k)=>a+(b-a)*k;
export const out3=k=>1-(1-k)**3,in3=k=>k**3,io=k=>k<.5?4*k**3:1-(-2*k+2)**3/2,back=(k,s=1.7)=>k<=0?0:1+(s+1)*(k-1)**3+s*(k-1)**2;
export const bounce=k=>{const n=7.5625,d=2.75;if(k<1/d)return n*k*k;if(k<2/d)return n*(k-=1.5/d)*k+.75;if(k<2.5/d)return n*(k-=2.25/d)*k+.9375;return n*(k-=2.625/d)*k+.984375};
export const elastic=k=>k<=0?0:k>=1?1:2**(-9*k)*Math.sin((k*10-.75)*2.094)+1;
export function rng(s){return()=>{s=(s*16807)%2147483647;return s/2147483647}}
export const cv=document.getElementById('o');cv.width=W;cv.height=H;export const g=cv.getContext('2d');
let R;export function ren(){if(!R){R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,alpha:true});R.setSize(W,H,false);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;R.toneMapping=THREE.NoToneMapping}return R}
export function draw3(s,c){ren().render(s,c);g.drawImage(R.domElement,0,0)}
export const F={};
export async function font3(n){F[n]=new Font(new TTFLoader().parse(await(await fetch('fonts/'+n+'.ttf')).arrayBuffer()))}
export async function font2(o){for(const [n,f] of Object.entries(o)){const q=new FontFace(n,`url(fonts/${f}.ttf)`);await q.load();document.fonts.add(q)}}
export async function img(u){const i=new Image();i.src=u;await i.decode();return i}
export const L=(c,o={})=>new THREE.MeshLambertMaterial({color:c,...o});
export function light(s,{sun=0xffe6c4,si=2.1,pos=[-6,9,10],hemi=[0xffffff,0xe8c9a0,.95],r=14}={}){const d=new THREE.DirectionalLight(sun,si);d.position.set(...pos);d.castShadow=true;d.shadow.mapSize.set(2048,2048);d.shadow.radius=4;d.shadow.bias=-.0006;d.shadow.normalBias=.03;Object.assign(d.shadow.camera,{left:-r,right:r,top:r,bottom:-r,near:.5,far:60});s.add(d,d.target);s.add(new THREE.HemisphereLight(...hemi));return d}
export function text3(txt,{f='Anton-Regular',w=5,h=9,depth=.3,mat,side,bevel=.015}={}){const G=new THREE.Group(),m=[mat,side||mat];let x=0;for(const ch of txt){if(ch===' '){x+=.32;continue}const ge=new TextGeometry(ch,{font:F[f],size:1,depth:.1,curveSegments:7,bevelEnabled:bevel>0,bevelThickness:.015,bevelSize:bevel,bevelSegments:2});ge.computeBoundingBox();const b=ge.boundingBox,c=b.max.x-b.min.x;ge.translate(-(b.min.x+c/2),0,0);const q=new THREE.Mesh(ge,m);q.castShadow=q.receiveShadow=true;q.position.x=x+c/2;x+=c+.05;G.add(q)}
 x-=.05;G.children.forEach(q=>{q.position.x-=x/2;q.userData.x=q.position.x});let k=w/x;const b=new THREE.Box3().setFromObject(G),hh=b.max.y-b.min.y;k=Math.min(k,h/hh);G.scale.set(k,k,depth/.12);G.userData={h:hh*k,y0:b.min.y*k,w:x*k};return G}
export const box=(a,b,c,m,r=.04)=>{const q=new THREE.Mesh(r?new RoundedBoxGeometry(a,b,c,2,Math.min(r,a/2.1,b/2.1,c/2.1)):new THREE.BoxGeometry(a,b,c),m);q.castShadow=q.receiveShadow=true;return q};
export function tex(w,h,fn){const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');fn(x,w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;t.ctx=x;return t}
export function grad(c1,c2,c3){const q=g.createLinearGradient(0,0,0,H);q.addColorStop(0,c1);q.addColorStop(c3?.55:1,c2);if(c3)q.addColorStop(1,c3);g.fillStyle=q;g.fillRect(0,0,W,H)}
export function txt(s,x,y,size,f,c='#1a1c26',{a=1,rot=0,sc=1,al='center',max=0,ctx=g,stroke=null,sw=0,shadow=null}={}){if(a<=0||sc<=0)return;ctx.save();ctx.globalAlpha*=a;ctx.translate(x,y);ctx.rotate(rot);ctx.scale(sc,sc);ctx.font=`${size}px ${f}`;if(max){const w=ctx.measureText(s).width;if(w>max){size*=max/w;ctx.font=`${size}px ${f}`}}ctx.textAlign=al;ctx.textBaseline='middle';if(shadow){ctx.fillStyle=shadow[0];ctx.fillText(s,shadow[1],shadow[2])}if(stroke){ctx.lineJoin='round';ctx.strokeStyle=stroke;ctx.lineWidth=sw;ctx.strokeText(s,0,0)}ctx.fillStyle=c;ctx.fillText(s,0,0);ctx.restore()}
export function rr(x,y,w,h,r,c,{sh=null,st=null,lw=4,ctx=g}={}){ctx.save();if(sh){ctx.shadowColor=sh[0];ctx.shadowBlur=sh[1];ctx.shadowOffsetY=sh[2]}ctx.fillStyle=c;ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fill();ctx.shadowColor='transparent';if(st){ctx.strokeStyle=st;ctx.lineWidth=lw;ctx.stroke()}ctx.restore()}
export function at(x,y,rot,sc,fn,a=1){if(sc<=0||a<=0)return;g.save();g.globalAlpha*=a;g.translate(x,y);g.rotate(rot);g.scale(sc,sc);fn();g.restore()}
export function roof(x,y,s,c,ctx=g){ctx.save();ctx.translate(x,y);ctx.scale(s,s);ctx.strokeStyle=c;ctx.lineWidth=16;ctx.lineCap=ctx.lineJoin='round';ctx.beginPath();ctx.moveTo(-130,52);ctx.lineTo(0,0);ctx.lineTo(130,52);ctx.stroke();ctx.fillStyle=c;for(const i of[-1,1])for(const j of[-1,1]){ctx.beginPath();ctx.roundRect(i*8-7+(i<0?-1:1),46+j*8-7,14,14,2);ctx.fill()}ctx.restore()}
export const RERA='In association with SQUAREAN CONSULTING · MahaRERA A031262502605';
// little flat illustrations
export function flat(ctx,x,y,w,h,wall,win,o={}){ctx.save();ctx.translate(x,y);ctx.fillStyle=wall;ctx.beginPath();ctx.roundRect(0,0,w,h,[w*.05,w*.05,0,0]);ctx.fill();ctx.fillStyle='rgba(0,0,0,.10)';ctx.fillRect(w*.82,0,w*.18,h);const c=o.c||3,r=o.r||5,gx=w*.8/c,gy=h*.86/r;for(let i=0;i<c;i++)for(let j=0;j<r;j++){ctx.fillStyle=o.hi&&o.hi(i,j)?o.hic:win;ctx.fillRect(w*.07+i*gx,h*.06+j*gy,gx*.62,gy*.55);ctx.fillStyle='rgba(0,0,0,.18)';ctx.fillRect(w*.07+i*gx-gx*.06,h*.06+j*gy+gy*.6,gx*.74,gy*.07)}ctx.restore()}
export function shake(t,hits){let a=0;for(const[h,p]of hits)if(t>=h)a+=p*Math.exp(-(t-h)*10);return[Math.sin(t*91)*a,Math.cos(t*77)*a]}
