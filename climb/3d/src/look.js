import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {VRMLoaderPlugin,VRMUtils} from '@pixiv/three-vrm';
const W=1600,H=900;const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(W,H);document.body.appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color(0xeeeeee);const cam=new THREE.PerspectiveCamera(30,W/H,.1,100);cam.position.set(0,1.0,5.2);cam.lookAt(0,.85,0);
sc.add(new THREE.DirectionalLight(0xffffff,2.5).translateZ(3).translateY(3));sc.add(new THREE.AmbientLight(0xffffff,1));
const L=new GLTFLoader();L.register(p=>new VRMLoaderPlugin(p));
window.go=async(files)=>{let i=0;for(const f of files){const g=await L.loadAsync(f);const v=g.userData.vrm;VRMUtils.rotateVRM0(v);v.scene.position.x=(i-(files.length-1)/2)*.9;sc.add(v.scene);
 const n=v.humanoid;n.getNormalizedBoneNode('leftUpperArm').rotation.z=-1.2;n.getNormalizedBoneNode('rightUpperArm').rotation.z=1.2;v.update(0);i++;}
 r.render(sc,cam);return 'ok';};
