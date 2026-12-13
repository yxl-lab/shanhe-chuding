#import <Metal/Metal.h>
#import <Foundation/Foundation.h>
#include <simd/simd.h>
#include <cstdio>
#include <cmath>
#include <algorithm>
#include <vector>
using namespace simd;
struct Batch {unsigned era,first,count,m;float low[3],high[3];};
struct Pass{float4 u,v,w,C,region;};
struct Box{float4 C;float3 ext;int era,N,res;};
int main(int argc,char**argv){@autoreleasepool{
 auto D=MTLCreateSystemDefaultDevice();auto queue=[D newCommandQueue];
 auto blob=[&](const char*s){return [NSData dataWithContentsOfFile:[NSString stringWithUTF8String:s] options:NSDataReadingMappedIfSafe error:nil];};
 auto b=blob("assets/city.batch");auto h=blob("assets/city.geo");auto g=(const Batch*)b.bytes;
 int N=b.length/sizeof(Batch),n=h.length/32;
 auto m=[D newBufferWithBytes:h.bytes length:h.length options:MTLResourceStorageModeShared];
 auto acc=[D newBufferWithLength:n*8 options:MTLResourceStorageModeShared];
 NSError *e=nil;auto src=[NSString stringWithContentsOfFile:@"scripts/ambient.metal" encoding:NSUTF8StringEncoding error:&e];auto lib=[D newLibraryWithSource:src options:nil error:&e];if(!lib){NSLog(@"%@",e);return 2;}
 auto shader=[MTLRenderPipelineDescriptor new];shader.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;shader.vertexFunction=[lib newFunctionWithName:@"horizon"];
 auto pipe=[D newRenderPipelineStateWithDescriptor:shader error:&e];auto cs=[D newComputePipelineStateWithFunction:[lib newFunctionWithName:@"exposure"] error:&e];
 if(!pipe||!cs){NSLog(@"%@",e);return 2;}
 auto zs=[MTLDepthStencilDescriptor new];zs.depthCompareFunction=MTLCompareFunctionLessEqual;zs.depthWriteEnabled=YES;auto zstate=[D newDepthStencilStateWithDescriptor:zs];
 Box boxes[]={
  {{0,333,12,1690},{555,609,68},1,20,4096},
  {{0,340,11,1460},{535,438,110},2,14,3072},
  {{1,331,16,535},{185,142,68},1,30,4096},
  {{33,48,8,368},{97,128,68},1,30,4096},
  {{0,337,15,163},{66,36,39},1,38,4096},
  {{47,-23,5,91},{34,24,25},1,36,3072},
  {{21,39,0,74},{29,15,7},1,36,3072},
  {{-36,327,1,23},{7,7,6},2,52,3072},
  {{16,308,3,8},{3.1,2,1.74},1,64,3072},
  {{28,326,16,13},{4.7,3.8,3.6},1,64,3072},
  {{28,323.85,17,4.8},{1.63,.44,.49},1,64,3072}};
 for(auto box:boxes)@autoreleasepool{
 auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatDepth32Float width:box.res height:box.res mipmapped:NO];
 d.usage=MTLTextureUsageShaderRead|MTLTextureUsageRenderTarget;d.storageMode=MTLStorageModePrivate;auto zmap=[D newTextureWithDescriptor:d];
 std::vector<int> relevant;
 for(int j=0;j<N;j++){
  auto &B=g[j];if(B.m||B.era!=box.era)continue;
  bool hit=true;for(int k=0;k<3;k++)if(B.low[k]>box.C[k]+box.ext[k]||B.high[k]<box.C[k]-box.ext[k])hit=false;
  if(hit)relevant.push_back(j);
 }
 for(int l=0;l<box.N;l++)@autoreleasepool{
 float z=(l+.33f)/box.N,r=sqrt(1-z*z),theta=l*2.399963f;
 float3 w={r*cosf(theta),r*sinf(theta),z},u=normalize(cross(float3{0,0,1},w)),v=cross(w,u);
 Pass a={make_float4(u,l),make_float4(v,0),make_float4(w,0),box.C,make_float4(box.ext,0)};
 auto q=[queue commandBuffer];auto rp=[MTLRenderPassDescriptor renderPassDescriptor];
 auto zc=rp.depthAttachment;zc.texture=zmap;zc.clearDepth=1;zc.loadAction=MTLLoadActionClear;zc.storeAction=MTLStoreActionStore;
 auto t=[q renderCommandEncoderWithDescriptor:rp];[t setRenderPipelineState:pipe];[t setDepthStencilState:zstate];[t setVertexBuffer:m offset:0 atIndex:0];[t setVertexBytes:&a length:sizeof(a) atIndex:1];
 for(int j:relevant){auto &B=g[j];[t drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:B.first vertexCount:B.count];}
 [t endEncoding];auto c=[q computeCommandEncoder];[c setComputePipelineState:cs];[c setTexture:zmap atIndex:0];
 for(int j:relevant){auto &B=g[j];a.region.w=B.count;[c setBytes:&a length:sizeof(a) atIndex:2];[c setBuffer:m offset:B.first*32 atIndex:0];[c setBuffer:acc offset:B.first*8 atIndex:1];[c dispatchThreads:MTLSizeMake(B.count,1,1) threadsPerThreadgroup:MTLSizeMake(128,1,1)];}
 [c endEncoding];[q commit];[q waitUntilCompleted];if(q.error){NSLog(@"%@",q.error);return 4;}
 }
 fprintf(stderr,"AO domain %.0f m  %d sites  %d groups\n",box.C.w,box.N,(int)relevant.size());
 }
 auto p=(__fp16*)acc.contents;std::vector<unsigned char> compact(n*2);
 for(int j=0;j<n*2;j++){float cov=p[j*2],w=p[j*2+1];compact[j]=w>.1?std::clamp(255.f*cov/w,0.f,255.f):0.f;}
 FILE*out=fopen("assets/city.ao","wb");fwrite(compact.data(),1,n*2,out);fclose(out);
 fprintf(stderr,"%d vertices\n",n);
}}
