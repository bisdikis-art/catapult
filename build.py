#!/usr/bin/env python3
"""Builds public/index.html from the artifact version (../catapult/app.html + phys.js),
swapping Claude's storage for Firebase Realtime Database with room codes."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
s = open(os.path.join(SRC, 'app.html')).read()
ph = open(os.path.join(SRC, 'phys.js')).read().replace("if(typeof module!=='undefined')module.exports=PHYS;", "").replace("let KD=14;", "let KD=3;")
s = s.replace('/*PHYS*/', ph)

FBV = '10.14.1'
SHIM = r'''<script src="https://www.gstatic.com/firebasejs/%s/firebase-app-compat.js"></script>
<script src="https://www.gstatic.com/firebasejs/%s/firebase-auth-compat.js"></script>
<script src="https://www.gstatic.com/firebasejs/%s/firebase-database-compat.js"></script>
<script src="firebase-config.js"></script>
<script>
/* Firebase connector: presents the same small db/user API the game was written against */
window.FB=(()=>{
 const cfg=window.FIREBASE_CONFIG||{},qs=new URLSearchParams(location.search);
 const clean=v=>String(v||'').toUpperCase().replace(/[^A-Z0-9-]/g,'').slice(0,12);
 const room=clean(qs.get('room'));
 const configured=!!(window.firebase&&cfg.apiKey&&!/PASTE/.test(cfg.apiKey+cfg.databaseURL));
 let app=null,uid=null,owner=false;
 const hosts=()=>{try{return JSON.parse(localStorage.getItem('cat.hosts')||'{}')}catch(e){return {}}};
 const saveHost=(code,pin)=>{try{const h=hosts();h[code]=pin;localStorage.setItem('cat.hosts',JSON.stringify(h))}catch(e){}};
 if(configured){app=firebase.initializeApp(cfg);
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
 const base=p=>`rooms/${room}/`+p;
 const db={
  doc:p=>({set:d=>R(base(p)).set(JSON.parse(JSON.stringify(d))).catch(e=>{throw err(e)}),
   get:async()=>docSnap(p.split('/').pop(),(await R(base(p)).get()).val()),
   onSnapshot:(n,e)=>{const h=s=>n(docSnap(p.split('/').pop(),s.val()));R(base(p)).on('value',h,x=>e&&e(err(x)));return()=>R(base(p)).off('value',h);}}),
  collection:p=>({onSnapshot:(n,e)=>{const h=s=>{const v=s.val()||{},docs=Object.keys(v).map(k=>docSnap(k,v[k]));n({docs,size:docs.length,empty:!docs.length,metadata:{fromCache:false,hasPendingWrites:false},docChanges:()=>[]});};
   R(base(p)).on('value',h,x=>e&&e(err(x)));return()=>R(base(p)).off('value',h);}})
 };
 let ready=null;
 function start(){
  if(ready)return ready;
  ready=(async()=>{
   await signIn();
   const ses=await R(base('session/live')).get().catch(()=>null);
   if(!ses||!ses.exists())return {missing:true};
   const pin=hosts()[room];
   if(pin){try{await claim(room,pin);owner=true;}catch(e){owner=false;}}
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
 return {configured,room,start,createRoom,
  local:!/^https?:$/.test(location.protocol)||/^(localhost|127\.|192\.168\.|10\.)/.test(location.hostname),
  joinUrl:()=>(/^https?:$/.test(location.protocol)?location.origin+location.pathname:'https://performancecatapult.netlify.app/')+'?room='+encodeURIComponent(room),
  go:code=>{location.search='?room='+encodeURIComponent(clean(code));},
  async becomeHost(pin){await signIn();await claim(room,pin);},
  clean};
})();
</script>
''' % (FBV, FBV, FBV)

LANDING = '''<div id="landing" class="hidden">
 <div class="landCard">
  <h1>Catapult</h1>
  <p class="sub">Principles of Flight · Ch. 1–3. Design an aerofoil, launch your glider, fly furthest.</p>
  <form id="joinForm"><label for="joinCode">Room code</label>
   <div class="row2"><input id="joinCode" maxlength="12" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="e.g. FLY-482"><button class="pri" type="submit">Join</button></div></form>
  <p class="note" id="landMsg" role="status"></p>
  <details id="hostBox"><summary>I’m the instructor: create a room</summary>
   <form id="hostForm"><label for="hostPin">Choose a PIN of 4–8 digits. You need it to open the control tower on another device.</label>
    <div class="row2"><input id="hostPin" inputmode="numeric" maxlength="8" autocomplete="off" placeholder="PIN"><button class="sky" type="submit">Create room</button></div></form>
  </details>
 </div>
</div>
<dialog id="pinDlg"><form method="dialog" id="pinForm">
 <h2>Instructor sign-in</h2>
 <p class="sub" style="margin:6px 0 0">Enter the PIN you chose when you created this room.</p>
 <input id="pinIn" inputmode="numeric" maxlength="8" autocomplete="off" placeholder="PIN">
 <p class="note" id="pinMsg" role="status"></p>
 <div class="actions"><button type="button" id="pinCancel">Cancel</button><button type="submit" class="sky">Open control tower</button></div>
</form></dialog>
'''
CSS = '''#landing{position:fixed;inset:0;z-index:60;background:#0d2a5c;display:grid;place-items:center;padding:20px;overflow:auto}
.landCard{background:var(--panel);color:var(--ink);border-radius:22px;padding:28px;width:min(520px,100%)}
.landCard h1{font-size:52px;color:var(--ink)}.landCard label{display:block;font-weight:600;margin:16px 0 6px}
.row2{display:flex;gap:10px}.row2 input{flex:1;font-size:22px;padding:10px 14px;border-radius:12px;border:1px solid var(--line);background:var(--bg);letter-spacing:1px;min-height:52px}
.row2 button{min-height:52px;font-size:18px}
#hostBox{margin-top:18px;border-top:1px solid var(--line);padding-top:12px}#hostBox summary{cursor:pointer;font-weight:600;color:var(--sky);min-height:44px;display:flex;align-items:center}
#roomChip b{font-size:20px}
.linkish{background:none;border:none;color:var(--sky);text-decoration:underline;padding:8px 0;min-height:44px;font-weight:600}
@media(prefers-reduced-motion:reduce)'''

rep = [
 (' <claude-people style="--claude-color:#fff"></claude-people>\n <claude-share style="--claude-color:#fff"></claude-share>\n', ''),
 ('<span class="chip" id="phaseChip">', '<span class="chip hidden" id="roomChip">Room <b id="roomTxt"></b></span>\n <span class="chip" id="phaseChip">'),
 ('@media(prefers-reduced-motion:reduce)', CSS),
 ('<div id="qrOverlay"', LANDING + '<div id="qrOverlay"'),
 ('<li>Open the iPad camera and scan the code.</li><li>Sign in to claude.ai with the email your invitation went to.</li><li>Type your name and tap “To the catapult”. The page opens full screen.</li>',
  '<li>Open the iPad camera and scan the code.</li><li>Type your name and tap “To the catapult”.</li><li>The game opens full screen. No account needed.</li>'),
 ('   <p class="note" id="qrUrl"></p>', '   <p style="font-size:22px;margin:8px 0">Room code <b id="qrCode" style="font-size:34px;letter-spacing:1px"></b></p>\n   <p class="note" id="qrUrl"></p>'),
 ('  <button type="submit" class="pri" style="width:100%">To the catapult</button>',
  '  <button type="submit" class="pri" style="width:100%">To the catapult</button>\n  <button type="button" class="linkish" id="iAmHost">I’m the instructor</button>'),
 ('<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcode-generator', SHIM + '<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcode-generator'),
 ("const JOIN_URL='https://claude.ai/artifact/Lk6owgGGJSPX3rfzEE9c92';", "const JOIN_URL=FB.joinUrl();"),
 ("function openQR(){$('#qrOverlay').classList.remove('hidden');$('#qrUrl').textContent=JOIN_URL;",
  "function openQR(){$('#qrOverlay').classList.remove('hidden');$('#qrUrl').textContent=JOIN_URL;$('#qrCode').textContent=FB.room;$('#qrUrl').style.color=FB.local?'#c0392b':'';if(FB.local)$('#qrUrl').textContent='This page was opened from a file or a local address, so the code points to '+JOIN_URL+' instead. That is the class site. Best: open the game from that address and create the room there.';"),
 ("'You are not connected to the class: sign in to claude.ai with the email your invitation went to, then open the link again. Until then you practise solo.'",
  "'Could not connect to the class. Check the Wi‑Fi and reload the page. Until then you practise solo.'"),
 (" Keep this page open: students’ results reach the class through it.", ""),
 (" if(!ST.db||!ST.me){ST.solo=true;ST.signedOut=!!C;onData();if(!ST.callsign)askName();return;}",
  " if(!ST.db||!ST.me){ST.solo=true;ST.signedOut=!!C;onData();if(FB.configured&&!FB.room||ST.roomMissing)return;if(!ST.callsign)askName();return;}"),
]
for a, b in rep:
    assert a in s, a[:80]
    s = s.replace(a, b)

# landing / room logic, inserted before boot
tail = "syncCtl(true);onData();boot();"
assert tail in s
s = s.replace(tail, r'''/* ---------- rooms (Firebase) ---------- */
function showLanding(msg){$('#landing').classList.remove('hidden');if(msg)$('#landMsg').textContent=msg;setTimeout(()=>$('#joinCode').focus(),50);}
$('#joinForm').addEventListener('submit',e=>{e.preventDefault();const c=FB.clean($('#joinCode').value);if(c.length<3){$('#landMsg').textContent='Type the room code shown on the board.';return;}FB.go(c);});
$('#hostForm').addEventListener('submit',async e=>{e.preventDefault();const pin=$('#hostPin').value.trim();
 if(!/^[0-9]{4,8}$/.test(pin)){$('#landMsg').textContent='The PIN must be 4 to 8 digits.';return;}
 $('#landMsg').textContent='Creating your room…';
 try{const code=await FB.createRoom(pin);FB.go(code);}catch(err){const m=String(err&&(err.code||'')+' '+(err.message||''));$('#landMsg').textContent=/admin-restricted|operation-not-allowed/.test(m)?'Anonymous sign-in is turned off. In the Firebase console: Authentication → Sign-in method → Add new provider → Anonymous → Enable → Save. Then reload this page.':/permission|PERMISSION/.test(m)?'The database refused the room. Publish database.rules.json in Realtime Database → Rules, then reload.':'Could not create the room. Check the Firebase setup (see README). '+m;}});
$('#iAmHost').addEventListener('click',()=>{try{$('#nameDlg').close();}catch(e){}$('#pinMsg').textContent='';$('#pinIn').value='';try{$('#pinDlg').showModal();}catch(e){$('#pinDlg').setAttribute('open','');}});
$('#pinCancel').addEventListener('click',()=>{$('#pinDlg').close();if(!ST.callsign&&!ST.owner)askName();});
$('#pinForm').addEventListener('submit',async e=>{e.preventDefault();const pin=$('#pinIn').value.trim();
 try{await FB.becomeHost(pin);location.reload();}catch(err){$('#pinMsg').textContent='That PIN is not right for this room.';}});
if(FB.room){$('#roomChip').classList.remove('hidden');$('#roomTxt').textContent=FB.room;}
if(!FB.configured){$('#joinForm').classList.add('hidden');$('#hostBox').classList.add('hidden');showLanding(!window.firebase?'The Firebase code could not load. Check the internet connection, turn off any content blocker for this site, and reload.':'This copy is not connected to Firebase yet: its project settings are missing.');}
else if(!FB.room)showLanding();
else if(FB.configured)FB.start().then(r=>{if(r&&r.missing){ST.roomMissing=true;try{$('#nameDlg').close();}catch(e){}showLanding(`Room ${FB.room} was not found. Check the code.`);}}).catch(()=>showLanding('Could not reach Firebase. Check the Wi‑Fi, or the Firebase setup if you are the instructor.'));
window.CATAPULT={ST,myPhase};
''' + tail)

cfgjs = open(os.path.join(HERE, 'firebase-config.js')).read()
assert 'PASTE' not in cfgjs
s = s.replace('<script src="firebase-config.js"></script>', '<script>\n' + cfgjs + '</script>')
import hashlib
bid = hashlib.sha1(s.encode()).hexdigest()[:10]
s = s.replace('<script>\n/* Firebase connector', '<script>window.BUILD_ID="' + bid + '";</script>\n<script>\n/* Firebase connector', 1)
assert bid in s
os.makedirs(os.path.join(HERE, 'public'), exist_ok=True)
open(os.path.join(HERE, 'public', 'index.html'), 'w').write(s)
print('built', len(s))
