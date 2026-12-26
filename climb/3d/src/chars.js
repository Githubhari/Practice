import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {VRMLoaderPlugin,VRMUtils} from '@pixiv/three-vrm';
const L=new GLTFLoader();L.register(p=>new VRMLoaderPlugin(p));
function texTo(map,fn){if(!map||!map.image)return map;const im=map.image,c=document.createElement('canvas');c.width=im.width;c.height=im.height;const x=c.getContext('2d');x.drawImage(im,0,0);
  const d=x.getImageData(0,0,c.width,c.height),a=d.data;for(let i=0;i<a.length;i+=4){const o=fn(a[i],a[i+1],a[i+2]);a[i]=o[0];a[i+1]=o[1];a[i+2]=o[2];}x.putImageData(d,0,0);
  const t=new THREE.CanvasTexture(c);t.flipY=map.flipY;t.colorSpace=map.colorSpace;t.wrapS=map.wrapS;t.wrapT=map.wrapT;return t;}
const grey=(k=1,b=0)=>(r,g,bb)=>{const l=(r*.3+g*.59+bb*.11)*k+b;return[l,l,l*1.03];};
const tint=(rr,gg,bb,mode='mul')=>(r,g,b)=>{const l=(r*.3+g*.59+b*.11)/255;return mode==='lum'?[l*rr*255,l*gg*255,l*bb*255]:[r*rr,g*gg,b*bb];};
function eachMat(vrm,fn){vrm.scene.traverse(o=>{if(!o.isMesh)return;const ms=Array.isArray(o.material)?o.material:[o.material];ms.forEach(m=>fn(m,m.name||'',o));});}
function setMap(m,f){['parametricRimColorFactor','matcapFactor','emissive'].forEach(k=>{if(m[k]&&m[k].isColor){const c=m[k];const o=f(c.r*255,c.g*255,c.b*255);c.setRGB(o[0]/255,o[1]/255,o[2]/255);}});if(m.shadeColorFactor){const c=m.shadeColorFactor;const o=f(c.r*255,c.g*255,c.b*255);c.setRGB(o[0]/255,o[1]/255,o[2]/255);}['map','shadeMultiplyTexture'].forEach(k=>{if(m[k]){m[k]=texTo(m[k],f);}});if(m.uniforms){['map','shadeMultiplyTexture'].forEach(k=>{if(m.uniforms[k]&&m.uniforms[k].value)m.uniforms[k].value=m[k]||texTo(m.uniforms[k].value,f);});}m.needsUpdate=true;}
export const LOOKS={
  veer:{file:'vrm/male2.vrm',rules:[[/Tops/,tint(1.05,.42,.22,'lum')],[/Bottoms/,tint(.35,.35,.37,'lum')],[/Shoes/,tint(1.25,1.25,1.25,'lum')],[/SKIN/,tint(.86,.66,.52)],[/EyeIris/,tint(1.2,.75,.3,'lum')],[/HAIR/,tint(.6,.6,.65)]],pack:true,phone:true},
  man:{file:'vrm/male1.vrm',rules:[[/CLOTH/,grey(.78)],[/HAIR/,grey(.35)],[/SKIN/,tint(.9,.86,.84)],[/EyeIris/,grey(.6)]],phone:true},
  woman:{file:'vrm/fem1.vrm',rules:[[/CLOTH/,grey(.8)],[/HAIR/,grey(.4)],[/SKIN/,tint(.9,.86,.84)],[/EyeIris/,grey(.6)]],phone:true},
  meera:{file:'vrm/fem1.vrm',rules:[[/CLOTH/,grey(.8)],[/HAIR/,grey(.3)],[/SKIN/,tint(.88,.74,.64)],[/EyeIris/,tint(.7,.45,.3,'lum')]],phone:true,scarf:true},
};
export async function makeChar(name,scene){const lk=LOOKS[name];const g=await L.loadAsync(lk.file);const vrm=g.userData.vrm;VRMUtils.rotateVRM0(vrm);
  VRMUtils.removeUnnecessaryVertices&&VRMUtils.removeUnnecessaryVertices(g.scene);
  eachMat(vrm,(m,n)=>{for(const[re,f]of lk.rules)if(re.test(n)){setMap(m,f);break;}});
  vrm.scene.traverse(o=>{o.frustumCulled=false;});
  const h=vrm.humanoid,B=k=>h.getNormalizedBoneNode(k),R=k=>h.getRawBoneNode(k);
  const holder=new THREE.Group();holder.rotation.order='YXZ';holder.add(vrm.scene);const ch={name,vrm,root:holder,B,R,h,phone:null};
  if(lk.pack){const p=new THREE.Mesh(new THREE.BoxGeometry(.28,.36,.14),new THREE.MeshToonMaterial({color:0x2b2b2e}));p.position.set(0,-.05,.17);R('chest').add(p);
    const s=new THREE.Mesh(new THREE.BoxGeometry(.2,.12,.03),new THREE.MeshToonMaterial({color:0x222224}));s.position.set(0,-.12,.25);R('chest').add(s);}
  if(lk.tape){['left','right'].forEach(sd=>{const c=new THREE.Mesh(new THREE.CylinderGeometry(.042,.04,.08,12),new THREE.MeshToonMaterial({color:0x1e1e20}));c.rotation.z=Math.PI/2;c.position.set((sd==='left'?1:-1)*.215,0,0);R(sd+'LowerArm').add(c);});}
  if(lk.scarf){const t=new THREE.Mesh(new THREE.TorusGeometry(.062,.022,10,20),new THREE.MeshToonMaterial({color:0x3cb7b0}));t.rotation.x=Math.PI/2;t.position.set(0,.03,0);R('neck').add(t);
    const k=new THREE.Mesh(new THREE.BoxGeometry(.06,.12,.02),new THREE.MeshToonMaterial({color:0x34a8a2}));k.position.set(.03,-.05,-.08);k.rotation.z=.4;R('neck').add(k);}
  if(lk.phone){const ph=new THREE.Group();const body=new THREE.Mesh(new THREE.BoxGeometry(.075,.15,.01),new THREE.MeshBasicMaterial({color:0x111111}));const scr=new THREE.Mesh(new THREE.PlaneGeometry(.066,.138),new THREE.MeshBasicMaterial({color:0x9fd8ff}));scr.position.z=.006;ph.add(body,scr);ch.phone=ph;ch.screen=scr;scene.add(ph);}
  scene.add(holder);return ch;}
/* pose: {bone:[x,y,z]} in radians on normalized bones */
const ALLB=['hips','spine','chest','upperChest','neck','head','leftUpperArm','leftLowerArm','leftHand','rightUpperArm','rightLowerArm','rightHand','leftUpperLeg','leftLowerLeg','leftFoot','rightUpperLeg','rightLowerLeg','rightFoot','leftShoulder','rightShoulder'];
const qa=new THREE.Quaternion(),qb=new THREE.Quaternion(),e=new THREE.Euler();
export function applyPose(ch,pose,pose2,k=0){for(const b of ALLB){const n=ch.B(b);if(!n)continue;const a=pose[b]||[0,0,0],c=(pose2&&pose2[b])||[0,0,0];
  qa.setFromEuler(e.set(a[0],a[1],a[2]));if(pose2){qb.setFromEuler(e.set(c[0],c[1],c[2]));qa.slerp(qb,k);}n.quaternion.copy(qa);}
  const cu=(pose.curl===undefined?.9:pose.curl)*(1-k)+((pose2&&pose2.curl!==undefined)?pose2.curl:(pose2?.9:0))*k;
  for(const sd of ['left','right'])for(const f of ['Index','Middle','Ring','Little'])for(const seg of ['Proximal','Intermediate','Distal']){const n=ch.B(sd+f+seg);if(n)n.rotation.set(0,0,(sd==='left'?1:-1)*cu*(seg==='Proximal'?.7:1));}
  const hy=(pose.hipY||0)*(1-k)+((pose2&&pose2.hipY)||0)*k;ch.B('hips').position.y=ch.hip0+hy;}
