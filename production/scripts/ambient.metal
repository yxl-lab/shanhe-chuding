#include <metal_stdlib>
using namespace metal;
struct V{packed_float3 p,n;uchar4 c;float m;};
struct A{float4 u,v,w,C,region;};
float3 mapToEye(float3 p,constant A&a){
 float3 v=p-a.C.xyz;
 return float3(dot(v,a.u.xyz)/a.C.w,dot(v,a.v.xyz)/a.C.w,.5-dot(v,a.w.xyz)/6400);
}
vertex float4 horizon(uint i[[vertex_id]],device const V*verts[[buffer(0)]],constant A&a[[buffer(1)]]){
 float3 q=mapToEye(verts[i].p,a);
 return float4(2*q.xy,q.z,1);
}
kernel void exposure(uint i[[thread_position_in_grid]], device const V*verts[[buffer(0)]],device half4*acc[[buffer(1)]],constant A&a[[buffer(2)]],depth2d<float> zmap[[texture(0)]]){
 if(i>=uint(a.region.w))return;
 V v=verts[i];float3 p=v.p;
 float3 q0=(p-a.C.xyz)/a.region.xyz;
 if(any(abs(q0)>1))return;
 float3 n=normalize(float3(v.n));
 float dn=dot(n,a.w.xyz);
 float4 sum=a.u.w<.5?float4(0.):float4(acc[i]);
 float pitch=a.C.w/zmap.get_width();
 float3 q=mapToEye(p+pitch*(n*sign(dn)*1.82+a.w.xyz*.82),a);
 constexpr sampler sm(coord::normalized,filter::nearest,address::clamp_to_edge);
 float dz=(q.z-zmap.sample(sm,float2(.5+q.x,.5-q.y)))*6400;
 float occ=smoothstep(.13*pitch,1.67*pitch,dz)*(1-.80*smoothstep(3.,32.,dz));
 float weight=.055+.945*abs(dn);
 if(dn>0){sum.x+=weight*occ;sum.y+=weight;}
 else{sum.z+=weight*occ;sum.w+=weight;}
 acc[i]=half4(sum);
}
