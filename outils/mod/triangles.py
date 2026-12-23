"""Bilan des triangles d'un paquet construit : python outils/mod/triangles.py <mod> [détail]
par véhicule et par niveau de détail (mailles comptées autant de fois qu'elles sont posées), puis la rame entière."""
import sys,re,os,collections
B=sys.argv[1]+'/content/vehicle/train/mi20/'; N={}
def tri(m):
    if m not in N: t=open(B+m,encoding='utf8').read(); N[m]=sum(int(c)//12 for c in re.findall(r'position = \{\s*count = (\d+),\s*offset',t.split('vertexAttr')[0]))
    return N[m]
def lods(f):
    t=open(B+f,encoding='utf8').read(); o=[]; a=0
    for m in re.finditer(r'visibleFrom = (-?\d+),\s*visibleTo = (\d+),\s*\},\s*(?=\{|\})',t):
        o.append((int(m[1]),int(m[2]),collections.Counter(re.findall(r'mesh = "(msh/[^"]+)"',t[a:m.start()])))); a=m.end()
    return o
if __name__=='__main__':
    R=collections.Counter(); D=collections.defaultdict(collections.Counter)
    for k,n in (('lead',2),('dbl',2),('sht',2),('dblm',1),('souf',2),('souf2',2),('souf3',2)):
        for a,b,C in lods(f'mi20_{k}.mdl'):
            s=sum(tri(m)*c for m,c in C.items()); R[a,b]+=0; print(f'{k:6s} {a:4d}-{b:4d} m {s:7d} tri, {sum(C.values()):3d} mailles')
            for d in (0,25,60,150,400):
                if a<=d<b: R['rame a',d]+=n*s; [D[d].update({m:n*c*tri(m)}) for m,c in C.items()]
    for d in (0,25,60,150,400):
        print('RAME a',d,'m :',R['rame a',d]); print('   ',', '.join(f'{m[4:-4]} {c}' for m,c in D[d].most_common(int(sys.argv[2]) if len(sys.argv)>2 else 12)))
