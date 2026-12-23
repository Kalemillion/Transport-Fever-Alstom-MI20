// node simplifier.mjs <taches.json> : mailles brutes (.f32 / .u32) -> meshoptimizer (contraction d'arêtes, erreur bornée en mètres).
// poids : mètres d'erreur comptés pour une unité de normale ou d'UV ; une arête vive ou une limite de couleur dépasse donc la tolérance.
import fs from 'node:fs'; import {pathToFileURL} from 'node:url'; const {taches,meshopt}=JSON.parse(fs.readFileSync(process.argv[2]));
const {MeshoptSimplifier:M}=await import(pathToFileURL(meshopt)); await M.ready;
for(const t of taches){const b=fs.readFileSync(t.f+'.v'),V=new Float32Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)),c=fs.readFileSync(t.f+'.i');let I=new Uint32Array(c.buffer.slice(c.byteOffset,c.byteOffset+c.length));
 const n=V.length/8,P=new Float32Array(3*n),A=new Float32Array(5*n);for(let i=0;i<n;i++){P.set(V.subarray(8*i,8*i+3),3*i);A.set(V.subarray(8*i+3,8*i+8),5*i)}
 const e=M.getScale(P,3),w=[t.n/e,t.n/e,t.n/e,t.uv/e,t.uv/e],F=['ErrorAbsolute','Permissive'];if(t.prune)F.push('Prune');
 // sommets verrouillés par le contrôle de fidélité (fidele.py) : 1 = ne bouge pas
 const L=new Uint8Array(n);
 if(t.garde){ // 2 = limite de couleur ou arête vive : le sommet ne glisse que le long de cette ligne
  const H=new Map;for(let i=0;i<n;i++){const k=Math.round(P[3*i]*1e4)+','+Math.round(P[3*i+1]*1e4)+','+Math.round(P[3*i+2]*1e4);(H.get(k)||H.set(k,[]).get(k)).push(i)}
  for(const g of H.values())for(const i of g)for(const j of g){if(i<=j)continue;const du=Math.hypot(A[5*i+3]-A[5*j+3],A[5*i+4]-A[5*j+4]),c=A[5*i]*A[5*j]+A[5*i+1]*A[5*j+1]+A[5*i+2]*A[5*j+2];if(du*t.uv>t.tol*.5||c<t.cos)L[i]=L[j]=2}}
 if(fs.existsSync(t.s+'.l')){const q=fs.readFileSync(t.s+'.l');for(let i=0;i<n;i++)if(q[i])L[i]=1}
 let a=I.length;for(let k=0;k<4;k++){[I]=M.simplifyWithAttributes(I,P,3,A,5,w,L,0,t.tol,F);if(I.length>=a*.995)break;a=I.length;if(k||1)break}
 fs.writeFileSync(t.s+'.o',Buffer.from(I.buffer,I.byteOffset,I.byteLength))}
