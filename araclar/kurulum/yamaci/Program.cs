// ApotheonTR-Yama: Apotheon Turkce yamasini oyunun KENDI dosyalarina uygular.
// Kullanim: ApotheonTR-Yama.exe <oyun klasoru> <yama klasoru>
// Yama klasoru: *.atrp fark dosyalari, exe_map.tsv, exe.txt (kaynak/hedef sha256), ApotheonTR.dll
using System; using System.IO; using System.Linq; using System.Collections.Generic;
using System.Security.Cryptography; using System.IO.Compression;
using Mono.Cecil; using Mono.Cecil.Cil; using Mono.Cecil.Rocks;

string gameDir, patchDir;
if(args.Length==3 && args[0]=="--ac"){ File.WriteAllBytes(args[2],Xnb(File.ReadAllBytes(args[1]))); return 0; }
if(args.Length!=2){ Console.WriteLine("Kullanim: ApotheonTR-Yama <oyun klasoru> <yama klasoru>"); return 2; }
gameDir=Path.GetFullPath(args[0]); patchDir=Path.GetFullPath(args[1]);
try { return Main2(); } catch(Exception ex){ Console.WriteLine("HATA: "+ex.Message); return 1; }

int Main2(){
  if(!File.Exists(Path.Combine(gameDir,"Apotheon.exe"))) { Console.WriteLine("HATA: Apotheon.exe bulunamadi: "+gameDir); return 1; }
  var jobs=new List<Job>();
  foreach(var p in Directory.GetFiles(patchDir,"*.atrp",SearchOption.AllDirectories)){
    var rel=p.Substring(patchDir.Length+1); rel=rel.Substring(0,rel.Length-5);
    var hdr=new byte[69]; using(var f=File.OpenRead(p)) f.Read(hdr,0,69);
    var mg=System.Text.Encoding.ASCII.GetString(hdr,0,5); if(mg!="ATRP1"&&mg!="ATRP2") throw new Exception("bozuk yama: "+rel);
    jobs.Add(new Job{Rel=rel,Patch=p,Src=Hex(hdr,5),Dst=Hex(hdr,37)});
  }
  var ex=File.ReadAllLines(Path.Combine(patchDir,"exe.txt"));
  jobs.Add(new Job{Rel="Apotheon.exe",Src=ex[0].Trim(),Dst=ex[1].Trim(),IsExe=true});

  // 1) on kontrol: hicbir seye dokunmadan once her dosyanin kaynagini dogrula
  int hazir=0; var hatalar=new List<string>();
  foreach(var j in jobs){
    var cur=Path.Combine(gameDir,j.Rel); var orig=cur+".orig";
    if(File.Exists(cur) && Sha(cur)==j.Dst){ j.Done=true; hazir++; continue; }
    if(File.Exists(orig) && Sha(orig)==j.Src) j.From=orig;
    else if(File.Exists(cur) && Sha(cur)==j.Src) j.From=cur;
    else hatalar.Add(j.Rel+(File.Exists(cur)?" (farkli surum)":" (yok)"));
  }
  if(hatalar.Count>0){
    Console.WriteLine("HATA: Su dosyalar beklenen orijinal surumle eslesmiyor, hicbir sey degistirilmedi:");
    foreach(var h in hatalar.Take(20)) Console.WriteLine("  "+h);
    if(hatalar.Count>20) Console.WriteLine("  ... ve "+(hatalar.Count-20)+" dosya daha");
    Console.WriteLine("Steam'de oyunun dosya butunlugunu dogrulayip tekrar deneyin.");
    return 1;
  }
  Console.WriteLine("On kontrol tamam: "+jobs.Count+" dosya ("+hazir+" zaten yamali).");

  // 2) yeni icerigi gecici klasorde uret ve dogrula
  var tmp=Path.Combine(Path.GetTempPath(),"ApotheonTR-"+Guid.NewGuid().ToString("N")); Directory.CreateDirectory(tmp);
  try{
    foreach(var j in jobs.Where(x=>!x.Done)){
      var outp=Path.Combine(tmp,j.Rel); Directory.CreateDirectory(Path.GetDirectoryName(outp));
      if(j.IsExe){
        Console.WriteLine("Apotheon.exe yamalaniyor...");
        File.Copy(Path.Combine(patchDir,"ApotheonTR.dll"),Path.Combine(tmp,"ApotheonTR.dll"),true);
        var a=Path.Combine(tmp,"_a.exe"); var b=Path.Combine(tmp,"_b.exe");
        File.Copy(j.From,Path.Combine(tmp,"_kaynak.exe"),true);
        Step("patch",Path.Combine(tmp,"_kaynak.exe"),a,Path.Combine(patchDir,"exe_map.tsv"));
        Step("inject",a,b,null); Step("enumfix",b,outp,null);
      } else ApplyPatch(j.From,j.Patch,outp);
      if(Sha(outp)!=j.Dst) throw new Exception("sonuc dogrulanamadi: "+j.Rel);
    }
    // 3) yerine koy: orijinali .orig olarak sakla (varsa dokunma), yenisini yaz
    int n=0;
    foreach(var j in jobs.Where(x=>!x.Done)){
      var cur=Path.Combine(gameDir,j.Rel); var orig=cur+".orig";
      if(!File.Exists(orig)) File.Move(cur,orig);
      File.Copy(Path.Combine(tmp,j.Rel),cur,true); n++;
    }
    Console.WriteLine("Yamalanan dosya: "+n);
  } finally { try{ Directory.Delete(tmp,true);}catch{} }
  return 0;
}

// Sikistirilmis XNB'yi (LZX) acar; sikistirilmamissa oldugu gibi dondurur.
byte[] Xnb(byte[] b){
  if(b.Length<14||b[0]!='X'||b[1]!='N'||b[2]!='B'||(b[5]&0x80)==0) return b;
  int outLen=BitConverter.ToInt32(b,10);
  var inp=new MemoryStream(b,14,b.Length-14); var outp=new MemoryStream();
  var dec=new ApotheonTRLzx.LzxDecoder(16);
  while(outp.Length<outLen){
    int hi=inp.ReadByte(), lo=inp.ReadByte(); int block=(hi<<8)|lo, frame=0x8000;
    if(hi==0xFF){ hi=lo; lo=inp.ReadByte(); frame=(hi<<8)|lo; hi=inp.ReadByte(); lo=inp.ReadByte(); block=(hi<<8)|lo; }
    if(block==0||frame==0) break;
    long pos=inp.Position; dec.Decompress(inp,block,outp,frame); inp.Position=pos+block;
  }
  var res=new byte[10+outLen]; Array.Copy(b,0,res,0,10); res[5]=(byte)(b[5]&0x7f);
  BitConverter.GetBytes(res.Length).CopyTo(res,6);
  outp.Position=0; outp.Read(res,10,outLen); return res;
}

void ApplyPatch(string srcPath,string patchPath,string outPath){
  var s=Xnb(File.ReadAllBytes(srcPath)); var all=File.ReadAllBytes(patchPath);
  byte[] ops; using(var ms=new MemoryStream(all,69,all.Length-69)) using(var ds=new DeflateStream(ms,CompressionMode.Decompress)) using(var o=new MemoryStream()){ ds.CopyTo(o); ops=o.ToArray(); }
  int i=0; var outp=new MemoryStream();
  Func<long> rv=()=>{ long n=0; int sh=0; while(true){ byte b=ops[i++]; n|=(long)(b&0x7f)<<sh; sh+=7; if((b&0x80)==0) return n; } };
  while(true){ byte t=ops[i++]; if(t==0) break;
    if(t==1){ int o=(int)rv(), l=(int)rv(); outp.Write(s,o,l); }
    else { int l=(int)rv(); outp.Write(ops,i,l); i+=l; } }
  var res=outp.ToArray();
  if(all[4]=='2'){ var pred=Predict(s,res); if(pred==null) throw new Exception("font tahmini yapilamadi: "+patchPath); for(int k=0;k<res.Length;k++) res[k]=(byte)(res[k]+pred[k]); }
  File.WriteAllBytes(outPath,res);
}

// --- Font dokusu tahmini (fark/fonttahmin.py ile birebir ayni hesap) ---
int R7(byte[] b,ref int o){ int n=0,sh=0; while(true){ int x=b[o++]; n|=(x&0x7f)<<sh; sh+=7; if((x&0x80)==0) return n; } }
int[] TexOfs(byte[] b){
  if(b.Length<14||b[0]!='X'||b[1]!='N'||b[2]!='B'||(b[5]&0x80)!=0) return null;
  int o=10; int n=R7(b,ref o); if(n<1||n>64) return null; string first=null;
  for(int k=0;k<n;k++){ int l=R7(b,ref o); var nm=System.Text.Encoding.UTF8.GetString(b,o,l); if(first==null) first=nm; o+=l+4; }
  if(!first.Contains("SpriteFontReader")) return null;
  R7(b,ref o); R7(b,ref o); R7(b,ref o);
  int fmt=BitConverter.ToInt32(b,o); int w=(int)(BitConverter.ToUInt32(b,o+4)&0xffff), h=(int)(BitConverter.ToUInt32(b,o+8)&0xffff); int size=(int)BitConverter.ToUInt32(b,o+16);
  return new[]{fmt,w,h,o+20,size};
}
int[] U565(int c){ int r=c>>11&0x1f,g=c>>5&0x3f,bl=c&0x1f; return new[]{r<<3|r>>2,g<<2|g>>4,bl<<3|bl>>2}; }
int[] Lerp(int[] a,int[] b,double t){ var o=new int[3]; for(int k=0;k<3;k++) o[k]=(int)Math.Floor(a[k]*(1-t)+b[k]*t); return o; }
byte[] Predict(byte[] src,byte[] dst){
  var ts=TexOfs(src); var td=TexOfs(dst);
  if(ts==null||td==null||ts[0]!=5||td[0]!=0||ts[1]!=td[1]||td[2]<ts[2]) return null;
  int w=ts[1],h=ts[2],p=ts[3]; var px=new byte[w*h*4];
  for(int by=0;by<h;by+=4) for(int bx=0;bx<w;bx+=4){
    var al=new int[16]; for(int k=0;k<8;k++){ int q=src[p+k]; int lo=q&0x0f, hi=q&0xf0; al[2*k]=lo|lo<<4; al[2*k+1]=hi|hi>>4; }
    int c1=src[p+8]|src[p+9]<<8, c2=src[p+10]|src[p+11]<<8; var u1=U565(c1); var u2=U565(c2);
    var codes=new[]{u1,u2,Lerp(u1,u2,1.0/3),Lerp(u1,u2,2.0/3)};
    for(int k=0;k<16;k++){ int idx=src[p+12+k/4]>>(2*(k%4))&3; int x=bx+k%4, y=by+k/4;
      if(x<w&&y<h){ int q=(y*w+x)*4; var c=codes[idx]; px[q]=(byte)c[0]; px[q+1]=(byte)c[1]; px[q+2]=(byte)c[2]; px[q+3]=(byte)al[k]; } }
    p+=16;
  }
  for(int k=0;k<px.Length;k+=4){ int a=px[k+3];
    for(int j=0;j<3;j++){ int v=px[k+j]; double u;
      if(a==0) u=v>0?255:0; else u=Math.Min(Math.Ceiling(v*(255.0/a)),255);
      px[k+j]=(byte)Math.Floor(u*(a/255.0)); } }
  var pred=new byte[dst.Length]; Array.Copy(px,0,pred,td[3],px.Length); return pred;
}
string Hex(byte[] b,int o){ return BitConverter.ToString(b,o,32).Replace("-","").ToLowerInvariant(); }
string Sha(string p){ using(var h=SHA256.Create()) using(var f=File.OpenRead(p)) return BitConverter.ToString(h.ComputeHash(f)).Replace("-","").ToLowerInvariant(); }
string U(string x){ var sb=new System.Text.StringBuilder(); for(int k=0;k<x.Length;k++){ if(x[k]=='\\'&&k+1<x.Length){ var c=x[++k]; sb.Append(c=='t'?'\t':c=='n'?'\n':c=='r'?'\r':c);} else sb.Append(x[k]); } return sb.ToString(); }

void Step(string mode,string exe,string outPath,string mapPath){
var res=new DefaultAssemblyResolver(); res.AddSearchDirectory(Path.GetDirectoryName(Path.GetFullPath(exe))); res.AddSearchDirectory(gameDir);
var mod=ModuleDefinition.ReadModule(exe,new ReaderParameters{AssemblyResolver=res});
string Consumer(Instruction i){ for(var n=i.Next;n!=null;n=n.Next){ var c=n.OpCode.Code;
  if(c==Code.Call||c==Code.Callvirt||c==Code.Newobj) return ((MethodReference)n.Operand).DeclaringType.Name+"::"+((MethodReference)n.Operand).Name;
  if(c==Code.Stfld||c==Code.Stsfld) return "field:"+((FieldReference)n.Operand).Name;
  if(c==Code.Ret) return "ret"; if(c==Code.Stelem_Ref) return "array";
  if(n.OpCode.FlowControl==FlowControl.Branch||n.OpCode.FlowControl==FlowControl.Cond_Branch) return "branch"; } return "?"; }
if(mode=="enumfix"){
  var ty=mod.GetType("Apotheon.Play.ApotheonGame"); var me=ty.Methods.Single(x=>x.Name=="DrawItemInfo");
  var body=me.Body; body.SimplifyMacros(); var il=body.GetILProcessor();
  var trRef=mod.AssemblyReferences.First(a=>a.Name=="ApotheonTR");
  var subType=new TypeReference("ApotheonTR","Sub",mod,trRef);
  var mTur=new MethodReference("Tur",mod.TypeSystem.String,subType){HasThis=false};
  mTur.Parameters.Add(new ParameterDefinition(mod.TypeSystem.String));
  var sites=body.Instructions.Where(i=>i.OpCode==OpCodes.Callvirt && ((MethodReference)i.Operand).FullName=="System.String System.Object::ToString()"
      && i.Previous.OpCode==OpCodes.Box && (((TypeReference)i.Previous.Operand).FullName=="Apotheon.ArmorType"||((TypeReference)i.Previous.Operand).FullName=="Apotheon.UpgradeType")).ToList();
  if(sites.Count!=4) throw new Exception("site sayisi "+sites.Count);
  foreach(var x in sites) il.InsertAfter(x, il.Create(OpCodes.Call,mTur));
  body.OptimizeMacros(); mod.Write(outPath); Console.WriteLine("  enum cagrisi: "+sites.Count);
} else if(mode=="inject"){
  // args: inject in.exe out.exe
  var ty=mod.GetType("Apotheon.PlayVideo"); var me=ty.Methods.First(x=>x.Name=="Draw");
  var body=me.Body; body.SimplifyMacros(); var il=body.GetILProcessor(); var ins=body.Instructions;
  var endCall=ins.Single(i=>i.OpCode==OpCodes.Callvirt && ((MethodReference)i.Operand).Name=="End");
  var anchor=endCall.Previous.Previous.Previous; // ldarg.0 of End sequence
  if(anchor.OpCode!=OpCodes.Ldarg_0 && anchor.OpCode!=OpCodes.Ldarg) throw new Exception("anchor");
  MethodReference MR(string name)=>mod.GetMemberReferences().OfType<MethodReference>().First(m=>m.FullName==name);
  var drawSrc=MR("System.Void Microsoft.Xna.Framework.Graphics.SpriteBatch::Draw(Microsoft.Xna.Framework.Graphics.Texture2D,Microsoft.Xna.Framework.Rectangle,System.Nullable`1<Microsoft.Xna.Framework.Rectangle>,Microsoft.Xna.Framework.Color)");
  var drawStr=MR("System.Void Microsoft.Xna.Framework.Graphics.SpriteBatch::DrawString(Microsoft.Xna.Framework.Graphics.SpriteFont,System.String,Microsoft.Xna.Framework.Vector2,Microsoft.Xna.Framework.Color,System.Single,Microsoft.Xna.Framework.Vector2,System.Single,Microsoft.Xna.Framework.Graphics.SpriteEffects,System.Single)");
  var rectCtor=MR("System.Void Microsoft.Xna.Framework.Rectangle::.ctor(System.Int32,System.Int32,System.Int32,System.Int32)");
  var nullCtor=MR("System.Void System.Nullable`1<Microsoft.Xna.Framework.Rectangle>::.ctor(!0)");
  var colWhite=MR("Microsoft.Xna.Framework.Color Microsoft.Xna.Framework.Color::get_White()");
  var colBlack=MR("Microsoft.Xna.Framework.Color Microsoft.Xna.Framework.Color::get_Black()");
  var colMul=MR("Microsoft.Xna.Framework.Color Microsoft.Xna.Framework.Color::op_Multiply(Microsoft.Xna.Framework.Color,System.Single)");
  var colCtor=MR("System.Void Microsoft.Xna.Framework.Color::.ctor(System.Int32,System.Int32,System.Int32)");
  var measure=MR("Microsoft.Xna.Framework.Vector2 Microsoft.Xna.Framework.Graphics.SpriteFont::MeasureString(System.String)");
  var vecCtor=MR("System.Void Microsoft.Xna.Framework.Vector2::.ctor(System.Single,System.Single)");
  var vecZero=MR("Microsoft.Xna.Framework.Vector2 Microsoft.Xna.Framework.Vector2::get_Zero()");
  var totalSec=MR("System.Double System.TimeSpan::get_TotalSeconds()");
  var texW=MR("System.Int32 Microsoft.Xna.Framework.Graphics.Texture2D::get_Width()");
  var texH=MR("System.Int32 Microsoft.Xna.Framework.Graphics.Texture2D::get_Height()");
  var getSM=(MethodReference)ins.First(i=>i.OpCode==OpCodes.Call && ((MethodReference)i.Operand).Name=="get_ScreenManager").Operand;
  var getSB=(MethodReference)ins.First(i=>i.OpCode==OpCodes.Callvirt && ((MethodReference)i.Operand).Name=="get_SpriteBatch").Operand;
  var smType=mod.GetType("Apotheon.ScreenManager");
  var getFonts=smType.Methods.First(m=>m.Name=="get_Fonts");
  var fontField=mod.GetType("Apotheon.SpriteFonts").Fields.First(f=>f.Name=="CapitalisTypOasis32");
  var fVP=ty.Fields.First(f=>f.Name=="videoplayer"); var fName=ty.Fields.First(f=>f.Name=="videoname"); var fTex=ty.Fields.First(f=>f.Name=="videoTexture");
  var vpType=fVP.FieldType; var tsType=totalSec.DeclaringType;
  var getPos=new MethodReference("get_PlayPosition",tsType,vpType){HasThis=true};
  var rectType=rectCtor.DeclaringType; var vecType=vecCtor.DeclaringType;
  var fRX=new FieldReference("X",mod.TypeSystem.Int32,rectType); var fRY=new FieldReference("Y",mod.TypeSystem.Int32,rectType);
  var fRW=new FieldReference("Width",mod.TypeSystem.Int32,rectType); var fRH=new FieldReference("Height",mod.TypeSystem.Int32,rectType);
  var fVX=new FieldReference("X",mod.TypeSystem.Single,vecType); var fVY=new FieldReference("Y",mod.TypeSystem.Single,vecType);
  var trRef=new AssemblyNameReference("ApotheonTR",new Version(1,0,0,0)); mod.AssemblyReferences.Add(trRef);
  var subType=new TypeReference("ApotheonTR","Sub",mod,trRef);
  var mFrame=new MethodReference("Frame",new ArrayType(mod.TypeSystem.Single),subType){HasThis=false};
  foreach(var pt in new TypeReference[]{mod.TypeSystem.Double,mod.TypeSystem.String,mod.TypeSystem.Int32,mod.TypeSystem.Int32,mod.TypeSystem.Int32,mod.TypeSystem.Int32,mod.TypeSystem.Int32,mod.TypeSystem.Int32}) mFrame.Parameters.Add(new ParameterDefinition(pt));
  var mText=new MethodReference("Text",mod.TypeSystem.String,subType){HasThis=false};
  var exType=mod.GetMemberReferences().OfType<MethodReference>().First(m=>m.DeclaringType.FullName=="System.Exception" && m.DeclaringType.Scope.Name=="mscorlib").DeclaringType;
  var vTS=new VariableDefinition(tsType); var vArr=new VariableDefinition(new ArrayType(mod.TypeSystem.Single));
  var vText=new VariableDefinition(mod.TypeSystem.String); var vFont=new VariableDefinition(fontField.FieldType);
  var vM=new VariableDefinition(vecType); var vPX=new VariableDefinition(mod.TypeSystem.Single); var vPY=new VariableDefinition(mod.TypeSystem.Single);
  foreach(var v in new[]{vTS,vArr,vText,vFont,vM,vPX,vPY}) body.Variables.Add(v);
  var L=new List<Instruction>();
  void E(Instruction i)=>L.Add(i);
  void SB(){ E(il.Create(OpCodes.Ldarg_0)); E(il.Create(OpCodes.Call,getSM)); E(il.Create(OpCodes.Callvirt,getSB)); }
  void A(int k,bool toInt){ E(il.Create(OpCodes.Ldloc,vArr)); E(il.Create(OpCodes.Ldc_I4,k)); E(il.Create(OpCodes.Ldelem_R4)); if(toInt) E(il.Create(OpCodes.Conv_I4)); }
  var tryStart=il.Create(OpCodes.Ldarg_0);
  var leaveOut=il.Create(OpCodes.Leave,anchor);
  E(tryStart); E(il.Create(OpCodes.Ldfld,fVP)); E(il.Create(OpCodes.Callvirt,getPos)); E(il.Create(OpCodes.Stloc,vTS));
  E(il.Create(OpCodes.Ldloca,vTS)); E(il.Create(OpCodes.Call,totalSec));
  E(il.Create(OpCodes.Ldarg_0)); E(il.Create(OpCodes.Ldfld,fName));
  var rectVar=body.Variables[0];
  foreach(var f in new[]{fRX,fRY,fRW,fRH}){ E(il.Create(OpCodes.Ldloca,rectVar)); E(il.Create(OpCodes.Ldfld,f)); }
  E(il.Create(OpCodes.Ldarg_0)); E(il.Create(OpCodes.Ldfld,fTex)); E(il.Create(OpCodes.Callvirt,texW));
  E(il.Create(OpCodes.Ldarg_0)); E(il.Create(OpCodes.Ldfld,fTex)); E(il.Create(OpCodes.Callvirt,texH));
  E(il.Create(OpCodes.Call,mFrame)); E(il.Create(OpCodes.Stloc,vArr));
  E(il.Create(OpCodes.Ldloc,vArr)); E(il.Create(OpCodes.Brfalse,leaveOut));
  E(il.Create(OpCodes.Call,mText)); E(il.Create(OpCodes.Stloc,vText));
  // serit: Draw(videoTexture, dst, src?, White*cover)
  SB(); E(il.Create(OpCodes.Ldarg_0)); E(il.Create(OpCodes.Ldfld,fTex));
  A(0,true);A(1,true);A(2,true);A(3,true); E(il.Create(OpCodes.Newobj,rectCtor));
  A(4,true);A(5,true);A(6,true);A(7,true); E(il.Create(OpCodes.Newobj,rectCtor)); E(il.Create(OpCodes.Newobj,nullCtor));
  E(il.Create(OpCodes.Call,colWhite)); A(8,false); E(il.Create(OpCodes.Call,colMul));
  E(il.Create(OpCodes.Callvirt,drawSrc));
  // yazi
  E(il.Create(OpCodes.Ldloc,vText)); E(il.Create(OpCodes.Call,MR("System.Boolean System.String::IsNullOrEmpty(System.String)"))); E(il.Create(OpCodes.Brtrue,leaveOut));
  E(il.Create(OpCodes.Ldarg_0)); E(il.Create(OpCodes.Call,getSM)); E(il.Create(OpCodes.Callvirt,getFonts)); E(il.Create(OpCodes.Ldfld,fontField)); E(il.Create(OpCodes.Stloc,vFont));
  E(il.Create(OpCodes.Ldloc,vFont)); E(il.Create(OpCodes.Ldloc,vText)); E(il.Create(OpCodes.Callvirt,measure)); E(il.Create(OpCodes.Stloc,vM));
  // px = cx - m.X*scale/2 ; py = cy - m.Y*scale/2
  A(11,false); E(il.Create(OpCodes.Ldloca,vM)); E(il.Create(OpCodes.Ldfld,fVX)); A(10,false); E(il.Create(OpCodes.Mul)); E(il.Create(OpCodes.Ldc_R4,2f)); E(il.Create(OpCodes.Div)); E(il.Create(OpCodes.Sub)); E(il.Create(OpCodes.Stloc,vPX));
  A(12,false); E(il.Create(OpCodes.Ldloca,vM)); E(il.Create(OpCodes.Ldfld,fVY)); A(10,false); E(il.Create(OpCodes.Mul)); E(il.Create(OpCodes.Ldc_R4,2f)); E(il.Create(OpCodes.Div)); E(il.Create(OpCodes.Sub)); E(il.Create(OpCodes.Stloc,vPY));
  void DS(bool shadow){
    SB(); E(il.Create(OpCodes.Ldloc,vFont)); E(il.Create(OpCodes.Ldloc,vText));
    E(il.Create(OpCodes.Ldloc,vPX)); if(shadow){A(13,false);E(il.Create(OpCodes.Add));}
    E(il.Create(OpCodes.Ldloc,vPY)); if(shadow){A(13,false);E(il.Create(OpCodes.Add));}
    E(il.Create(OpCodes.Newobj,vecCtor));
    if(shadow){ E(il.Create(OpCodes.Call,colBlack)); A(9,false); E(il.Create(OpCodes.Ldc_R4,0.7f)); E(il.Create(OpCodes.Mul)); }
    else { E(il.Create(OpCodes.Ldc_I4,236)); E(il.Create(OpCodes.Ldc_I4,223)); E(il.Create(OpCodes.Ldc_I4,175)); E(il.Create(OpCodes.Newobj,colCtor)); A(9,false); }
    E(il.Create(OpCodes.Call,colMul));
    E(il.Create(OpCodes.Ldc_R4,0f)); E(il.Create(OpCodes.Call,vecZero)); A(10,false); E(il.Create(OpCodes.Ldc_I4_0)); E(il.Create(OpCodes.Ldc_R4,0f));
    E(il.Create(OpCodes.Callvirt,drawStr));
  }
  DS(true); DS(false);
  E(leaveOut);
  var hStart=il.Create(OpCodes.Pop); var hLeave=il.Create(OpCodes.Leave,anchor);
  E(hStart); E(hLeave);
  foreach(var i in L) il.InsertBefore(anchor,i);
  body.ExceptionHandlers.Add(new ExceptionHandler(ExceptionHandlerType.Catch){TryStart=tryStart,TryEnd=hStart,HandlerStart=hStart,HandlerEnd=anchor,CatchType=exType});
  body.InitLocals=true; body.OptimizeMacros(); body.MaxStackSize=Math.Max(body.MaxStackSize,16);
  mod.Write(outPath); Console.WriteLine("  altyazi komutu: "+L.Count);
} else if(mode=="patch"){
  var key=new Dictionary<string,string[]>();
  foreach(var line in File.ReadAllLines(mapPath,System.Text.Encoding.UTF8)){ if(line.Length==0) continue;
    var p=line.Split('\t'); key[p[0]+"@"+p[1]]=new[]{U(p[2]),U(p[3])}; }
  int n=0;
  foreach(var t in mod.GetTypes()) foreach(var m in t.Methods){ if(!m.HasBody) continue;
    foreach(var i in m.Body.Instructions) if(i.OpCode.Code==Code.Ldstr){
      var k=m.FullName+"@"+i.Offset; string[] v;
      if(key.TryGetValue(k,out v)){ if((string)i.Operand!=v[0]) throw new Exception("uyusmazlik "+k); i.Operand=v[1]; n++; } } }
  if(n!=key.Count) throw new Exception("eslesen "+n+" / "+key.Count);
  mod.Write(outPath); Console.WriteLine("  metinler: "+n);
}

  mod.Dispose();
}

class Job{ public string Rel,Patch,Src,Dst,From; public bool IsExe,Done; }
