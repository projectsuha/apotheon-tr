import fs from 'fs'; import path from 'path'; import { Presser, BufferReader } from './xnbx.mjs';
// Tüm .xnb dosyalarını sıkıştırmasız XNB'ye çevirir (başlık bayrağı ve boyut düzeltilir)
const [,,src,out]=process.argv;
const walk=d=>fs.readdirSync(d,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(path.join(d,e.name)):[path.join(d,e.name)]);
const origLog=console.log; console.log=()=>{};
for (const f of walk(src).filter(f=>f.endsWith('.xnb'))){
  const b=fs.readFileSync(f); const rel=path.relative(src,f); const o=path.join(out,rel); fs.mkdirSync(path.dirname(o),{recursive:true});
  if(!(b[5]&0x80)){ fs.writeFileSync(o,b); continue; }
  const dsize=b.readUInt32LE(10);
  const br=new BufferReader(new Uint8Array(b).buffer); br.bytePosition=14;
  const dec=new Uint8Array(Presser.decompress(br, b.length-14, dsize));
  const res=Buffer.alloc(10+dec.length); b.copy(res,0,0,10); res[5]=b[5]&0x7f; res.writeUInt32LE(res.length,6); Buffer.from(dec).copy(res,10);
  fs.writeFileSync(o,res);
}
console.log=origLog; console.log('done');
