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
FBJS = open(os.path.join(SRC, 'fb.js')).read()
CFGJS = open(os.path.join(HERE, 'firebase-config.js')).read()
assert 'PASTE' not in CFGJS
def head(game):
    """Firebase SDK, project settings and the shared connector, for one page of the platform."""
    return ('<script src="https://www.gstatic.com/firebasejs/%s/firebase-app-compat.js"></script>\n'
            '<script src="https://www.gstatic.com/firebasejs/%s/firebase-auth-compat.js"></script>\n'
            '<script src="https://www.gstatic.com/firebasejs/%s/firebase-database-compat.js"></script>\n' % (FBV, FBV, FBV)
            + '<script>\n' + CFGJS + '</script>\n'
            + '<script>window.BUILD_ID="@@BUILD@@";window.GAME="%s";</script>\n' % game
            + '<script>\n' + FBJS + '</script>\n')
SHIM = head('catapult')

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
 ('<span id="viewTabs" class="hidden"', '<a class="hidden" id="courseBtn" href="./" style="color:#fff;font-weight:600;border:1px solid rgba(255,255,255,.25);background:rgba(255,255,255,.12);border-radius:8px;padding:5px 10px;text-decoration:none;font-size:14px">Course</a>\n <span id="viewTabs" class="hidden"'),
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
else if(!FB.room)location.replace('./');
else if(FB.configured)FB.start().then(r=>{if(r&&r.missing){ST.roomMissing=true;try{$('#nameDlg').close();}catch(e){}showLanding(`Room ${FB.room} was not found. Check the code.`);}}).catch(()=>showLanding('Could not reach Firebase. Check the Wi‑Fi, or the Firebase setup if you are the instructor.'));
$('#courseBtn').href=FB.pageUrl('home');FB.start().then(()=>{if(FB.isOwner())$('#courseBtn').classList.remove('hidden');}).catch(()=>{});
window.CATAPULT={ST,myPhase};
''' + tail)

import hashlib
def finish(page, name):
    bid = hashlib.sha1(page.encode()).hexdigest()[:10]
    page = page.replace('@@BUILD@@', bid)
    open(os.path.join(HERE, 'public', name), 'w').write(page)
    print('built', name, len(page))
os.makedirs(os.path.join(HERE, 'public'), exist_ok=True)
finish(s, 'catapult.html')
for src, game, name in [('home.html', 'home', 'index.html'), ('lift.html', 'lift', 'lift.html'), ('downwash.html', 'downwash', 'downwash.html'), ('design.html', 'design', 'design.html')]:
    t = open(os.path.join(SRC, src)).read()
    assert '<!--FB-->' in t
    finish(t.replace('<!--FB-->', head(game)), name)
