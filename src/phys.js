const PHYS=(()=>{
let KD=14;
const g=9.81,RAD=Math.PI/180,H0=8,EMAX=26,ETA_C=.8,AR=7,CLA=2*Math.PI/(1+2/AR)*RAD; // per degree
const DENS=[{n:'Sea level',rho:1.225},{n:'1500 m',rho:1.058},{n:'3000 m',rho:.909}];
const MISSIONS={
 dist:{n:'Maximum distance',d:'Whoever flies furthest wins.',u:'m'},
 time:{n:'Maximum flight time',d:'Whoever stays airborne longest wins.',u:'s'},
 spot:{n:'Spot landing',d:'Land as close as you can to the target at 40 m.',u:'m',target:40}
};
// NACA 4-digit: m = max camber (fraction), p = position of max camber (fraction), t = thickness (fraction)
function shape(m,p,t,N=60){
 const up=[],lo=[],cam=[];
 for(let i=0;i<=N;i++){
  const b=i/N*Math.PI,x=(1-Math.cos(b))/2;
  const yt=5*t*(.2969*Math.sqrt(x)-.126*x-.3516*x*x+.2843*x**3-.1036*x**4);
  let yc=0,dy=0;
  if(m>0){if(x<p){yc=m/(p*p)*(2*p*x-x*x);dy=2*m/(p*p)*(p-x);}else{yc=m/((1-p)**2)*((1-2*p)+2*p*x-x*x);dy=2*m/((1-p)**2)*(p-x);}}
  const th=Math.atan(dy);
  up.push([x-yt*Math.sin(th),yc+yt*Math.cos(th)]);lo.push([x+yt*Math.sin(th),yc-yt*Math.cos(th)]);cam.push([x,yc]);
 }
 return {up,lo,cam};
}
function derive(D,env){
 const m=D.camber/100,p=D.campos/100,t=D.thick/100,S=D.area,b=Math.sqrt(S*AR),c=S/b;
 const a0L=-D.camber*(.75+.8*p);                         // zero-lift AoA (deg)
 let acrit=t<.15?8+(t-.04)/.11*7:15-(t-.15)/.09*2.5;      // thin wings stall early
 acrit+=D.camber*.25;
 const clmax=CLA*(acrit-a0L);
 const CLd=Math.max(.1,m*11);                             // camber "design" lift coefficient
 const cdp=.0105*(1+2*t+60*t**4)+.012*(m*10)**2*.05;     // profile drag grows with thickness
 const k=1/(Math.PI*.8*AR);
 const mass=.09+S*(.55+2.2*t*.2)+.03;                     // fuselage + wing structure
 const W=mass*g,rho=env.rho;
 const cl=aoa=>{const a=aoa-a0L;if(aoa<=acrit)return CLA*a;const o=aoa-acrit;return clmax*(1-.45*Math.min(1,o/4));};
 const cd=aoa=>{const L=cl(aoa);let d=cdp+.025*(L-CLd)**2+.0012*D.camber+k*L*L+.012;if(aoa>acrit)d+=.05+.02*(aoa-acrit);return d;};
 const CL=cl(D.aoa),CD=cd(D.aoa),LD=CL/CD,stalled=D.aoa>acrit;
 const Vg=CL>.02?Math.sqrt(2*W/(rho*S*CL)):null;
 const E=EMAX*(D.pull/100)**2,V0=Math.sqrt(2*ETA_C*E/mass);
 const strength=(1.5+t*100*.55)*(.2/S)**.3;                 // how much force (×W) the wing can take
 // best LD scan
 let best={LD:0,aoa:0};for(let a=-4;a<=20;a+=.25){const v=cl(a)/cd(a);if(v>best.LD)best={LD:v,aoa:a};}
 const cp=CL>.05?.25+(.025*D.camber)/CL*.6:null;           // centre of pressure moves aft as CL falls (cambered)
 return {m,p,t,S,b,c,a0L,acrit,clmax,CLd,cdp,k,mass,W,rho,cl,cd,CL,CD,LD,stalled,Vg,E,V0,strength,best,cp,
  phi:D.angle*RAD,aoa:D.aoa,naca:`${Math.round(D.camber)}${Math.round(D.campos/10)}${String(Math.round(D.thick)).padStart(2,'0')}`,
  nLaunch:.5*rho*V0*V0*S*Math.max(CL,0)/W};
}
function rng(seed){let s=seed>>>0||1;return()=>((s=Math.imul(s^(s>>>15),2246822507)^Math.imul(s^(s>>>13),3266489909),(s^=s>>>16)>>>0)/4294967296);}
function simulate(P,env,opt={}){
 const dt=1/500,R=rng(opt.seed||7),ph=[0,1,2,3].map(()=>R()*6.283);
 const V0=P.V0*Math.sqrt(opt.bonus?1.1:1);
 let t=0,x=0,y=H0,vx=V0*Math.cos(P.phi),vy=V0*Math.sin(P.phi),next=0,broken=false,turn=0,gPrev=null;
 const S=[],ev={maxAlt:y,apexX:0,maxV:V0,maxF:0,brk:null,stallT:0,loop:false,Edrag:0};
 let gd=0,aEff=P.aoa;
 while(t<120){
  let wx=-env.wind,wy=0;
  if(env.turb){wx+=.8*Math.sin(1.1*t+ph[0])+.4*Math.sin(3.7*t+ph[2]);wy+=.5*Math.sin(2.3*t+ph[1])+.3*Math.sin(5.1*t+ph[3]);}
  if(env.thermal){const d=(x-55)/12;wy+=1.6*Math.exp(-d*d);}
  const ax=vx-wx,ay=vy-wy,V=Math.max(Math.hypot(ax,ay),.01),gam=Math.atan2(ay,ax),Q=.5*P.rho*V*V;
  aEff=P.aoa-Math.max(-8,Math.min(8,gd*KD));   // tailplane damping: path curving up -> AoA eased
  const CLs=P.cl(aEff),CDs=P.cd(aEff);
  let L=broken?0:Q*P.S*CLs,D=Q*P.S*(broken?.4:CDs);
  // aircraft holds its AoA, but a launch too fast makes the lift huge: wing may fail
  if(!broken&&L>P.strength*P.W){broken=true;ev.brk={t,x,y,F:L/P.W,V};}
  const Fx=-D*Math.cos(gam)-L*Math.sin(gam),Fy=-D*Math.sin(gam)+L*Math.cos(gam)-P.W;
  vx+=Fx/P.mass*dt;vy+=Fy/P.mass*dt;x+=vx*dt;y+=vy*dt;t+=dt;
  ev.Edrag+=D*V*dt;if(!broken&&L/P.W>ev.maxF)ev.maxF=L/P.W;
  if(gPrev!=null){let d=gam-gPrev;if(d>Math.PI)d-=2*Math.PI;if(d<-Math.PI)d+=2*Math.PI;turn+=d;gd=gd*.9+.1*(d/dt);if(!ev.loop&&turn>Math.PI*1.2)ev.loop={t,x,y};}
  gPrev=gam;
  if(P.stalled)ev.stallT+=dt;
  if(y>ev.maxAlt){ev.maxAlt=y;ev.apexX=x;ev.apexT=t;}
  if(t>=next){S.push([+t.toFixed(3),x,y,gam,V,L,D,broken?1:0]);next+=1/30;}
  if(y<=0)break;
 }
 S.push([t,x,0,Math.atan2(vy,vx),Math.hypot(vx,vy),0,0,broken?1:0]);
 let peaks=0,dir=0,lastMax=-1e9;
 for(let i=1;i<S.length;i++){const a=S[i-1][2],b=S[i][2];if(b<a){if(dir>0)lastMax=a;dir=-1;}else if(b>a){if(dir<0&&lastMax-a>.3)peaks++;dir=1;}}
 ev.peaks=peaks;
 const dist=Math.max(0,x),time=t;
 let outcome='ok';if(broken)outcome='break';else if(ev.loop)outcome='loop';else if(P.stalled)outcome='stall';
 return {S,ev,dist,time,outcome,V0,land:{vy,vx},KE0:.5*P.mass*V0*V0,E:P.E*(opt.bonus?1.1:1)};
}
function score(r,mission){
 if(r.outcome==='break')return 0;
 if(mission==='time')return r.time;
 if(mission==='spot')return Math.abs(r.dist-MISSIONS.spot.target);
 return r.dist;
}
return {setKD:v=>KD=v,g,RAD,H0,EMAX,ETA_C,DENS,MISSIONS,shape,derive,simulate,score};
})();
if(typeof module!=='undefined')module.exports=PHYS;
