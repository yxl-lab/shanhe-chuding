// Top-down ray/triangle intersections of each Mantaflow BOBJ mesh.
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
typedef struct {float x,y,z;} vec;
void extract(vec *v,int nv,int *f,int nf,float *dst,int w,int h,float L,float maxFill) {
  for(int i=0;i<nv;i++){v[i].x=(v[i].x+.5f)*w-.5f;v[i].y=v[i].y*w+.5f*h-.5f; v[i].z*=L;}
  for(int j=0;j<nf;j++){
    vec a=v[f[j*3]], b=v[f[j*3+1]], c=v[f[j*3+2]];
    if(a.z>maxFill||b.z>maxFill||c.z>maxFill)continue;
    int x0=fmaxf(0,ceilf(fminf(a.x,fminf(b.x,c.x)))),y0=fmaxf(0,ceilf(fminf(a.y,fminf(b.y,c.y))));
    int x1=fminf(w-1,floorf(fmaxf(a.x,fmaxf(b.x,c.x)))),y1=fminf(h-1,floorf(fmaxf(a.y,fmaxf(b.y,c.y))));
    float p=b.x-a.x,q=b.y-a.y,r=c.x-a.x,s=c.y-a.y,d=p*s-q*r;
    if(fabsf(d)<1.e-8)continue;
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
      float u=((x-a.x)*s-(y-a.y)*r)/d,t=((y-a.y)*p-(x-a.x)*q)/d;
      if(u<-.00001f||t<-.00001f||u+t>1.00001f)continue;
      int k=y*w+x;
      float ht=a.z+(b.z-a.z)*u+(c.z-a.z)*t;
      if(ht>dst[k])dst[k]=ht;
    }
  }
}
