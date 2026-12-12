const vscode=require('vscode');
const fs=require('fs');
const path=require('path');
const crypto=require('crypto');
const {execFile}=require('child_process');
let panel,timer;
function activate(context){
 const root=vscode.workspace.workspaceFolders?.[0]?.uri.fsPath;
 if(!root||!fs.existsSync(path.join(root,'tools','trainer.bashrc')))return;
 const script=path.join(root,'tools','panel.py'),rc=path.join(root,'tools','trainer.bashrc'),practice=path.join(root,'cviceni');
 const name='Bioinformatika · Bash';
 let terminal,activeSession='main',browse=null,busy=false,epoch=0,lastSent='';
 function showTerminal(){
   terminal=vscode.window.terminals.find(t=>t.name===name)||vscode.window.createTerminal({name,cwd:fs.existsSync(practice)?practice:root,shellPath:'/bin/bash',shellArgs:['--rcfile',rc,'-i'],env:{BIO_EXPLORER_SESSION:'main'}});
   terminal.show(false);selectTerminal(terminal);
 }
 async function selectTerminal(t){
   if(!t)return;
   const token=++epoch;
   let id;
   try{id=await t.processId}catch{}
   if(token!==epoch)return;
   activeSession=t===terminal||t.name===name?'main':id?'shell-'+id:'main';
   browse=null;lastSent='';push();
 }
 function run(args,cb){
   execFile('python3',[script,...args],{cwd:root,timeout:6000,maxBuffer:16*1024*1024},(err,out)=>{if(err){cb(err);return}try{cb(null,JSON.parse(out))}catch(e){cb(e)}});
 }
 function push(){
   if(!panel||!panel.visible||busy)return;
   const target=panel,token=epoch;
   busy=true;
   run(['state',activeSession,...(browse?[browse]:[])],(err,data)=>{
     busy=false;
     if(!panel||panel!==target||token!==epoch)return;
     if(err){target.webview.postMessage({type:'offline'});return}
     const sig=JSON.stringify(data);
     if(sig!==lastSent){lastSent=sig;target.webview.postMessage({type:'state',data})}
   });
 }
 function wire(p){
   if(panel&&panel!==p){p.dispose();return}
   panel=p;p.webview.options={enableScripts:true,localResourceRoots:[]};
   const nonce=crypto.randomBytes(18).toString('base64');
   let html=fs.readFileSync(path.join(root,'tools','panel.html'),'utf8');
   html=html.replace('<head>','<head><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; script-src \'nonce-'+nonce+'\';">').replace('<script>','<script nonce="'+nonce+'">');
   p.webview.html=html;lastSent='';
   const receiver=p.webview.onDidReceiveMessage(m=>{
     if(m?.type==='ready'){lastSent='';push()}
     else if(m?.type==='browse'&&typeof m.path==='string'&&path.isAbsolute(m.path)){browse=m.path;epoch++;lastSent='';push()}
     else if(m?.type==='follow'){browse=null;epoch++;lastSent='';push()}
     else if(m?.type==='preview'&&typeof m.path==='string'&&path.isAbsolute(m.path)){
       run(['preview',m.path],(err,data)=>{if(panel===p)p.webview.postMessage({type:'preview',data:err?{path:m.path,available:false,text:''}:data,request:m.request})})
     }else if(m?.type==='terminal')showTerminal();
   });
   const visibility=p.onDidChangeViewState(()=>{if(p.visible){lastSent='';push()}});
   p.onDidDispose(()=>{receiver.dispose();visibility.dispose();if(panel===p){panel=undefined;clearInterval(timer)}});
   clearInterval(timer);timer=setInterval(push,450);push();
 }
 function open(){
   if(panel)panel.reveal(vscode.ViewColumn.One,true);
   else wire(vscode.window.createWebviewPanel('bioExplorer','Průzkumník',vscode.ViewColumn.One,{enableScripts:true,retainContextWhenHidden:true,localResourceRoots:[]}));
   showTerminal();
 }
 context.subscriptions.push(
   vscode.commands.registerCommand('bioExplorer.open',open),
   vscode.window.registerWebviewPanelSerializer('bioExplorer',{async deserializeWebviewPanel(p){wire(p);showTerminal()}}),
   vscode.window.onDidChangeActiveTerminal(t=>selectTerminal(t)),
   vscode.window.onDidCloseTerminal(t=>{if(t===terminal)terminal=undefined}),
   {dispose(){clearInterval(timer)}}
 );
 // Give restored editors a chance to deserialize before creating a new one.
 setTimeout(()=>{if(!panel)open()},350);
}
exports.activate=activate;
exports.deactivate=()=>clearInterval(timer);
