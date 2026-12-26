import * as THREE from 'three';import {makeChar,applyPose} from './chars.js';
const W=1600,H=900;const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(W,H);document.body.appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color(0xdddddd);const cam=new THREE.PerspectiveCamera(30,W/H,.1,100);cam.position.set(0,1.0,5.2);cam.lookAt(0,.85,0);
const d=new THREE.DirectionalLight(0xffffff,2.2);d.position.set(1,3,3);sc.add(d,new THREE.AmbientLight(0xffffff,1.1));
window.go=async(names,poses,side)=>{if(side==='side'){cam.position.set(4,1.3,0);cam.lookAt(0,1.2,0);cam.fov=22;cam.updateProjectionMatrix();}else{cam.position.set(0,1.3,4);cam.lookAt(0,1.2,0);cam.fov=22;cam.updateProjectionMatrix();}const cs=[];for(let i=0;i<names.length;i++){const c=await makeChar(names[i],sc);c.hip0=c.B('hips').position.y;c.root.position[side==='side'?'z':'x']=(i-(names.length-1)/2)*(side==='side'?-.8:.7);cs.push(c);}
 cs.forEach((c,i)=>{applyPose(c,poses[i]||{});c.vrm.update(1/30);});r.render(sc,cam);return 'ok';};
