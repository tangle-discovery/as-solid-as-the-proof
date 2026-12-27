// The flight as a pure function of flight time. Height, speed, distance, engines and heat are computed (analysis/flight);
// attitude, plume shape, sky and steam are illustration.
export const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,k)=>a+(b-a)*k,ss=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)},RAD=Math.PI/180
export const fmtT=t=>{const s=Math.abs(Math.floor(t)),h=Math.floor(s/3600),m=Math.floor(s/60)%60;return(t<0?'T−':'T+')+(h?h+':'+String(m).padStart(2,'0'):m)+':'+String(s%60).padStart(2,'0')}
function series(o){const t=o.t_s;let i=0;return{t1:t[t.length-1],at(k,x){const y=o[k];if(!y)return 0;if(x<=t[0])return y[0];if(x>=t[t.length-1])return y[y.length-1];if(!(t[i]<=x&&x<t[i+1])){let a=0,b=t.length-1;while(b-a>1){const m=(a+b)>>1;t[m]<=x?a=m:b=m}i=a}return y[i]+(y[i+1]-y[i])*(x-t[i])/(t[i+1]-t[i])}}}
export function flight(tr){
const S=series(tr),B=series(tr.booster),E=tr.events,ev=(k,d)=>E[k]??d
const tSep=ev('separation',154.5),tSECO=ev('seco_as_flown_ours',574),tEntry=ev('entry_published',2867),tFlip=ev('flip',3967),tEnd=S.t1,tB=B.t1,pA=1057,pB=1635
const gam=(s,t)=>Math.atan2(s.at('alt_km',t+1)-s.at('alt_km',t-1),Math.max(1e-6,s.at('downrange_km',t+1)-s.at('downrange_km',t-1)))
function th(t){if(t<8)return 0;const h=Math.PI/2;if(t<tSECO)return(h-gam(S,t))*ss(8,30,t);if(t<tEntry-200)return mix(h-gam(S,tSECO-1),h,ss(tSECO,tSECO+60,t));const a=mix(62,90,ss(tEntry+500,tFlip-160,t))*RAD,e=clamp(h-(Math.max(gam(S,t),-h)+a),0,h*1.02),c=mix(h,e,ss(tEntry-200,tEntry-40,t));return t<tFlip-2?c:mix(c,0,ss(tFlip-2,tFlip+7,t))}
// how fast the show runs at each moment: keyed on log(speed) and eased, so nothing jumps
const RATE=[[-12,1.2],[6,1.2],[24,5],[90,8],[tSep-13,3.2],[tSep-3,1.15],[tSep+11,1.3],[tSep+31,8],[tSep+155,38],[tSECO-16,20],[tSECO+10,14],[tSECO+90,150],[pA-60,60],[pA+80,55],[pB-60,70],[pB+260,230],[tEntry-260,170],[tEntry+30,34],[3250,34],[3560,42],[tFlip-90,26],[tFlip-14,3.4],[tFlip,1.7],[tEnd+4,1.5]]
const rate=t=>{for(let i=1;i<RATE.length;i++)if(t<RATE[i][0]){const[a,x]=RATE[i-1],[b,y]=RATE[i];return Math.exp(mix(Math.log(x),Math.log(y),ss(a,b,t)))}return 1.5}
const tab=[[0,-12]];for(let t=-12,s=0;t<tEnd+4;){const r=rate(t);s+=.05;t+=r*.05;tab.push([s,t])}const len=tab[tab.length-1][0]
const at=s=>{const i=clamp(Math.floor(s/.05),0,tab.length-2);return mix(tab[i][1],tab[i+1][1],clamp((s-tab[i][0])/.05))},inv=t=>{let a=0,b=tab.length-1;while(b-a>1){const m=(a+b)>>1;tab[m][1]<=t?a=m:b=m}return tab[a][0]}
// one camera path: [flight time, turn round, height angle, distance, aim up the stack]. No cuts.
const CAM=[[-12,68,3,205,-6],[2,66,-3,232,-36],[14,60,-14,250,-30],[45,52,-12,215,-18],[100,66,2,175,-14],[tSep-9,78,8,120,-8],[tSep,82,6,100,-6],[tSep+16,72,-10,118,-10],[tSep+60,56,-12,96,-2],[tSECO-60,48,14,92,0],[tSECO+60,42,22,92,0],[pA-70,72,34,82,4],[pA+90,92,44,70,8],[pB-60,78,40,74,8],[pB+240,58,18,100,0],[tEntry-160,46,-10,92,0],[tEntry+120,38,-14,78,0],[3300,30,-6,86,0],[3700,48,2,108,0],[tFlip-20,60,-2,122,0],[tFlip+6,64,4,112,-2],[tEnd+4,74,5,150,6]]
function cam(t){let i=1;while(i<CAM.length-1&&t>CAM[i][0])i++;const p=CAM[Math.max(i-2,0)],a=CAM[i-1],b=CAM[i],n=CAM[Math.min(i+1,CAM.length-1)],u=clamp((t-a[0])/(b[0]-a[0])),d=b[0]-a[0];return[1,2,3,4].map(k=>{const m0=a===p?0:(b[k]-p[k])/(b[0]-p[0])*d,m1=n===b?0:(n[k]-a[k])/(n[0]-a[0])*d,lim=3*Math.abs(b[k]-a[k]),q=x=>clamp(x,-lim,lim),A=(b[k]-a[k])*m0>0?q(m0):0,C=(b[k]-a[k])*m1>0?q(m1):0,u2=u*u,u3=u2*u;return(2*u3-3*u2+1)*a[k]+(u3-2*u2+u)*A+(-2*u3+3*u2)*b[k]+(u3-u2)*C})}
function state(t){const sep=t>=tSep,alt=S.at('alt_km',t),dr=S.at('downrange_km',t),a=th(t),u=t-tSep;let bo=null
 if(sep){bo={th:th(tSep),turn:-Math.PI*.98*ss(.8,10,u),gap:1.15*u*u,on:t<tSep+48}}
 const p=Math.exp(-Math.max(0,alt)/7.6),xp=clamp(1-Math.pow(p,.35)),ign=clamp((t+2.6)/1.8);let nb=t<-2.6?0:t<0?Math.round(33*ign):sep?B.at('engines_booster',Math.min(t,tB)):S.at('engines_booster',t)
 const en=ss(tEntry-60,tEntry+40,t)*(1-ss(tFlip+1,tFlip+7,t))
 return{t,sep,alt,dr,th:a,bo,xp,nb:Math.round(nb),ns:Math.round(S.at('engines_ship',t)),v:S.at('speed_mps',t),g:S.at('accel_g',t),heat:t>tEntry-120?S.at('tile_surface_K',t):0,roll:mix(0,Math.PI,ss(tSECO+20,tSECO+90,t)),aft:en*(.55+.12*Math.sin(t*.05)),fwd:en*(.42+.1*Math.sin(t*.043+1)),
 focus:sep?mix(62,92,ss(tSep,tSep+22,t)):62,low:ss(tFlip-300,tFlip-60,t)}}
// what happened, and how we know when: 'Seen' in a picture, 'Reported', 'Planned' by SpaceX, or 'Our sum'
const T=k=>fmtT(ev(k,0)),EVT=[[-12,'Launch day','Sun up on the real thing. From here on it is an illustration, computed.'],
[0,'Lift-off','','Seen: the broadcast clock starts here.'],
[ev('maxq_published',45)-4,'Max Q','The plan has the air pushing hardest about now.',`Planned for ${T('maxq_published')}. The broadcast's speeds say later; our sums, ${T('maxq_ours')}.`],
[58,'Climbing'],
[ev('booster_engine_out',102),'One booster engine is out','Which one is our guess.','Reported, at about T+1:42. We have no picture of it.'],
[ev('meco',142)-1,'Most booster engines shut down','','Our guess, moved with the staging we saw. The plan said T+2:22. It was done by T+2:33.'],
[ev('ship_ignition',143),'Hot staging','The ship lights while still attached. The gaps in the truss let the fire out.','Seen: all six burning by T+2:33. The moment it lit is our guess.'],
[tSep+1,'The stages part','','Seen: flame round the join at T+2:33, apart at T+2:35.'],
[tSep+2.6,'Booster turns back','About 90 degrees off its planned way, says SpaceX. Five engines had trouble relighting.','Reported. Which side it swung to is our guess.'],
[ev('ship_engine_out',179)+14,'Ship on five engines','One vacuum engine stopped. Which one is our guess.','Reported, about 40 seconds after the stages parted.'],
[tSECO,'Engines off, just short of orbit','','Our sum, good to about half a minute. Pictures show only that it came after T+6:30 and before T+9:48.'],
[tSECO+30,'Coasting','Leftover propellant is dumped. That part is our assumption.'],
[pA,'22 payloads leave','Twenty dummies and two real Starlinks, through a slot 0.9 m high.','Planned times. That they left was reported.'],
[pB,'Coasting','The planned engine relight was skipped.','Reported.'],
[tEntry-20,'Entry','Tiles glow by the temperature we compute for them.','Planned time.'],
[tEntry+330,'Still in the heat','One tile was left off on purpose, to measure the load on its neighbours.','Planned. SpaceX said so before launch. Where it was, we found no word.'],
[tFlip-160,'Falling belly first','','Our sum.'],
[tFlip-3,'Flip','Two engines turn the ship upright.','Seen: dark at T+1:06:06, lit at T+1:06:08.'],
[tEnd-.5,'Splashdown, Indian Ocean','Nothing was caught on this flight.','Seen: the height reads zero from T+1:06:24.']]
const CH=[['Launch',-12],['Staging',ev('ship_ignition',143)-1],['Payload',pA],['Entry',tEntry-20],['Flip',tFlip-3]]
const when={maxq:ev('maxq_published',45)-4,'engine-out':ev('booster_engine_out',102)+1,staging:ev('ship_ignition',143)-.5,boostback:tSep+5,'ship-burn':tSep+225,coast:tSECO+40,payload:pA+20,entry:tEntry+20,belly:tFlip-150,flip:tFlip-3,splashdown:tEnd}
// when each stage was in front of a public camera, in show time: [when, seen]
const cuts=[0,1].map(v=>{const l=(tr.seen||[]).filter(x=>x[2]==='both'||x[2]===(v?'ship':'booster')).map(x=>[x[0],x[1]]).sort((a,b)=>a[0]-b[0]),m=[];for(const x of l){const p=m[m.length-1];if(p&&x[0]<=p[1]+1.5)p[1]=Math.max(p[1],x[1]);else m.push([...x])}return tr.seen?[[-9,0],...m.flatMap(([a,b])=>{const u=inv(a),w=Math.max(inv(b),u+.12),k=Math.min(1.6,(w-u)*.4);return[[u,1,k,w-u],[w,0,k,w-u]]})]:[]})
const shot=t=>(tr.seen||[]).filter(x=>x[0]<=t&&t<=x[1]&&(t<tSep||x[2]!=='booster')).pop()
return{cuts,shot,when,at,inv,len,cam,state,EVT,CH,tEnd,pA,pB,ev}}
