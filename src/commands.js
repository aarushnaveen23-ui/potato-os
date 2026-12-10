(() => {
 const APPS={chrome:'chrome', 'google chrome':'chrome',edge:'edge','microsoft edge':'edge',notepad:'notepad',calculator:'calculator',calc:'calculator',explorer:'explorer','file explorer':'explorer',paint:'paint','task manager':'taskmgr'};
 const SETTINGS={sound:'sound',audio:'sound',display:'display',screen:'display',wifi:'network','wi-fi':'network',network:'network',bluetooth:'bluetooth',notifications:'notifications',personalization:'personalization',updates:'windowsupdate','windows update':'windowsupdate',system:'system'};
 function matchCommand(input){
  const text=String(input||'').trim().toLowerCase().replace(/[.!?]+$/g,'');
  if(/^(lock|lock my|lock the) (pc|computer|screen|windows)( please)?$/.test(text)) return {type:'lock'};
  const a=/^(?:open|launch|start|run) (.+)$/.exec(text);
  if(a&&APPS[a[1].trim()]) return {type:'launch',target:APPS[a[1].trim()]};
  const s=/^(?:open|show) (.+?) settings$/.exec(text)||/^(?:open|show) settings (.+)$/.exec(text);
  if(s&&SETTINGS[s[1].trim()]) return {type:'settings',target:SETTINGS[s[1].trim()]};
  return null;
 }
 if(typeof window!=='undefined') window.POTATO_COMMANDS={matchCommand};
 if(typeof module!=='undefined') module.exports={matchCommand};
})();
