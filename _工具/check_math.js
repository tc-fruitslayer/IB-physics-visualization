// Scan every topic page's math (outside <script>) against offline KaTeX.
const fs=require('fs'), path=require('path');
const katex=require('../vendor/katex/katex.min.js');
let errs=[], n=0;
for(const f of fs.readdirSync('topics').filter(x=>x.endsWith('.html'))){
  let t=fs.readFileSync(path.join('topics',f),'utf8').replace(/<script[\s\S]*?<\/script>/g,'');
  const maths=[];
  t.replace(/\$\$([\s\S]+?)\$\$/g,(m,x)=>{maths.push([x,true]);return '';});
  t.replace(/\$([^$\n]+?)\$/g,(m,x)=>{maths.push([x,false]);return '';});
  for(const [s,disp] of maths){
    let q=s.replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&amp;/g,'&');
    n++;
    try{katex.renderToString(q,{throwOnError:true,displayMode:disp,strict:'ignore'});}
    catch(e){errs.push([f,q.slice(0,110),e.message.slice(0,80)]);}
  }
}
for(const e of errs) console.log('ERR',e[0],JSON.stringify(e[1]),'::',e[2]);
console.log('formulas',n,'errors',errs.length);
process.exit(errs.length?1:0);
