import fs from 'fs';
import {MeshoptSimplifier} from 'meshoptimizer';
await MeshoptSimplifier.ready;
const buf=fs.readFileSync(process.argv[2]);
const jsonLen=buf.readUInt32LE(12);
const gltf=JSON.parse(buf.subarray(20,20+jsonLen).toString('utf8'));
const binOff=20+jsonLen+8;
const bin=buf.subarray(binOff);
const acc=i=>gltf.accessors[i], bv=i=>gltf.bufferViews[i];
function view(a){const b=bv(a.bufferView); return bin.subarray((b.byteOffset||0)+(a.byteOffset||0));}
const prim=gltf.meshes[0].primitives[0];
const posA=acc(prim.attributes.POSITION), uvA=acc(prim.attributes.TEXCOORD_0), nA=acc(prim.attributes.NORMAL), tA=acc(prim.attributes.TANGENT), iA=acc(prim.indices);
const n=posA.count;
const pos=new Float32Array(view(posA).buffer, view(posA).byteOffset, n*3).slice();
const uv=new Float32Array(view(uvA).buffer, view(uvA).byteOffset, n*2).slice();
const nrmI=new Int8Array(view(nA).buffer, view(nA).byteOffset, n*4);
const tanI=new Int8Array(view(tA).buffer, view(tA).byteOffset, n*4);
const idx=new Uint32Array(view(iA).buffer, view(iA).byteOffset, iA.count).slice();
console.log('verts',n,'tris',iA.count/3);
// attributes: uv*2 weight via values, normal
const attr=new Float32Array(n*5);
for(let i=0;i<n;i++){attr[i*5]=uv[i*2];attr[i*5+1]=uv[i*2+1];attr[i*5+2]=nrmI[i*4]/127;attr[i*5+3]=nrmI[i*4+1]/127;attr[i*5+4]=nrmI[i*4+2]/127;}
const target=parseInt(process.argv[4]||'600000');
const [simp,err]=MeshoptSimplifier.simplifyWithAttributes(idx,pos,3,attr,5,[2,2,0.5,0.5,0.5],null,target,0.01);
console.log('simplified indices',simp.length,'tris',simp.length/3,'error',err);
const [remap,unique]=MeshoptSimplifier.compactMesh(simp);
console.log('unique verts',unique);
const npos=new Float32Array(unique*3), nuv=new Float32Array(unique*2);
const nnrm=new Int8Array(unique*4), ntan=new Int8Array(unique*4);
for(let i=0;i<n;i++){const r=remap[i]; if(r===0xffffffff) continue;
  npos.set(pos.subarray(i*3,i*3+3),r*3); nuv.set(uv.subarray(i*2,i*2+2),r*2);
  nnrm.set(nrmI.subarray(i*4,i*4+4),r*4); ntan.set(tanI.subarray(i*4,i*4+4),r*4);}
const nidx=simp; // compactMesh already remapped indices in place? check: it returns remap and modifies? docs: returns [remap, unique], indices updated
// rebuild GLB keeping images/materials from original (bufferViews 0..2 images)
const imgViews=gltf.images.map(im=>{const b=bv(im.bufferView); return {data:bin.subarray(b.byteOffset||0,(b.byteOffset||0)+b.byteLength), mime:im.mimeType, name:im.name};});
const chunks=[]; let off=0; const views=[];
function add(data,target){const p=(4-off%4)%4; if(p){chunks.push(Buffer.alloc(p));off+=p;}
  const v={buffer:0,byteOffset:off,byteLength:data.length}; if(target)v.target=target;
  views.push(v); chunks.push(Buffer.from(data.buffer??data, data.byteOffset??0, data.byteLength)); off+=data.length; return views.length-1;}
const imgViewIdx=imgViews.map(im=>add(im.data));
let mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];
for(let i=0;i<unique;i++)for(let k=0;k<3;k++){mn[k]=Math.min(mn[k],npos[i*3+k]);mx[k]=Math.max(mx[k],npos[i*3+k]);}
const vPos=add(Buffer.from(npos.buffer),34962), vN=add(Buffer.from(nnrm.buffer),34962), vT=add(Buffer.from(ntan.buffer),34962), vUV=add(Buffer.from(nuv.buffer),34962), vI=add(Buffer.from(nidx.buffer),34963);
const out={asset:{version:'2.0',generator:'peanut production LOD meshoptimizer'},scene:0,
 scenes:[{name:'Scene',nodes:[0]}],nodes:[{name:'Peanut',mesh:0}],
 meshes:[{name:'Peanut',primitives:[{attributes:{POSITION:0,NORMAL:1,TANGENT:2,TEXCOORD_0:3},indices:4,material:0}]}],
 accessors:[
  {bufferView:vPos,byteOffset:0,componentType:5126,count:unique,type:'VEC3',min:mn,max:mx},
  {bufferView:vN,byteOffset:0,componentType:5120,count:unique,type:'VEC3',normalized:true},
  {bufferView:vT,byteOffset:0,componentType:5120,count:unique,type:'VEC4',normalized:true},
  {bufferView:vUV,byteOffset:0,componentType:5126,count:unique,type:'VEC2'},
  {bufferView:vI,byteOffset:0,componentType:5125,count:nidx.length,type:'SCALAR'}],
 bufferViews:views,buffers:[{byteLength:off}],
 materials:gltf.materials,textures:gltf.textures,
 images:imgViews.map((im,i)=>({mimeType:im.mime,name:im.name,bufferView:imgViewIdx[i]}))};
// normal/tangent stride: bufferView needs byteStride 4 for padded int8
views[vN].byteStride=4; views[vT].byteStride=4;
let json=Buffer.from(JSON.stringify(out)); const jp=(4-json.length%4)%4; if(jp)json=Buffer.concat([json,Buffer.alloc(jp,0x20)]);
const binBuf=Buffer.concat(chunks);
const head=Buffer.alloc(12);head.write('glTF',0);head.writeUInt32LE(2,4);head.writeUInt32LE(12+8+json.length+8+binBuf.length,8);
const jh=Buffer.alloc(8);jh.writeUInt32LE(json.length,0);jh.write('JSON',4);
const bh=Buffer.alloc(8);bh.writeUInt32LE(binBuf.length,0);bh.writeUInt32LE(0x004e4942,4);
fs.writeFileSync(process.argv[3],Buffer.concat([head,jh,json,bh,binBuf]));
console.log('wrote',process.argv[3]);
