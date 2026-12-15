import json, struct, zipfile, pathlib, numpy as np
def glb(path, xyz, rgb, idx=None):
    xyz=np.ascontiguousarray(xyz,dtype='<f4'); rgb=np.ascontiguousarray(rgb,dtype='u1')
    chunks=[]; views=[]; acc=[]
    def add(a,target,ctype,kind,normalized=False,bounds=False):
        offset=sum(len(x) for x in chunks); b=a.tobytes(); chunks.append(b+b'\0'*((-len(b))%4))
        views.append(dict(buffer=0,byteOffset=offset,byteLength=len(b),target=target))
        d=dict(bufferView=len(views)-1,componentType=ctype,count=len(a),type=kind)
        if normalized:d['normalized']=True
        if bounds:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        acc.append(d); return len(acc)-1
    prim=dict(attributes=dict(POSITION=add(xyz,34962,5126,'VEC3',bounds=True),COLOR_0=add(rgb,34962,5121,'VEC3',True)),mode=0 if idx is None else 4,material=0)
    if idx is not None:prim['indices']=add(np.asarray(idx,dtype='<u4').ravel(),34963,5125,'SCALAR')
    binary=b''.join(chunks); doc=dict(asset=dict(version='2.0',generator='Agropixel pilot'),extensionsUsed=['KHR_materials_unlit'],materials=[dict(doubleSided=True,extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(baseColorFactor=[1,1,1,1],metallicFactor=0,roughnessFactor=1))],scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0)],meshes=[dict(primitives=[prim])],accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(binary))])
    # glTF vertex attributes require 4-byte alignment per element; use RGBA.
    # RGB is supplied as RGBA by callers.
    acc[1]['type']='VEC4'
    j=json.dumps(doc,separators=(',',':')).encode(); j+=b' '*((-len(j))%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(binary)));f.write(struct.pack('<I4s',len(j),b'JSON'));f.write(j);f.write(struct.pack('<I4s',len(binary),b'BIN\0'));f.write(binary)
    print(path.name,len(xyz),'vertices',0 if idx is None else len(idx),'faces',path.stat().st_size,flush=True)
def rgba(c):
    return np.column_stack((c,np.full(len(c),255,dtype=np.uint8)))
