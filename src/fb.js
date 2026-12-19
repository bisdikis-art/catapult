/* Firebase connector shared by every page of the platform.
   window.GAME names the page: 'home', 'catapult' (Day 1), 'lift' (Day 2), 'downwash' (Day 3) ...
   Each game keeps its data under rooms/{CODE}/games/{GAME}/ (Day 1 keeps its original paths).
   It presents the same small db/user API the games were written against (window.claude.use). */
window.FB=(()=>{
 const cfg=window.FIREBASE_CONFIG||{},qs=new URLSearchParams(location.search);
 const GAME=window.GAME||'catapult';
 const PAGES={home:'./',catapult:'catapult.html',lift:'lift.html',downwash:'downwash.html',design:'design.html'};
 const clean=v=>String(v||'').toUpperCase().replace(/[^A-Z0-9-]/g,'').slice(0,12);
 const room=clean(qs.get('room'));
 const configured=!!(window.firebase&&cfg.apiKey&&!/PASTE/.test(cfg.apiKey+cfg.databaseURL));
 let uid=null,owner=false;
 const hosts=()=>{try{return JSON.parse(localStorage.getItem('cat.hosts')||'{}')}catch(e){return {}}};
 const saveHost=(code,pin)=>{try{const h=hosts();h[code]=pin;localStorage.setItem('cat.hosts',JSON.stringify(h))}catch(e){}};
 if(configured){firebase.initializeApp(cfg);
  if(cfg.emulator){firebase.auth().useEmulator(cfg.emulator.auth);firebase.database().useEmulator(cfg.emulator.host,cfg.emulator.dbPort);}}
 const R=p=>firebase.database().ref(p);
 async function signIn(){if(uid)return uid;const c=await firebase.auth().signInAnonymously();uid=c.user.uid;return uid;}
 async function claim(code,pin){await R(`rooms/${code}/claims/${uid}`).set(String(pin));saveHost(code,String(pin));return true;}
 function newCode(){const L='ABCDEFGHJKLMNPQRSTUVWXYZ',w=L[Math.random()*24|0]+L[Math.random()*24|0]+L[Math.random()*24|0];return w+'-'+String(100+Math.random()*900|0);}
 async function createRoom(pin){
  await signIn();
  for(let i=0;i<6;i++){const code=newCode();
   try{await R(`rooms/${code}/secret/pin`).set(String(pin));}catch(e){continue;}
   await claim(code,pin);
   await R(`rooms/${code}/session/live`).set({phase:'lobby',round:1,practiceEnd:0,practiceMin:5,mission:'dist',wind:0,dens:0,turb:false,thermal:false,created:Date.now()});
   return code;}
  throw new Error('Could not create a room');
 }
 const docSnap=(id,v)=>({id,exists:v!=null,data:()=>v==null?undefined:v,metadata:{fromCache:false,hasPendingWrites:false}});
 const err=e=>({code:/permission/i.test(String(e&&e.message||e))?'invalid_argument':'unavailable',message:String(e&&e.message||e)});
 const base=p=>`rooms/${room}/`+(GAME==='catapult'||GAME==='home'?'':`games/${GAME}/`)+p;
 const db={
  doc:p=>({set:d=>R(base(p)).set(JSON.parse(JSON.stringify(d))).catch(e=>{throw err(e)}),
   update:d=>R(base(p)).update(JSON.parse(JSON.stringify(d))).catch(e=>{throw err(e)}),
   get:async()=>docSnap(p.split('/').pop(),(await R(base(p)).get()).val()),
   onSnapshot:(n,e)=>{const h=s=>n(docSnap(p.split('/').pop(),s.val()));R(base(p)).on('value',h,x=>e&&e(err(x)));return()=>R(base(p)).off('value',h);}}),
  collection:p=>({onSnapshot:(n,e)=>{const h=s=>{const v=s.val()||{},docs=Object.keys(v).map(k=>docSnap(k,v[k]));n({docs,size:docs.length,empty:!docs.length,metadata:{fromCache:false,hasPendingWrites:false},docChanges:()=>[]});};
   R(base(p)).on('value',h,x=>e&&e(err(x)));return()=>R(base(p)).off('value',h);}})
 };
 const pageUrl=g=>(PAGES[g]||'./')+'?room='+encodeURIComponent(room);
 let ready=null;
 function start(){
  if(ready)return ready;
  ready=(async()=>{
   await signIn();
   const ses=await R(`rooms/${room}/session/live`).get().catch(()=>null);
   if(!ses||!ses.exists())return {missing:true};
   const pin=hosts()[room];
   if(pin){try{await claim(room,pin);owner=true;}catch(e){owner=false;}}
   /* students follow the instructor to "today's game" */
   if(GAME!=='home')R(`rooms/${room}/platform/current`).on('value',s=>{const g=s.val()||'catapult';
    if(!owner&&g!==GAME&&PAGES[g])location.replace(pageUrl(g));});
   return {ok:true};
  })();
  return ready;
 }
 if(configured&&room){
  window.claude={use:async name=>{let r;try{r=await start();}catch(e){return null;}if(!r.ok)return null;
   if(name==='db')return db;
   if(name==='user')return {id:async()=>uid,isOwner:async()=>owner,can:async()=>true,canEdit:async()=>owner};
   return null;}};
 }
 const dir=()=>location.origin+location.pathname.replace(/[^/]*$/,'');
 return {configured,room,start,createRoom,GAME,PAGES,pageUrl,
  isOwner:()=>owner,
  local:!/^https?:$/.test(location.protocol)||/^(localhost|127\.|192\.168\.|10\.)/.test(location.hostname),
  joinUrl:()=>(/^https?:$/.test(location.protocol)?dir():'https://performancecatapult.netlify.app/')+'?room='+encodeURIComponent(room),
  go:code=>{location.href='./?room='+encodeURIComponent(clean(code));},
  setCurrent:g=>R(`rooms/${room}/platform/current`).set(g),
  onCurrent:cb=>R(`rooms/${room}/platform/current`).on('value',s=>cb(s.val()||'catapult')),
  async becomeHost(pin){await signIn();await claim(room,pin);},
  clean};
})();
