// All drawing is four small shaders. Model space is z up, metres. World space is z up with the focus at the origin.
const HEAD=`#version 300 es
precision highp float;precision highp int;precision highp sampler2D;`
const OBJ=`uniform sampler2D uO;uniform mat4 uRig[3];uniform mat4 uVP;
void obj(int id,out vec4 a,out vec4 b,out vec4 c,out vec4 s){a=texelFetch(uO,ivec2(0,id),0);b=texelFetch(uO,ivec2(1,id),0);c=texelFetch(uO,ivec2(2,id),0);s=texelFetch(uO,ivec2(3,id),0);}
vec3 mul(vec4 a,vec4 b,vec4 c,vec3 p){vec4 q=vec4(p,1.);return vec3(dot(a,q),dot(b,q),dot(c,q));}`
// the light: a dark room with two tall soft boxes, cross-fading to an open sky on launch day
const ENV=`uniform float uDay;uniform vec3 uSun;
float box(float x,float a,float w,float s){return smoothstep(w+s,w-s,abs(x-a));}
float k0;vec3 env(vec3 d,float ro){float az=atan(d.y,d.x),s=.05+ro*.5;
 vec3 v=vec3(.030,.037,.050)+vec3(.09,.115,.15)*smoothstep(-.9,.9,d.z)+vec3(.13,.16,.20)*(.5+.5*sin(az*2.+.6));
 v+=vec3(1.55,1.62,1.75)*box(az,-1.75,.16,s)*smoothstep(-.95,-.1,d.z)*(1.-ro*.45);
 v+=vec3(.62,.80,1.05)*box(az,2.75,.34,s)*(1.-ro*.5)*.8; v+=vec3(1.25,.78,.42)*box(az,.18,.10,s)*.55*(1.-ro*.5);
 vec3 h=vec3(.50,.58,.68),z=vec3(.10,.19,.38),g=vec3(.12,.11,.085);k0=1.;
 vec3 k=mix(h,z,smoothstep(0.,.75,d.z)); k=mix(g,k,smoothstep(-.05-ro*.3,.05+ro*.3,d.z)); float sd=max(dot(d,uSun),0.); k+=vec3(9.,7.6,5.6)*pow(sd,mix(500.,14.,ro))*mix(1.,.10,ro)+vec3(.5,.42,.3)*pow(sd,6.);
 return mix(v,k,uDay);}`
export const solidV=HEAD+OBJ+`
layout(location=0)in vec3 p;layout(location=1)in vec3 n;layout(location=2)in float oid;uniform vec3 lo,sc;out vec3 mp,wp,wn,lp;flat out vec4 st;flat out float id;
void main(){vec4 a,b,c;obj(int(oid),a,b,c,st);vec3 q=lo+sc*p;lp=q;mp=mul(a,b,c,q);vec3 m=vec3(dot(a.xyz,n),dot(b.xyz,n),dot(c.xyz,n));mat4 r=uRig[int(st.z)];vec4 w=r*vec4(mp,1.);wp=w.xyz;wn=mat3(r)*m;id=oid;gl_Position=st.x<.002?vec4(2.,2.,2.,1.):uVP*w;}`
export const solidF=HEAD+ENV+`
in vec3 mp,wp,wn,lp;flat in vec4 st;flat in float id;out vec4 o;
uniform vec3 uEye,uCol;uniform float uMetal,uRough,uSkin,uRing,uPick,uCutA,uCutW,uShip,uHeat,uTileId,uAlt;uniform vec4 uTile,uTile2;uniform vec4 uSelC;uniform vec2 uGlow;uniform float uStrip;
const float PI=3.14159265;
float H(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float hexD(vec2 q){q=abs(q);return max(q.x,q.x*.5+q.y*.8660254);}
void main(){float f=st.x;float az=atan(mp.y,mp.x),rr=length(mp.xy);float edge=0.;
 if(uSkin>.5&&uCutW>.001){float d=abs(mod(az-uCutA+PI,2.*PI)-PI);if(d<uCutW)discard;edge=smoothstep(.09,.02,(d-uCutW)*rr);}
 // a piece turns from drawing to metal from the bottom up
 if(f<1.){float g=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));if(g>smoothstep(.45,1.,f))discard;}
 vec3 N=normalize(wn),V=normalize(uEye-wp);if(dot(N,V)<0.)N=-N;
 vec3 col=uCol;float me=uMetal,ro=uRough,oid=id;float tile=0.,W=0.;vec3 em=vec3(0.);
 if(uSkin>.5){ // weld seams: straw and blue heat tint either side of a thin bead
  if(uRing>0.){float e=min(lp.z,uRing-lp.z),px=fwidth(mp.z);float seen=st.y>1.1&&st.y<1.4?0.:1.;edge=max(edge,(1.-seen)*.55*smoothstep(.012+px*.9,.004,e));float k=smoothstep(.16+px,.0,e)*seen;col*=mix(vec3(1.),vec3(.80,.72,.62),k*.7);col*=1.-.55*seen*smoothstep(.022+px,.004,e);N=normalize(N+.010*vec3(sin(az*23.+id*7.),cos(az*19.+id*3.),sin(az*13.+lp.z*5.+id)));col*=.94+.10*H(vec2(id,3.));}
  if(uShip>.5&&uTile.x>0.){float a=mod(az,2.*PI)-PI;W=max(0.,cos(a));float ha=mp.z>uTile2.x?PI:uTile.y;if(mp.z>uTile.z&&mp.z<uTile2.x+9.){
   float ph=uTile.x*.8660254;float v=(mp.z-uTile.z)/ph,j=floor(v),best=9.;vec2 bq=vec2(0.);float bs=0.;
   for(int k=0;k<2;k++){float jj=j+float(k),z=uTile.z+jj*ph,r=uTile2.y;if(z>uTile2.z){float u=z-uTile2.z;r=sqrt(uTile2.w*uTile2.w-u*u)-(uTile2.w-uTile2.y);}float s=a*r/uTile.x+.5*mod(jj,2.);float c=floor(s+.5);vec2 q=vec2((s-c)*uTile.x,(v-jj)*ph);float d=hexD(q);if(d<best){best=d;bq=q;bs=H(vec2(c,jj)+7.);}}
   if(mp.z>uTile.w+bs*1.6){if(abs(a)<ha){tile=1.;}else if(abs(a)<uStrip){col=vec3(.022,.024,.028);me=.0;ro=.42;}}
   if(tile>.5){float px=fwidth(mp.z)+fwidth(a*rr)*.5,gap=smoothstep(uTile.x*.5-.010-px*.6,uTile.x*.5-.002+px*.4,best),fade=smoothstep(uTile.x*.75,uTile.x*.2,px);col=vec3(.020,.022,.026)*mix(1.,.62+.9*bs,fade);col=mix(col,vec3(.003),gap*fade);me=0.;ro=mix(.62,.40+.25*bs,fade);N=normalize(N+(bs-.5)*.05*fade*vec3(1.,.6,.8));oid=uTileId;}}}
 }
 if(uHeat>700.&&uShip>.5){float w=max(0.,-mp.x/max(rr,.5));float T=uHeat*(.70+.30*w),g=clamp((T-780.)/1000.,0.,1.)*smoothstep(.05,.5,w)*(tile>.5||uMetal<.4?1.:.0);em=(vec3(3.4,.62,.08)*g*g+vec3(1.4,.9,.4)*pow(g,5.));}
 if(uPick>.5){o=vec4(floor((oid+1.)/256.)/255.,mod(oid+1.,256.)/255.,0.,1.);return;}
 float nv=max(dot(N,V),0.);vec3 R=reflect(-V,N);vec3 F0=mix(vec3(.04),col,me);vec3 F=F0+(max(vec3(1.-ro),F0)-F0)*pow(1.-nv,5.);
 vec3 E=env(R,ro),D=env(N,1.);D=mix(D,vec3(dot(D,vec3(.33)))*vec3(1.02,1.,.97),.6);float dl=max(dot(N,uSun),0.);vec3 c=E*F+col*(1.-me)*(D*.9+uDay*dl*vec3(2.6,2.35,2.));c+=col*me*D*.22;
 // measured from pictures: carries a faint printed-photo screen. official shapes and claimed ones do not
 if(st.y>.5&&st.y<1.5&&uDay<.99){vec2 g=mat2(.8,.6,-.6,.8)*gl_FragCoord.xy/uGlow.x;float t=length(fract(g)-.5);c*=mix(1.,.80+.42*smoothstep(.5,.18,t),(1.-uDay)*uGlow.y);}
 c+=em;c+=edge*vec3(.55,.66,.82)*(1.-uDay);
 if(st.w>1.5)c=mix(c,uSelC.rgb,.16)+uSelC.rgb*(.10+.5*pow(1.-nv,2.5));else if(st.w>.5)c*=.20;
 c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);o=vec4(pow(clamp(c,0.,1.),vec3(.4545)),1.);}`
// lines: every segment is a quad with constant width on screen
export const lineV=HEAD+OBJ+`
layout(location=0)in vec3 a0;layout(location=1)in vec3 b0;layout(location=2)in float oid;uniform vec2 uRes;uniform float uW,uDay,uPick,uLA;out vec4 kc;out float al,sd;flat out float dash,id;
void main(){vec4 a,b,c,s;obj(int(oid),a,b,c,s);id=oid;mat4 r=uRig[int(s.z)];vec4 A=uVP*(r*vec4(mul(a,b,c,a0),1.)),B=uVP*(r*vec4(mul(a,b,c,b0),1.));
 float g=floor(s.y+.01),al0=g>2.5?.95:g>1.5?.66*uLA:0.;float f=s.x;float bir=smoothstep(0.,.35,f)*(1.-smoothstep(.7,1.,f));al0=max(al0*smoothstep(0.,.4,f),bir*.9);if(g<1.5&&f>=1.)al0=0.;if(s.w>.5&&s.w<1.5)al0*=.22;if(s.z>1.5&&s.w<.5)al0*=.30;if(s.w>1.5)al0=max(al0,.55)*1.5;
 if(uPick>.5&&g<1.5)al0=0.;
 vec3 ink=g>2.5?vec3(1.,.66,.24):vec3(.66,.79,.98);if(uDay>.5)ink=mix(ink,g>2.5?vec3(.9,.5,.1):vec3(.88,.93,1.),.6);if(s.w>1.5)ink=vec3(1.,.80,.45);kc=vec4(ink,al0);
 if(al0<.01||f<.002||A.w<.1||B.w<.1){gl_Position=vec4(2.,2.,2.,1.);return;}
 vec2 sa=A.xy/A.w*uRes*.5,sb=B.xy/B.w*uRes*.5,d=sb-sa;float L=length(d);d=L>1e-4?d/L:vec2(1.,0.);vec2 n=vec2(-d.y,d.x);int v=gl_VertexID;float e=(v&1)==0?-1.:1.;bool z=v>1;float w=uW*.5+1.;vec4 P=z?B:A;P.xy+=n*e*w/uRes*2.*P.w;P.z-=.00006*P.w;sd=e*w;al=z?L:0.;dash=g>2.5?1.:0.;gl_Position=P;al*=P.w;kc.rgb*=1.;kc.a*=1.;kc*=P.w;}`
export const lineF=HEAD+`in vec4 kc;in float al,sd;flat in float dash,id;uniform float uW,uPick;out vec4 o;
void main(){float w=1./gl_FragCoord.w;vec4 k=kc/w;if(uPick>.5){o=vec4(floor((id+1.)/256.)/255.,mod(id+1.,256.)/255.,1.,1.);return;}
 float x=al/w;float a=k.a*smoothstep(uW*.5+.6,uW*.5-.4,abs(sd));if(dash>.5)a*=smoothstep(.0,.12,abs(fract(x/(uW*7.5))-.5)-.17);o=vec4(k.rgb*a,a);}`
export const bgV=HEAD+`out vec2 q;void main(){q=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);gl_Position=vec4(q,1.,1.);}`
// one ray per pixel against a round Earth. Coast and clouds are painted, not mapped
export const bgF=HEAD+`in vec2 q;out vec4 o;uniform mat4 uInv;uniform float h,dr,uDay,uAsp,uEx;uniform vec3 uSun;
float H(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float N(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(H(i),H(i+vec2(1,0)),f.x),mix(H(i+vec2(0,1)),H(i+vec2(1,1)),f.x),f.y);}
float F(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*N(p);p=mat2(.8,.6,-.6,.8)*p*2.03+7.1;a*=.5;}return s*1.07;}
void main(){vec4 v=uInv*vec4(q,1.,1.);vec3 d=normalize(v.xyz/v.w);
 float gr=(H(gl_FragCoord.xy)-.5)/255.;vec3 room=mix(vec3(.0025,.0035,.006),vec3(.014,.020,.032),exp(-dot(q*vec2(min(uAsp,1.)*1.1,.62),q*vec2(min(uAsp,1.)*1.1,.62))*1.7));
 vec3 col=room;if(uDay>.001){const float Re=6371.;float hk=max(h,.002);float dens=exp(-hk/8.5),b=(Re+hk)*d.z,c=hk*(2.*Re+hk),disc=b*b-c;
 vec3 zen=mix(vec3(.003,.005,.012),vec3(.045,.13,.34),dens),hor=mix(vec3(.10,.26,.52),vec3(.55,.62,.69),dens);
 float e=d.z+sqrt(2.*hk/Re);vec3 k=mix(hor,zen,1.-exp(-max(e,0.)*mix(26.,3.4,dens)));
 float sd=max(dot(d,uSun),0.);k+=vec3(1.,.78,.48)*(pow(sd,900.)*5.+pow(sd,8.)*.30*(dens+.12));
 if(dens<.4){vec3 sp=floor(d*150.),sf=fract(d*150.)-.5;float sr=fract(sin(dot(sp,vec3(12.9,78.2,37.7)))*43758.5);k+=vec3(step(.9965,sr))*smoothstep(.16,.04,length(sf))*(.5+sr*1.2)*(1.-smoothstep(.0,.35,dens))*.6*step(.03,e);}
 if(b<0.&&disc>0.){float t=c/(-b+sqrt(disc));vec3 p=d*t;vec2 g=vec2(p.x+dr,p.y);
  float lod=smoothstep(900.,60.,t);float cl=hk>1.5?smoothstep(.50,.76,F(g*vec2(.030,.036)+3.))*smoothstep(1.5,9.,hk)*.9:0.;
  float land=0.;vec3 L=vec3(0.);if(g.x<30.){float coast=g.x+.35*sin(g.y*.7)+.5*(F(g*.9)-.5);land=1.-smoothstep(-.05,.02,coast-.5);float m=F(g*3.*mix(.3,1.,lod));L=mix(vec3(.34,.30,.21),vec3(.19,.23,.12),smoothstep(.35,.65,m));L=mix(L,vec3(.11,.19,.22),smoothstep(.58,.66,F(g*1.3+9.)));}
  vec3 sea=mix(vec3(.012,.060,.115),vec3(.045,.17,.23),exp(-max(g.x,0.)*.5));if(lod>0.&&hk<30.){sea*=.86+.28*N(g*90.);}
  vec3 n=vec3(0.,0.,1.);sea+=vec3(1.,.82,.55)*pow(max(dot(reflect(d,n),uSun),0.),40.)*.55;
  k=mix(sea,L,land);k=mix(k,vec3(.84,.87,.90),cl);float hz=1.-exp(-t/(mix(170.,28.,dens)+hk*5.));k=mix(k,hor,hz*.92);}
 k*=mix(vec3(1.),vec3(.80,.94,1.25),1.-uEx)*uEx;col=mix(room,k,uDay);}
 o=vec4(pow(col,vec3(.4545))+gr,1.);}`
export const plumeV=HEAD+`layout(location=0)in vec3 p;layout(location=1)in vec4 e;layout(location=2)in vec3 e2;uniform mat4 uM,uVP;uniform float x,tm,uGz;uniform vec3 uEye;out float u,o0;out vec3 n,w;
void main(){u=-p.z;o0=e2.y;float len=e2.x*(1.+.03*sin(tm*41.+e.x*9.));float r=e.w*mix(1.,mix(2.1,8.,x),pow(u,mix(.9,.55,x)));vec4 W=uM*vec4(e.xy+p.xy*r,e.z+p.z*len,1.);float un=uGz-W.z;if(un>0.){W.z=uGz+.3+.12*un;W.xy+=normalize(e.xy+p.xy*.6+vec2(.01))*un*.55;}n=mat3(uM)*vec3(p.xy,0.);w=uEye-W.xyz;gl_Position=e2.y<.01?vec4(2.,2.,2.,1.):uVP*W;}`
export const plumeF=HEAD+`in float u,o0;in vec3 n,w;uniform float x,uGain;out vec4 o;void main(){float f=pow(abs(dot(normalize(n),normalize(w))),1.6);float dia=.70+.30*cos(u*96.)*(1.-x)*smoothstep(.4,0.,u);vec3 c=mix(vec3(1.,.72,.62),vec3(1.,.36,.15),smoothstep(.02,.42,u));c=mix(c,vec3(.62,.70,1.),x*.8);float a=o0*f*pow(1.-u,mix(1.05,2.2,x))*mix(.85,.26,x)*dia;a+=o0*1.7*exp(-u*mix(16.,34.,x))*f;o=vec4(c*a*2.*uGain,0.);}`
export const puffV=HEAD+`layout(location=0)in vec4 p;layout(location=1)in vec2 k;uniform mat4 uVP;uniform float uPx;out vec2 a;void main(){gl_Position=uVP*vec4(p.xyz,1.);gl_PointSize=min(p.w*uPx/gl_Position.w,512.);a=k;}`
export const puffF=HEAD+`in vec2 a;out vec4 o;void main(){vec2 d=gl_PointCoord-.5;float s=smoothstep(.5,.0,length(d));if(a.y>1.5){float g=a.x*s*s*s;o=vec4(vec3(1.,.62,.27)*g,g*.12);return;}vec3 c=mix(vec3(.86,.84,.82),vec3(1.,.66,.36),a.y)*(.82-.35*d.y);float m=a.x*s*s;o=vec4(c*m,m);}`
