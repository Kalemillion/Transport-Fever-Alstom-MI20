"""Cotes des voitures lues sur la photo du train entier (flanc plan, en perspective) : python outils/photo/cotes_profil.py
u = colonne de l'image pleine résolution (8146 px). Étalons : cotes de la voiture de tête (19,25 m) ; toutes les portes ont la même largeur (inconnue)."""
import numpy as np
from scipy.optimize import least_squares
TETE=[(1695,1957.5),(2917,3119)]; CT=(4.684,14.695)                      # vantaux de la tête, axes connus
VIT=[((2113.5,2263.5),7.4045,1.1922),((2371,2511.5),9.4561,1.2001)]      # vitres de la tête, cotées sur une autre photo
P={'2 av':(3612,3775),'2 ar':(4364,4497.5),'3 av':(4670.5,4791.5),'3 ar':(5090,5196),'4 av':(5335,5431.5)}
H={'t av':(1826,247.5),'t ar':(3018,213),'2 av':(3693,193.5),'2 ar':(4431,173.5),'3 av':(4731,167),'3 ar':(5143,156.5),'4 av':(5383,148.5)}     # hauteur des vantaux
PT={'fin tete':3330,'vitre tete a':3166,'vitre tete b':3258.5,'2 debut':3396,'2 vitre av a':3470,'2 vitre av b':3555,'2 bas1 a':3845,'2 bas1 b':3942.5,'2 bas2 a':3974,'2 bas2 b':4070,'2 bas3 a':4099,'2 bas3 b':4191,'2 bas4 a':4220,'2 bas4 b':4306.5,'2 vitre ar a':4520,'2 vitre ar b':4548.5,'2 fin':4571,'3 debut':4599,'3 vitre av a':4621.5,'3 vitre av b':4649,'3 baie3 a':5005,'3 baie3 b':5070,'3 vitre ar a':5214.5,'3 vitre ar b':5237.5,'3 fin':5255,'4 debut':5275,'4 vitre av a':5294,'4 vitre av b':5317}
f=lambda q,u:q[0]+q[1]*(u-3000)/(1-q[2]*(u-3000)*1e-4)      # projection d'une droite
def ajuste(b=0,rng=None):
    n=(lambda s:rng.normal(0,s)) if rng else (lambda s:0)
    T=[(a+n(1),c+n(1)) for a,c in TETE]; V=[((a+n(1),c+n(1)),m,w) for (a,c),m,w in VIT]; Q={k:(a+n(1),c+n(1)) for k,(a,c) in P.items()}; h={k:(u,v+n(1)) for k,(u,v) in H.items()}
    def r(q):
        o=[]
        for (a,c),m in zip(T,CT): o+=[(f(q,a)-m+q[3]/2)*80,(f(q,c)-m-q[3]/2)*80]
        for (a,c),m,w in V: o+=[(f(q,a)-m+w/2)*60,(f(q,c)-m-w/2)*60]
        for a,c in Q.values(): o.append((f(q,c)-f(q,a)-q[3])*70)
        o+=[(q[4]*(1-q[2]*(u-3000)*1e-4)-v)*1. for u,v in h.values()]      # hauteur proportionnelle a 1/profondeur
        return o
    return least_squares(r,[14.6,.009,1.,1.87,213],x_scale=[1,.001,.1,.1,20],loss='soft_l1',f_scale=2)
if __name__=='__main__':
    s=ajuste(); q=s.x; rng=np.random.default_rng(1); E=[ajuste(rng=rng).x for _ in range(60)]
    print('q',q.round(4),'largeur commune des portes',q[3].round(3),'residus',np.round(s.fun,1))
    c=lambda q,k:np.mean([f(q,u) for u in P[k]])
    def dit(n,g): print(f'{n:34s} {g(q):7.3f} +- {np.std([g(e) for e in E]):.3f}')
    dit('tete : axe porte ar -> fin caisse',lambda q:f(q,PT['fin tete'])-14.695); dit('fin de caisse tete, depuis le nez',lambda q:f(q,PT['fin tete']))
    dit('soufflet 1-2',lambda q:f(q,PT['2 debut'])-f(q,PT['fin tete'])); dit('soufflet 2-3',lambda q:f(q,PT['3 debut'])-f(q,PT['2 fin'])); dit('soufflet 3-4',lambda q:f(q,PT['4 debut'])-f(q,PT['3 fin']))
    for a in ('2','3'):
        dit(f'voiture {a} longueur caisse',lambda q:f(q,PT[a+' fin'])-f(q,PT[a+' debut'])); dit('  debut -> axe porte av',lambda q:c(q,a+' av')-f(q,PT[a+' debut'])); dit('  entraxe des portes',lambda q:c(q,a+' ar')-c(q,a+' av')); dit('  axe porte ar -> fin',lambda q:f(q,PT[a+' fin'])-c(q,a+' ar'))
    dit('voiture 4 debut -> axe porte av',lambda q:c(q,'4 av')-f(q,PT['4 debut']))
    for k in PT:
        if k.endswith(' a'): k=k[:-2]; dit('vitre '+k+' largeur',lambda q:f(q,PT[k+' b'])-f(q,PT[k+' a'])); 
    for k in ('2 bas1','2 bas2','2 bas3','2 bas4'): dit(k+' centre / debut v2',lambda q:(f(q,PT[k+' b'])+f(q,PT[k+' a']))/2-f(q,PT['2 debut']))
    dit('2 vitre av centre / debut',lambda q:(f(q,PT['2 vitre av b'])+f(q,PT['2 vitre av a']))/2-f(q,PT['2 debut'])); dit('vitre tete centre',lambda q:(f(q,PT['vitre tete b'])+f(q,PT['vitre tete a']))/2)
