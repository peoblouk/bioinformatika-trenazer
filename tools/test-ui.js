// No external dependencies: exercise the exact embedded UI logic with a minimal DOM.
const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const html=fs.readFileSync(path.join(__dirname,'panel.html'),'utf8');
assert.match(html,/html,body\{[^}]*overflow:hidden/);
const src=html.split('<script>')[1].split('</script>')[0];
function element(){return {children:[],textContent:'',className:'',hidden:false,clientWidth:320,clientHeight:165,style:{setProperty(){}},classList:{toggle(){},add(){},remove(){}},content:{firstChild:{}},append(...a){this.children.push(...a)},replaceChildren(...a){this.children=a},setAttribute(){}}}
const els=new Map(),messages=[];
const doc={getElementById(id){if(!els.has(id))els.set(id,element());return els.get(id)},createElement(){return element()},createTextNode(text){return {textContent:text}}};
const mockWindow={addEventListener(){}};
const mockResize=class {observe(){}};
const test=src+`
const r="/workspaces/repo",c=r+"/cviceni",p=c+"/project_folder";
const file=(dir,name)=>({path:dir+"/"+name,name,type:"file",size:10,mode:"-rw-r--r--"});
const dir=(parent,name)=>({path:parent+"/"+name,name,type:"dir",size:0});
const a=file(c,"atp6.fas"),b=file(c,"cox1.fas");
const fixtureFolder=(path,entries)=>({path,entries,total:entries.length});
const empty={added:[],removed:[],moved:[],modified:[]};
const op=(id,kind,command,targets=[],outputs=[],scan=[],diff=empty,status=0)=>({id,kind,command,targets,outputs,scan,diff,status,before:c,cwd:c});
function state(cwd,operation,entries=[a,b,dir(c,"project_folder")]){
 return {version:4,session:"test",root:r,cwd,focus:cwd,operation,folders:{[r]:fixtureFolder(r,[dir(r,"cviceni"),file(r,"README.md")]),[c]:fixtureFolder(c,entries),[p]:fixtureFolder(p,[file(p,"atp6.fas"),file(p,"cox1.fas")])}};
}
applyState(state(c,op("1","ls","ls",[a.path,b.path],[],[c])));
assert.equal(S.focus,c);assert.ok($("grid").children.some(e=>e.className==="scanline"));assert.equal($("cwd").textContent,c);
applyState(state(r,op("2","cd","cd ..",[r])));
assert.equal(S.focus,r);assert.equal($("cwd").textContent,r);
applyState(state(r,op("3","ls","ls",[r+"/README.md"],[],[r])));
assert.ok($("grid").children.some(e=>e.className.includes("target")));
applyState(state(c,op("4","mkdir","mkdir project_folder",[],[p],[],{...empty,added:[p]})));
assert.ok($("grid").children.some(e=>e.className.includes("output")));
const move=op("5","mv","mv *.fas project_folder",[a.path,b.path],[p],[],{...empty,moved:[{from:a.path,to:p+"/atp6.fas"},{from:b.path,to:p+"/cox1.fas"}]});
applyState(state(c,move,[dir(c,"project_folder")]));
assert.equal(effectGroups(move).length,1);assert.equal(effectGroups(move)[0].names.length,2);
applyState(state(p,op("6","cat","cat atp6.fas",[p+"/atp6.fas"]),[dir(c,"project_folder")]));
assert.equal(S.selected,p+"/atp6.fas");assert.equal($("preview").hidden,false);
assert.ok(messages.some(m=>m.type==="preview"&&m.path===p+"/atp6.fas"));
const many=Array.from({length:80},(_,i)=>file(c,"file"+i+".txt"));
applyState(state(c,op("7","ls","ls",many.map(x=>x.path),[],[c]),many));
assert.ok($("grid").children.length<80);assert.ok(!$("next").disabled);
$("next").onclick();assert.equal(S.page,1);
assert.ok(wrapLines("ACGT".repeat(80),20).length>1);
return {passed:true,pagination:$("pagecount").textContent};
`;
const runner=new Function('document','window','ResizeObserver','requestAnimationFrame','cancelAnimationFrame','acquireVsCodeApi','assert','messages',test);
const result=runner(doc,mockWindow,mockResize,()=>0,()=>{},()=>({postMessage:m=>messages.push(m)}),assert,messages);
console.log('PASS: UI command highlights, workspace navigation, move pages, cat preview, fixed grid pagination.',result);
