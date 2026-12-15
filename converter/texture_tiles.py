import numpy as np, pathlib, struct, json, zipfile, xml.etree.ElementTree as ET, shutil, sys, os, gc, time

from PIL import Image
def setup(model_zip,chunk_zip,work):
    source=pathlib.Path(model_zip).resolve();raw=pathlib.Path(work)/'mesh.ply'
    with zipfile.ZipFile(source) as z:
        with z.open('mesh.ply') as f,raw.open('wb') as o:shutil.copyfileobj(f,o,4*1024*1024)
    chunk_zip=pathlib.Path(chunk_zip).resolve()
    with zipfile.ZipFile(chunk_zip) as z:r=ET.fromstring(z.read('doc.xml'))
    tr=next(x for x in r.iter('transform') if x.find('rotation') is not None and x.find('translation') is not None and x.find('scale') is not None)
    R=np.fromstring(tr.findtext('rotation'),sep=' ').reshape(3,3);t=np.fromstring(tr.findtext('translation'),sep=' ');scale=float(tr.findtext('scale'))
    lon=np.arctan2(t[1],t[0]);lat=np.arctan2(t[2],np.hypot(t[0],t[1])*(1-.00669437999))
    east=np.array([-np.sin(lon),np.cos(lon),0]);north=np.array([-np.sin(lat)*np.cos(lon),-np.sin(lat)*np.sin(lon),np.cos(lat)]);M=np.array([east,np.cross(east,north),-north])@R*scale
    with raw.open('rb') as f:
        ls=[]
        while True:
            l=f.readline()
            if not l:raise ValueError('missing PLY header')
            ls.append(l)
            if l.strip()==b'end_header':break
        offset=f.tell()
    h=b''.join(ls);assert b'format binary_little_endian 1.0' in h, 'Only binary little-endian PLY is supported';n=int(next(l.split()[2] for l in ls if l.startswith(b'element vertex ')));nf=int(next(l.split()[2] for l in ls if l.startswith(b'element face ')))
    vd=np.dtype([('xyz','<f4',(3,)),('rgb','u1',(3,)),('confidence','<f4')])
    fd=np.dtype([('n','u1'),('ids','<i4',(3,))]+([('uvn','u1'),('uv','<f4',(6,))] if b' texcoord' in h else [])+([('tex','<i4')] if b' texnumber' in h else []))
    assert raw.stat().st_size==offset+n*vd.itemsize+nf*fd.itemsize
    v=np.memmap(raw,dtype=vd,mode='r',offset=offset,shape=(n,));f=np.memmap(raw,dtype=fd,mode='r',offset=offset+n*vd.itemsize,shape=(nf,))
    return source,v,f,M
def write_glb(path,parts,images):
    # External JPEG atlases; exact UVs and geometry, indexed per material.
    binary=bytearray();views=[];acc=[];prims=[]
    def add(a,target,ctype,kind,normalized=False,bounds=False):
        a=np.ascontiguousarray(a);pad=(-len(binary))%4;binary.extend(b'\0'*pad);off=len(binary);raw=a.tobytes();binary.extend(raw);views.append(dict(buffer=0,byteOffset=off,byteLength=len(raw),target=target))
        d=dict(bufferView=len(views)-1,componentType=ctype,count=len(a),type=kind)
        if normalized:d['normalized']=True
        if bounds:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        acc.append(d);return len(acc)-1
    for part in parts:
        pos,uv,col,idx,mat=part
        a=dict(POSITION=add(pos,34962,5126,'VEC3',bounds=True))
        if uv is not None:a['TEXCOORD_0']=add(uv,34962,5126,'VEC2')
        if col is not None:a['COLOR_0']=add(col,34962,5121,'VEC4',True)
        prims.append(dict(attributes=a,indices=add(idx.ravel(),34963,5125,'SCALAR'),material=mat,mode=4))
    mats=[]
    for i in range(max(1,len(images))):
        pbr=dict(baseColorFactor=[1,1,1,1],metallicFactor=0,roughnessFactor=1)
        if images:pbr['baseColorTexture']=dict(index=i)
        mats.append(dict(doubleSided=True,extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=pbr))
    doc=dict(asset=dict(version='2.0',generator='Synapse Infra detail tiles'),extensionsUsed=['KHR_materials_unlit'],materials=mats,scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0)],meshes=[dict(primitives=prims)],accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(binary))])
    if images:doc.update(images=[dict(uri=x) for x in images],textures=[dict(source=i,sampler=0) for i in range(len(images))],samplers=[dict(wrapS=33071,wrapT=33071,magFilter=9729,minFilter=9987)])
    binary.extend(b'\0'*((-len(binary))%4));doc['buffers'][0]['byteLength']=len(binary)
    j=json.dumps(doc,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
    with path.open('wb') as f:
        f.write(struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(binary)));f.write(struct.pack('<I4s',len(j),b'JSON'));f.write(j);f.write(struct.pack('<I4s',len(binary),b'BIN\0'));f.write(binary)
def run(name,model_zip,chunk_zip,output,work,tile_size=120.,max_faces=400000,texture_size=4096):
    start=time.time();source,v,f,M=setup(model_zip,chunk_zip,work);B=160000
    if 'uv' not in f.dtype.names:raise ValueError('This archive does not contain per-corner texture UVs')
    out=pathlib.Path(output)/'detail'/name;out.mkdir(parents=True,exist_ok=False)
    lo=np.full(3,np.inf);hi=-lo
    for i in range(0,len(v),B):
        x=v['xyz'][i:i+B].astype(np.float64)@M.T;lo=np.minimum(lo,x.min(0));hi=np.maximum(hi,x.max(0))
    center=(lo+hi)/2
    # Match the coordinate system of existing overview geometry.
    print(name,'extent',hi-lo,flush=True)
    tex=[]
    with zipfile.ZipFile(source) as z:
        doc=ET.fromstring(z.read('doc.xml'))
        for e in doc.findall('texture'):
            page=int(e.get('id','0')); src=e.get('path');path=out/('atlas_%02d.jpg'%page)
            if not path.exists():
                with z.open(src) as fp,Image.open(fp) as im:
                    original=im.size;im.thumbnail((texture_size,texture_size),Image.Resampling.LANCZOS);im.convert('RGB').save(path,quality=88,optimize=False)
                    print(name,src,original,'->',im.size,path.stat().st_size,flush=True)
            tex.append((page,path.name))
    tex=dict(tex)
    # Spatially partition source face IDs, not resample or alter their vertices.
    size=tile_size
    nx=int(np.floor((hi[0]-lo[0])/size))+1;nz=int(np.floor((hi[2]-lo[2])/size))+1
    spool=pathlib.Path(work)/'spool';spool.mkdir(exist_ok=True)
    for old in spool.glob('*.bin'):old.unlink()
    counts={}
    for i in range(0,len(f),B):
        a=f[i:i+B];assert np.all(a['n']==3)
        ids=a['ids'];q=(v['xyz'][ids].mean(axis=1,dtype=np.float64)@M.T)
        ix=np.clip(np.floor((q[:,0]-lo[0])/size).astype(int),0,nx-1)
        iz=np.clip(np.floor((q[:,2]-lo[2])/size).astype(int),0,nz-1)
        keys=ix*nz+iz
        for k in np.unique(keys):
            sel=np.flatnonzero(keys==k).astype(np.int32)+i
            with (spool/('%04d.bin'%k)).open('ab') as o:o.write(sel.tobytes())
            counts[int(k)]=counts.get(int(k),0)+len(sel)
        if i and i%1600000==0:print(name,'partition faces',i,'/',len(f),flush=True)
    manifest=[];total=0
    for k,count in sorted(counts.items()):
        # Further split unusually dense tiles to bound GPU / RAM.
        ids=np.fromfile(spool/('%04d.bin'%k),dtype=np.int32)
        for partidx,chunk in enumerate(np.array_split(ids,max(1,int(np.ceil(count/max_faces))))):
            if not len(chunk):continue
            a=f[chunk];faces=a['ids'];assert np.all(a['uvn']==6) and faces.min()>=0 and faces.max()<len(v)
            pages=a['tex'] if 'tex' in a.dtype.names else np.zeros(len(a),np.int32)
            parts=[];images=[];bmin=np.full(3,np.inf);bmax=-bmin
            for page in np.unique(pages):
                assert int(page) in tex,(name,page)
                m=pages==page;vi=faces[m].reshape(-1);uv=a['uv'][m].reshape(-1,2).copy();uv[:,1]=1-uv[:,1]
                # Index by exact source vertex and exact source UV, retaining seam duplicates.
                data=np.empty(len(vi),dtype=[('i','<i4'),('u','<f4'),('v','<f4')]);data['i']=vi;data['u']=uv[:,0];data['v']=uv[:,1]
                unique,inv=np.unique(data,return_inverse=True)
                pos=(v['xyz'][unique['i']].astype(np.float64)@M.T-center).astype('<f4')
                uvs=np.column_stack((unique['u'],unique['v'])).astype('<f4')
                bmin=np.minimum(bmin,pos.min(0));bmax=np.maximum(bmax,pos.max(0))
                parts.append((pos,uvs,None,inv.astype('<u4'),len(images)));images.append(tex[int(page)])
            file='tile_%02d_%02d_%02d.glb'%(k//nz,k%nz,partidx)
            tmp=out/(file+'.tmp');write_glb(tmp,parts,images);tmp.replace(out/file)
            manifest.append(dict(file='detail/'+name+'/'+file,label='Sector %02d-%02d / %d'%(k//nz+1,k%nz+1,partidx+1),faces=len(a),bytes=(out/file).stat().st_size,bounds=[bmin.tolist(),bmax.tolist()],texture_pages=images));total+=len(a)
            del a,parts,images
        if len(manifest)%5==0:print(name,'tiles',len(manifest),'faces',total,flush=True)
    assert total==len(f)
    meta=dict(site=name,source_faces=len(f),tiles=manifest,tile_size_m=size,method='Original triangles and per-corner UVs; JPEG texture atlases resized to configured maximum pixel size; no geometric simplification; manually loaded spatial sectors.',source_texture_pages=len(tex),texture_max_px=texture_size,max_faces_per_part=max_faces,elapsed_s=round(time.time()-start,1))
    (out/'manifest.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
    print(name,'DONE',len(manifest),'tiles',total,'original faces',meta['elapsed_s'],'seconds',flush=True)
    shutil.rmtree(spool)
