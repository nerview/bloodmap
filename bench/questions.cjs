// Makes a question set from JavaScript/TypeScript comments. Usage: node questions.cjs FOLDER COPY OUT.json
// The first sentence of a function's doc comment becomes the question; every comment is then blanked in COPY.
const ts=require(process.env.TYPESCRIPT||"typescript"),fs=require('fs'),path=require('path');
const [,,root,copy,out]=process.argv,qs=[];
(function walk(d){for(const e of fs.readdirSync(path.join(root,d),{withFileTypes:true})){const r=d?d+'/'+e.name:e.name;
  if(e.isDirectory()){if(!['node_modules','graphify-out','bloodmap-out','.git'].includes(e.name))walk(r);continue}
  if(!/\.([mc]?js|[mc]?ts|jsx|tsx)$/.test(e.name)||/\.d\.[mc]?ts$/.test(e.name))continue;
  const src=fs.readFileSync(path.join(root,r),'utf8'),sf=ts.createSourceFile(r,src,99,true),cut=[];
  (function v(n){for(const c of [...(ts.getLeadingCommentRanges(src,n.pos)||[]),...(ts.getTrailingCommentRanges(src,n.end)||[])])cut.push([c.pos,c.end]);
    const isFn=ts.isFunctionLike(n)&&n.body||ts.isClassLike(n),holder=isFn&&!n.name&&n.parent&&(ts.isVariableDeclaration(n.parent)||ts.isPropertyAssignment(n.parent)||ts.isBinaryExpression(n.parent))?n.parent:n;
    const nm=n.name||(holder!==n&&(holder.name||holder.left));
    if(isFn&&nm){let h=n;for(let i=0;h&&i<4&&!(h.jsDoc&&h.jsDoc.length);i++)h=ts.isBlock(h)||ts.isClassLike(h.parent||h)?null:h.parent;
      const doc=h&&h.jsDoc&&h.jsDoc.length?ts.getTextOfJSDocComment(h.jsDoc[h.jsDoc.length-1].comment):'';
      if(doc)qs.push({q:doc,name:nm.getText(sf).split('.').pop(),file:r,line:sf.getLineAndCharacterOfPosition(nm.getStart(sf)).line+1})}
    ts.forEachChild(n,v)})(sf);
  let t=src;for(const [a,b] of cut)t=t.slice(0,a)+t.slice(a,b).replace(/[^\r\n]/g,' ')+t.slice(b);
  fs.mkdirSync(path.dirname(path.join(copy,r)),{recursive:true});fs.writeFileSync(path.join(copy,r),t)}})('');
fs.writeFileSync(out,JSON.stringify(qs));
