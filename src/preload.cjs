'use strict';
const {contextBridge,ipcRenderer}=require('electron');
const call=(channel,data)=>ipcRenderer.invoke(channel,data);
contextBridge.exposeInMainWorld('potato',Object.freeze({
 listUsers:()=>call('auth:list'),createAccount:d=>call('auth:create',d),login:d=>call('auth:login',d),
 getSettings:()=>call('settings:get'),saveAISettings:d=>call('settings:save-ai',d),chat:d=>call('ai:chat',d),
 chooseFolder:()=>call('files:choose'),listFiles:p=>call('files:list',p),openFile:p=>call('files:open',p),
 createFolder:n=>call('files:mkdir',n),createTextFile:d=>call('files:create-text',d),
 launchApp:n=>call('pc:launch',n),openSettings:p=>call('pc:settings',p),lockPC:()=>call('pc:lock'),
 notify:d=>call('system:notify',d)
}));
