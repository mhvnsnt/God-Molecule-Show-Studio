import fs from 'fs';
import {MeshoptDecoder} from 'meshoptimizer';
await MeshoptDecoder.ready;
const inp=process.argv[2], out=process.argv[3];
const buf=fs.readFileSync(inp);
const jsonLen=buf.readUInt32LE(12);
const gltf=JSON.parse(buf.subarray(20,20+jsonLen).toString('utf8'));
let off=20+jsonLen;
const binLen=buf.readUInt32LE(off); const bin=buf.subarray(off+8, off+8+binLen);
// build new binary: copy non-meshopt bufferViews, decode meshopt ones
const chunks=[]; let newOff=0;
const align=()=>{const p=(4-newOff%4)%4; if(p){chunks.push(Buffer.alloc(p)); newOff+=p;}};
for(const bv of gltf.bufferViews){
  align();
  const ext=bv.extensions?.EXT_meshopt_compression;
  let data;
  if(ext){
    const src=bin.subarray(ext.byteOffset, ext.byteOffset+ext.byteLength);
    const dest=new Uint8Array(ext.count*ext.byteStride);
    MeshoptDecoder.decodeGltfBuffer(dest, ext.count, ext.byteStride, src, ext.mode, ext.filter);
    data=Buffer.from(dest.buffer, dest.byteOffset, dest.byteLength);
    delete bv.extensions;
  } else {
    data=bin.subarray(bv.byteOffset||0,(bv.byteOffset||0)+bv.byteLength);
  }
  bv.buffer=0; bv.byteOffset=newOff; bv.byteLength=data.length;
  chunks.push(Buffer.from(data)); newOff+=data.length;
}
align();
gltf.buffers=[{byteLength:newOff}];
gltf.extensionsUsed=(gltf.extensionsUsed||[]).filter(e=>e!=='EXT_meshopt_compression');
gltf.extensionsRequired=(gltf.extensionsRequired||[]).filter(e=>e!=='EXT_meshopt_compression');
if(!gltf.extensionsUsed.length) delete gltf.extensionsUsed;
if(!gltf.extensionsRequired.length) delete gltf.extensionsRequired;
let json=Buffer.from(JSON.stringify(gltf),'utf8');
const jp=(4-json.length%4)%4; if(jp) json=Buffer.concat([json,Buffer.alloc(jp,0x20)]);
const binBuf=Buffer.concat(chunks);
const head=Buffer.alloc(12); head.write('glTF',0); head.writeUInt32LE(2,4); head.writeUInt32LE(12+8+json.length+8+binBuf.length,8);
const jh=Buffer.alloc(8); jh.writeUInt32LE(json.length,0); jh.write('JSON',4);
const bh=Buffer.alloc(8); bh.writeUInt32LE(binBuf.length,0); bh.writeUInt32LE(0x004e4942,4);
fs.writeFileSync(out, Buffer.concat([head,jh,json,bh,binBuf]));
console.log('wrote',out,12+8+json.length+8+binBuf.length);
