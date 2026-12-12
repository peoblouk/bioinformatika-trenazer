// Real browser test of the actual webview HTML; mock only VS Code's message transport.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {execFileSync}=require('node:child_process');
const fs=require('node:fs');
(async()=>{
 const executable=['/usr/bin/google-chrome','/usr/bin/chromium','/usr/bin/chromium-browser'].find(p=>fs.existsSync(p));
 const browser=await chromium.launch({headless:true,...(executable?{executablePath:executable}:{}),args:['--no-sandbox']});
 const real=JSON.parse(execFileSync('python3',[path.join(__dirname,'test-explorer.py'),'--json'],{encoding:'utf8',timeout:120000,maxBuffer:32*1024*1024}));
 const sizes=[[1280,480],[1024,320],[820,300],[768,240],[390,300]];
 const r='/workspaces/bioinformatika-trenazer',c=r+'/cviceni',p=c+'/project_folder';
 const file=(dir,name)=>({path:dir+'/'+name,name,type:'file',size:100,mode:'-rw-r--r--'});
 const dir=(parent,name)=>({path:parent+'/'+name,name,type:'dir',size:0});
 const a=file(c,'atp6.fas'),b=file(c,'cox1.fas'),d=file(c,'nad1.fas');
 const empty={added:[],removed:[],moved:[],modified:[]};
 const op=(id,kind,command,targets=[],outputs=[],scan=[],diff=empty,status=0)=>({id,kind,command,targets,outputs,scan,diff,status,before:c,cwd:c});
 const folder=(path,entries)=>({path,entries,total:entries.length});
 function state(cwd,operation,entries=[a,b,d,dir(c,'project_folder')]){
  return {version:4,session:'browser-test',root:r,cwd,focus:cwd,operation,folders:{[r]:folder(r,[dir(r,'cviceni'),dir(r,'tools'),dir(r,'seed'),file(r,'README.md')]),[c]:folder(c,entries),[p]:folder(p,[file(p,'atp6.fas'),file(p,'cox1.fas'),file(p,'nad1.fas')])}};
 }
 try{
 for(const [width,height] of sizes){
  const page=await browser.newPage({viewport:{width,height}});
  const errors=[];page.on('pageerror',err=>errors.push(err.message));
  await page.addInitScript(()=>{window.bridge=[];window.acquireVsCodeApi=()=>({postMessage:m=>window.bridge.push(m)});});
  await page.goto(pathToFileURL(path.resolve(__dirname,'panel.html')).href);
  const send=async data=>{await page.evaluate(data=>window.postMessage({type:'state',data},'*'),data);await page.waitForTimeout(100);};
  const fixed=async label=>{
   const layout=await page.evaluate(()=>{const box=id=>{const e=document.getElementById(id),r=e.getBoundingClientRect();return {width:r.width,height:r.height,top:r.top,bottom:r.bottom}};return {w:document.documentElement.clientWidth,h:document.documentElement.clientHeight,sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,grid:box('grid'),footer:document.querySelector('footer').getBoundingClientRect().bottom,tiles:[...document.querySelectorAll('.tile')].map(e=>{const r=e.getBoundingClientRect();return {top:r.top,bottom:r.bottom,height:r.height,width:r.width}})}}); 
   assert.equal(layout.sw,layout.w,label+': horizontal overflow');assert.equal(layout.sh,layout.h,label+': vertical overflow');
   assert.ok(layout.grid.height>20,label+': grid collapsed '+JSON.stringify(layout));assert.ok(layout.footer<=height+1,label+': footer outside viewport');
   for(const t of layout.tiles)assert.ok(t.top>=layout.grid.top-1&&t.bottom<=layout.grid.bottom+1,label+': tile outside grid');
  };
  await send(state(c,op('1','ls','ls',[a.path,b.path,d.path],[],[c])));
  assert.equal(await page.locator('#cwd').textContent(),c);assert.ok(await page.locator('.scanline').count());await fixed('ls');
  await send(state(r,op('2','cd','cd ..',[r])));assert.equal(await page.locator('#cwd').textContent(),r);await fixed('cd');
  await send(state(r,op('3','ls','ls',[r+'/README.md'],[],[r])));assert.ok(await page.locator('.tile.target').count());
  await send(state(c,op('4','mkdir','mkdir project_folder',[],[p],[],{...empty,added:[p]})));assert.ok(await page.locator('.tile.output').count());await fixed('mkdir');
  await send(state(c,op('5','mv','mv *.fas project_folder',[a.path,b.path,d.path],[p],[],{...empty,moved:[a,b,d].map(f=>({from:f.path,to:p+'/'+f.name}))}),[dir(c,'project_folder')]));
  assert.ok((await page.locator('#effects').textContent()).includes('atp6.fas'));await fixed('mv');
  await send(state(p,op('6','cat','cat atp6.fas',[p+'/atp6.fas']),[dir(c,'project_folder')]));
  assert.ok(await page.locator('#preview').isVisible());
  const req=await page.evaluate(()=>window.bridge.filter(m=>m.type==='preview').at(-1));
  assert.ok(req);await page.evaluate(req=>window.postMessage({type:'preview',request:req.request,data:{path:req.path,text:'>sample\n'+'ACGT'.repeat(1000),available:true}},'*'),req);
  await page.waitForTimeout(100);assert.ok(await page.locator('#pnext').isEnabled());await fixed('cat');
  const many=Array.from({length:80},(_,i)=>file(c,'file'+i+'.txt'));
  await send(state(c,op('7','ls','ls',many.map(x=>x.path),[],[c]),many));
  assert.ok(await page.locator('#next').isEnabled());await page.locator('#next').click();assert.ok((await page.locator('#pagecount').textContent()).startsWith('2 / '));await fixed('80 files');
  assert.deepEqual(errors,[]);await page.screenshot({path:'browser-'+width+'x'+height+'.png'});
  for(const [i,event] of real.events.entries()){
    await send(event);
    assert.equal(await page.locator('#cwd').textContent(),event.cwd,'Real Bash cwd '+i);
    assert.ok((await page.locator('#cmd').textContent()).includes(event.operation.command),'Real Bash command '+i);
    await fixed('real Bash '+i);
    if(event.operation.kind==='mv'&&event.operation.diff.moved.length)assert.ok(await page.locator('.move-file').count(),'Move icons '+i);
    if(event.operation.kind==='ls'&&event.operation.scan.length)assert.ok(await page.locator('.scanline').count(),'Real ls scan '+i);
    if(event.operation.command==='cat atp6.fas'){
      assert.ok(await page.locator('#preview').isVisible());
      const req=await page.evaluate(()=>window.bridge.filter(m=>m.type==='preview').at(-1));
      await page.evaluate(({req,preview})=>window.postMessage({type:'preview',request:req.request,data:preview},'*'),{req,preview:real.preview});
      await page.waitForTimeout(70);assert.ok((await page.locator('#ptext').textContent()).includes('>vzorek_A_atp6'));
    }
  }
  assert.deepEqual(errors,[]);await page.close();
  console.log('PASS Chromium '+width+'×'+height);
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
