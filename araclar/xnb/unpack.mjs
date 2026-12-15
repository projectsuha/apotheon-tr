import fs from 'fs'; import path from 'path';
import * as XNB from 'xnb';
const [,,src,out]=process.argv;
for (const f of fs.readdirSync(src).filter(f=>f.endsWith('.xnb'))){
  const buf=fs.readFileSync(path.join(src,f));
  const base=f.replace('.xnb','');
  const files=await XNB.unpackToFiles(buf,{fileName:base});
  for (const {data,extension} of files){ fs.writeFileSync(path.join(out,base+'.'+extension),data instanceof Blob?Buffer.from(await data.arrayBuffer()):data); }
  const c=await XNB.unpackToContent(buf);
  const ch=c.content.characterMap||[]; 
  console.log(f, c.type, 'chars',ch.length, 'lineSpacing',c.content.verticalLineSpacing,'default',JSON.stringify(c.content.defaultCharacter));
  console.log('  ', ch.join(''));
  const tr='çÇğĞıİöÖşŞüÜ'; console.log('  turkish present:', [...tr].map(x=>x+(ch.includes(x)?'✓':'✗')).join(' '));
}
