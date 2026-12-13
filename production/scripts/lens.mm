#import <Metal/Metal.h>
#import <Foundation/Foundation.h>
#include <simd/simd.h>
#include <cstdio>
#include <vector>
#include <cmath>
#include <chrono>
#include <algorithm>
using namespace simd;
struct Batch {unsigned era,first,count,m;float low[3],high[3];};
struct Frame {float4 eye,right,up,front,sun,sx,sy,centre,info,ctrl,pe,pr,pu,pf;};
static auto start=std::chrono::steady_clock::now();
static double sec(){return std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();}
int main(int argc,char **argv){@autoreleasepool{
 if(argc<7){fprintf(stderr,"lens prefix width first end step shadowSize [override era] [comma frames]\n");return 1;}
 int W=atoi(argv[2]),H=W*9/16,A=atoi(argv[3]),B=atoi(argv[4]),step=atoi(argv[5]),S=atoi(argv[6]);
 auto dev=MTLCreateSystemDefaultDevice();auto queue=[dev newCommandQueue];
 auto load=[&](const char*ext){NSData *d=[NSData dataWithContentsOfFile:[NSString stringWithFormat:@"%s.%s",argv[1],ext] options:NSDataReadingMappedIfSafe error:nil];if(!d.length){fprintf(stderr,"missing %s\n",ext);exit(2);}return d;};
 auto buffer=[&](NSData *d){return [dev newBufferWithBytes:d.bytes length:d.length options:MTLResourceStorageModeShared];};
 auto mesh=buffer(load("geo")),ani=buffer(load("ani")); auto ao=strstr(argv[1],"gray")?[dev newBufferWithLength:mesh.length/16 options:MTLResourceStorageModeShared]:buffer(load("ao"));auto cam=load("cam"),batch=load("batch");
 NSData* other=[NSData dataWithContentsOfFile:[NSString stringWithFormat:@"%s.alt",argv[1]]];auto alt=other.length==3600*8*4?(const float*)other.bytes:nullptr;
 auto flight=buffer([NSData dataWithContentsOfFile:@"assets/flight7.bin"]);
 auto cover=buffer([NSData dataWithContentsOfFile:@"assets/crown7.bin"]);
 auto leafOcclusion=[dev newBufferWithLength:cover.length/16 options:MTLResourceStorageModeShared];
 memset(leafOcclusion.contents,34,leafOcclusion.length);
 int birdBytes=flight.length/152;
 auto timing=load("tim");auto code=(const float*)timing.bytes;
 auto c=(const float*)cam.bytes;auto g=(const Batch*)batch.bytes;int N=batch.length/sizeof(Batch),stride=ani.length/3600;
 NSError *err=nil;auto src=[NSString stringWithContentsOfFile:@"scripts/light.metal" encoding:NSUTF8StringEncoding error:&err];if(stride>559*64){
  auto deform=[NSString stringWithContentsOfFile:@"scripts/skin4.metal" encoding:NSUTF8StringEncoding error:&err];
  if(!deform.length)return 14;
  src=[src stringByReplacingOccurrencesOfString:@"// DEFORM" withString:deform];
  src=[src stringByReplacingOccurrencesOfString:@"ms[uint(v.rig)]" withString:@"dressMatrix(float3(v.p),uint(v.rig),ms)"];
 }
 auto lib=[dev newLibraryWithSource:src options:nil error:&err];
 if(!lib){NSLog(@"%@",err);return 3;}
 int samples=getenv("SAMPLES")?atoi(getenv("SAMPLES")):4;
 if(![dev supportsTextureSampleCount:samples])return 13;
 auto pipeline=[&](NSString*vs,NSString*fs,bool depth,MTLPixelFormat format){
 auto p=[MTLRenderPipelineDescriptor new];p.vertexFunction=[lib newFunctionWithName:vs];
 if([fs isEqualToString:@"lighting"])p.rasterSampleCount=samples;
 if(fs){p.fragmentFunction=[lib newFunctionWithName:fs];p.colorAttachments[0].pixelFormat=format;}
 if([fs isEqualToString:@"stable6"])p.colorAttachments[1].pixelFormat=MTLPixelFormatRGBA16Float;
 if(depth)p.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;
 NSError *e=nil;auto res=[dev newRenderPipelineStateWithDescriptor:p error:&e];if(!res){NSLog(@"%@",e);exit(4);}return res;};
 auto psh=pipeline(@"vsDepth",nil,true,MTLPixelFormatInvalid),pgeo=pipeline(@"vsCity",@"lighting",true,MTLPixelFormatRGBA16Float),ppost=pipeline(@"full",@"film",false,MTLPixelFormatBGRA8Unorm);
 auto pmirror=pipeline(@"vsCity",@"mirrored",true,MTLPixelFormatRGBA16Float);
 auto tex=[&](int w,int h,MTLPixelFormat fmt,bool cpu=false){auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:w height:h mipmapped:NO];d.usage=MTLTextureUsageShaderRead|MTLTextureUsageRenderTarget;d.storageMode=cpu?MTLStorageModeShared:MTLStorageModePrivate;return[dev newTextureWithDescriptor:d];};
 if(ao.length*16!=mesh.length)return 10;
 auto fetch=[](NSString *name){return[NSData dataWithContentsOfFile:name options:NSDataReadingMappedIfSafe error:nil];};
 NSData *flows[2]={fetch(@"assets/flow/river.f16"),fetch(@"assets/flow/pool.f16")};
 id<MTLTexture> water[2]={tex(384,288,MTLPixelFormatR16Float,true),tex(224,224,MTLPixelFormatR16Float,true)};
 auto hdr=tex(4096,1024,MTLPixelFormatRGBA16Float,true);
 NSData *sky=fetch(@"assets/daybreak.rgba16");if(sky.length!=4096*1024*8)return 11;
 [hdr replaceRegion:MTLRegionMake2D(0,0,4096,1024) mipmapLevel:0 withBytes:sky.bytes bytesPerRow:4096*8];
 fprintf(stderr,"FLIP river %lu pool %lu\n",flows[0].length/(384*288*2),flows[1].length/(224*224*2));
 auto sh=tex(S,S,MTLPixelFormatDepth32Float),depth=tex(W,H,MTLPixelFormatDepth32Float),col=tex(W,H,MTLPixelFormatRGBA16Float),out=tex(W,H,MTLPixelFormatBGRA8Unorm,true);
 auto msTex=[&](MTLPixelFormat f){
  auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:f width:W height:H mipmapped:NO];
  d.textureType=MTLTextureType2DMultisample;d.usage=MTLTextureUsageRenderTarget;d.sampleCount=samples;
  d.storageMode=MTLStorageModeMemoryless;return[dev newTextureWithDescriptor:d];};
 id<MTLTexture> cc=samples>1?msTex(MTLPixelFormatRGBA16Float):nil;
 id<MTLTexture> zz=samples>1?msTex(MTLPixelFormatDepth32Float):nil;
 auto reflection=tex(W,H,MTLPixelFormatRGBA16Float),mirrorZ=tex(W,H,MTLPixelFormatDepth32Float);
 auto aux=tex(W,H,MTLPixelFormatBGRA8Unorm);
 auto topZ=tex(S/2,S/2,MTLPixelFormatDepth32Float);
 NSData *maps=[NSData dataWithContentsOfFile:@"assets/pbr.bin" options:NSDataReadingMappedIfSafe error:nil];
 if(maps.length!=24*4194304){fprintf(stderr,"Run scripts/pack.py first.\n");return 3;}
 auto spec=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm width:1024 height:1024 mipmapped:YES];spec.textureType=MTLTextureType2DArray;spec.arrayLength=24;spec.usage=MTLTextureUsageShaderRead;spec.storageMode=MTLStorageModeShared;
 auto array=[dev newTextureWithDescriptor:spec];
 for(int k=0;k<24;k++)[array replaceRegion:MTLRegionMake2D(0,0,1024,1024) mipmapLevel:0 slice:k withBytes:(const char*)maps.bytes+4194304*k bytesPerRow:4096 bytesPerImage:4194304];
 auto generate=[queue commandBuffer];auto bl=[generate blitCommandEncoder];[bl generateMipmapsForTexture:array];[bl endEncoding];[generate commit];[generate waitUntilCompleted];
 auto matte=tex(3840,2160,MTLPixelFormatR8Unorm,true);
 NSData* title=[NSData dataWithContentsOfFile:@"assets/titles.raw"];
 if(title.length==3840*2160)[matte replaceRegion:MTLRegionMake2D(0,0,3840,2160) mipmapLevel:0 withBytes:title.bytes bytesPerRow:3840];
 auto ds=[MTLDepthStencilDescriptor new];ds.depthCompareFunction=MTLCompareFunctionLessEqual;ds.depthWriteEnabled=YES;auto zstate=[dev newDepthStencilStateWithDescriptor:ds];
 // Reverse-Z on perspective passes only, keep both orthographic depth maps in normal order.
 ds.depthCompareFunction=MTLCompareFunctionGreater;
 auto cameraDepth=[dev newDepthStencilStateWithDescriptor:ds];
 std::vector<unsigned char>pixels(W*H*4);std::vector<int> frames;
 if(argc>8){for(char*t=strtok(argv[8],",");t;t=strtok(nullptr,","))frames.push_back(atoi(t));}else for(int i=A;i<B;i+=step)frames.push_back(i);
 bool stable=getenv("STABLE")&&atoi(getenv("STABLE")),wasSplit=true;
 auto pst=stable?pipeline(@"full",@"stable6",false,MTLPixelFormatBGRA8Unorm):nil;
 auto now=stable?tex(W,H,MTLPixelFormatBGRA8Unorm):nil;
 id<MTLTexture> hist[2]={nil,nil};
 if(stable)for(int j=0;j<2;j++)hist[j]=tex(W,H,MTLPixelFormatRGBA16Float);
 int n=0;
 for(int id:frames)@autoreleasepool{
  float sec7=id/24.f;float t=code[3*id];int era=sec7<15.5||sec7>=138?2:1;if(argc>7&&atoi(argv[7]))era=atoi(argv[7]);
  int dissolve=(!(argc>7&&atoi(argv[7]))&&!strstr(argv[1],"gray")&&((sec7>=14.25&&sec7<16.75)||(sec7>=135.5&&sec7<140.5)));
  for(int u=0;u<2;u++){
   auto surf=water[u];int w=surf.width,h=surf.height,len=w*h*2,available=flows[u].length/len;
   int wanted=u?(id<3408?id-1:id-3420):203-std::abs((id-1212+4060)%406-203);
   if(!available||(W>=3840 && argc<=7 && available<(u?104:204)))return 12;
   int k=std::clamp(wanted,0,available-1);
   [surf replaceRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0 withBytes:(const char*)flows[u].bytes+len*k bytesPerRow:2*w];
  }
  auto cmd=[queue commandBuffer];
  float blend=(alt&&!(argc>7&&atoi(argv[7])))?alt[id*8+7]:0;bool seam=blend>0;
  for(int layer=dissolve||seam;layer>=0;--layer){
  if(dissolve)era=t<15?2-layer:1+layer;
  auto q=layer&&seam?alt+id*8:c+id*7;float3 eye={q[0],q[1],q[2]},target={q[3],q[4],q[5]},Z={0,0,1},f=normalize(target-eye),r=normalize(cross(f,Z)),u=cross(r,f),sun=normalize(float3{.87f,.4f,.32f}),sx=normalize(cross(Z,sun)),sy=cross(sun,sx);
  float field=tanf(q[6]*M_PI/360.0),span;float3 mid;
  float clock=code[3*id+layer];

  // Southeast on the facade. The soft second unit is directed back through the park trees.
  sun=normalize(float3{.927f,-.355f,.294f});
  if(clock<15||clock>=112) sun=normalize(float3{.52f,.91f,.36f});
  else if(clock<33) sun=normalize(eye.y < -55.f?float3{.78f,-.63f,.443f}:float3{-.89f,.36f,.347f});
  else if(clock<40) sun=normalize(float3{-.65f,.75f,.238f});
  else if(clock<47) sun=normalize(float3{.89f,.314f,.291f});
  else if(clock>=69&&clock<86) sun=normalize(float3{.86f,-.51f,.17f});
  else if(clock>=86) sun=normalize(float3{.868f,.403f,.24f});
  sx=normalize(cross(Z,sun));sy=cross(sun,sx);
  if(clock<15||clock>=112){span=era==1?43:31;mid={-36,327,1};}
  else if(clock<33){span=eye.y< -55.?184:106;mid=eye.y< -55.?float3{8,-26,12}:float3{43,-23,4};}
  else if(clock<47){span=(clock>=40&&eye.x<35.f)?38:170;mid=span==38?float3{30,39,2}:float3{16,64,3};}
  else if(clock<55){span=126;mid={58,149,5};}
  else if(clock<69){span=316;mid={3,288,8};}
  else if(clock<73){span=20;mid={16,308,3};}
  else if(clock<77){span=139;mid={8,328,14};}
  else if(clock<86){span=14;mid={28,326,16};}
  else if(clock<97){span=704;mid={-4,369,7};}
  else {span=1630;mid={0,340,10};}
  
  if(sec7>=13&&sec7<20){float dz=((era==1)-(t>=10.5))*5.1f;eye.z+=dz;target.z+=dz;}
  float near=.065f+.905f*std::clamp((eye.z-34.f)/58.f,0.f,1.f);
  Frame a={make_float4(eye,near),make_float4(r,field),make_float4(u,field*H/W),make_float4(f,t),make_float4(sun,0),make_float4(sx,0),make_float4(sy,0),make_float4(mid,span),float4{float(W),float(H),float(S),float(era)},float4{float(strstr(argv[1],"gray")!=nullptr),length(target-eye),0,0}};
  a.sx.w=clock;a.sy.w=sec7; if(getenv("CLAY"))a.ctrl.x=2; a.ctrl.z=(dissolve||seam)?(layer?-1:1):0;a.ctrl.w=blend;
  auto prev=q;
  if(id>0){
   auto ok=[&](const float*v){return fabs(v[2]-q[2])<3.8 && hypot(v[0]-q[0],v[1]-q[1])<5 && fabs(q[6]-v[6])<.5;};
   if(ok(c+(id-1)*7))prev=c+(id-1)*7;else if(alt&&ok(alt+(id-1)*8))prev=alt+(id-1)*8;
  }
  float3 pe={prev[0],prev[1],prev[2]},pt={prev[3],prev[4],prev[5]},pf=normalize(pt-pe),pr=normalize(cross(pf,Z)),pu=cross(pr,pf);
  float pw=tanf(prev[6]*M_PI/360.0);pe.z+=eye.z-q[2];
  a.pe=make_float4(pe,0);a.pr=make_float4(pr,pw);a.pu=make_float4(pu,pw*H/W);a.pf=make_float4(pf,0);
  float4 actors[97]={{0}};int act=0;
  const auto m0=(const float4*)((const char*)ani.contents+stride*id);
  if(era==1&&clock>14&&clock<73){
    for(int k=4;k<std::min(stride/64,559)&&act<96;k+=6){
     float4 p=m0[k*4+3];if(length(p.xyz-eye)<45)actors[++act]=p;
    }
  }
  actors[0].x=act;
  bool mirrors=(clock<15||clock>=112||(clock>=33.&&clock<47.));
  a.sun.w=clock<15||clock>=112?(era==2?.5012f:5.10f):clock<33?.037f:clock<47?-1.80f:clock<72?.027f:5.1f;
  Frame orig=a;
  for(int phase:{-1,0,-2,1,2}){
   bool reflecting=phase==-2;if(reflecting&&!mirrors)continue;
   int pass=reflecting?1:phase;
   a=orig;
   if(reflecting){a.eye.z=2*a.sun.w-a.eye.z;a.right.z*=-1;a.up.z*=-1;a.front.z*=-1;}
   if(pass<0){a.sun={0,0,1,0};a.sx={1,0,0,0};a.sy={0,1,0,0};}
   auto rp=[MTLRenderPassDescriptor renderPassDescriptor];
   if(pass<2){auto z=rp.depthAttachment;z.texture=reflecting?mirrorZ:pass<0?topZ:pass?depth:sh;z.loadAction=MTLLoadActionClear;z.clearDepth=pass==1?0:1;z.storeAction=MTLStoreActionStore;}
   if(pass>0){auto ca=rp.colorAttachments[0];ca.texture=reflecting?reflection:pass==1?col:(layer?aux:stable?now:out);ca.loadAction=MTLLoadActionClear;ca.storeAction=MTLStoreActionStore;ca.clearColor=MTLClearColorMake(0,0,0,0);}
   if(samples>1&&phase==1){
    auto ca=rp.colorAttachments[0];auto za=rp.depthAttachment;
    ca.resolveTexture=col;ca.texture=cc;ca.storeAction=MTLStoreActionMultisampleResolve;
    ca.clearColor=MTLClearColorMake(.81,.751,.692,0);
    za.resolveTexture=depth;za.texture=zz;za.storeAction=MTLStoreActionMultisampleResolve;za.depthResolveFilter=MTLMultisampleDepthResolveFilterMax;
   }
   auto e=[cmd renderCommandEncoderWithDescriptor:rp];
   [e setRenderPipelineState:reflecting?pmirror:pass<1?psh:pass==1?pgeo:ppost];
   if(pass>0){[e setFragmentBytes:&a length:sizeof(a) atIndex:0];[e setFragmentTexture:pass==1?sh:col atIndex:0];}
   if(pass==1&&!reflecting){[e setFragmentBytes:actors length:sizeof(actors) atIndex:1];[e setFragmentTexture:array atIndex:1];[e setFragmentTexture:topZ atIndex:2];[e setFragmentTexture:water[0] atIndex:3];[e setFragmentTexture:water[1] atIndex:4];[e setFragmentTexture:reflection atIndex:5];}
   if(pass<2){
    [e setDepthStencilState:(pass==1?cameraDepth:zstate)];[e setVertexBuffer:mesh offset:0 atIndex:0];[e setVertexBuffer:ani offset:id*stride atIndex:1];[e setVertexBytes:&a length:sizeof(a) atIndex:2];
    if(pass==1){[e setVertexBuffer:ao offset:0 atIndex:3];[e setVertexTexture:water[0] atIndex:0];[e setVertexTexture:water[1] atIndex:1];}
    for(int j=0;j<N;j++){
     auto &b=g[j];if(b.era&&b.era!=era)continue;
     if(reflecting&&!b.m&&b.high[2]<a.sun.w+.02f)continue;
     // Conservative six-batch body box, evaluated from the pelvis. Arms, boots,
     // historical hats and all delayed cloth stay inside the expanded bounds.
     if (b.m && stride>559*64) {
       int hip=(int(b.m)-1)/6*6+3;
       float3 ctr=m0[hip*4+3].xyz+float3{0,0,.91f};
       float3 o=ctr-(pass>0?a.eye.xyz:mid);
       if(pass>0){
          float z=dot(o,a.front.xyz)+1.69f;
          if(z<=near||fabs(dot(a.right.xyz,o))>z*field+1.69f||fabs(dot(a.up.xyz,o))>z*field*H/W+1.69f)continue;
       }else if(fabs(dot(o,a.sx.xyz))>span*.5f+1.69f||fabs(dot(o,a.sy.xyz))>span*.5f+1.69f)continue;
     }
     if(!b.m){
      auto lo=make_float3(b.low[0],b.low[1],b.low[2]),hi=make_float3(b.high[0],b.high[1],b.high[2]),o=(hi+lo)*.5f-(pass>0?a.eye.xyz:mid);auto v=(hi-lo)*.5f;
      if(pass>0){float z=dot(o,a.front.xyz)+dot(v,simd_abs(a.front.xyz));if(z<=near||fabs(dot(a.right.xyz,o))>z*field+dot(v,simd_abs(a.right.xyz))||fabs(dot(a.up.xyz,o))>z*field*H/W+dot(v,simd_abs(a.up.xyz)))continue;}
      else if(fabs(dot(o,a.sx.xyz))>span*.5f+dot(v,simd_abs(a.sx.xyz))||fabs(dot(o,a.sy.xyz))>span*.5f+dot(v,simd_abs(a.sy.xyz)))continue;
     }
     [e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:b.first vertexCount:b.count];
    }
    if(era==1&&clock>=55&&clock<65&&abs(eye.x)<1&&phase==1){
      [e setVertexBuffer:cover offset:0 atIndex:0];
      [e setVertexBuffer:leafOcclusion offset:0 atIndex:3];
      [e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:cover.length/32];
    }
    if(id>=480&&id<632&&era==1&&eye.y< -55&&clock<33&&phase>=0&&!reflecting){
      [e setVertexBuffer:flight offset:birdBytes*(id-480) atIndex:0];
      [e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:birdBytes/32];
    }
   }else{[e setFragmentTexture:depth atIndex:1];[e setFragmentTexture:layer?col:aux atIndex:2];[e setFragmentTexture:matte atIndex:3];[e setFragmentTexture:sh atIndex:4];[e setFragmentTexture:reflection atIndex:5];[e setFragmentTexture:hdr atIndex:6];[e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];}
   [e endEncoding];
  }
  if(stable&&!layer){
   auto rp2=[MTLRenderPassDescriptor renderPassDescriptor];
   for(int j=0;j<2;j++){
    auto ca=rp2.colorAttachments[j];ca.texture=j?hist[n%2]:out;ca.loadAction=MTLLoadActionDontCare;ca.storeAction=MTLStoreActionStore;
   }
   bool valid=n>0&&id==frames[n-1]+1&&prev!=q&&!seam&&!dissolve&&!wasSplit;
   orig.pe.w=valid?(eye.z>45?.58f:.46f):0.f;
   auto en=[cmd renderCommandEncoderWithDescriptor:rp2];[en setRenderPipelineState:pst];
   [en setFragmentBytes:&orig length:sizeof(orig) atIndex:0];
   [en setFragmentTexture:now atIndex:0];[en setFragmentTexture:depth atIndex:1];
   [en setFragmentTexture:hist[1-n%2] atIndex:2];[en setFragmentTexture:col atIndex:3];
   [en drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[en endEncoding];
   wasSplit=seam||dissolve;
  }
  }
  [cmd commit];[cmd waitUntilCompleted];if(cmd.error){NSLog(@"%@",cmd.error);exit(7);}
  [out getBytes:pixels.data() bytesPerRow:W*4 fromRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0];if(fwrite(pixels.data(),1,pixels.size(),stdout)!=pixels.size())return 8;
  n++;if(n==1||n%60==0||n==frames.size())fprintf(stderr,"%s %dx%d frame %d count %d %.3fs %.2ffps Metal %.1fMiB\n",argv[1],W,H,id,n,sec(),n/sec(),dev.currentAllocatedSize/1048576.);
 }
}}
