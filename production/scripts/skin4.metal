// The first 558 matrices correspond to the original 6 draw batches per actor.
// The following 558 matrices animate hems, elbow drapes and tibias.
// Mirror of rig4.weights in Blender. Bind vertices are in figure-local metres.
inline float4x4 dressMatrix(float3 p, uint rig, device const float4x4* ms) {
    if(!rig) return ms[0];
    const uint part=(rig-1u)%6u;
    const uint base=rig-part;
    const uint aux=base+558u;
    if (part<2u) {
        float k=smoothstep(.08f,.204f,p.z);
        return ms[rig]*(1.f-k)+ms[aux+4u+part]*k;
    }
    if (part==2u) {
        float r=smoothstep(-.17f,.17f,p.x);
        float k=1.f-smoothstep(.135f,.986f,p.z);
        return ms[rig]*(1.f-k)+ms[aux]*(k*(1.f-r))+ms[aux+1u]*(k*r);
    }
    if (part==3u) {
        float k=smoothstep(1.035f,1.38f,p.z);
        return ms[base+2u]*(1.f-k)+ms[rig]*k;
    }
    if (part==4u) {
        float k=smoothstep(.145f,.26f,p.y)*smoothstep(.73f,1.135f,p.z);
        float firm=smoothstep(1.13f,1.424f,p.z)*(1.f-k);
        uint side=(p.x>0.f)?1u:0u;
        return ms[base+3u]*firm+ms[rig]*k+ms[aux+2u+side]*((1.f-k)-firm);
    }
    return ms[rig];
}
