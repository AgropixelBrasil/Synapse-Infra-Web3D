import numpy as np, pathlib, struct, json, zipfile, xml.etree.ElementTree as ET, shutil, sys, gc, time
from glb_io import glb,rgba
from texture_tiles import setup
B=300000
def linear8(rgb):
    lut=np.arange(256,dtype=np.float64)/255
    lut=np.rint(np.where(lut<=.04045,lut/12.92,((lut+.055)/1.055)**2.4)*255).astype('u1')
    return lut[rgb]
def run(name,model_zip,chunk_zip,output,work,cell):
    start=time.time();source,v,f,M=setup(model_zip,chunk_zip,work)
    n=len(v);nf=len(f);W=pathlib.Path(output)
    def pos(sl):return v['xyz'][sl].astype(np.float64)@M.T
    lo=np.full(3,np.inf);hi=-lo
    for i in range(0,n,B):
        q=pos(slice(i,min(n,i+B)));lo=np.minimum(lo,q.min(0));hi=np.maximum(hi,q.max(0))
    center=(lo+hi)/2; span=hi-lo
    dims=np.floor(span/cell).astype(np.int64)+1
    keys=np.empty(n,np.int64)
    for i in range(0,n,B):
        sl=slice(i,min(n,i+B));q=np.minimum(np.floor((pos(sl)-lo)/cell).astype(np.int64),dims-1);keys[sl]=(q[:,0]*dims[1]+q[:,1])*dims[2]+q[:,2]
    active,inv=np.unique(keys,return_inverse=True);del keys
    mapping=inv.astype(np.int32);del inv
    nv=len(active);del active
    if nv>=1600000:raise ValueError('Too many occupied cells for current overview encoder; increase cell size')
    sums=np.zeros((nv,6),np.float64);counts=np.zeros(nv,np.int32)
    for i in range(0,n,B):
        sl=slice(i,min(n,i+B));k=mapping[sl];x=pos(sl);np.add.at(counts,k,1)
        for j in range(3):
            np.add.at(sums[:,j],k,x[:,j]);np.add.at(sums[:,j+3],k,v['rgb'][sl,j])
    a=sums/counts[:,None];xyz=(a[:,:3]-center).astype(np.float32);rgb=np.rint(a[:,3:]).clip(0,255).astype(np.uint8);del a,sums,counts
    print(name,'HD simplified vertices',nv,'cell',cell,flush=True)
    # Sorted canonical triangle key with orientation bit; batch union keeps RAM bounded.
    merged=np.empty(0,np.int64); chunks=[]
    for i in range(0,nf,B):
        sl=slice(i,min(nf,i+B));assert np.all(f['n'][sl]==3)
        ids=f['ids'][sl];assert ids.min()>=0 and ids.max()<n
        if 'uvn' in f.dtype.names:assert np.all(f['uvn'][sl]==6)
        tri=mapping[ids];good=(tri[:,0]!=tri[:,1])&(tri[:,0]!=tri[:,2])&(tri[:,1]!=tri[:,2]);tri=tri[good]
        parity=((tri[:,0]>tri[:,1]).astype(np.int8)+(tri[:,0]>tri[:,2])+(tri[:,1]>tri[:,2]))%2
        q=np.sort(tri,axis=1).astype(np.int64);k=(q[:,0]*nv+q[:,1])*nv+q[:,2]
        chunks.append(np.unique(k*2+parity))
        if len(chunks)==20 or i+B>=nf:
            new=np.unique(np.concatenate(chunks));chunks=[];merged=np.union1d(merged,new)
        if i and i%9000000==0:print(name,'faces scanned',i,'/',nf,'encoded',len(merged),flush=True)
    k=merged//2;keep=np.r_[True,k[1:]!=k[:-1]];encoded=merged[keep];del merged,k,keep
    k=encoded//2;tri=np.column_stack((k//(nv*nv),k//nv%nv,k%nv)).astype(np.uint32)
    flip=(encoded%2)!=0;tri[flip,1],tri[flip,2]=tri[flip,2].copy(),tri[flip,1].copy();del k,encoded,flip
    assert len(tri)>0 and tri.max()<nv
    out=W/(name+'_mesh_hd.tmp');glb(out,xyz,rgba(linear8(rgb)),tri);out.replace(W/(name+'_mesh_hd.glb'))
    meta=dict(source_vertices=n,source_faces=nf,display_vertices=nv,display_faces=len(tri),cell_m=cell,dimensions_m=span.tolist(),source_archive=source.name,method='voxel vertex clustering; duplicate and degenerate faces removed; RGB vertex colors only',orientation='approximate ENU centered; X east Y up Z south',elapsed_s=round(time.time()-start,2))
    (W/(name+'_mesh_hd.json')).write_text(json.dumps(meta,indent=2),encoding='utf8');print(name,'DONE',json.dumps(meta),flush=True)
    del v,f,mapping,xyz,rgb,tri;gc.collect()

