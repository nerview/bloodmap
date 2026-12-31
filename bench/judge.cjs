// Independent judge: TypeScript's language service resolves each call to a function or class in the project.
// Usage: node judge.cjs FOLDER OUTPUT.json   (set TYPESCRIPT to the path of typescript.js if it is not installed)
const ts=require(process.env.TYPESCRIPT||"typescript");
const fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]).replace(/\\/g,'/');
const files=[];(function w(d){for(const e of fs.readdirSync(d,{withFileTypes:true})){if(e.isDirectory()){if(!['node_modules','graphify-out','bloodmap-out','.git'].includes(e.name))w(d+'/'+e.name)}else if(/\.([mc]?js|[mc]?ts|tsx)$/.test(e.name)&&!/\.d\.[mc]?ts$/.test(e.name))files.push(d+'/'+e.name)}})(root);
const opts={allowJs:true,jsx:1,checkJs:false,noEmit:true,target:99,module:ts.ModuleKind.CommonJS,moduleResolution:2,maxNodeModuleJsDepth:0,types:[]};
const host={getScriptFileNames:()=>files,getScriptVersion:()=>'1',getScriptSnapshot:f=>fs.existsSync(f)?ts.ScriptSnapshot.fromString(fs.readFileSync(f,'utf8')):undefined,getCurrentDirectory:()=>root,getCompilationSettings:()=>opts,getDefaultLibFileName:o=>ts.getDefaultLibFilePath(o),fileExists:ts.sys.fileExists,readFile:ts.sys.readFile,readDirectory:ts.sys.readDirectory,directoryExists:ts.sys.directoryExists,getDirectories:ts.sys.getDirectories};
const ls=ts.createLanguageService(host),prog=ls.getProgram();const set=new Set(files);
const line=(sf,p)=>sf.getLineAndCharacterOfPosition(p).line+1;
const fnish=n=>{while(n&&ts.isParenthesizedExpression(n))n=n.expression;return n&&(ts.isFunctionLike(n)||ts.isClassLike(n))};
function decl(sf,pos){let n=ts.getTokenAtPosition(sf,pos);
  for(let i=0;n&&i<6;i++,n=n.parent){
    if(ts.isParameter(n))return null;
    if(ts.isClassLike(n))return n; if(ts.isConstructorDeclaration(n))return n.parent;
    if(ts.isFunctionLike(n))return n;
    if((ts.isVariableDeclaration(n)||ts.isPropertyAssignment(n)||ts.isPropertyDeclaration(n)))return fnish(n.initializer)?n:null;
    if(ts.isBinaryExpression(n)){let r=n.right;while(ts.isBinaryExpression(r))r=r.right;return fnish(r)?n:null}
  }return null}
// A function with overloads has several declarations; `same` maps each one's line to the line that is scored.
const same={},checker=prog.getTypeChecker();
const at=dn=>{const sf=dn.getSourceFile(),nm=dn.name||(ts.isBinaryExpression(dn)?dn.left:null);return line(sf,nm?nm.getStart(sf):dn.getStart(sf))};
function main(dn){const s=dn.name&&checker.getSymbolAtLocation(dn.name),sf=dn.getSourceFile();if(!s||!ts.isFunctionLike(dn))return dn;
  const all=(s.declarations||[]).filter(d=>d.getSourceFile()===sf&&ts.isFunctionLike(d)&&!ts.isAccessor(d));if(all.length<2||!all.includes(dn))return dn;
  const best=all.find(d=>d.body)||all[0];for(const d of all)same[sf.fileName.slice(root.length+1)+':'+at(d)]=at(best);return best}
const out=[];let total=0;
for(const f of files){const sf=prog.getSourceFile(f);(function v(n){
  if(ts.isCallExpression(n)||ts.isNewExpression(n)){total++;let c=n.expression;while(ts.isParenthesizedExpression(c))c=c.expression;
    const t=ts.isPropertyAccessExpression(c)?c.name:ts.isElementAccessExpression(c)?c.argumentExpression:c;
    if(t.kind!==ts.SyntaxKind.ImportKeyword){const seen=new Set();
    for(const d of ls.getDefinitionAtPosition(f,t.getStart(sf))||[]){const df=d.fileName;if(!set.has(df))continue;const dsf=prog.getSourceFile(df);let dn=decl(dsf,d.textSpan.start);if(!dn)continue;dn=main(dn);
      const nm=dn.name||(ts.isBinaryExpression(dn)?dn.left:null);const dl=line(dsf,nm?nm.getStart(dsf):dn.getStart(dsf));const k=df+dl;if(seen.has(k))continue;seen.add(k);
      out.push({file:f.slice(root.length+1),line:line(sf,n.getStart(sf)),end:line(sf,c.getEnd()),dfile:df.slice(root.length+1),dline:dl,site:n.getStart(sf)})}}}
  ts.forEachChild(n,v)})(sf)}
fs.writeFileSync(process.argv[3],JSON.stringify({files:files.map(f=>f.slice(root.length+1)),total,calls:out,same}));console.log(path.basename(root),files.length,'files',total,'call sites',out.length,'resolved in project');
