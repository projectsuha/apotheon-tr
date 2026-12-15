using Mono.Cecil; using Mono.Cecil.Cil; using Mono.Cecil.Rocks; using System.Text.Json;
var mode=args[0]; var exe=args[1];
var res=new DefaultAssemblyResolver(); res.AddSearchDirectory(Path.GetDirectoryName(Path.GetFullPath(exe)));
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
  body.OptimizeMacros(); mod.Write(args[2]); Console.WriteLine("enum cagrisi eklendi: "+sites.Count);
} else if(mode=="refs"){
  foreach(var a in mod.AssemblyReferences) Console.WriteLine(a.FullName);
} else if(mode=="subtest"){
  var asm=System.Reflection.Assembly.LoadFrom(args[2]); var ty=asm.GetType("ApotheonTR.Sub")!;
  var fr=ty.GetMethod("Frame")!; var tx=ty.GetMethod("Text")!;
  foreach(var t in new double[]{0.5,0.95,1.3,2.5,4.45,4.7,7,25.25,30,44,50}){
    var r=(float[]?)fr.Invoke(null,new object[]{t,"opening_720p",0,0,1920,1080,1280,720});
    Console.WriteLine(t+": "+(r==null?"null":string.Join(",",r.Select(v=>v.ToString("0.##")))+" | "+tx.Invoke(null,null)));
  }
  Console.WriteLine("credits: "+(fr.Invoke(null,new object[]{2.5,"credits_720p",0,0,1920,1080,1280,720})==null));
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
  mod.Write(args[2]); Console.WriteLine("enjekte edildi: "+L.Count+" komut");
} else if(mode=="il"){
  var ty=mod.GetType(args[2]); var me=ty.Methods.First(x=>x.Name==args[3]);
  Console.WriteLine("locals: "+string.Join(", ",me.Body.Variables.Select(v=>v.Index+":"+v.VariableType)));
  foreach(var i in me.Body.Instructions) Console.WriteLine(i);
  foreach(var f in ty.Fields) Console.WriteLine("field "+f.FullName);
} else if(mode=="members"){
  foreach(var mr in mod.GetMemberReferences()) { var n=mr.FullName; if(n.Contains("SpriteBatch::Draw")||n.Contains("Color::")||n.Contains("MeasureString")||n.Contains("Nullable`1<Microsoft.Xna.Framework.Rectangle>")||n.Contains("Rectangle::.ctor")||n.Contains("Vector2::.ctor")||n.Contains("get_PlayPosition")||n.Contains("TimeSpan::get_TotalSeconds")||n.Contains("get_Zero")||n.Contains("Texture2D::get_")) Console.WriteLine(n); }
} else if(mode=="dump"){
  var rows=new List<object>();
  foreach(var t in mod.GetTypes()) foreach(var m in t.Methods){ if(!m.HasBody) continue;
    foreach(var i in m.Body.Instructions) if(i.OpCode.Code==Code.Ldstr)
      rows.Add(new{m=m.FullName,c=Consumer(i),s=(string)i.Operand,o=i.Offset}); }
  File.WriteAllText(args[2],JsonSerializer.Serialize(rows,new JsonSerializerOptions{WriteIndented=false}));
  Console.WriteLine(rows.Count);
} else if(mode=="patch"){
  // args: patch in.exe out.exe map.json ; map: list of {m,o,s,tr}
  var map=JsonSerializer.Deserialize<List<Dictionary<string,JsonElement>>>(File.ReadAllText(args[3]))!;
  var key=map.ToDictionary(e=>e["m"].GetString()+"@"+e["o"].GetInt32(), e=>(e["s"].GetString(),e["tr"].GetString()));
  int n=0;
  foreach(var t in mod.GetTypes()) foreach(var m in t.Methods){ if(!m.HasBody) continue;
    foreach(var i in m.Body.Instructions) if(i.OpCode.Code==Code.Ldstr){
      var k=m.FullName+"@"+i.Offset;
      if(key.TryGetValue(k,out var v)){ if((string)i.Operand!=v.Item1) throw new Exception("uyusmazlik "+k); i.Operand=v.Item2; n++; } } }
  if(n!=key.Count) throw new Exception($"eslesen {n} / {key.Count}");
  mod.Write(args[2]); Console.WriteLine("degisen "+n);
}
