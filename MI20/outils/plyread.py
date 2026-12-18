import numpy as np
def read(p):
    f=open(p,'rb'); h=b''
    while not h.endswith(b'end_header\n'): h+=f.readline()
    hd=h.decode(); n=int([l for l in hd.splitlines() if l.startswith('element vertex')][0].split()[-1])
    props=[l.split() for l in hd.splitlines() if l.startswith('property')]
    fixed=sum({'float32':4,'float':4,'uint8':1,'uchar':1}[p[1]] for p in props if p[1]!='list')
    names=[p[2] for p in props if p[1]!='list']; lists=sum(1 for p in props if p[1]=='list')
    b=f.read(); B=np.frombuffer(b,np.uint8); off=np.empty(n,np.int64); o=0
    for i in range(n):
        off[i]=o; o+=fixed
        for _ in range(lists): k=b[o]; o+=1+4*k
    R=B[off[:,None]+np.arange(fixed)]
    xyz=R[:,:12].copy().view('<f4').reshape(n,3); col=R[:,12:15]
    nrm=R[:,15:27].copy().view('<f4').reshape(n,3) if 'nx' in names else np.zeros((n,3),np.float32)
    return xyz,nrm,col
