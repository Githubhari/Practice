import * as THREE from 'three';import {makeChar,applyPose} from './chars.js';
const W=1080,H=1920,FPS=24;
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(W,H);r.setPixelRatio(1);r.toneMapping=THREE.ACESFilmicToneMapping;r.toneMappingExposure=1.0;document.body.appendChild(r.domElement);
const sc=new THREE.Scene();const FOGC=new THREE.Color(0x1b2230);sc.background=FOGC.clone();sc.fog=new THREE.FogExp2(FOGC,0.045);
const cam=new THREE.PerspectiveCamera(38,W/H,.05,400);
const TL=new THREE.TextureLoader();const tex=u=>{const t=TL.load(u);t.colorSpace=THREE.SRGBColorSpace;return t;};
/* lights */
const hemi=new THREE.HemisphereLight(0x8fa6c8,0x10131a,1.05);sc.add(hemi);
const moon=new THREE.DirectionalLight(0xa8c0ff,1.2);moon.position.set(-3,6,4);sc.add(moon);
const warm=new THREE.PointLight(0xffb766,0,8,1.6);sc.add(warm);
const blue1=new THREE.PointLight(0x7ec8ff,2.5,3,2);sc.add(blue1);
/* backdrop: the city from the design */
const bd=new THREE.Mesh(new THREE.PlaneGeometry(80,142),new THREE.MeshBasicMaterial({map:tex('assets/world.png'),fog:false}));bd.position.set(0,52,-90);sc.add(bd);
const glow=new THREE.Sprite(new THREE.SpriteMaterial({map:radial(),color:0xffb45a,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,fog:false,opacity:0}));glow.position.set(0,105.3,-89);glow.scale.set(6,6,1);sc.add(glow);
function radial(){const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');const g=x.createRadialGradient(64,64,0,64,64,64);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.25,'rgba(255,220,160,.6)');g.addColorStop(1,'rgba(255,160,60,0)');x.fillStyle=g;x.fillRect(0,0,128,128);return new THREE.CanvasTexture(c);}
/* street */
const ground=new THREE.Mesh(new THREE.PlaneGeometry(60,200),new THREE.MeshStandardMaterial({color:0x14171d,roughness:.25,metalness:.6}));ground.rotation.x=-Math.PI/2;ground.position.z=-60;sc.add(ground);
const screens=[];const scrCols=[0x4cc9f0,0xf72585,0x7209b7,0x4361ee,0x06d6a0,0xffbe0b];
for(let i=0;i<26;i++){const side=i%2?1:-1,z=-2-i*3.2;const wall=new THREE.Mesh(new THREE.BoxGeometry(2,14,3),new THREE.MeshStandardMaterial({color:0x1c2029,roughness:.9}));wall.position.set(side*6.5,7,z);sc.add(wall);
  const m=new THREE.MeshBasicMaterial({color:scrCols[i%6]});const s=new THREE.Mesh(new THREE.PlaneGeometry(2.6,1.6),m);s.position.set(side*5.45,3.2+(i%3)*1.6,z);s.rotation.y=-side*Math.PI/2;sc.add(s);screens.push(m);}
/* far crowd billboards cut from the crowd design */
const crowdTex=[0,1,2,3].map(i=>tex(`assets/crowd${i}.png`));const bills=[];
let sd=5;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
for(let i=0;i<70;i++){const k=i%4;const m=new THREE.SpriteMaterial({map:crowdTex[k],color:0x9aa4b4,transparent:true,alphaTest:.3});const sp=new THREE.Sprite(m);const h=1.62+rnd()*.15;sp.scale.set(h*.38,h,1);
  sp.position.set((rnd()-.5)*8.5,h/2,-3.5-rnd()*26);sc.add(sp);bills.push(sp);}
/* rain */
const NR=2200,rp=new Float32Array(NR*6),rs=[];for(let i=0;i<NR;i++)rs.push([rnd()*16-8,rnd()*12,rnd()*-30+6,0.7+rnd()*.6]);
const rg=new THREE.BufferGeometry();rg.setAttribute('position',new THREE.BufferAttribute(rp,3));const rain=new THREE.LineSegments(rg,new THREE.LineBasicMaterial({color:0x9fb3d1,transparent:true,opacity:.35,fog:true}));sc.add(rain);
function rainAt(t,ox,oz){for(let i=0;i<NR;i++){const d=rs[i];const y=((d[1]-t*9*d[3])%12+12)%12;const x=d[0]+ox,z=d[2]+oz;rp.set([x,y,z,x-.03,y+.35,z],i*6);}rg.attributes.position.needsUpdate=true;}
/* mountain of screens (for the climb) */
const mtn=new THREE.Group();mtn.position.set(0,0,-140);sc.add(mtn);const MS=Math.tan(32*Math.PI/180);
{const bm=new THREE.MeshStandardMaterial({color:0x14161b,roughness:.6,metalness:.3});for(let i=0;i<520;i++){const u=rnd(),z=-u*22,x=(rnd()-.5)*(26-u*20);const y=Math.max(0,(-z)*MS-Math.abs(x)*.35)+rnd()*.2;
  const b=new THREE.Mesh(new THREE.BoxGeometry(.5+rnd()*.9,.06+rnd()*.06,.9+rnd()*1.3),bm);b.position.set(x,y,z);b.rotation.set(rnd()*.8-.4,rnd()*6,rnd()*.8-.4);mtn.add(b);
  if(rnd()<.35){const s=new THREE.Mesh(new THREE.PlaneGeometry(.4,.7),new THREE.MeshBasicMaterial({color:scrCols[i%6],transparent:true,opacity:.35}));s.position.set(x,y+.08,z);s.rotation.set(-Math.PI/2+rnd()*.5,0,rnd()*6);mtn.add(s);}}
 const ramp=new THREE.Mesh(new THREE.PlaneGeometry(4,22/Math.cos(32*Math.PI/180)),bm);ramp.rotation.x=-Math.PI/2+32*Math.PI/180;ramp.position.set(0,11*MS-.02,-11);mtn.add(ramp);}
const peakLight=new THREE.Sprite(new THREE.SpriteMaterial({map:radial(),color:0xffc070,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,fog:false,opacity:0}));sc.add(peakLight);
/* characters */
const C={};let ready=false;
const CROWD=[['man',-.9,-.9,.2],['woman',.85,-1.1,-.3],['man',-1.6,-2.6,.4],['woman',.2,-2.9,0],['man',1.7,-3.4,-.4],['woman',-.6,-4.6,.2]];
const crowd=[];
(async()=>{C.veer=await makeChar('veer',sc);C.meera=await makeChar('meera',sc);for(const[n,x,z,ry]of CROWD){const c=await makeChar(n,sc);c.root.position.set(x,0,z);c.root.rotation.y=ry;crowd.push(c);}
  [C.veer,C.meera,...crowd].forEach(c=>{c.hip0=c.B('hips').position.y;});C.meera.root.position.set(1.15,0,-1.9);C.meera.root.rotation.y=-.25;ready=true;})();
window.isReady=()=>ready;
/* poses (normalized bones; +x on spine/head = lean back, upperLeg +x = forward, lowerLeg -x = knee bend, right forearm +y = bend) */
const DOWN={leftUpperArm:[0,0,1.36],rightUpperArm:[0,0,-1.36],leftLowerArm:[0,-.15,0],rightLowerArm:[0,.15,0]};
const PHONE={...DOWN,rightUpperArm:[.35,.3,-1.2],rightLowerArm:[0,1.15,0],leftUpperArm:[.35,-.3,1.2],leftLowerArm:[0,-1.15,0],head:[-.5,0,0],neck:[-.25,0,0],spine:[-.08,0,0],upperChest:[-.06,0,0]};
const LOOKUP={...PHONE,head:[.25,0,0],neck:[.05,0,0],spine:[.02,0,0]};
const LOWER={...DOWN,rightUpperArm:[.15,0,-1.25],rightLowerArm:[0,.5,0],head:[.15,0,0]};
function gait(t,run){const f=run?2.6:1.7,a=run?.85:.5,p=t*f*Math.PI*2,s=Math.sin(p);const pose={...DOWN,spine:[run?-.28:-.04,0,0],head:[run?.18:0,0,0],
  leftUpperLeg:[a*s,0,0],rightUpperLeg:[-a*s,0,0],leftLowerLeg:[-(run?1.3:.7)*Math.max(0,Math.sin(p+1.6)),0,0],rightLowerLeg:[-(run?1.3:.7)*Math.max(0,Math.sin(p+1.6+Math.PI)),0,0],
  leftFoot:[.2*Math.max(0,-s),0,0],rightFoot:[.2*Math.max(0,s),0,0],
  leftUpperArm:[-a*.8*s,0,1.25],rightUpperArm:[a*.8*s,0,-1.25],leftLowerArm:[0,run?-1.4:-.3,0],rightLowerArm:[0,run?1.4:.3,0],hipY:-(run?.05:.02)*Math.abs(Math.cos(p))};return pose;}
function climb(t){const p=t*1.3*Math.PI*2,s=Math.sin(p);return{...DOWN,spine:[-.45,0,0],chest:[-.15,0,0],head:[.5,0,0],
  leftUpperLeg:[.7+.5*s,0,0],rightUpperLeg:[.7-.5*s,0,0],leftLowerLeg:[-1.1-.4*Math.max(0,Math.sin(p+1.6)),0,0],rightLowerLeg:[-1.1-.4*Math.max(0,Math.sin(p+1.6+Math.PI)),0,0],leftFoot:[-.3,0,0],rightFoot:[-.3,0,0],
  leftUpperArm:[1.4-.6*s,0,.9],rightUpperArm:[1.4+.6*s,0,-.9],leftLowerArm:[0,-.4,0],rightLowerArm:[0,.4,0],hipY:-.18};}
const RAISE={...DOWN,rightUpperArm:[0,0,1.25],rightLowerArm:[0,.1,0],leftUpperArm:[0,0,1.15],head:[.35,0,0],spine:[.1,0,0],chest:[.08,0,0]};
const KNEEL={...DOWN,leftUpperLeg:[1.5,0,0],leftLowerLeg:[-1.6,0,0],rightUpperLeg:[.3,0,0],rightLowerLeg:[-2.3,0,0],rightFoot:[.6,0,0],spine:[-.3,0,0],head:[.1,0,0],rightUpperArm:[.6,0,-1.2],leftUpperArm:[.6,0,1.2],hipY:-.5};
const ease=x=>x<0?0:x>1?1:x*x*(3-2*x);const lerp=(a,b,k)=>a+(b-a)*k;const cl=(x,a,b)=>Math.max(a,Math.min(b,x));
function setCam(px,py,pz,tx,ty,tz,fov=38){cam.position.set(px,py,pz);cam.lookAt(tx,ty,tz);cam.fov=fov;cam.updateProjectionMatrix();}
/* the film: one pure function of time */
export const SHOTS=[['A',0,4.2],['B',4.2,8.4],['C',8.4,11.6],['D',11.6,16.4],['E',16.4,22.4],['F',22.4,28.2],['G',28.2,32.5]];
const TOTAL=32.5;window.TOTAL=TOTAL;
let lastShot=null;
function frame(t){const sh=SHOTS.find(s=>t>=s[1]&&t<s[2])||SHOTS[SHOTS.length-1];const lt=t-sh[1],D=sh[2]-sh[1],k=lt/D;
  const V=C.veer;V.root.visible=true;V.root.rotation.set(0,0,0);V.root.position.set(0,0,0);crowd.forEach(c=>c.root.visible=true);C.meera.root.visible=true;bills.forEach(b=>b.visible=true);
  mtn.visible=false;peakLight.material.opacity=0;warm.intensity=0;glow.material.opacity=0;sc.fog.density=.045;V.phone=V.phone;
  let vp=PHONE,vp2=null,vk=0,mp=PHONE,mp2=null,mk=0,rainO=[0,0];
  const crowdPose=PHONE;
  const flick=i=>.75+.25*Math.sin(t*7+i*2.1);screens.forEach((m,i)=>m.color.setHex(scrCols[(i+Math.floor(t*.7+i))%6]).multiplyScalar(flick(i)));
  if(sh[0]==='A'){ /* hook: close on Veer lit blue, pull back to reveal the endless crowd */
    vp=PHONE;const e=ease(k);setCam(lerp(.18,1.5,e),lerp(1.3,1.85,e),lerp(1.05,4.4,e),0,lerp(1.32,1.15,e),lerp(0,-3,e),lerp(30,40,e));
  }else if(sh[0]==='B'){ /* the light appears on the mountain; only he looks up */
    glow.material.opacity=ease(k*2);const e=ease((k-.35)/.4);vp=PHONE;vp2=LOOKUP;vk=e;warm.intensity=e*1.6;warm.position.set(0,2.2,-1.2);
    if(k<.5)setCam(0,1.2,-9,0,lerp(88,96,k*2),-90,22); else setCam(.2,1.36,1.15,0,1.42,0,30);
  }else if(sh[0]==='C'){ /* he lowers the phone and lets it fall; nobody notices */
    vp=LOOKUP;vp2=LOWER;vk=ease(k/.35);warm.intensity=1.6;warm.position.set(0,2.2,-1.2);
    if(k>.4){const f=cl((k-.4)/.25,0,1);V.phoneFall=f;}else V.phoneFall=0;
    setCam(1.3,1.25,2.3,0,.9,0,36);
  }else if(sh[0]==='D'){ /* he turns and walks into the crowd, toward the light */
    warm.intensity=2;const turn=ease(k/.15);V.root.rotation.y=Math.PI*turn;const wz=-Math.max(0,lt-.6)*1.15;V.root.position.set(.1*Math.sin(lt),0,wz);warm.position.set(0,2.2,wz-1.2);
    vp=lt>.6?gait(lt,false):LOWER;glow.material.opacity=1;setCam(.4,1.0,2.6+wz*.55,0,1.4,wz-6,40);V.phoneFall=1;
  }else if(sh[0]==='E'){ /* alone in the rain: running, falling, getting up */
    crowd.forEach(c=>c.root.visible=false);C.meera.root.visible=false;bills.forEach(b=>b.visible=false);V.phoneFall=2;
    const x=lt*3.2-8;const fallS=2.2,fallE=2.7,upS=3.6,upE=4.6;let px=x;
    if(lt<fallS){vp=gait(lt,true);}else if(lt<upS){const f=ease((lt-fallS)/(fallE-fallS));px=fallS*3.2-8+f*.8;V.root.rotation.x=f*1.45;vp=gait(fallS,true);vp2={...DOWN,leftUpperArm:[1.3,0,1.0],rightUpperArm:[1.3,0,-1.0]};vk=f;V.root.position.y=f*.15;}
    else if(lt<upE){const f=ease((lt-upS)/(upE-upS));px=fallS*3.2-8+.8;V.root.rotation.x=1.45*(1-ease(f*2));vp=KNEEL;vp2=DOWN;vk=ease((f-.4)/.6);V.root.position.y=.15*(1-f);}
    else{px=fallS*3.2-8+.8+(lt-upE)*3.2;vp=gait(lt,true);}
    V.root.rotation.y=Math.PI/2;V.root.position.x=px;V.root.position.z=-6;warm.intensity=1.8;warm.position.set(px,2,-5);
    setCam(px-.5,1.1,-1.2,px+.3,1.0,-6,40);rainO=[px,-6];
  }else if(sh[0]==='F'){ /* the climb to the top of the screen mountain */
    crowd.forEach(c=>c.root.visible=false);C.meera.root.visible=false;bills.forEach(b=>b.visible=false);mtn.visible=true;V.phoneFall=2;sc.fog.density=.03;
    const up=cl(lt/4.2,0,1),d=up*20.5;const y=d*MS,z=-140-d;V.root.rotation.y=Math.PI;V.root.position.set(0,y,z);
    if(lt<4.2){vp=climb(lt);}else{vp=climb(4.2);vp2=RAISE;vk=ease((lt-4.2)/.7);}
    const pk=ease((lt-4.6)/.8);peakLight.material.opacity=pk;peakLight.position.set(0,y+2.5,z);peakLight.scale.setScalar(2+pk*14);warm.intensity=1.5+pk*6;warm.position.set(0,y+2.3,z+.5);
    if(lt<3.2)setCam(2.2,y+1.6,z+4.2,0,y+1.1,z-1,40);else{const e=ease((lt-3.2)/2.6);setCam(lerp(2.2,4,e),y+lerp(1.6,1.0,e),z+lerp(4.2,7,e),0,y+lerp(1.1,2.2,e),z,lerp(40,46,e));}
    rainO=[0,z];
  }else{ /* Meera looks up. Then another. */
    V.root.visible=false;glow.material.opacity=1;glow.scale.set(6+k*4,6+k*4,1);V.phoneFall=2;
    mp=PHONE;mp2=LOOKUP;mk=ease((lt-.8)/1.2);const lower=ease((lt-2.2)/.9);if(lower>0){mp=LOOKUP;mp2=LOWER;mk=lower;}
    warm.intensity=mk*2+lower*1;warm.position.set(1.15,2.2,-3);
    if(lt<2.9)setCam(1.55,1.45,-.9,1.15,1.42,-1.9,32);else{const e=ease((lt-2.9)/1.4);setCam(lerp(1.55,.2,e),lerp(1.45,1.3,e),lerp(-.9,4.2,e),0,lerp(1.42,3,e),-20,lerp(32,42,e));}
  }
  applyPose(V,vp,vp2,vk);
  crowd.forEach((c,i)=>{let p=crowdPose,p2=null,kk=0;if(sh[0]==='G'&&i===1){kk=ease((lt-3.1)/1);p2=LOOKUP;}if(sh[0]==='G'&&i===3){kk=ease((lt-3.6)/1);p2=LOOKUP;}applyPose(c,p,p2,kk);});
  applyPose(C.meera,mp,mp2,mk);
  /* phones: held between both hands, screen toward the face */
  const all0=[V,C.meera,...crowd];all0.forEach(c=>c.vrm.scene.updateMatrixWorld(true));
  const hold=(c,on)=>{const ph=c.phone;ph.visible=c.root.visible&&on;if(!on)return;const a=new THREE.Vector3(),b=new THREE.Vector3(),h=new THREE.Vector3();c.R('leftHand').getWorldPosition(a);c.R('rightHand').getWorldPosition(b);c.R('head').getWorldPosition(h);
    const m=a.add(b).multiplyScalar(.5);const fw=new THREE.Vector3(0,0,1).applyQuaternion(c.root.quaternion);m.addScaledVector(fw,.04);m.y+=.03;ph.position.copy(m);ph.lookAt(h);c.screen.material.color.setHex(0x9fd8ff);c.lastPh=m.clone();};
  crowd.forEach(c=>hold(c,true));
  const mHold=sh[0]!=='G'||mk<.5||!mp2||mp2!==LOWER;hold(C.meera,mHold);
  if(!V.phoneFall)hold(V,true);
  else{const ph=V.phone;ph.visible=V.phoneFall<2;if(V.phoneFall<2){const f=Math.min(1,V.phoneFall),p0=V.dropFrom||new THREE.Vector3(.1,1.05,.3);ph.position.set(p0.x+.05*f,lerp(p0.y,.012,f*f),p0.z+.05*f);ph.rotation.set(-Math.PI/2*f,0,f*.7);V.screen.material.color.setHex(f>.97?0x0a0a0a:0x9fd8ff);}}
  if(!V.phoneFall&&V.lastPh)V.dropFrom=V.lastPh.clone();
  blue1.position.copy(cam.position).add(new THREE.Vector3(0,-.2,-.6));blue1.intensity=sh[0]==='A'?.7*ease(1-k*1.5)+.2:sh[0]==='G'?.8:0;
  if(!rainO[0]&&!rainO[1])rainO=[cam.position.x,cam.position.z-6];rainAt(t,rainO[0],rainO[1]);
  /* spring bones: settle on cuts */
  const dt=1/FPS;const all=[V,C.meera,...crowd];if(lastShot!==sh[0]){all.forEach(c=>{c.vrm.springBoneManager&&c.vrm.springBoneManager.reset();});lastShot=sh[0];}
  all.forEach(c=>c.vrm.update(dt));
  r.render(sc,cam);}
window.frame=frame;
