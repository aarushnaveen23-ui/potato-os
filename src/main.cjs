'use strict';
const {app,BrowserWindow,ipcMain,dialog,shell,Notification,safeStorage}=require('electron');
const path=require('node:path'),fs=require('node:fs'),crypto=require('node:crypto'),{spawn}=require('node:child_process');
const {matchCommand}=require('./commands.js');
let mainWindow,rootFolder=null,currentFolder=null;
const fileInUserData=n=>path.join(app.getPath('userData'),n);
const readJSON=(f,fallback)=>{try{return JSON.parse(fs.readFileSync(f,'utf8'));}catch{return fallback;}};
const writeJSON=(f,v)=>{fs.mkdirSync(path.dirname(f),{recursive:true});fs.writeFileSync(f,JSON.stringify(v,null,2),{mode:0o600});};
const accounts=()=>readJSON(fileInUserData('accounts.json'),[]);
const cleanUser=v=>{const s=String(v||'').trim().toLowerCase();if(!/^[a-z0-9][a-z0-9_. -]{1,23}$/.test(s))throw Error('Username must be 2–24 safe characters.');return s;};
const hash=(p,s)=>crypto.scryptSync(String(p),s,64).toString('hex');
const APPS={chrome:'chrome.exe',edge:'msedge.exe',notepad:'notepad.exe',calculator:'calc.exe',explorer:'explorer.exe',paint:'mspaint.exe',taskmgr:'taskmgr.exe'};
const SETTINGS={sound:'ms-settings:sound',display:'ms-settings:display',network:'ms-settings:network-status',bluetooth:'ms-settings:bluetooth',notifications:'ms-settings:notifications',personalization:'ms-settings:personalization',windowsupdate:'ms-settings:windowsupdate',system:'ms-settings:about'};
function inside(p){
 if(!rootFolder)throw Error('Choose a folder first.');
 const root=fs.realpathSync(rootFolder),resolved=path.resolve(p);
 const actual=fs.existsSync(resolved)?fs.realpathSync(resolved):path.join(fs.realpathSync(path.dirname(resolved)),path.basename(resolved));
 const rel=path.relative(root,actual);
 if(rel==='..'||rel.startsWith('..'+path.sep)||path.isAbsolute(rel))throw Error('That path is outside your chosen folder.');
 return resolved;
}
function listFolder(p){
 const dir=inside(p||currentFolder||rootFolder);
 if(!fs.statSync(dir).isDirectory())throw Error('Select a folder.');
 currentFolder=dir;
 const entries=fs.readdirSync(dir,{withFileTypes:true}).filter(x=>!x.isSymbolicLink()).slice(0,500).map(x=>{
  const full=path.join(dir,x.name);let size=0;try{if(x.isFile())size=fs.statSync(full).size;}catch{}
  return {name:x.name,path:full,isDirectory:x.isDirectory(),size};
 }).sort((a,b)=>Number(b.isDirectory)-Number(a.isDirectory)||a.name.localeCompare(b.name));
 return {current:dir,entries};
}
function createWindow(){
 mainWindow=new BrowserWindow({width:1360,height:860,minWidth:950,minHeight:640,title:'POTATO OS',backgroundColor:'#fff4df',show:false,webPreferences:{preload:path.join(__dirname,'preload.cjs'),contextIsolation:true,nodeIntegration:false,sandbox:true}});
 mainWindow.webContents.session.setPermissionRequestHandler((_w,permission,cb,details)=>{
  const audio=permission==='media'&&details?.mediaTypes?.includes('audio')&&!details?.mediaTypes?.includes('video');cb(Boolean(audio));
 });
 mainWindow.loadFile(path.join(__dirname,'index.html'));mainWindow.once('ready-to-show',()=>mainWindow.show());
 mainWindow.webContents.setWindowOpenHandler(({url})=>{if(url.startsWith('https://'))shell.openExternal(url);return {action:'deny'};});
}
app.whenReady().then(()=>{app.setAppUserModelId('app.potatokingdom.potatoos');createWindow();app.on('activate',()=>{if(!BrowserWindow.getAllWindows().length)createWindow();});});
app.on('window-all-closed',()=>{if(process.platform!=='darwin')app.quit();});

ipcMain.handle('auth:list',()=>accounts().map(x=>x.username));
ipcMain.handle('auth:create',(_e,d)=>{
 const username=cleanUser(d?.username),password=String(d?.password||'');if(password.length<8||password.length>128)throw Error('Password must be 8–128 characters.');
 const all=accounts();if(all.some(x=>x.username===username))throw Error('Account already exists.');
 const salt=crypto.randomBytes(16).toString('hex');all.push({username,salt,hash:hash(password,salt)});writeJSON(fileInUserData('accounts.json'),all);return {username};
});
ipcMain.handle('auth:login',(_e,d)=>{
 const username=cleanUser(d?.username),item=accounts().find(x=>x.username===username);if(!item)throw Error('Account not found.');
 const got=Buffer.from(hash(String(d?.password||''),item.salt),'hex'),want=Buffer.from(item.hash,'hex');
 if(got.length!==want.length||!crypto.timingSafeEqual(got,want))throw Error('Incorrect password.');return {username};
});
ipcMain.handle('settings:get',()=>{
 const v=readJSON(fileInUserData('settings.json'),{});return {provider:v.provider||'openrouter',model:v.model||(v.provider==='gemini'?'gemini-2.5-flash':'openai/gpt-4o-mini'),hasKey:Boolean(v.key&&safeStorage.isEncryptionAvailable())};
});
ipcMain.handle('settings:save-ai',(_e,d)=>{
 const provider=d?.provider==='gemini'?'gemini':'openrouter',model=String(d?.model||'').trim().slice(0,120),key=String(d?.apiKey||'').trim(),old=readJSON(fileInUserData('settings.json'),{});
 if(key&&!safeStorage.isEncryptionAvailable())throw Error('Secure key storage is unavailable on this PC.');
 writeJSON(fileInUserData('settings.json'),{provider,model:model||(provider==='gemini'?'gemini-2.5-flash':'openai/gpt-4o-mini'),key:key?safeStorage.encryptString(key).toString('base64'):(old.key||'')});return {saved:true};
});
ipcMain.handle('ai:chat',async(_e,d)=>{
 const cfg=readJSON(fileInUserData('settings.json'),{});if(!cfg.key||!safeStorage.isEncryptionAvailable())throw Error('Add an AI API key in Settings first.');
 const key=safeStorage.decryptString(Buffer.from(cfg.key,'base64')),provider=cfg.provider||'openrouter',model=cfg.model||'openai/gpt-4o-mini';
 const history=(Array.isArray(d?.messages)?d.messages:[]).slice(-12).map(m=>({role:m.role==='assistant'?'assistant':'user',content:String(m.content||'').slice(0,5000)}));
 const system='You are POTATO, a friendly desktop helper. Never claim to have performed PC actions. Only suggest the approved apps and fixed Windows Settings shortcuts. Never provide or run shell commands or scripts.';
 let response,data;
 if(provider==='gemini'){
  response=await fetch('https://generativelanguage.googleapis.com/v1beta/models/'+encodeURIComponent(model)+':generateContent?key='+encodeURIComponent(key),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({systemInstruction:{parts:[{text:system}]},contents:history.map(m=>({role:m.role==='assistant'?'model':'user',parts:[{text:m.content}]})),generationConfig:{maxOutputTokens:900,temperature:.65}})});
  data=await response.json();if(!response.ok)throw Error(data?.error?.message||'Gemini request failed.');return {text:data?.candidates?.[0]?.content?.parts?.map(p=>p.text||'').join('')||'No reply returned.'};
 }
 response=await fetch('https://openrouter.ai/api/v1/chat/completions',{method:'POST',headers:{Authorization:'Bearer '+key,'Content-Type':'application/json','HTTP-Referer':'https://github.com/','X-Title':'POTATO OS'},body:JSON.stringify({model,messages:[{role:'system',content:system},...history],temperature:.65,max_tokens:900})});
 data=await response.json();if(!response.ok)throw Error(data?.error?.message||'OpenRouter request failed.');return {text:data?.choices?.[0]?.message?.content||'No reply returned.'};
});
ipcMain.handle('files:choose',async()=>{
 const r=await dialog.showOpenDialog(mainWindow,{properties:['openDirectory','createDirectory']});if(r.canceled||!r.filePaths[0])return null;
 rootFolder=fs.realpathSync(r.filePaths[0]);currentFolder=rootFolder;return listFolder(rootFolder);
});
ipcMain.handle('files:list',(_e,p)=>listFolder(p));
ipcMain.handle('files:open',async(_e,p)=>{
 const file=inside(p);if(!fs.existsSync(file)||fs.lstatSync(file).isSymbolicLink())throw Error('File is unavailable.');
 const err=await shell.openPath(file);if(err)throw Error(err);return {opened:true};
});
ipcMain.handle('files:mkdir',(_e,n)=>{
 const name=String(n||'').trim();if(!/^[\p{L}\p{N} _.-]{1,60}$/u.test(name)||name==='.'||name==='..')throw Error('Use a simple folder name.');
 fs.mkdirSync(inside(path.join(currentFolder||rootFolder,name)));return {created:true};
});
ipcMain.handle('files:create-text',(_e,d)=>{
 const name=String(d?.name||'').trim();if(!/^[\p{L}\p{N} _.-]{1,60}$/u.test(name)||name==='.'||name==='..')throw Error('Use a simple file name.');
 const file=name.toLowerCase().endsWith('.txt')?name:name+'.txt';fs.writeFileSync(inside(path.join(currentFolder||rootFolder,file)),String(d?.content||'').slice(0,20000),{flag:'wx'});return {created:true};
});
ipcMain.handle('pc:launch',(_e,name)=>{
 const exe=APPS[String(name||'').toLowerCase()];if(!exe)throw Error('App is not in the approved launcher.');
 if(process.platform!=='win32')throw Error('PC app launcher currently supports Windows only.');
 return new Promise((resolve,reject)=>{const child=spawn(exe,[],{detached:true,stdio:'ignore'});child.once('error',reject);child.once('spawn',()=>{child.unref();resolve({launched:true});});});
});
ipcMain.handle('pc:settings',async(_e,p)=>{const uri=SETTINGS[String(p||'').toLowerCase()];if(!uri)throw Error('Settings shortcut is not approved.');await shell.openExternal(uri);return {opened:true};});
ipcMain.handle('pc:lock',()=>{
 if(process.platform!=='win32')throw Error('PC lock is Windows-only.');
 return new Promise((resolve,reject)=>{const child=spawn('rundll32.exe',['user32.dll,LockWorkStation'],{detached:true,stdio:'ignore',windowsHide:true});child.once('error',reject);child.once('spawn',()=>{child.unref();resolve({locked:true});});});
});
ipcMain.handle('system:notify',(_e,d)=>{if(Notification.isSupported())new Notification({title:String(d?.title||'POTATO OS').slice(0,80),body:String(d?.body||'').slice(0,240)}).show();return {shown:Notification.isSupported()};});
