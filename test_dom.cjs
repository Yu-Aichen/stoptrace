const {test}=require('node:test'), assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
const source=fs.readFileSync(__dirname+'/StopTrace.html','utf8').match(/<script>([\s\S]*)<\/script>/)[1];
function setup(){
  const tag=()=>({value:'0',textContent:'',hidden:true,list:[],handlers:{},appendChild(c){this.list.push(c)},replaceChildren(...c){this.list=c},addEventListener(n,f){this.handlers[n]=f}});
  const dom={}, document={getElementById(id){return dom[id]??=tag()},createElement:tag};
  vm.runInNewContext(source,{document});
  return dom;
}
['Low-voltage pattern','Stale encoder pattern','Evidence incomplete','Conflicting signals','No repeated pattern','No stop recorded'].forEach((label,i)=>test(label,()=>{
  const d=setup();d.scenario.value=String(i);d.scenario.handlers.change();assert.equal(d.status.textContent,label);
  if(i===2){assert.equal(d.evidence.list.some(x=>x.textContent.includes('601 ms')),false);assert.match(d.excluded.textContent,/^1 row/)}
}));
for(const [label,src] of [['invalid JSON','{!'],['invalid schema','{"t":1,"kind":"stop","value":2}'],['timestamp order','{"t":2,"kind":"stop","value":1}\n{"t":1,"kind":"stop","value":1}']]){
 test(label+' is visibly stale until recovery',()=>{
  const d=setup(), good=d.trace.value, before=d.evidence.list;
  d.trace.value=src;d.trace.handlers.input();assert.equal(d.pending.hidden,false);
  d.run.handlers.click();assert.match(d.notice.textContent,new RegExp(label));assert.equal(d.evidence.list,before);assert.equal(d.pending.hidden,false);
  d.trace.value=good;d.trace.handlers.input();d.run.handlers.click();assert.equal(d.notice.textContent,'');assert.equal(d.pending.hidden,true);
 });
}
