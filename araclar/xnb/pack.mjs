import fs from 'fs'; import path from 'path'; import * as XNB from 'xnb';
const [,,src,out,...NAMES]=process.argv;
for (const n of NAMES){
  const fl=[{name:n+'.json',data:new Blob([fs.readFileSync(path.join(src,n+'.json'))])},{name:n+'.png',data:new Blob([fs.readFileSync(path.join(src,n+'.png'))])}];
  const res=await XNB.pack(fl,{compression:'none',debug:true});
  if(res[0].status!=='fulfilled'){console.log(n,res[0].reason);continue}; const r=res[0].value; const d=r.data instanceof Blob?Buffer.from(await r.data.arrayBuffer()):Buffer.from(r.data);
  fs.writeFileSync(path.join(out,n+'.xnb'),d);
  const x=await XNB.unpackToXnbData(d); const c=x.content;
  console.log(n,'bytes',d.length,'flags',d[5],'chars',c.characterMap.length,c.characterMap.slice(95).join(''),'glyphs',c.glyphs.length,c.cropping.length,c.kerning.length,'tex',c.texture.format,c.texture.export.width,c.texture.export.height,'ls',c.verticalLineSpacing);
}
