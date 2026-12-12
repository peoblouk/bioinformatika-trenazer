const vscode = require('vscode');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const {execFile} = require('child_process');
let panel, timer, busy=false;
function activate(context) {
  const root=vscode.workspace.workspaceFolders?.[0]?.uri.fsPath;
  if(!root || !fs.existsSync(path.join(root,'tools','trainer.bashrc'))) return;
  const practice=path.join(root,'cviceni');
  let terminal;
  function showTerminal() {
    terminal=vscode.window.terminals.find(t=>t.name==='Bioinformatika – vizualizace') || vscode.window.createTerminal({name:'Bioinformatika – vizualizace',cwd:practice,shellPath:'/bin/bash',shellArgs:['--rcfile',path.join(root,'tools','trainer.bashrc'),'-i']});
    terminal.show(true);
  }
  function push() {
    if(!panel || busy || !panel.visible) return;
    busy=true;
    execFile('python3',['-c','import json,sys; sys.path.insert(0,"tools"); from panel import state; print(json.dumps(state(),ensure_ascii=False))'],{cwd:root,timeout:4000,maxBuffer:8*1024*1024},(err,out)=>{
      busy=false;
      if(err || !panel) return;
      try { panel.webview.postMessage({type:'state',data:JSON.parse(out)}); } catch{}
    });
  }
  function wire(p) {
    panel=p;
    p.webview.options={enableScripts:true,localResourceRoots:[]};
    const nonce=crypto.randomBytes(18).toString('base64');
    let html=fs.readFileSync(path.join(root,'tools','panel.html'),'utf8');
    html=html.replace('<head>','<head><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; script-src \'nonce-'+nonce+'\';">').replace('<script>','<script nonce="'+nonce+'">');
    p.webview.html=html;
    const receiver=p.webview.onDidReceiveMessage(m=>{if(m?.type==='ready')push()});
    const view=p.onDidChangeViewState(()=>{if(p.visible)push()});
    p.onDidDispose(()=>{receiver.dispose();view.dispose();if(panel===p){panel=undefined;clearInterval(timer)}});
    clearInterval(timer);timer=setInterval(push,700);push();
  }
  function open() {
    if(panel) panel.reveal(vscode.ViewColumn.One,true);
    else wire(vscode.window.createWebviewPanel('bioExplorer','Průzkumník souborů',vscode.ViewColumn.One,{enableScripts:true,retainContextWhenHidden:true,localResourceRoots:[]}));
    showTerminal();
  }
  context.subscriptions.push(vscode.commands.registerCommand('bioExplorer.open',open),vscode.window.registerWebviewPanelSerializer('bioExplorer',{async deserializeWebviewPanel(p){wire(p);showTerminal()}}),{dispose(){clearInterval(timer)}});
  if(fs.existsSync(practice)) open();
}
exports.activate=activate;
exports.deactivate=()=>clearInterval(timer);
