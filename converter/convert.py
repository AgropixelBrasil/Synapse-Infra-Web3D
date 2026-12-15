from pathlib import Path
import argparse,tempfile,re,struct,json
import numpy as np
from glb_io import glb,rgba
from overview import run as overview
from texture_tiles import run as texture
def positive(v):
    x=float(v)
    if not np.isfinite(x) or x<=0:raise argparse.ArgumentTypeError('must be positive and finite')
    return x
def count(v):
    x=int(v)
    if x<1:raise argparse.ArgumentTypeError('must be positive')
    return x
def las(src,out,name,stride):
    with open(src,'rb') as f:h=f.read(375)
    if h[:4]!=b'LASF' or len(h)<227 or h[104]!=2:raise ValueError('Only uncompressed LAS point format 2 is supported')
    n=struct.unpack_from('<I',h,107)[0];off=struct.unpack_from('<I',h,96)[0];rec=struct.unpack_from('<H',h,105)[0]
    if n==0 or rec<26 or off+n*rec>Path(src).stat().st_size:raise ValueError('Invalid LAS header or record size')
    scale=np.array(struct.unpack_from('<3d',h,131))
    if not np.isfinite(scale).all() or np.any(scale<=0):raise ValueError('Invalid LAS scales')
    dt=np.dtype(dict(names=['xyz','rgb'],formats=[('<i4',3),('<u2',3)],offsets=[0,20],itemsize=rec))
    a=np.memmap(src,dtype=dt,mode='r',offset=off,shape=(n,))[::stride]
    center=np.array([(int(a['xyz'][:,i].min())+int(a['xyz'][:,i].max()))/2 for i in range(3)])
    x=np.empty((len(a),3),np.float32);c=np.empty((len(a),3),np.uint8)
    maximum=int(a['rgb'].max());den=65535 if maximum>255 else 255
    l=np.arange(256)/255;l=np.rint(np.where(l<=.04045,l/12.92,((l+.055)/1.055)**2.4)*255).astype('u1')
    for i in range(0,len(a),200000):
        sl=slice(i,i+200000);q=(a['xyz'][sl].astype(np.float64)-center)*scale
        x[sl]=q[:,[0,2,1]];x[sl,2]*=-1
        c[sl]=l[np.rint(a['rgb'][sl].astype(np.float32)*255/den).clip(0,255).astype('u1')]
    dest=out/(name+'_points.glb');glb(dest,x,rgba(c))
    (out/(name+'_points.json')).write_text(json.dumps(dict(source_points=n,display_points=len(x),stride=stride,orientation='source axes X,Z,-Y; centered; source projected coordinates assumed metric',color='sRGB to linear'),indent=2))
def main():
    p=argparse.ArgumentParser(description='Synapse Infra: convert archived geometry without a proprietary runtime')
    sub=p.add_subparsers(dest='mode',required=True)
    for mode in ('overview','texture','las'):
        q=sub.add_parser(mode);q.add_argument('--name',required=True);q.add_argument('--output',type=Path,required=True)
        if mode=='las':
            q.add_argument('--las',type=Path,required=True);q.add_argument('--stride',type=count,default=1)
        else:
            q.add_argument('--model-zip',type=Path,required=True);q.add_argument('--chunk-zip',type=Path,required=True)
            if mode=='overview':q.add_argument('--cell',type=positive,required=True)
            else:
                q.add_argument('--tile-size',type=positive,default=120.);q.add_argument('--max-faces',type=count,default=400000);q.add_argument('--texture-size',type=count,default=4096)
    a=p.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9_-]+',a.name):p.error('name may contain ASCII letters, numbers, underscores, hyphens only')
    a.output.mkdir(parents=True,exist_ok=True)
    if a.mode=='las':
        if (a.output/(a.name+'_points.glb')).exists():p.error('output already exists')
        las(a.las,a.output,a.name,a.stride);return
    if a.mode=='overview' and (a.output/(a.name+'_mesh_hd.glb')).exists():p.error('output already exists')
    # Temporary extraction is isolated from original files; released after memmaps close.
    with tempfile.TemporaryDirectory(prefix='synapse-',dir=a.output) as work:
        if a.mode=='overview':overview(a.name,a.model_zip,a.chunk_zip,a.output,work,a.cell)
        else:texture(a.name,a.model_zip,a.chunk_zip,a.output,work,a.tile_size,a.max_faces,a.texture_size)
if __name__=='__main__':main()
