#include <metal_stdlib>
using namespace metal;
struct Frame{float4 eye,r,u,f,sun,sx,sy,centre,info,ctrl,pe,pr,pu,pf;};
struct Vert{packed_float3 p,n;uchar4 col;float rig;};
// DEFORM
struct Vary{float4 pos[[position]];float3 p,n,col;int kind[[flat]];float2 occ;float3 local;float rig[[flat]];};
float3 shadow(float3 p,constant Frame&a){
 float3 v=p-a.centre.xyz;return float3(dot(v,a.sx.xyz),dot(v,a.sy.xyz),0)/a.centre.w+float3(.5,.5,.5-dot(v,a.sun.xyz)/4200);}
float3 gust(float3 p,int k,float t){if(k==13||k==14){p.x+=sin(p.z*1.67+p.y*.6+t*1.87)*.041*min(p.z,1.f);p.y+=sin(p.x*2+t*2.4)*.016;}return p;}
vertex float4 vsDepth(uint j[[vertex_id]],device const Vert*vs[[buffer(0)]],device const float4x4*ms[[buffer(1)]],constant Frame&a[[buffer(2)]]){
 Vert v=vs[j];
 // A displaced liquid receives shadows but its flat rest mesh cannot occlude it.
 if(v.col.a==8)return float4(2.,2.,2.,1.);
 float3 p=gust((ms[uint(v.rig)]*float4(v.p,1)).xyz,v.col.a,a.f.w);float3 q=shadow(p,a);return float4(q.xy*2-1,q.z,1);}
float2 hydroUV(float3 p,bool tiny){
 return tiny?(p.xy-float2(-36,327))/1.44f+.5f:(p.xy-float2(33,39))/float2(24,18)+.5f;
}
vertex Vary vsCity(uint j[[vertex_id]],device const Vert*vs[[buffer(0)]],device const float4x4*ms[[buffer(1)]],constant Frame&a[[buffer(2)]],device const uchar2*occ[[buffer(3)]],texture2d<float>river[[texture(0)]],texture2d<float>pool[[texture(1)]]){
 Vert v=vs[j];float4x4 m=ms[uint(v.rig)];float3 p=gust((m*float4(v.p,1)).xyz,v.col.a,a.f.w);
 if(v.col.a==8){
  bool tiny=p.z>0;float2 uv=hydroUV(p,tiny);
  constexpr sampler sc(coord::normalized,filter::linear,address::clamp_to_edge);
  constexpr sampler sr(coord::normalized,filter::linear,address::repeat);
  p.z+=tiny?pool.sample(sc,uv,level(0)).r:river.sample(sr,uv,level(0)).r;
 }
 float3 d=p-a.eye.xyz;float z=dot(d,a.f.xyz);
 return {float4(dot(d,a.r.xyz)/a.r.w,dot(d,a.u.xyz)/a.u.w,a.eye.w,z),p,(m*float4(v.n,0)).xyz,float3(v.col.rgb)/255,int(v.col.a),float2(occ[j])/255.,float3(v.p),v.rig};}
float hash(float2 p){float3 q=fract(p.xyx*float3(.1031,.11369,.13787));q+=dot(q,q.yzx+19.19);return fract((q.x+q.y)*q.z);}
float noise(float2 p){float2 i=floor(p),f=fract(p);f=f*f*(3-2*f);return mix(mix(hash(i),hash(i+float2(1,0)),f.x),mix(hash(i+float2(0,1)),hash(i+1),f.x),f.y);}
float3 air(float3 d,constant Frame&a){
 float fog=pow(saturate(dot(d,a.sun.xyz)),3.f);
 return mix(float3(.88,.77,.69),float3(.39,.48,.575),sqrt(saturate(d.z*1.64)))+float3(.42,.301,.17)*fog;}
// Two array layers per CC0 scan. Diffuse/roughness and tangent-space normals.
constant float means[12]={156,116,87,97,139,121,68,96,123,80,123,104};
fragment float4 mirrored(Vary in[[stage_in]],constant Frame&a[[buffer(0)]],depth2d<float> sh[[texture(0)]]){
 if(in.p.z<a.sun.w+.048||in.kind==8)discard_fragment();
 float3 n=normalize(in.n),d=in.p-a.eye.xyz;if(dot(d,n)>0)n=-n;
 float3 q=shadow(in.p+n*a.centre.w*1.7/a.info.z,a);q.y=1-q.y;
 constexpr sampler sp(coord::normalized,filter::linear,address::clamp_to_edge,compare_func::less_equal);
 float2 texel=float2(.82,0)/a.info.z;
 float lit=.42*sh.sample_compare(sp,q.xy,q.z)+.145*(
     sh.sample_compare(sp,q.xy+texel,q.z)+sh.sample_compare(sp,q.xy-texel,q.z)+
     sh.sample_compare(sp,q.xy+texel.yx,q.z)+sh.sample_compare(sp,q.xy-texel.yx,q.z));
 float ao=dot(in.n,d)>0?in.occ.y:in.occ.x;
 float3 color=in.col*(float3(.408,.466,.532)*(1-ao*.64)+float3(1.19,.863,.552)*lit*saturate(dot(n,a.sun.xyz)));
 if(in.kind==2||in.kind==4){
    float h=in.p.z-a.sun.w;
    float2 st=float2(in.p.x+.69*in.p.y,in.p.z);
    float grit=.61*noise(st*1.68)+.39*noise(st*6.31);
    float wick=1.-smoothstep(.04,.62,h-.182*(grit-.5));
    color*=mix(float3(1.),float3(.49,.55,.52),wick);
    color*=.93+.145*grit;
 }
 color+=float3(.082,.047,.021)*lit*(.36+.64*saturate(n.z));
 return float4(mix(color,float3(.76,.69,.61),1-exp(-length(d)*.003)),1);
}
fragment float4 lighting(Vary in[[stage_in]],constant Frame&a[[buffer(0)]],depth2d<float> sh[[texture(0)]],texture2d_array<float> bank[[texture(1)]],depth2d<float> roof[[texture(2)]],constant float4* bodies[[buffer(1)]],texture2d<float>river[[texture(3)]],texture2d<float>pool[[texture(4)]],texture2d<float>mirror[[texture(5)]]){
 float3 p=in.p,n=normalize(in.n),d=p-a.eye.xyz;float dist=length(d);d/=dist;if(dot(n,d)>0)n=-n;
 float ao=(in.col.r==49.f/255.f&&in.col.g==43.f/255.f)?0.:dot(in.n,d)>0?in.occ.y:in.occ.x;
 float3 sun=a.sun.xyz;
 float texel=a.centre.w/a.info.z;
 float3 q=shadow(p+n*(texel*1.4)+sun*texel*.7,a);
 float border=max(abs(q.x-.5),abs(q.y-.5));q.y=1-q.y;
 constexpr sampler sp(coord::normalized,filter::linear,address::clamp_to_edge,compare_func::less_equal);
 // A nine-site shadow filter with an initial separation estimate in world space.
 float lit=0;
 float dif=abs(dot(sun,n));
 float dz=0;
 constexpr sampler rawDepth(coord::normalized,filter::nearest,address::clamp_to_edge);
 for(int i=0;i<4;i++){
   float2 off=float2(i%2,i/2)-.5;
   dz+=max(0.f,(q.z-sh.sample(rawDepth,q.xy+off*2./a.info.z))*4200.f)*.25;
 }
 float radius=clamp(.0041*dz/texel,1.26f,3.31f);
 for(int i=0;i<9;i++){
   float2 off=float2(cos(i*2.39996),sin(i*2.39996))*sqrt(i/8.f);
   lit+=sh.sample_compare(sp,q.xy+off*radius/a.info.z,q.z-.67*texel*(radius-.84)/4200.)*(1./9.);
 }
 lit=mix(lit,.42,smoothstep(.425f,.5f,border));
 if(a.ctrl.x>1.5){
  float hemi=.51+.11*n.z;
  float key=.39*saturate(dot(n,sun))*lit;
  float value=(key+hemi*(1.-ao*.69))*(in.kind==17?.78:1.);
  return float4(value,value,value,1);
 }
 float3 c=in.col;int k=in.kind;
 bool rollGeom=(k==21||k==22),sheetGeom=(k==23||k==24);
 if(k==21||k==23)k=7;
 if(k==22||k==24)k=15;
 float t=a.f.w;float shot=a.sx.w;
 float dawn=.22+.78*smoothstep(12.f,96.f,t);
 float3 an=abs(n);
 float2 uv=an.z>.70?p.xy:float2(an.y>an.x?p.x:p.y,p.z);
 bool eastPier=k==2&&p.x>30.4&&p.x<31.5&&p.y>28&&p.y<50&&p.z>.1;
 if(eastPier)uv=float2(p.y+.293*p.x,p.z+.124*p.x);
 float2 tex=uv+float2(.7,.6);float du=max(length(fwidth(tex)),dist*2.*a.r.w/a.info.x);
 float micro=0,glossy=0,filmWet=0,roughness=.65;
 float3 oldn=n;
 float2 plan=(p.xy-a.centre.xy)/a.centre.w*float2(1,-1)+.5;
 constexpr sampler rsh(coord::normalized,filter::nearest,address::clamp_to_edge);
 float under=0;
 for(int i=0;i<5;i++){
  float2 offset=float2(cos(i*2.4),sin(i*2.4))*(.09+.19*i);
  float height=(.5-roof.sample(rsh,plan+offset/a.centre.w))*4200+a.centre.z-p.z;
  under+=.2*smoothstep(.06,.6,height)*(1-smoothstep(11.f,35.f,height));
 }
 under*=1-smoothstep(.41,.49,max(abs(plan.x-.5),abs(plan.y-.5)));
 float worn=noise(tex*.55)*.55+noise(tex*2.4)*.25+noise(tex*9.4)*.2;
 bool floorStone=k==5||k==6||(k==2&&an.z>.86&&p.z<1.1&&p.y>28&&p.y<51);
 bool paving=(k==5||k==6)&&a.info.w==1;
 bool laidFlags=paving && k==6 && ((p.z>5.05&&p.y>313.8&&p.y<326.35&&abs(p.x)<53.05)||
  (abs(p.x-48)<2.51&&p.y<19.01&&p.y>-53.)||(p.x>8.99&&p.x<28.01&&p.y<27.01&&p.y>20.99)||
  (p.x>10.99&&p.x<17.01&&p.y<21.01&&p.y>-4.)||(abs(p.x-64)<2.51&&p.y<164&&p.y>127));
 float pavingMix=0.f;
 bool puddle=k==8&&a.info.w==2&&p.z>.20&&abs(p.x+36)<1.2&&abs(p.y-327)<1.2;
 if(a.ctrl.x<.5){
  float var=noise(tex*1.17)*.14+noise(tex*.28)*.16+noise(tex*5.2)*.07-.185;
  float grain=(noise(tex*62)-.5)*(1.-smoothstep(.002,.012,du));
  c*=1+var+.075*grain;
  if(k==1||k==2||k==4||k==5||k==6||k==7||k==9||k==10||k==15||k==16){
   int id=k==1?3:k==2?4:k==4?8:k==5?2:k==6?5:k==9?10:k==10?0:7;
   float2 scl=k==1?float2(1.43,2.97):k==2?float2(1.48):k==4?float2(3.7,2.68):k==5?float2(3.75):k==6?float2(3.96):k==10?float2(.84):float2(3.2);
   float2 coords=uv/scl;
   if(paving){
    // Continuous stone scans supply aggregate only. Actual flag meshes own their seams.
    id=k==5?4:7;
    coords=float2(.961*uv.x+.276*uv.y,-.276*uv.x+.961*uv.y)/(k==5?2.43:1.57);
   }
   if(k==1&&abs(n.z)<.75)coords=coords.yx;
   constexpr sampler ms(coord::normalized,filter::linear,mip_filter::linear,address::repeat,max_anisotropy(4));
   float4 albedo=bank.sample(ms,coords,uint(id*2));
   float3 norm=bank.sample(ms,coords,uint(id*2+1)).rgb*2-1;
   if(k==1&&abs(n.z)<.75)norm.xy=norm.yx;
   roughness=albedo.a;
   float l=clamp(dot(albedo.rgb,float3(.31,.54,.15))*255/means[id],.25f,1.75f);
   float strength=paving?(k==5?.63:.51):k==10?1.21:k==1?.46:k==2?.82:k==4?.89:floorStone?.75:.37;
   c*=max(.16,1+(l-1)*strength);
   float2 slope=norm.xy*(paving?.296:k==10?1.43:k==1?.43:k==2?.79:k==4?.84:floorStone?.38:.23);
   if(paving){
     float2 grainUV=float2(.87*uv.x-.49*uv.y,.49*uv.x+.87*uv.y)/.66;
     float3 fines=bank.sample(ms,grainUV,8u).rgb;
     float dust=dot(fines,float3(.30,.58,.12))-.545;
     float soot=.66*(noise(p.xy*.37)-.5)+.34*(noise(p.xy*1.6)-.5);
     float tread=noise(p.xy*float2(.163,.018));
     c*=float3(.969,1.002,1.05)*(1.+dust*.34+soot*.199+.064*(tread-.5));
     roughness=clamp(.85+.075*soot+.08*dust,.74,.94);
     c*=k==5?.865:.809;
   }
   float3 bump=an.z>.70?float3(slope,0):an.y>an.x?float3(slope.x,0,slope.y):float3(0,slope);
   if(eastPier)bump=float3(0,slope);
   n=normalize(n+bump);
   if(k==1||k==2||k==4){
     float age=saturate((worn-.44)*2.25+(roughness-.73)*.24-.32*(l-1));
     c=mix(c,float3(dot(c,float3(.31,.55,.14)))*float3(.92,.83,.735),age*(k==1?.72:.45));
     c*=1.-(k==1?.34:.44)*age;
     if(k==4)c*=.65+.35*smoothstep(-.25,2.3,p.z+worn*.66);
     if(k==2){
      c*=.9;
      if(abs(p.y-39)<10.2&&p.z<-.28){
       float damp=1-smoothstep(-1.56,-.64,p.z+.35*(worn-.4)+.11*noise(uv*12));
       c*=mix(float3(1.),float3(.44,.54,.39),damp);
      }
     }
   }
  }
  if((k==2||k==4||k==5||k==6)&&!laidFlags&&!(k==2 && p.z>1.75 && abs(p.y-308.19)<.75 && p.x>6 && p.x<22)){
   float2 size=k==4?float2(.43,.115):k==5?float2(.55,.287):k==6?float2(1.105,.64):float2(1.53,.56);
   float2 tx=uv/size;
   if(paving)tx+=(float2(noise(p.xy*6.3),noise(p.xy*8.3+1.))-.5)*.009;
   tx.x+=.5*floor(tx.y);
   float2 frac=fract(tx);
   float2 e=min(frac,1.-frac)*size;
   float joint=k==4?.006:paving?.0054:.0047;
   float2 footprint=max(fwidth(uv),float2(.00006f));
   float2 rim=1.-smoothstep(max(float2(0.),joint*.55-footprint*.55),joint*1.38+footprint*.56,e);
   rim*=min(1.,float2(joint)*1.46/footprint);
   float mortar=max(rim.x,rim.y);
   float value=hash(floor(tx))-.5;
   float fade=1.-smoothstep(.022,.21,du);
   c*=1.+value*(k==4?.098:paving?.135:.092)*fade;
   c*=1.-(k==4?.15:paving?.31:.18)*mortar;
   if(paving){
     float2 lip=1.-smoothstep(float2(.004),.019+footprint*.37,e);
     c*=1.-.096*max(lip.x,lip.y)*fade;
     c*=1.-.022*(noise(p.xy*10.)-.5);
   }
   c*=1.+grain*.09;
   glossy=.026;
   if(k==4&&abs(p.x-48)<3.35&&abs(p.y)<21.1)c*=.67+.21*abs(p.y)/21;
  }
  if(k==1){
   float2 gr=float2(tex.x*22+noise(tex*3.1)*.9,tex.y*1.7);
   float v=noise(gr)*.8+noise(gr*4)*.2;
   c*=1+(v-.5)*.176*(1.-smoothstep(.013,.093,du));
   float cracks=smoothstep(.63,.78,noise(gr*.45)*.7+.3*noise(tex*8));
   c=mix(c,c*float3(.66,.8,.85),cracks*.59);glossy=.085;
  }
  if(k==3){
     c*=1.02;glossy=.45;
     if(abs(p.y-323.91)<.45&&abs(p.z-17.2)<.47&&abs(p.x-28)<5.9){
        float pitting=noise(uv*300)*.29+noise(uv*71.)*.27+noise(uv*22.)*.44;
        c*=float3(.912,.914,.861)*(.79+.37*pitting);
        float cavities=smoothstep(.7,.835,pitting);
        c*=1.-.31*cavities;glossy=.27+.14*noise(uv*17)-.24*cavities;
        n=normalize(n+float3(pitting-.5,noise(uv*14)-.5,noise(uv*47)-.5)*.17);
     }
  }
  if(k==0){c*=1.03+grain*.053;glossy=.021;}
  if(k==7||k==15){
   float2 tx=float2((k==7?p.x:p.y)/.32,(k==7?p.y:p.x)/.317);
   float2 foot=fwidth(tx);
   // Upper bound the projected frequency on a curved barrel. A derivative
   // at its silhouette belongs to the visible cap, not to the whole pitch.
   float tilePixel=dist*2.*a.r.w/(a.info.x*.32);
   float tileFreq=max(tilePixel,min(foot.x,tilePixel*1.64));
   float across=1.-smoothstep(.087,.47,foot.x);
   float down=1.-smoothstep(.055,.37,foot.y);
   float a0=fract(tx.x)-.5;
   float crest=exp(-a0*a0*26);
   float3 tang=k==7?float3(1,0,0):float3(0,1,0);
   if(rollGeom || sheetGeom){
      // The curved caps supply their own normals. Converge to the pitch normal below Nyquist.
      // High-frequency variation on intersecting cover and pan tiles is
      // band-limited toward a shared periodic section in roof coordinates.
      float band=1.-smoothstep(.09,.377,tileFreq);
      float3 base=oldn-tang*dot(tang,oldn);
      if(dot(base,base)>.021){
        base=normalize(base);
        if(base.z<0.)base=-base;
        float phase=6.28318531*a0;
        float3 lobe=normalize(base+tang*(.58*sin(phase)+.113*sin(phase*2.)*band)*band);
        float w=smoothstep(.018,.115,tileFreq);
        n=normalize(mix(n,lobe,w*.85+.14*smoothstep(.104,.21,tileFreq)));
        float pan=.905+.107*cos(phase)*band;
        c*=mix(rollGeom?1.025:.801,pan,w);
      }
   }else{
      n=normalize(n+tang*(1.91*a0*crest*across));
      c*=mix(.903,.804+.22*crest,across);
   }
   float seam=smoothstep(.418,.50,abs(fract(tx.y)-.5))*down;
   c*=1.+.081*(noise(tx*.61)-.5)*across-.083*seam;
   glossy=.156;
  }
  if(k==17){
    float2 silk=float2(in.local.x+.61*in.local.y,in.local.z);
    float warp=noise(silk*float2(153,16))-.5;
    float weaveFade=1.-smoothstep(.001,.004,length(fwidth(silk)));
    c*=.961+.056*warp*weaveFade+.067*noise(silk*6);
    float rim=pow(1-saturate(-dot(d,n)),3.);
    c+=float3(.085,.063,.048)*rim*(.4+.6*lit);
    glossy=.033;
  }
  if(k==8){
    // Displaced by the original time-varying FLIP heightfields. Recover the physical
    // tangent at one solver-surface sample, then add a filtered wind spectrum.
    constexpr sampler sc(coord::normalized,filter::linear,address::clamp_to_edge);
    constexpr sampler sr(coord::normalized,filter::linear,address::repeat);
    float2 xy=hydroUV(p,puddle);
    float2 sx=puddle?float2(1./224.,0):float2(1./384.,0);
    float2 sy=puddle?float2(0,1./224.):float2(0,1./288.);
    float2 slope;
    float bankD=min(p.y-30.5f,47.5f-p.y);
    float channel=saturate(1.-smoothstep(8.4f,10.f,abs(p.y-39.)));
    float arch=abs(p.x-14.f*clamp(round(p.x/14.f),-2.f,2.f))-(abs(p.x)<7.?4.5:3.);
    float shelter=channel*(1.-smoothstep(-.36,1.19,arch));
    float bank=channel*(1.-smoothstep(-.12,.95,bankD));
    float energy=0.;
    float capillary=0.,crest8=0.;
    float2 travel=float2(0.);
    if(puddle){
     slope=float2(pool.sample(sc,xy+sx).r-pool.sample(sc,xy-sx).r,pool.sample(sc,xy+sy).r-pool.sample(sc,xy-sy).r)*(112./1.44);
     // Two-scale derivative avoids a square-grid imprint on the wet crown.
     float2 broad=float2(pool.sample(sc,xy+2.*sx).r-pool.sample(sc,xy-2.*sx).r,
                           pool.sample(sc,xy+2.*sy).r-pool.sample(sc,xy-2.*sy).r)*(56./1.44);
     slope=mix(slope,broad,.18)*1.76;
    }else{
     slope=float2(river.sample(sr,xy+sx).r-river.sample(sr,xy-sx).r,river.sample(sr,xy+sy).r-river.sample(sr,xy-sy).r)*8.;
     // 8-point Scharr slope of the animated heightfield for the FLIP normals.
     float pp=river.sample(sr,xy+sx+sy).r,mp=river.sample(sr,xy-sx+sy).r;
     float pm=river.sample(sr,xy+sx-sy).r,mm=river.sample(sr,xy-sx-sy).r;
     slope=slope*.625+float2(pp+pm-mp-mm,pp+mp-pm-mm)*1.5;
     slope*=.72*rsqrt(1.+9.*dot(slope,slope));
     float2 adv=p.xy-float2(.215,.069)*(t-40.);
     float fetch=.53+.61*noise(adv*float2(.61,.42))+.21*noise(adv*float2(1.7,.89));
     fetch*=1.-.51*shelter;
     fetch*=1.-.44*bank;
     float2 dx=dfdx(p.xy),dy=dfdy(p.xy);
     float2 wind=0.;
     float2 dWind=0.;
     float phaseShift=2.34*noise(adv*.543)+1.15*noise(adv*1.036+3.);
     // Coherent phase in world coordinates, no per-frame randomness. Attenuate
     // spatial and temporal frequencies near Nyquist instead of clipping crests.
     for(int j=0;j<24;j++){
       float az=j<16?-.368+.79*sin(2.401*j)+.207*sin(1.56*j):1.75+.49*sin(1.86*j);
       float2 axis=float2(cos(az),sin(az));
       float freq=j<16?7.13+4.53*j+.721*j*j:31.+17.7*(j-16);
       float omega=sqrt(9.81*freq+.000073*freq*freq*freq);
       float footprint=freq*length(float2(dot(dx,axis),dot(dy,axis)));
       float amp=(1.-smoothstep(.64,3.02,footprint))*(1.-smoothstep(27.,52.,omega));
       float phase=dot(p.xy-float2(30.,39.),axis)*freq-(t-40.)*omega*.82+2.31*j+phaseShift*sin(4.*j+.2);
       // Cross-ripples gather in narrow, moving wind lanes. All components
       // use the world-space frame clock and retain the Nyquist cut-off above.
       float group=.37+.83*noise(adv*float2(.177,1.61)+float2(.04*j,.06*j));
       float att=j<16?.0087*(.86+.25*group):.0057*group;
       float2 amplitude=axis*(att*amp);
       capillary+=cos(phase+.18)*amp*(j>=16?.19:.022);
       crest8+=sin(phase)*amp*(j<6?.21:.018);
       wind+=amplitude*cos(phase);
       dWind+=amplitude*sin(phase)*sin(.82*omega*.0075);
     }
     energy=saturate(length(wind)*17.);
     travel=dWind*fetch*(1.-smoothstep(19.,78.,dist));
     slope+=fetch*wind*(1.-smoothstep(19.,78.,dist));
     slope*=1.-smoothstep(44.,138.,dist);
    }
    n=normalize(float3(-slope,1.));
    float3 refl=reflect(d,n);
    float facing=saturate(-dot(n,d));
    float fres=.0204+.9796*pow(1.-facing,5.);
    float3 sky=air(refl,a)*float3(.854,.897,.923);
    float2 suv=in.pos.xy/a.info.xy;
    // The reflection camera has a mirrored vertical axis. Unmirror the ray, then
    // reproject it in the source camera. Limit long offsets at glancing angles.
    float3 rCam=refl*float3(1.,1.,-1.);
    float2 hit=.5+.5*float2(dot(rCam,a.r.xyz)/a.r.w,-dot(rCam,a.u.xyz)/a.u.w)/max(.22f,dot(rCam,a.f.xyz));
    float2 bend=(hit-suv)*(puddle?.61:.267);
    bend*=rsqrt(1.+dot(bend,bend)*(puddle?18.:67.));
    bend*=puddle?1.:(1.-.56*bank);
    float2 at=suv+bend;
    float3 env=sky;
    float mask=0.;
    if(puddle||(shot>=33.&&shot<47.)){
      float2 edge=smoothstep(float2(0.),abs(bend)+.008,min(suv,1.-suv));
      at=suv+edge*bend;
      // Anisotropic reconstruction aligned to the distorted reflection
      // footprint. The central ray remains dominant on quieter water.
      float2 fx=dfdx(at),fy=dfdy(at);
      float2 px8=1./float2(mirror.get_width(),mirror.get_height());
      float2 u8=clamp(fx*.34,-px8*6.,px8*6.)+float2(px8.x*.72,0.);
      float2 v8=clamp(fy*.34,-px8*8.,px8*8.)+float2(0.,px8.y*.72);
      float4 m=mirror.sample(sc,at,level(0))*.28;
      m+=.116*(mirror.sample(sc,at+u8,level(0))+mirror.sample(sc,at-u8,level(0))+
               mirror.sample(sc,at+v8,level(0))+mirror.sample(sc,at-v8,level(0)));
      m+=.064*(mirror.sample(sc,at+u8+v8,level(0))+mirror.sample(sc,at-u8-v8,level(0))+
               mirror.sample(sc,at-u8+v8,level(0))+mirror.sample(sc,at+u8-v8,level(0)));
      env=mix(sky,m.rgb/max(m.a,.001),m.a);
      mask=m.a;
    }
    float3 luminous=float3(1.,.668,.344);
    float3 result;
    if(puddle){
      float3 tint=mix(float3(.239,.21,.14),float3(.414,.353,.26),worn);
      // A narrow gap between the reflected branches makes the ripple fronts
      // legible. It is fixed in world space through the two views of the crown.
      float3 gap=normalize(float3(.043,.961,.237));
      float opening=saturate(dot(refl,gap));
      float canopy=noise(refl.xy*float2(39.,26.)+refl.z*23.)*.55+noise(refl.xz*18.)*.45;
      float gaps=smoothstep(.19,.75,canopy);
      env=mix(env,float3(.66,.74,.763),(.291+.369*gaps)*pow(opening,3.));
      result=mix(tint*(.74+.47*lit),env,.257+.706*fres);
      result+=float3(.086,.102,.126)*(.35+.65*smoothstep(.16,.81,fres));
      result+=luminous*(.117*pow(opening,89.)+(.165+.63*gaps)*pow(opening,1091.)+1.07*pow(saturate(dot(refl,sun)),142.))*(.42+.58*fres);
    }else{
      float2 adv=p.xy-float2(.269,.039)*(t-40.);
      float silt=.46*noise(adv*.49)+.32*noise(adv*1.47)+.22*noise(adv*.145);
      float3 body=mix(float3(.059,.111,.124),float3(.169,.197,.158),smoothstep(.04,.82,silt));
      body=mix(body,float3(.178,.191,.111),.47*bank);
      body*=.56+.73*lit+.058*energy;
      float scatter=.057*pow(saturate(1.-facing),1.33);
      body+=float3(.77,.893,.663)*scatter*lit;
      float3 through=env*float3(.938,.99,.963);
      float transmission=.203+.703*fres;
      body*=1.+.046*crest8;
      result=mix(body,through,transmission);
      result*=1.+.023*capillary*(.37+.63*lit);
      // A broad warm lobe from the bank opposite the key. Suppress the narrow
      // glints under the arch and where the key is blocked.
      float3 patch=normalize(float3(-.915,.325,.226));
      float r=saturate(dot(refl,patch));
      // Integrate the sharp patch over a small shutter interval using
      // the analytic change of the wind slopes, keeping the frame's FLIP geometry.
      float ra=saturate(dot(reflect(d,normalize(float3(-slope+travel,1.))),patch));
      float rb=saturate(dot(reflect(d,normalize(float3(-slope-travel,1.))),patch));
      float hot=pow(r,1640.)*.5+.25*(pow(ra,1640.)+pow(rb,1640.));
      float narrow=pow(r,3110.)*.5+.25*(pow(ra,3110.)+pow(rb,3110.));
      float roll=pow(r,83.)*.158+pow(r,523.)*.284+hot*.662+narrow*(.57+.27*capillary);
      float r2=saturate(dot(refl,normalize(float3(-.805,.56,.192))));
      roll+=.12*pow(r2,260.)+.45*pow(r2,1400.);
      roll*=clamp(.95+.38*crest8+.14*capillary,.49,1.37);
      float3 glow=luminous*roll*(.14+.86*lit)*(1.-.93*shelter);
      result+=glow;
      result+=float3(.096,.138,.151)*pow(1.-facing,3.)*lit*(1.-mask);
      result+=float3(.054,.053,.039)*energy*(.21+.79*lit);
      result*=1.-.41*bank;
      result*=1.-.224*shelter;
      result*=1.-.11*under;
    }
    // At altitude keep the moat below the walls in value. Filter the small wave facets
    // towards a diffuse bank reflection and apply the same aerial extinction as the land.
    if(a.eye.z>55.f && !puddle) {
      float strip=smoothstep(.08,.9,noise(p.xy*.044+t*.006));
      float3 bankColour=mix(float3(.156,.207,.185),float3(.283,.314,.291),strip);
      float3 wide=mix(bankColour,clamp(result,0.f,1.f),.22);
      float3 veil=mix(float3(.691,.646,.606),float3(.735,.714,.733),.51);
      float mist=1.-exp(-.000385*dist);
      wide=mix(wide,veil,mist);
      return float4(mix(mix(result,sky,1.-exp(-dist*.0015)),wide,smoothstep(55.f,108.f,a.eye.z)),.965);
    }
    return float4(mix(result,sky,1.-exp(-dist*.0015)),.965);
  }
  if(k==9||k==13||k==14||k==16){
   // Frequency-limited aggregate, in world metres.
   float fineLod=1.-smoothstep(.010,.065,du);
   float midLod=1.-smoothstep(.087,.56,du);
   c*=1.+.27*(noise(uv*2.)-.5)*midLod+.205*(noise(uv*.24)-.5);
   if(k==9){
    c*=.928+.24*(noise(uv*38.16)-.5)*(1.-smoothstep(.002,.021,du));
    if(p.z>6.5){
      float2 slopeXY=float2(p.x+.56*p.z-.34*p.y,p.y+.24*p.x-1.42*p.z);
      float cut=noise(slopeXY*.008)*.37+.31*noise(slopeXY*.024)+.22*noise(slopeXY*.081)+.1*noise(slopeXY*.186);
      float frameRidge=smoothstep(.3,.69,cut+.13*(n.z-.67));
      float dry=smoothstep(.36,.67,noise(p.xy*.0032)+.22*(1.-n.z));
      float3 mineral=mix(float3(.152,.197,.147),float3(.38,.321,.232),dry);
      c=mix(c,mineral,.36)*(.51+.84*frameRidge);
      c*=mix(float3(.88,.981,1.05),float3(1.12,1.014,.808),smoothstep(.1,.9,cut));
      n=normalize(n+float3(.3,.2,-.15)*(cut-.5));
    }
   }
   if(k==16||k==13){
    float2 twig=float2(p.x+.41*p.y,p.z-.62*p.y);
    float leaf=.5+.46*(noise(twig*2.67)-.5)*midLod+.33*(noise(twig*9.64)-.5)*fineLod+.21*(noise(twig*16.29)-.5)*fineLod;
    float canopy=noise(twig*.24)*.57+noise(twig*.63)*.26+noise(twig*1.48)*.17;
    float value=mix(canopy,leaf,.50*midLod);
    float scatter=smoothstep(.278,.704,value);
    float autumn=smoothstep(.42,.64,noise(p.xy*.039)+.33*(canopy-.5));
    n=normalize(n+float3(.19,.27,.56)*(scatter-.5));
    c*=mix(float3(.603,.809,.701),float3(1.032,.891,.569),autumn)*(.62+.58*scatter);
   }
  }
  if(k==10){
   float2 tc=uv+float2(p.z*.11,p.x*.061);
   float mott=noise(tc*4)*.47+noise(tc*19)*.35+noise(tc*62)*.18;
   c*=.51+.52*mott;
   c=mix(c,c*float3(.59,.71,.34),smoothstep(.48f,.77f,mott));
   glossy=.12+.17*worn;
   filmWet=an.z>.7?.32*smoothstep(.28,.75,worn):0;
  }
  if(k==12&&abs(n.z)<.2){
   float2 uv2=uv/float2(3,3.11);float2 st=abs(fract(uv2)-.5);
   float2 px=max(fwidth(uv2),float2(.004));
   float2 pwin=1.-smoothstep(float2(.293,.28)-.59*px,float2(.293,.28)+.59*px,st);
   float light=1.-smoothstep(.32,.91,length(px));
   c*=mix(float3(.865),mix(float3(1.),float3(.36,.45,.53)+.34*hash(floor(uv2)),pwin.x*pwin.y),light);
   c*=1.-.24*smoothstep(.47-.56*px.y,.47+.56*px.y,st.y)*light;
  }
 }
 if(floorStone&&oldn.z>.74){
  // No image-forming reflection on unpolished court brick or stone. Darkening follows soil.
  float patina=smoothstep(.31,.76,worn+.16*(noise(p.xy*.127)-.5));
  filmWet=0.;
  glossy=k==6?.031:.022;
  c*=paving?1.-.082*patina:.947-.07*patina;
  if(paving&&laidFlags)c*=mix(.81,1.,smoothstep(.77,.99,oldn.z));
 }
 if(a.info.w==2&&a.eye.z<5){
    under*=.29;
    float pattern=noise(p.xy*2.1+float2(-.12,.06)*t)*.65+noise(p.xy*5.6)*.35;
    lit=max(lit,.86*smoothstep(.24,.72,pattern+.25*(p.x+36)));
    if(k==10){
      float film=smoothstep(.355,.503,p.z);
      float sheen=smoothstep(.26,.72,noise(p.xy*5)*.7+.3*noise(p.xy*59));
      c*=float3(1.18,1.111,1.04);
      glossy+=film*(.19+.33*sheen);
      lit=max(lit,film*(.47+.53*pattern)*smoothstep(-.46,.39,p.x+36+.38*pattern));
    }
    if(k==9||k==13||k==14){
       float2 foot=p.xy-float2(-36,327);
       float shade=smoothstep(.83,1.46,max(abs(foot.x),abs(foot.y)));
       float dap=noise(p.xy*.78+t*.017)*.75+noise(p.xy*2.8)*.25;
       c*=float3(.89,.89,.78)*(.68+.32*shade)*(.63+.49*smoothstep(.35,.62,dap));
       lit*=.27+.73*smoothstep(.3,.76,dap);
    }
    if(puddle)c+=float3(.21,.18,.145);
    if(k==0&&length(p.xy-float2(-35.85,326.43))<.22){lit=max(.85f,lit);c*=.94;}
 }
 // In the extreme closeups, vary colour and the highlight normal independently.
 // Millimetre inclusions are keyed to object space. Fade them before undersampling.
 if(((shot>=69&&shot<86)||(shot>=15&&shot<55)||(shot<15&&a.info.w==1))&&dist<9. && (k==2||k==1||k==3)){
    float3 coord=p-float3(28.,324.,17.);
    float2 seed=float2(.61*coord.x-.787*coord.y+.221*coord.z,.23*coord.x+.413*coord.y+coord.z);
    float2 uvA=seed*float2(313.,292.);
    float2 uvB=float2(coord.x+.477*coord.z-.21*coord.y,coord.y+.77*coord.z)*116.;
    float physicalPixel=max(length(fwidth(seed)),dist*2.*a.r.w/a.info.x);
    float detailFade=(1.-smoothstep(.00115,.0052,physicalPixel))*(1.-smoothstep(6.,9.,dist));
    float microFade=1.-smoothstep(.00027,.00114,physicalPixel);
    constexpr sampler aniso(coord::normalized,filter::linear,mip_filter::linear,address::repeat,max_anisotropy(4));
    uint scan=k==2?4u:k==1?3u:7u;
    float2 coords=k==1?seed*float2(1.2,5.4):seed*float2(4.53);
    float3 grain=bank.sample(aniso,coords,uint(scan*2u)).rgb;
    float3 grainNormal=bank.sample(aniso,coords,uint(scan*2u+1u)).rgb*2.-1.;
    float sc=clamp(dot(grain,float3(.285,.602,.113))*255./means[scan],.49f,1.55f)-1.;
    float agate=noise(uvA)*.47+noise(uvB)*.32+mix(.5,noise(uvA*2.8),microFade)*.21;
    float pinholes=smoothstep(.67,.828,agate);
    float speck=(noise(uvB*.48)-.5)*.33+(noise(uvA*3.72)-.5)*.67*microFade;
    float grit=sin(7.*seed.x+noise(uvB*.074)*9.);
    float variation=(sc*(k==2?.353:.254)+(agate-.5)*.217-pinholes*.32+speck*.189+grit*.026)*detailFade;
    if(k==3)variation*=.50;
    if(k==2) {
      float bed=.56*noise(float2(seed.x*7.,seed.y*92.))+.44*noise(seed*43.);
      float mineral=smoothstep(.61,.87,bed);
      c*=mix(float3(.975,1.001,1.044),float3(1.086,1.045,.994),mineral);
      c*=.909+.174*bed;
      glossy=.037+.036*(1.-roughness);
    }
    c*=max(.39,1.+variation);
    float3 surface=float3(grainNormal.xy,agate-.5);
    n=normalize(n+surface*detailFade*(k==2?.37:k==1?.234:.093));
    glossy*=1.-.45*pinholes*detailFade;
 }
 float nl=saturate(dot(n,sun));
 float3 H=normalize(sun-d);
 float nv=saturate(dot(n,-d));
 float graz=1.-nv;
 float wet=pow(graz,4.f);
 float contact=smoothstep(.015,.98,ao);
 bool park=a.info.w==2&&a.eye.z<5;
 bool detail=(shot>=69&&shot<73)||(shot>=77&&shot<86);
 // Cool skylight is reduced under a covered walkway. The lower hemisphere is
 // warmed by the stone court. Keep light values above white until the lens pass.
 float cavity=1.-contact*((k==9||k==13||k==14)?.49:.78);
 float upward=.5+.5*n.z;
 float3 skylight=mix(float3(.31,.37,.43),float3(.40,.456,.52),dawn);
 float skyWindow=(.4+.96*upward)*(.91+.14*dot(n,normalize(float3(-.47,-.86,.19))));
 float3 indirect=skylight*skyWindow*(1.-.427*under)*cavity;
 float3 bounce=float3(.285,.164,.092)*(.4+under*.74)*(1.-.72*n.z)*(.44+.56*cavity);
 float3 sunColour=mix(float3(1.66,1.152,.698),float3(1.53,1.163,.776),dawn);
 float cloud=0;
 if(!park){
    float2 cast=p.xy-sun.xy*p.z/sun.z;
    cloud=noise(cast*.0134+t*.003)*.52+noise(cast*.048-t*.003)*.3+.18*noise(cast*.167);
    lit*=.57+.43*smoothstep(.22,.635,cloud);
 }
 if(k==7||k==15){
   c*=float3(.815,.866,.773);
   float hue=noise(p.xy*.68)*.32+noise(p.xy*.149)*.68;
   c*=mix(float3(.946,.856,.87),float3(1.084,1.071,.957),hue);
   glossy=.29;
 }
 if(k==1||k==2){indirect*=1.08;bounce*=1.08;}
 if(k==1){
    // Vermilion lacquer has a darker red substrate and broad, low contrast wear.
    float pigment=smoothstep(.04,.34,c.r-c.g);
    float grit=noise(float2(uv.x*6.2,uv.y*.422))*.33+.45*noise(uv*.991)+.22*noise(uv*4.51);
    c*=mix(float3(.997,.974,.96),float3(.981,.949,.866),pigment);
    c*=.898+.183*grit;
    glossy*=.90+.44*grit;
    if(a.info.w==1&&p.z>5.1&&shot<15.){
      float fill=smoothstep(-36.8,-35.2,p.x);
      indirect+=float3(.15,.11,.077)+.55*fill*fill*float3(1,.63,.36);
      c+=float3(.049,.024,.01)*fill;
    }
    if(p.y>310.&&p.y<380.&&dist<49.){
      float closeWood=1.-smoothstep(27.,49.,dist);
      float stripe=noise(float2(uv.x*.95,uv.y*2.67))*.65+noise(uv*4.5)*.35;
      bounce+=float3(.238,.144,.082)*(.42+.58*stripe)*smoothstep(-.2,.7,-n.y)*closeWood;
      float erosion=smoothstep(.62,.84,noise(uv*21.3)*.68+.32*mix(noise(uv*108.),.5,smoothstep(.002,.008,du)))*(1.-smoothstep(.012,.05,du));
      c*=1.-.146*erosion*closeWood;
    }
 }
 if(k==2&&abs(p.y-39)<12&&p.z>-.7){
    float streak=.44*noise(p.xy*float2(4.11,.14))+.56*noise(p.xy*float2(.58,.98));
    c*=.767+.228*streak;
 }
 if(k==13||k==14||k==16){
   float translucent=pow(saturate(dot(d,sun)),4.);
   nl=.18+.8*abs(dot(n,sun));
   sunColour+=float3(.79,.85,.23)*translucent;
   if(k==16){c*=.893;sunColour*=float3(1.01,1.04,.94);}
 }
 if(k==9)indirect*=1.-.24*smoothstep(2.,16.,p.z);
 if(k==0){indirect+=.041;sunColour*=1.01;}
 if(park&&k==3&&p.z>.426&&length(p.xy-float2(-35.85,326.43))<.22){
    float fresnel=pow(graz,2.2f);
    float beam=pow(saturate(dot(n,normalize(float3(-.56,-.1,.92)))),24.);
    c=mix(float3(.604,.463,.234),float3(.164,.155,.123),fresnel);
    indirect+=float3(1.,.84,.411)*(.431+.27*fresnel)+beam*3.2;
    glossy=1.21;
 }else if(park&&k==3){
    glossy=.84;c*=.51;
    c+=float3(1.,.826,.527)*pow(saturate(dot(n,H)),14.);
 }
 if(shot>=55&&shot<69 && (k==1||k==2||k==3||k==7||k==15)) {
   float pool=.5+.5*sin(p.x*.14+1.5);
   sunColour*=1.05+.27*pool;
   if(k==7||k==15)glossy*=1.04;
 }
 if(shot>=15&&shot<33 && a.eye.y> -55.){
    // Broad reflected key cuts off below the lip of the tunnel.
    float mouth=exp(-.077*abs(p.y+21.));
    float shade=smoothstep(-1.4,1.6,-(p.y+26.)+.82*(p.x-48)+.66*p.z);
    lit*=.28+.68*shade;
    if(k==4||k==2||k==1)lit=max(lit,.39*nl);
    if(k==17)lit*=.58;
    if(k==1||k==4||k==2)c*=.95;
    if(k==17||k==0)bounce+=float3(.056,.045,.045);
    float lateral=smoothstep(-.26,.88,dot(n,float3(-.85,.05,.34)));
    float spill=.14+.86*mouth;
    bounce+=float3(.246,.128,.052)*lateral*spill;
    if(k==4)c*=1.16;
    if(k==5||k==6)c*=.82;
    if(k==17||k==0){
      float3 back=normalize(float3(-.69,.69,.32));
      c+=float3(.147,.082,.041)*pow(graz,2.2)*(.18+1.3*saturate(dot(n,back)));
      indirect+=float3(.125,.134,.137)*(.6+mouth);
    }
 }
 if(k==17){
    float edge=pow(graz,2.);
    c*=float3(.754,.843,.913);glossy=.018;
    indirect+=.056+.11*edge;
    float fiber=pow(saturate(dot(n,H)),7.)*(.53+.47*edge);
    bounce+=float3(.16,.129,.095)*fiber;
 }
 if(park){
   indirect*=float3(.95,.948,.892);
   bounce*=.47;
   if(k==10){
     float f=smoothstep(-.64,.48,p.x+36+(p.z-.33)*1.83);
     float r=smoothstep(.39,.51,p.z+.016*noise(p.xy*31));
     nl=max(nl,r*(.22+.28*f));
     lit*=.95+.145*r;
     if(a.eye.z<.95) {
       float band=smoothstep(-.107,.13,p.x+35.93-.71*(p.y-326.47)+.06*(noise(p.xy*9)-.5));
       lit*=.37+.57*band;glossy*=.82;
     }
     indirect*=.93+.28*f;
   }
   if(k==0&&length(p.xy-float2(-35.85,326.43))<.22){
      nl=max(nl,.50f);c*=float3(.893,.79,.56);sunColour*=.96;indirect+=.21;
      float vein=noise(p.xy*317.5);
      float var=.42*noise(p.xy*79.)+.38*noise(p.xy*224.)+.20*vein;
      c*=mix(float3(.863,.742,.527),float3(1.02,1.018,1.),smoothstep(.213,.64,var));
      c*=.964+.071*vein;
      indirect+=float3(.22,.133,.048)*(.55+.45*saturate(dot(d,sun)));
      glossy=.12;
   }
   if(k==13||k==14){
     sunColour*=.55;indirect*=.91;
     if(k==14&&dist<6.3) {
       float nearGem=(1.-smoothstep(4.,6.3,dist))*smoothstep(-.02,.37,p.z)*smoothstep(-36.64,-35.27,p.x);
       sunColour+=float3(.52,.57,.17)*nearGem;
       nl+=.26*nearGem;
     }
     float side=pow(saturate(dot(d,sun)),6.);
     if(k==14)bounce+=float3(.33,.368,.11)*side*(.43+.57*noise(p.xy*7))*smoothstep(.0,.13,p.z);
   }
   if(k==0||k==1){
     float bark=smoothstep(.56,1.,length(p.xy-float2(-36,327)));
     float2 longitudinal=float2(p.x*18+p.y*13-p.z*2,p.z*4.);
     c*=1+bark*(((noise(longitudinal)-.5)*.47+(noise(uv*84)-.5)*.41));
   }
 }
 // Close-set light control. Feathered, world-anchored muslin returns light
 // from the white stairs into the east bay. No screen-space tint.
 if(shot>=69 && shot<73 && abs(p.y-308.19)<1.1 && p.z>1.65 && abs(p.x-16.33)<4.6) {
   float nd=dot(n,normalize(float3(.54,.79,.036)));
   float easeIn=exp(-.136*(p.x-16.33)*(p.x-16.33));
   indirect+=float3(.253,.251,.236)*(.33+.67*smoothstep(-.2,.85,nd))*(.34+.66*cavity)*easeIn;
   bounce+=float3(.089,.053,.029)*saturate(-n.z);
   c*=.94+.084*noise(uv*24);
 }
 if(shot>=77.&&shot<81.&&p.z>12.8&&dist<13.5){
   float3 panel=normalize(float3(30.55,322.7,13.12)-p);
   float3 strip=normalize(float3(23.66,323.60,15.02)-p);
   float3 follow=normalize(float3(.71,-.458,-.725));
   float aperture=.38+.62*cavity;
   float fall=exp(-.099*dot(p-float3(28.,325.95,15.741),p-float3(28.,325.95,15.741)));
   float rim=pow(saturate(dot(reflect(d,n),strip)),6.);
   float edge=pow(saturate(dot(n,follow)),3.);
   float open=saturate(dot(n,panel)*.91+.14);
   float gap=smoothstep(-.24,.32,p.x*.322+p.z*.48-16.33+.092*noise(uv*3.2));
   bounce+=float3(.646,.572,.475)*open*aperture*fall;
   indirect+=float3(.219,.281,.296)*saturate(dot(n,strip))*fall*aperture;
   c+=float3(.098,.086,.062)*rim*fall*aperture;
   sunColour*=.86;
   lit*=.91;
   if(k==1){
     float mott=smoothstep(.12,.89,noise(uv*4.7)*.64+.36*noise(uv*28));
     float wear=smoothstep(.68,.934,.55*noise(uv*36)+.45*noise(uv*123));
     float2 grainDir=float2(p.x*7.6+p.y*8.2,p.z*102.);
     float grainV=noise(grainDir+.96*noise(uv*4.))-0.5;
     c=mix(c,float3(.403,.284,.171),.425*wear);
     c*=1.+.156*grainV*(1.-smoothstep(.002,.008,du));
     glossy=.068+.038*mott;
     float sheen=pow(saturate(dot(reflect(d,n),normalize(float3(.042,-.71,-.703)))),14.);
     c+=float3(.059,.076,.089)*sheen*cavity;
     c*=.84+.28*mott;
     if(in.col.g>in.col.r){c*=float3(1.,1.14,1.19);}
   }
   bounce+=float3(.48,.306,.141)*gap*edge*aperture;
 }
 if(shot>=81 && shot<86 && k==3 && dist<6.){
   float3 ref=reflect(d,n);
   float lamp=pow(saturate(dot(ref,normalize(float3(.63,-.45,.197)))),29.f);
   float bar=pow(saturate(dot(ref,normalize(float3(.32,-.73,.59)))),15.f);
   float longbar=pow(saturate(dot(ref,normalize(float3(.97,-.08,.16)))),92.);
   float gobo=noise(uv*2.+.61)*.68+noise(uv*5.13)*.32;
   float pit=pow(saturate((noise(uv*67.)*.57+mix(.5,noise(uv*333.),1.-smoothstep(.00041,.0016,du))*.43)),6.);
   // A ceramic glaze has warm body colour and a separate cool, nearly colourless sky reflection.
   float skyBand=smoothstep(-.13,.61,ref.z)*(1.-smoothstep(.57,.96,ref.z));
   float occl=.26+.74*cavity;
   float amber=.47*noise(uv*12.)+.27*noise(uv*26.)+.26*noise(uv*4.8);
   c*=float3(1.005,1.018,.846)*(.894+.21*gobo-.47*pit);
   c*=mix(float3(.823,.694,.67),float3(1.12,1.107,1.04),smoothstep(.13,.91,amber));
   c+=float3(.136,.186,.229)*skyBand*occl*(.19+.81*graz);
   c+=float3(.298,.336,.372)*pow(saturate(dot(ref,normalize(float3(.291,-.846,.422)))),91.)*occl;
   glossy*=.85;
   c+=float3(.93,.888,.816)*glossy*(lamp*.61+bar*.44+longbar*1.33)*(.21+.79*cavity);
   indirect+=float3(.107,.112,.123)*saturate(dot(n,float3(0.,-.81,.52)));
   sunColour*=float3(1.02,1.1,1.11);
 }
 if(paving && abs(oldn.z)<.82 && p.z<5.19){nl*=.32;glossy=.013;c*=.74;}
 if(k==7||k==15){
   // Use an axis-independent footprint, not abrupt derivative excursions
   // in the projected UV at each rolled side.
   float pitchPixel=dist*2.*a.r.w/(a.info.x*.32);
   glossy*=1.-.71*smoothstep(.032,.215,pitchPixel);
 }
 if(!park&&!detail&&a.info.w==1){
   float mass=(k==1||k==4||k==7||k==15||k==11||k==0)?1.f:0.f;

   float pale=(k==2||k==5||k==6)?.67:1.;


   float canopy=(k==16||k==9)?1.f:0.f;

   indirect*=mix(float3(1.),float3(.825,.906,.997),mass*.81+.39*canopy);
   bounce*=1.-.23*mass;
   sunColour*=float3(1.095,1.082,1.021)*(.85+.15*pale);
   if(k==1||k==0||k==11){
      float underEave=(.45+.55*under)*pow(saturate(-n.y),1.8);
      bounce+=float3(.148,.098,.063)*underEave*cavity;
   }
   if(k==4){
      float2 block=uv/float2(.43,.115);
      block.x+=.5*floor(block.y);
      float baked=hash(floor(block));
      float scale=smoothstep(.1,.92,baked)*(1.-smoothstep(.018,.14,du));
      float2 edgeDist=.5-abs(fract(block)-.5);
      float fillet=min(edgeDist.x*3.71,edgeDist.y);
      float shadowLine=(1.-smoothstep(.009,.064,fillet))*(1.-smoothstep(.008,.05,du));
      float weather=noise(uv*.881)*.48+noise(uv*2.78)*.23+noise(uv*.211)*.29;
      float damp=(1.-smoothstep(.11,1.97,p.z+.919*(weather-.5)));
      c*=mix(float3(.855,.918,.978),float3(1.027,1.001,.981),.79*scale+.18*weather);
      c*=.984+.24*(weather-.5)-.18*shadowLine;
      c*=mix(float3(1.),float3(.543,.641,.54),damp);
      c+=float3(.032,.029,.021)*smoothstep(.664,.806,weather)*(.19+.81*scale);
   }
   if(k==2)c*=float3(1.015,.998,.963);
   if(k==16||k==9){indirect*=float3(.87,.958,1.01);bounce*=.60;}
 }
 // Low warm sun, soft blue return from the shadow side. Project from world space.
 if(shot>=15&&shot<69 && a.info.w==1) {
   bool portal=shot<33;
   bool court=shot>=55;
   bool establishing=portal&&a.eye.y< -55.;
   if(portal||court||shot>=47){
      float lateral=p.x-.68*p.z+.28*p.y;
      float open=smoothstep(-.83,.59,sin(lateral*.098+.4)+.34*noise(p.xy*.23));
      float height=smoothstep(.03,15.,p.z);
      float facing=.45+.55*saturate(.21-n.y);
      if(k==4||k==2||k==1||k==11){
        float cut=smoothstep(-2.1,1.8, p.z-5.7-.137*p.x+1.85*sin(p.x*.136)+.46*(noise(p.xz*.23)-.5));
        float fall=portal?.23+.77*cut:.4+.6*open;
        if(k==1||k==11){
          c*=float3(1.071,.977,.924);
          bounce+=float3(.265,.134,.047)*fall*facing*cavity;
        }
        if(k==4){
          c*=float3(1.08,1.,.99);
          bounce+=float3(.691,.396,.175)*cut*(.48+.52*open)*facing*cavity;
          indirect*=float3(.87,1.,1.13);
        }
        if(portal&&k==2)bounce+=float3(.228,.145,.083)*fall*cavity;
        if(court&&k==2)c*=float3(1.019,1.045,1.08);
      }
      if(k==7||k==15){
        float glimmer=.55+.45*sin(p.x*.084+.67+cos(p.y*.27));
        float streak=.44+.56*smoothstep(-.53,.84,.8-glimmer+sin(.37*p.z));
        c*=float3(1.087,1.06,.941);
        bounce+=float3(.523,.333,.147)*(.60+.4*glimmer)*streak*cavity;
        glossy*=1.08;
      }
      if(k==17||k==0){
        bounce+=float3(.095,.046,.013)+float3(.578,.349,.143)*pow(saturate(n.x*.96+n.z*.34),3.);
      }
      if(p.z<.31&&k!=17&&k!=0&&k!=14){
        float swath=smoothstep(-.76,.91,sin(.218*p.y+.075*p.x+1.48)+.32*noise(p.xy*.34));
        float cut=exp(-.057*abs(p.y+(court?-262.:19.)-.35*p.x));
        float light=(.22+.78*swath)*cut;
        if(court)light*=.59;
        if(establishing)light+=.46*exp(-.027*abs(p.y+53.+p.x*.39));
        bounce+=float3(.912,.571,.289)*light*cavity;
      }
   }else if(shot>=40 && k==2){
      c*=float3(.904,.957,1.044);
      indirect*=float3(.96,1.025,1.131);
   }
 }
 // V8. Reflected stone light and filtered early light. The aperture on the
 // east wall projects a diagonal band onto the court in world coordinates.
 if(a.info.w==1 && shot>=15. && shot<112.){
   float3 neutral=float3(dot(c,float3(.237,.689,.074)));
   float elevation=smoothstep(.2,21.,p.z);
   if(k==1||k==11||k==4||k==3){
     c=mix(c,neutral,k==4?.28:.146);
     bounce*=float3(.764,.838,.922);
     float shade=smoothstep(.23,.87,under);
     indirect*=mix(float3(.899,.946,1.043),float3(.763,.811,.91),shade);
   }
   if(k==7||k==15){
     c=mix(c,neutral,.20);
     bounce*=.49;
     indirect*=.795;
     float hot=smoothstep(.28,.85,cloud);
     sunColour*=float3(1.22,1.19,1.12)*(.76+.48*hot);
   }
   if(shot>=55. && shot<73.){
     float distE=p.y-.392*p.x-292.5;
     float window=1.-smoothstep(6.3,21.,abs(distE));
     float across=smoothstep(-4.,4.,p.y+.18*p.x-277.);
     if(p.z<6. && (paving||k==2||k==0||k==17)){
       float opening=window*.83+.35*across;
       lit*=.27+.82*opening;
       bounce*=.59+.53*opening;
       indirect*=float3(.68,.82,1.02);
       if(paving||k==2){
          float pool=exp(-.00157*powr(abs(p.x-4.+.26*(p.y-284.)),2.));
          bounce+=float3(.876,.61,.299)*window*(.44+.56*pool)*max(.32,n.z)*cavity;
       }
     }
     if(k==2&&p.y>305.){
        float lip=pow(max(.0,dot(n,normalize(float3(.8,-.21,.415)))),3.);
        bounce+=float3(.64,.415,.215)*lip*cavity;
     }
     if(k==0||k==17){
       float rim=pow(1.-saturate(dot(-d,n)),2.15)*saturate(n.x*.85+n.z*.65);
       bounce+=float3(1.85,1.12,.56)*rim;
     }
     if(p.y>310.&&p.y<370.){
       float pool=exp(-.0021*p.x*p.x);
       if(k==1||k==11||k==4){
         indirect*=.795;
         bounce*=.75;
         bounce+=float3(.19,.097,.035)*pool*(1.-under*.69);
         sunColour*=1.23;
       }
       if(k==7||k==15){
         float stroke=.5+.5*cos(p.x*.098+1.85);
         float edge=powr(saturate(n.x*.86+n.z*.58),4.2);
         bounce+=float3(.44,.26,.08)*(.2+.8*stroke)*edge;
       }
     }
   }
   if(shot>=86.){
     float sweep=smoothstep(.27,.79,.69*noise(p.xy*.0031)+.31*noise(p.xy*.0072));
     float slope=saturate(dot(n,normalize(float3(.76,.42,.54))));
     float gold=.22+.78*smoothstep(-.22,.58,sin(p.y*.018-p.x*.004));
     sunColour*=.82+.67*sweep;
     indirect*=float3(.80,.886,1.01);
     if(k==7||k==15)bounce+=float3(.93,.595,.31)*cavity*(.13+.87*slope)*gold;
     if(k==9||k==16){
       float clear=smoothstep(580.,1210.,p.y);
       sunColour*=float3(1.26,1.09,.94);
       indirect*=float3(.72,.86,1.);
       c*=.845+.41*sweep;
       c=mix(c,neutral,.10*clear);
     }
   }
 }
 // Integrated lime weathering, contact stains and broken highlights on the east lane.
 if(a.info.w==1 && shot<55. && dist<193.){
    bool east=shot>=15.&&shot<33.&&a.eye.y> -55.;
    bool portal=shot>=33.&&shot<47.;
    if(east && p.y< -15. && p.x>35.){
       float2 proj=float2(.72*p.x+.48*p.y-1.04*p.z,.66*p.y-.13*p.x+.84*p.z);
       float tone=.62*noise(proj*.72)+.27*noise(proj*1.87)+.11*noise(proj*4.41);
       float band=smoothstep(.385,.644,tone+.3*sin(proj.x*1.15+1.4));
       float window=smoothstep(.25,1.7,p.z+.38*(p.y+32.)+3.1);
       float rake=saturate(.56*max(.0,-n.x)+.57*max(.0,n.z)+.27);
       float strip=exp(-.042*powr(abs(p.y+32.7+.256*p.x-11.7-1.54*p.z),2.));
       float open=.12+.674*band+.28*window;
       float3 eastLight=float3(1.06,.783,.49)*rake*open*cavity;
       bounce+=eastLight*(.46+.47*strip);
       if(k==2||k==6||k==4)indirect+=float3(.086,.119,.155)*cavity;
       if(k==1||k==0||k==17)bounce+=eastLight*pow(1.-nv,2.)*.6;
       if(k==1)lit*=.64+.36*band;
       if(k==17)c*=float3(.84,.87,.91);
       if(k==1)c*=.93;
       if(p.z<.24 && paving){
         float wear=noise(p.xy*float2(1.1,.107))*.75+.25*noise(p.xy*.92);
         c*=.837+.347*wear;
         bounce+=float3(.439,.273,.121)*strip;
       }
    }
    if((k==2||k==4)&&dist<52.){
       float2 face=float2(.786*p.x+.617*p.y+.071*p.z,p.z+.05*p.y);
       float grain=.55*noise(face*2.183)+.23*noise(face*7.44)+.22*noise(face*14.);
       float bleed=.55*noise(face*float2(18.,1.34))+.45*noise(face*float2(53.,6.3));
       float dust=smoothstep(.546,.754,.69*grain+.31*bleed);
       float tide=(p.y>29.&&p.y<49.)?-1.37:0.;
       float verdigris=.64*dust*(1.-smoothstep(.04,.89,p.z-tide+.31*(grain-.44)));
       c*=mix(float3(1.),float3(.42,.52,.32),verdigris);
       c*=.943+.129*grain-.129*dust;
       c=mix(c,float3(dot(c,float3(.24,.64,.12))),.182);
       if(k==2){roughness=.85; glossy*=.615;}
    }
    if(k==1){
       float2 sand=float2(.68*p.x+.83*p.y+.038*p.z,p.z);
       float raw=.65*noise(sand*float2(13.6,1.62))+.35*noise(sand*float2(95.6,7.16));
       float marks=.42*noise(sand*4.1)+.3*noise(sand*15.3)+.28*raw;
       float resin=1.-smoothstep(.61,.748,marks);
       c*=.83+.27*raw;
       c=mix(c,c*float3(.74,1.13,1.63),1.-resin);
       float3 pearl=normalize(float3(-.88,.31,.33));
       float wet8=pow(saturate(dot(reflect(d,n),pearl)),22.);
       c+=float3(.165,.123,.093)*wet8*resin*cavity;
       glossy*=.926+.32*resin;
    }
    if(portal && p.y>16.){
      float fogBank=smoothstep(13.,39.,p.y);
      float stripe=.54+.46*cos(p.x*.19+.131*p.y+.14*p.z);
      float hot=exp(-.027*abs(p.x-18.))*(.42+.58*stripe);
      if(k==2||paving)bounce+=float3(.822,.567,.334)*hot*(.4+.6*fogBank)*cavity;
      if(k==1||k==11||k==4)bounce+=float3(.464,.275,.144)*hot*cavity;
      if(k==7||k==15)bounce+=float3(.591,.389,.153)*cavity*hot;
      if(k==17||k==0)bounce+=float3(.529,.29,.107)*pow(1.-nv,1.9);
    }
 }
 float3 key=sunColour*lit*nl;
 float power=k==3?51.:k==7||k==15?66.:k==10?110.:k==1?51.:paving?14.:77.;
 if(k==7||k==15)power=mix(power,23.f,smoothstep(.038,.151,dist*2.*a.r.w/(a.info.x*.32)));
 float halfcos=saturate(dot(n,H));
 float spec=pow(halfcos,power)+.125*pow(halfcos,15.);
 float3 reflectRay=reflect(d,n);
 float3 envLight=mix(float3(.79,.533,.32),float3(.55,.63,.74),smoothstep(-.17,.53,reflectRay.z));
 float reflectance=(.04+.96*wet)*glossy;
 float3 edgeLight=envLight*reflectance*cavity*(.64+.47*lit);
 float3 glint=float3(1.,.804,.513)*glossy*spec*lit*(1.34+2.97*wet);
 if(paving){glint*=.14;edgeLight*=.23;}
 if(detail){
    glint*=1.23;
    edgeLight+=envLight*glossy*pow(saturate(dot(reflectRay,normalize(float3(-.4,-.77,.21)))),7.)*.26;
 }
 if(k==7||k==15){
   if(shot>=86&&a.info.w==1){
     float raking=pow(saturate(dot(reflectRay,normalize(float3(.43,.773,.56)))),12.);
     float sweep=.37+.63*pow(saturate(n.z),4.);
     edgeLight+=float3(.192,.104,.041)*raking*sweep*cavity;
   }
   float sharp=pow(saturate(dot(reflectRay,normalize(float3(.57,.77,.28)))),18.);
   edgeLight+=float3(1.,.664,.321)*glossy*sharp*(.23+.77*lit);
 }
 if(k==16){
   float hills=smoothstep(1060.,1440.,p.y)*smoothstep(1120.,1740.,dist);
   key*=1.-.22*hills;
   indirect*=1.+.073*hills;
 }
 c=c*sqrt((indirect+bounce)*(indirect+bounce)+key*(key+.62*(indirect+bounce)))+glint+edgeLight;
 // Continuous extinction with distance. Keep local architecture distinct from the remote hills.
 float aerial=smoothstep(24.,109.,a.eye.z);
 float coast=smoothstep(610.,2250.,dist);
 float fog=mix(.00094,.00032,smoothstep(44.,680.,dist));
 fog=mix(fog,.00033+.000073*smoothstep(1300.,4700.,dist),coast);
 fog*=1.-.112*aerial;
 fog*=mix(1.,.813,smoothstep(14.f,98.f,p.z));
 if(park)fog=.016;
 if(shot>=15&&shot<69&&a.info.w==1)fog*=.69;
 float3 A=air(d,a);
 if((k==5||k==6)&&t<38){
  float2 v=p.xy-float2(48.f,-36.3+.918*max(0.f,t-18));
  c*=1-.33*exp(-dot(v,v)*8.8f);
 }
 if(floorStone && dist<41 && p.z<1.1){
   float shadowR=8;
   for(int i=1;i<=int(bodies[0].x);i++){
     float2 delta=p.xy-bodies[i].xy;
     shadowR=min(shadowR,dot(delta,delta));
   }
   c*=1.-.61*exp(-shadowR*7.8)*(1.-smoothstep(31.,41.,dist));
   filmWet*=smoothstep(.08,.37,shadowR);
 }
 float high=smoothstep(27.f,148.f,a.eye.z);
 A=mix(A,float3(.665,.691,.741),.29+high*.67);
 if(p.z>8.&&dist>680.)A=mix(A,float3(.616,.658,.736),.59*coast*smoothstep(8.,100.,p.z));
 // Fine joints at the bridge approach expose the horizontal support slab.
 // Shade the bedding as recessed mortar, including the narrow return below the flags.
 if(laidFlags&&p.y>-.1&&p.y<27.01&&p.x>8.99&&p.x<28.01&&shot>=35.f&&shot<40.f){
   float bed=p.y<21.f?.043:.052;
   float inside=1.-smoothstep(bed+.0007,bed+.0058,p.z);
   float amount=max(inside,.30*(1.-smoothstep(.60,.96,oldn.z)));
   float3 jointC=float3(.128,.124,.118)*(.95+.10*worn);
   c=mix(c,jointC,amount*smoothstep(35.,35.58,shot));
 }
 float haze=1-exp(-dist*fog);
 if(a.info.w==2&&a.eye.z<5){A=float3(.665,.669,.64);haze+=.018;}
 float clouds=noise(p.xy*.009+t*.009)*.68+noise(p.xy*.023-t*.015)*.22+noise(p.xy*.096)*.1;
 float mist=(.28+.33*high)*smoothstep(.18,.82,clouds)*smoothstep(33.f,215.f,dist)*exp(-max(p.z,0.f)*.053f);
 mist*=.29+1.41*smoothstep(.26,.74,clouds);
 if(a.info.w==1){
  float drift=noise(p.xy*.023+float2(.105,.042)*t)*.63+.37*noise(p.xy*.057+t*.022);
  float bank=smoothstep(.31,.82,drift)*exp(-.47*max(p.z,0.))*smoothstep(27.,108.,dist);
  mist+=bank*(.29+.19*high);
  if(shot>14.95&&shot<47.)mist+=smoothstep(14.,65.,dist)*exp(-.54*max(p.z,0.))*.17;
 }
 float3 vapour=mix(float3(.60,.65,.714),float3(1.,.779,.52),smoothstep(.21,.75,clouds));
 c=mix(c,A,saturate(haze));
 float lowValley=smoothstep(280.f,760.f,dist)*exp(-.021*max(0.f,p.z-16.f))*(.15+.60*clouds);
 mist=mist*.54+lowValley*.675;
 c=mix(c,vapour,saturate(mist*.345));
 if(dist>435.){
   // Depth-stratified breaks in the mist expose ridges and cover hollows.
   float band=.53*noise(p.xy*float2(.0023,.0072)+.03)+.29*noise(p.xy*.0114)+.18*noise(p.xy*.0212);
   float valley=smoothstep(435.,1125.,dist)*(1.-smoothstep(9.,78.,p.z-27.*(band-.45)));
   float stratum=.76*valley*smoothstep(.275,.768,band);
   float ridge=smoothstep(25.,122.,p.z)*smoothstep(760.,1500.,dist);
   c*=mix(float3(1.),float3(.72,.831,.979),ridge*.82);
   float3 air8=mix(float3(.54,.599,.663),float3(1.03,.83,.628),smoothstep(-.42,.53,d.x+.34*band));
   c=mix(c,air8,stratum*.77);
 }


 if(a.info.w==2&&a.eye.z<5)c+=float3(.038,.021,.008)*saturate(p.z-.35);
 // Reserved alpha above one flags static ceramics in the half-float
 // attachment. Neutral for wetness, motion blur and full-opacity reads.
 float tag8=(k==7||k==15)&&in.rig<.5?.42f:0.f;
 return float4(max(c,0.f),min(in.rig>.5?.965f:1.f,1-.88*filmWet)+tag8);
}
struct Quad{float4 p[[position]];float2 uv;};
vertex Quad full(uint id[[vertex_id]]){float2 p=float2(id==1?2:0,id==2?2:0);return {float4(p*float2(2,-2)+float2(-1,1),0,1),p};}
fragment float4 film(Quad in[[stage_in]],constant Frame&a[[buffer(0)]],texture2d<float> src[[texture(0)]],depth2d<float> dp[[texture(1)]],texture2d<float> aux[[texture(2)]],texture2d<float> matte[[texture(3)]],depth2d<float> sh[[texture(4)]],texture2d<float> mirror[[texture(5)]],texture2d<float> dawnSky[[texture(6)]]){
 constexpr sampler s(coord::normalized,filter::linear,address::clamp_to_edge);
 float2 uv=in.uv,v=uv*2-1;float3 dir=normalize(a.f.xyz+v.x*a.r.xyz*a.r.w-v.y*a.u.xyz*a.u.w);
 float4 raw=src.sample(s,uv);float3 sky=air(dir,a);
 if(a.ctrl.x>1.5){
    float val=raw.a==0?.87:raw.r;
    if(a.ctrl.z>0){
       float x=a.f.w<15?smoothstep(9.26,11.74,a.f.w):smoothstep(105.5,110.5,a.f.w);
       val=mix(val,aux.sample(s,uv).r,a.ctrl.w>0?a.ctrl.w:x);
    }
    return float4(val,val,val,1.);
 }
 if(raw.a==0){
    float az=atan2(dir.x,dir.y);
    // Use an unobstructed section of the sunrise map, locked to each set.
    float shift=(a.sx.w>=69 && a.sx.w<86)?1.38:(a.sx.w>=40&&a.sx.w<47?1.:.09);
    float2 coord=float2(.718+(az+shift)*.171,.782-asin(clamp(dir.z,-1.f,1.f))*.667);
    float3 cloud=dawnSky.sample(s,clamp(coord,float2(.532,.025),float2(.916,.791))).rgb;
    float3 mapped=pow(cloud/(cloud+.93),float3(.46));
    float lum=dot(mapped,float3(.27,.59,.14));
    sky=mix(sky,mix(float3(lum),mapped,.61)*float3(1.012,.974,.983),.91*smoothstep(-.024,.107,dir.z));
    if(a.sx.w>=33&&a.sx.w<86)sky*=float3(.989,.977,.952);
    if(a.sx.w>=15&&a.sx.w<86&&a.info.w==1){
      float h=smoothstep(.06,.47,dir.z);
      float2 plane=dir.xy/max(dir.z+.046,.045)*float2(1.05,1.53);
      float drift=.003*a.sy.w;
      float layer=.54*noise(plane*1.73+drift)+.27*noise(plane*3.96+drift)+.13*noise(plane*9.54)+.06*noise(plane*16.5);
      float mist=smoothstep(.29,.77,.85*layer+.11*noise(plane*32.)+.04*noise(plane*59.));
      float3 tones=mix(float3(1.16,.828,.582),float3(.314,.434,.543),h);
      float3 dome=mix(tones,float3(.954,.803,.694),mist*(.17+.65*h));
      sky=mix(sky,dome,.737);
    }
 }
 float3 c=raw.a>0?raw.rgb:sky;
 constexpr sampler nd(coord::normalized,filter::nearest,address::clamp_to_edge);
 float w=1./a.info.x;float t=a.f.w;float shot=a.sx.w;
 bool park=a.info.w==2&&a.eye.z<5;
 bool insert=(a.eye.x>31.f&&a.eye.x<34.f&&shot>40&&shot<47)||(shot>=69&&shot<73)||(shot>=77&&shot<86);
 bool entry=shot>=15&&shot<33;
 float z=a.eye.w/max(.000001f,dp.sample(nd,uv));
 float2 ar=float2(1,1.77778);
 float3 ray=a.f.xyz+v.x*a.r.xyz*a.r.w-v.y*a.u.xyz*a.u.w;
 float3 point=a.eye.xyz+ray*z;
 // Reproject the static environment through a 165 degree virtual shutter.
 float3 v0=point-a.pe.xyz;
 float2 old=.5+.5*float2(dot(v0,a.pr.xyz)/a.pr.w,-dot(v0,a.pu.xyz)/a.pu.w)/max(.01f,dot(v0,a.pf.xyz));
 float2 velocity=clamp(old-uv,float2(-.016),float2(.016));
 float2 dpix=ar*w;
 // FLIP and puddle reflections are handled in the surface shader. No reflected pass
 // is composited across the court or through partially covered silhouettes.
 if(length(velocity)>w*.42 && raw.a>.01){
  // Repeated 32 cm tiles can cross half a row per frame in flight.
  // Lengthen the shutter on ceramic interiors approaching that rate.
  float sweep8=raw.a>1.28?smoothstep(.22,.56,length(velocity*float2(1.,.5625))*z*2.*a.r.w/.32):0.f;
  float3 blur=c;float weights=1;
  for(int i=-3;i<=3;i++){
   if(i==0)continue;
   float2 pos=uv+velocity*(i*(.074+.092*sweep8));
   float4 val=src.sample(s,pos);
   float factor=.955*smoothstep(w*.42,w*1.5,length(velocity))*(1-.88*saturate((1-raw.a)*2));
   if(val.a<1.22)factor*=1.-.91*sweep8;
   blur+=(val.a>0?val.rgb:sky)*factor;weights+=factor;
  }
  c=blur/weights;
 }
 float rays=0;
 if(a.eye.z<34&&!insert){
  float forward=saturate(dot(dir,a.sun.xyz));
  float maxDepth=min(z,a.centre.w*.48);
  float seed=fract(52.982f*fract(dot(in.p.xy,float2(.06711056,.00583715))));
  for(int i=0;i<24;i++){
   float d=maxDepth*(i+seed)/24;
   float3 P=a.eye.xyz+ray*d;
   float3 st=shadow(P,a);
   float L=sh.sample(nd,float2(st.x,1-st.y));
   float strength=(1-smoothstep(.41,.5,max(abs(st.x-.5),abs(st.y-.5))));
   rays+=strength*float(L>=st.z)*(.20+.8*exp(-.11*abs(P.z)));
  }
  float closeup=float(a.info.w==2&&a.eye.z<5);
  rays*=min(1.,maxDepth*(closeup?.12:.019))*(.038+.164*forward*forward+.122*closeup+.062*float(entry))/24.;
 }
 if(raw.a>.01&&z<416){
  float occ=0;
  float rad=clamp(.47/(z*a.r.w),.003f,.023f);
  for(int i=0;i<12;i++){
   float angle=i*2.39996f;float2 at=uv+float2(cos(angle),sin(angle))*ar*rad*((i+.7)/12);
   float oz=a.eye.w/max(.000001f,dp.sample(nd,at));
   float diff=(z-oz)/max(.02f,z*rad*a.r.w*2);
   occ+=smoothstep(.042f,.33f,diff)*(1-smoothstep(.75f,3.1f,diff));
  }
  c*=1-(insert?.047:.043)*occ*(1.-smoothstep(232.,416.,z));
 }
 // Thin-lens-like CoC in screen widths, with foreground rejection at silhouettes.
 bool shoulders=shot>=55.&&shot<61.&&a.eye.x>7.;
 if(park||insert||entry||shoulders){
  float focus=a.ctrl.y;
  if(park&&a.eye.z>.94)focus=dot(float3(-35.89,326.59,.494)-a.eye.xyz,a.f.xyz);
  if(entry&&a.eye.y> -55.)focus=length(a.eye.xyz-float3(48,-36.30+max(0.f,t-18)*.918,1.295));
  if(shoulders)focus=mix(7.94,2.96,smoothstep(71.9,78.,a.sy.w));
  float coc=abs((z-focus)/max(z,.15f));
  float amount=insert?(shot>=77&&shot<81?.0039:.00545):park?.0069:.0026*smoothstep(20.,28.,t);
  if(shoulders)amount=.0049+.0012*smoothstep(75.,78.,a.sy.w);
  float blur=min(.0073f,amount*max(0.,coc-(park?.092:.027)));
  if(blur>max(.00016f,w*.42f)){
    float3 acc=0;float valid=0;
    float3 sum=c;float weights=1;
    int count=insert?68:park?59:shoulders?42:15;
    for(int j=0;j<count;j++){
     float angle=j*2.39996;float2 off=float2(cos(angle),sin(angle))*sqrt((j+.5)/count)*blur*ar;
     float4 cr=src.sample(s,uv+off);float depth=a.eye.w/max(.0000001f,dp.sample(nd,uv+off));
     float take=z>focus?smoothstep(.89*focus,1.08*focus,depth):1;
     float3 cc=cr.a>0?cr.rgb:sky;
     take*=1.+.79*smoothstep(.56,1.2,dot(cc,float3(.3,.6,.1)));
     sum+=cc*take;weights+=take;
    }
    float mixBlur=smoothstep(.4,1.51,blur/w);
    c=mix(c,sum/weights,mixBlur);
  }
 }
 float3 glow=0;
 for(int i=0;i<8;i++){
  float2 df=float2(cos(i*2.4),sin(i*2.4))*ar*(.002+.011*i/8);
  float4 c2=src.sample(s,uv+df);
  glow+=max(float3(0),(c2.a>0?c2.rgb:sky)-.63);
 }
 c+=glow*float3(.014,.012,.009);
 float vign=dot(v,v);
 if(park){
    float dist=min(17.f,z);
    if(a.eye.z<.95&&z>1.88){
      float farDepth=0;
      for(int m=0;m<16;m++){
        float2 off=float2(cos(m*2.39996),sin(m*2.39996))*sqrt((m+.5)/16.)*.0068*ar;
        farDepth+=clamp(a.eye.w/max(.0000001f,dp.sample(nd,uv+off)),1.88f,17.f);
      }
      dist=mix(dist,farDepth/16.,smoothstep(1.88,2.52,z));
    }
    float flick=0;
    float3 axis=normalize(float3(.67,.86,.417));
    // Finite bands of airborne mist under a moving, perforated canopy.
    float2 uv0=a.eye.xy+axis.xy*((4.4-a.eye.z)/axis.z);
    float2 dv=dir.xy-axis.xy*dir.z/axis.z;
    float seed=fract(52.982f*fract(dot(in.p.xy,float2(.06711056,.00583715))));
    for(int j=0;j<33;j++){
       float travel=(j+seed)*dist/33;
       float2 pos=uv0+dv*travel;
       float wind=.042*sin(t*.58+pos.x);
       float gaps=.56*noise(pos*.99+wind)+.27*noise(pos*2.18+wind)+.17*noise(pos*4.48);
       float lane=dot(pos-float2(-32,332),float2(.89,-.452));
       float broad=noise(float2(1.9*lane,.91+wind));
       float slats=noise(float2(5.9*lane,.17+wind));
       float gates=.62*gaps+.25*broad+.13*slats;
       float density=smoothstep(.51,.64,gates)*smoothstep(-37.4,-35.,a.eye.x+travel*dir.x+1.35*(a.eye.z+travel*dir.z));
       flick+=density;
    }
    float sunlight=pow(saturate(dot(dir,a.sun.xyz)),3.);
    c+=float3(1.31,1.05,.648)*(flick/33.)*(1-exp(-dist*.18))*sunlight;
    float vap=smoothstep(4.,13.,dist);
    c=mix(c,float3(.699,.714,.698),vap*.22);
    c+=float3(.43,.285,.14)*vap*pow(saturate(dot(dir,a.sun.xyz)),9.);
 }
 if(entry&&a.eye.y> -55.){
    float spread=smoothstep(4.,37.,z)*(1-smoothstep(0.,.57,abs(uv.x-.59)));
    c+=float3(.057,.043,.036)*spread;
 }
 if(shot>=33&&shot<40){
    float dist=min(90.f,z);
    float3 axis=normalize(float3(-.55,.79,.316));
    float2 origin=a.eye.xy+axis.xy*((12.-a.eye.z)/axis.z);
    float2 dv=dir.xy-axis.xy*dir.z/axis.z;
    float mist=0;
    for(int i=0;i<22;i++){
       float travel=(i+.5)*dist/22.;
       float2 at=origin+dv*travel;
       float factor=smoothstep(.465,.76,.68*noise(at*.087)+.32*noise(at*.246));
       mist+=factor*exp(-.29*abs(a.eye.z+travel*dir.z-.59))*smoothstep(13.,30.,travel);
    }
    c+=float3(.381,.244,.126)*(mist/22.)*(.26+pow(saturate(dot(dir,axis)),6.));
 }
 // Atmospheric perspective towards a luminous bank of cloud. Depth and height
 // limit the veil to the space behind the first row of officials.
 if(shot>=15 && shot<69 && a.info.w==1){
    bool gate=shot<33;
    bool front=gate&&a.eye.y< -55.;
    bool hall=shot>=55;
    float3 bank=normalize(front?float3(.386,1.,.368):gate?float3(-.991,1.,.478):hall?float3(.381,1.,.281):float3(.367,1.,.18));
    float alignment=saturate(dot(dir,bank));
    float falloff=pow(alignment,22.);
    float halo=pow(alignment,195.);
    float deep=smoothstep(1.5,front||hall?57.:23.,z);
    float glow=falloff*(.055+.12*deep)+(.115+.19*deep)*halo;
    float visible=smoothstep(241.,440.,z);
    float flare=(.48*halo+.31*pow(alignment,768.)+2.13*pow(alignment,23800.))*visible;
    float strength=front?1.18:gate?.39:hall?.94:shot<40?.64:.14;
    c+=float3(1.,.627,.271)*(glow+flare)*strength;
    bool reveal=hall&&abs(a.eye.x)<.8;
    if(reveal){
       // Occluded sun core. The light opens above the east roof on the crane move.
       float2 sunXY=.5+.5*float2(dot(bank,a.r.xyz)/a.r.w,-dot(bank,a.u.xyz)/a.u.w)/max(.01,dot(bank,a.f.xyz));
       float2 delta=(uv-sunXY)/ar;
       float R=length(delta);
       float lift=smoothstep(1.65,5.39,a.eye.z);
       float star=powr(abs(cos(4.*atan2(delta.y,delta.x)+.32)),18.);
       float leak=.294*exp(-R*10.9)+.915*exp(-R*44.)+.285*exp(-R*22.)*star;
       c+=float3(1.,.69,.34)*leak*(.15+.85*lift);
       float courtEdge=smoothstep(16.,54.,z)*(1.-smoothstep(.06,.292,abs(dir.z+.02)));
       float3 origin=a.eye.xyz+ray*min(52.,z);
       float spray=.66*noise(origin.xy*.054)+.34*noise(origin.xy*.126);
       c+=float3(.28,.20,.113)*courtEdge*(.043+.62*spray*spray)*smoothstep(-.43,.48,dir.x);
    }
    if(front||hall||gate){
      float travel=min(z,front||hall?104.f:34.f);
      float veil=0.;
      float2 axis=float2(.91,-.71);
      float2 uv0=a.eye.xy-axis*(a.eye.z/.364);
      float2 dv=ray.xy-axis*ray.z/.364;
      for(int j=0;j<14;j++){
        float s=(j+.5)*travel/14;
        float2 beam=uv0+dv*s;
        float cloud=.63*noise(.057*beam)+.37*noise(.135*beam+.006*a.sy.w);
        float depth=smoothstep(4.,28.,s);
        float h=a.eye.z+s*ray.z;
        veil+=smoothstep(.431,.738,cloud)*exp(-.24*abs(h-1.62))*depth;
      }
      c+=float3(1.,.686,.398)*(.00032+.218*veil/14.)*(.69+.6*falloff);
    }
 }
 float rim=pow(saturate(dot(dir,a.sun.xyz)),11.f);
 c+=rim*float3(.234,.159,.078)*(park?.55:.86);
 c+=rays*float3(1,.703,.411);
 if(a.eye.z>30){
   float bend=smoothstep(.06,.46,-dir.z)*(1.-smoothstep(720.,1810.,z));
   c*=1.+bend*.069;
   c*=mix(float3(1.),float3(.937,.985,1.053),smoothstep(32.f,121.f,a.eye.z));
   c+=float3(.26,.12,.025)*pow(saturate(uv.x-.39*uv.y),6.f)*smoothstep(35.f,97.f,a.eye.z);
 }
 if(a.eye.z>55.){
   float air=pow(saturate(dot(dir,normalize(float3(.324,.98,.055)))),30.);
   float sunspot=pow(saturate(dot(dir,normalize(float3(.324,.98,.055)))),414.);
   float height=smoothstep(61.,133.,a.eye.z);
   float disc=pow(saturate(dot(dir,normalize(float3(.324,.98,.055)))),29000.);
   c+=height*(air*float3(.175,.082,.039)+sunspot*float3(.797,.342,.106)+disc*float3(2.1,1.81,.99));
 }
 c+=float3(.021,.013,.009)*smoothstep(.13,1.,uv.x)*(.82-.65*uv.y);
 // Warm shoulder, preserved colour separation in the penumbra, soft highlight roll-off.
 float dusk=smoothstep(2.f,90.f,t);
 float lum=dot(c,float3(.23,.66,.11));
 float chroma=(park?.867:entry?.952:insert?.79:.917)-.15*smoothstep(.72,1.32,lum);
 c=mix(float3(lum),c,chroma);
 if(a.info.w==1){
   float neutral=dot(c,float3(.241,.685,.074));
   bool low=shot>=55.&&shot<61.&&a.eye.x>7.;
   bool heroic=shot>=55.&&shot<65.&&abs(a.eye.x)<1.;
   float shade=1.-smoothstep(.13,.51,neutral);
   c=mix(c,float3(neutral),insert?.056:heroic?.075:.107);
   if(shot>=15.){
     c*=mix(float3(1.008,.995,.981),float3(.902,.98,1.055),shade);
     if(low)c*=float3(.791,.822,.863)-.09*smoothstep(75.,78.,a.sy.w);
     if(heroic){
       c*=1.-.161*smoothstep(.51,1.,uv.y);
       c*=.948+.097*smoothstep(78.,82.,a.sy.w);
     }
     if(shot>86.){
       c*=1.026+.087*smoothstep(.453,.739,neutral);
       c+=float3(.039,.017,.011)*smoothstep(.64,.94,uv.x);
     }
   }
 }
 float ink=park?.0:insert?.39:1.;
 c=(c-.298)*(1.178+.051*ink)+.309;
 c+=float3(.015,.010,-.002)*smoothstep(.43,.74,lum)*ink;
 c+=float3(.039,.052,.065)*(1-smoothstep(.053,.437,lum))*(1.-.063*ink);
 c*=mix(float3(.989,1,1.018),float3(1.018,1.005,.977),dusk);
 c*=1-.101*vign;
 float3 roll=max(c-.684,0.f);
 c=min(c,.684f)+.321*(1.-exp(-roll/.321));
 c=max(float3(.024,.03,.033),c);
 if(a.ctrl.x<.5){
  if(a.ctrl.z>0){
   float3 back=aux.sample(s,uv).rgb;
   float x=t<15 ? smoothstep(9.26f,11.74f,t) : smoothstep(105.5f,110.5f,t);
   if(a.ctrl.w>0)x=a.ctrl.w; c=mix(c,back,x);
  }
  if(abs(a.sy.w-20.)<.48)c*=.33+.67*smoothstep(.0,.46,abs(a.sy.w-20.));
  // Last handover uses the evaluated secondary view across the whole dissolve.
  if(a.sy.w>21&&a.sy.w<27.7&&uv.y>.69){
   float alpha=smoothstep(21.f,21.92f,a.sy.w)*(1-smoothstep(25.f,25.88f,a.sy.w));
   c*=1-.31*alpha*exp(-dot((uv-float2(.14,.793))*float2(5,9),(uv-float2(.14,.793))*float2(5,9)));
   c=mix(c,float3(.99,.95,.843),alpha*matte.sample(s,uv).r);
  }
  if(t>112){
   float alpha=smoothstep(113.65f,115.28f,t);
   float mask=uv.y<.69?matte.sample(s,uv).r:0;
   c=mix(c,float3(.052,.076,.078),.6*alpha);
   c=mix(c,uv.y<.526?float3(1,.954,.834):float3(.889,.762,.552),mask*alpha);
  }
  c*=smoothstep(.0f,.54f,a.sy.w)*(1-smoothstep(148.94f,149.97f,a.sy.w));
 }

 c+=.0024*(hash(in.p.xy)-.5);
 return float4(saturate(c),1);
}

// Camera-based reprojection for static detail. Reject mismatched coverage, depth,
// moving meshes, FLIP, puddles and shot changes. No frame interpolation.
struct Output6 {float4 image[[color(0)]];float4 hist[[color(1)]];};
fragment Output6 stable6(Quad in[[stage_in]],constant Frame&a[[buffer(0)]],texture2d<float> src[[texture(0)]],depth2d<float> dp[[texture(1)]],texture2d<float> saved[[texture(2)]],texture2d<float> linearScene[[texture(3)]]){
 constexpr sampler s(coord::normalized,filter::linear,address::clamp_to_edge);
 constexpr sampler nd(coord::normalized,filter::nearest,address::clamp_to_edge);
 float2 uv=in.uv,v=uv*2-1;
 float z=a.eye.w/max(.000001f,dp.sample(nd,uv));
 float3 c=src.sample(nd,uv).rgb;
 float mask=linearScene.sample(nd,uv).a;
 bool accept=mask>.995&&z<24000;
 bool ceramic=mask>1.28&&z>8.f;
 if(ceramic){
   // Only a small optical prefilter on the tagged ceramics. Other surfaces
   // and uncovered silhouettes retain the full transfer function.
   float3 q=src.sample(nd,uv,int2(-1,0)).rgb+src.sample(nd,uv,int2(1,0)).rgb+
            src.sample(nd,uv,int2(0,-1)).rgb+src.sample(nd,uv,int2(0,1)).rgb;
   c=mix(c,.25*q,.35*smoothstep(.012,.084,z*2.*a.r.w/(a.info.x*.32)));
 }
 if(accept&&a.pe.w>0){
   float3 ray=a.f.xyz+v.x*a.r.xyz*a.r.w-v.y*a.u.xyz*a.u.w;
   float3 v0=a.eye.xyz+ray*z-a.pe.xyz;
   float target=dot(v0,a.pf.xyz);
   float2 old=.5+.5*float2(dot(v0,a.pr.xyz)/a.pr.w,-dot(v0,a.pu.xyz)/a.pu.w)/max(.01f,target);
   float4 h=saved.sample(s,old);
   float ok=1.-smoothstep(.0017,.010,abs(h.a-target)/max(target,.01f));
   float err=length(c-h.rgb);
   float w=a.pe.w*ok*(1.-smoothstep(.062,.225,err));
   if(ceramic){
     // Tile history follows camera motion only. Reprojection and local
     // clamping are performed in the current view, never over a cut.
     float disagreement=abs(h.a-target)/max(.01f,target);
     float tileOk=1.-smoothstep(.0016,.009,disagreement);
     w=.738*tileOk*(1.-smoothstep(.144,.433,err));
   }
   if(w>.001&&all(old>0)&&all(old<1)){
     float3 l=src.sample(nd,uv,int2(-1,0)).rgb,r=src.sample(nd,uv,int2(1,0)).rgb;
     float3 u=src.sample(nd,uv,int2(0,1)).rgb,b=src.sample(nd,uv,int2(0,-1)).rgb;
     float3 lo=min(c,min(min(l,r),min(u,b))), hi=max(c,max(max(l,r),max(u,b)));
     c=mix(c,clamp(h.rgb,lo-.008,hi+.008),w);
   }
 }
 return {float4(c,1),float4(c,accept?z:0.f)};
}
