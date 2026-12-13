"""Fine secondary boughs on the western crowns silhouetted in the water-level dolly."""
import numpy as np
def build(g):
    patches=[];colours=[]
    for name,era,rig,grp in g.groups:
        if era!=1 or name!='02 · 拾景 / 西庑外侧': continue
        for (_,sm),(v,f,c,_) in grp.items():
            if not sm:continue
            v=np.asarray(v,dtype=float);c=np.asarray(c,dtype='B');f=np.asarray(f,dtype='i')
            tri=v[f];x,y,z=tri.mean(1).T
            sel=(c[:,3]==16)&(x>-157)&(x<-105)&(y>45)&(y<219)&(z>7.3)
            if sel.any():
                patches.append(tri[sel]);colours.append(c[sel,:3])
    if not patches:raise RuntimeError('Build the west grove before west8.build')
    tri=np.concatenate(patches)
    c=np.concatenate(colours)
    a,b,d=tri.transpose(1,0,2)
    normals=np.cross(b-a,d-a)
    area=np.linalg.norm(normals,axis=1)
    normals/=np.maximum(area[:,None],1.e-7)
    # More branches on light-facing shoulders and high points. Keep a smaller
    # sampling of all sides so there are no cutouts from secondary viewpoints.
    x,y,z=tri.mean(1).T
    h=(z-7.3)/12.
    weights=area*(.23+np.clip(.81*normals[:,2]+.52*normals[:,0]-.35*normals[:,1],0,1))
    weights*=.09+np.clip(h,0,1)**1.7
    rng=np.random.default_rng(813953)
    n=10500
    ids=rng.choice(len(tri),n,p=weights/weights.sum())
    selected=tri[ids]
    uv=rng.dirichlet([.67,.67,.67],size=n)
    centres=np.sum(selected*uv[:,:,None],axis=1)
    towards=np.array([.45,-.29,.79])
    dirs=.75*normals[ids]+.25*towards
    # Include the highest vertex of each original treetop, avoiding a
    # single sharp point left above a rounded mass.
    north=tri.reshape(-1,3)
    raised=np.where(north[:,2]>12.)[0]
    loc,ii=np.unique(north[raised],return_index=True,axis=0)
    owner=raised[ii]//3
    top=np.abs(loc[:,1]-120)<82
    loc,owner=loc[top],owner[top]
    if len(loc)>2350:
        ix=np.argsort(loc[:,2])[-2350:]
        loc,owner=loc[ix],owner[ix]
    centres[:len(loc)]=loc
    ids[:len(loc)]=owner
    dirs[:len(loc)]=towards
    # Main crownlets overlap their supporting mesh. Two unequal sprays
    # grow to either side. Position and colour are fixed in world space.
    r=rng.uniform(.277,.704,n)
    r[:len(loc)]=rng.uniform(.54,.91,len(loc))
    centres+=dirs*r[:,None]*.28
    angles=rng.uniform(-np.pi,np.pi,n)
    shade=c[ids]*rng.uniform(.89,1.17,(n,1))+[6,9,6]
    g.group('02 · 林冠 / 西庑桥景细枝',1)
    for layer in range(3):
        rad=r.copy(); tt=angles+2.75*layer
        mid=centres.copy()
        if layer:
            rad*=rng.uniform(.38,.63,n)
            mid+=r[:,None]*np.c_[.72*np.cos(tt),.72*np.sin(tt),rng.uniform(.18,.59,n)]
        stretch=rng.uniform(.59,.97,n)*rad
        xyz=[mid+np.c_[np.zeros(n),np.zeros(n),-.80*stretch],mid+np.c_[.15*rad*np.cos(tt),.15*rad*np.sin(tt),stretch]]
        count=4 if layer else 6
        for k in range(1 if layer else 2):
            for j in range(count):
                u=tt+j*2*np.pi/count+k*.47+rng.uniform(-.11,.11,n)
                w=rad*rng.uniform(.76,1.17,n)*(1.-.15*k)
                dz=stretch*(rng.uniform(-.22,.26,n)+(.08 if layer else -.22+.79*k))
                xyz.append(mid+np.c_[w*np.cos(u),w*np.sin(u),dz])
        v=np.stack(xyz,axis=1)
        faces=[]
        for j in range(count):
            a=j+2;b=(j+1)%count+2
            faces.append((0,b,a))
            if not layer:
                faces.append((a,b,b+count,a+count));a+=count;b+=count
            faces.append((1,a,b))
        colors=np.clip(shade*rng.uniform(.94,1.14,(n,1)),27,174).astype('B')
        for vtx,colour in zip(v.tolist(),colors.tolist()):
            g.mesh('',vtx,faces,colour,16,True)
    print('West grove',len(tri),'source triangles',len(loc),'shoulder vertices',n*40,'additional triangles',flush=True)
