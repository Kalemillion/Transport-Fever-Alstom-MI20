import numpy as np
PPM=212; W=4096; Z0,Z1=0.5,4.3; SH=int((Z1-Z0)*PPM)  # 805 px      # above the 128-170 px/m of the wiki TF3 (Guidelines > Texturing, "aim for") on purpose: the 4096 atlas stays the same size, and the maps halved to 2048 (mga, normal, glass) would fall to 85 px/m
JOINT=1.7
EXT=1.08      # whole-train photo (outils/photo/cotes_profil.py): the gangway 1-2 is 1.08 m nearer the lead car's rear door; cars 2 and 6 have a longer platform on that side
LEAD,DBL,SHT=19.25-EXT,14.33,11.335  # DBL: car 4; cars 2 and 6: DBL+EXT. 2*18.17+2*15.41+14.33+2*11.335 = 104.16
ROW={'leadL':0,'leadR':SH,'dbl':2*SH,'sht':3*SH}
FRONT=(3100,3*SH)          # front face origin (y=-1.55, z=Z1)
SW_Y=4*SH+20               # swatches
SW=['dark','grey','lightgrey','black','white','blue','interior','grille','wheel','roof','floor','metal','seat',
 'seat_b','seat_n','seat_g','seat_r','ifloor','ifloor_d','ceil','cove','stair','steel','shell','bellow','screen',
 'plan','rerb','sticker','ufr','prio','desk','dash','yellow','red','cabscreen','pane','ifloor_m','brass']
# screens drawn in the free part of the atlas (x,y,w,h in px)
PANEL={'p_long':(3050,1612,1040,300),'p_court':(3050,1920,560,230),'souf':(3060,2364,256,48),'soufn':(3340,2364,256,48),'p_bienv':(3050,2235,560,120),'p_sv1':(3620,1920,200,440),'p_sv2':(3830,1920,200,440),
 'c_d1':(2420,2425,160,130),'c_d2':(2590,2425,160,130),'c_d3':(2760,2425,160,130),'c_d4':(2930,2425,160,130),'c_left':(2420,2565,240,170),'c_right':(2670,2565,420,170),'c_btn':(2420,2745,170,170),'c_wall':(2600,2745,220,170),'c_mid':(2830,2745,60,130),'c_grid':(2420,2925,600,50),'hood':(2425,2990,660,92),'olive':(3780,2430,50,50),'hose':(3850,2430,50,50),'smoke':(3920,2430,50,50)}
def sw_uv(name):
    if name in PANEL: x,y,w,h=PANEL[name]; return (x/W,y/W,(x+w)/W,(y+h)/W)
    i=SW.index(name); x,y=sw_xy(i); return ((x+40)/W,(y+40)/W,(x+240)/W,(y+240)/W)
def sw_xy(i): return (i%13*300,SW_Y+i//13*282)
# painted tiles of the bogies and wheels (free corner of the atlas, right of the swatches): one per colour, 204 x 88 px; the faces are projected on them
# by their place on the bogie (geo.paint), so the paint runs on from face to face; bogie tiles darken and turn brown toward the rail, wheel tiles are even
BOGT=['dark','grey','lightgrey','black','white','shell','w_dark','w_metal','w_wheel','w_brass']; BX,BZ=(-1.7,1.7),(-.15,1.35)      # u: x (or y) in m, v: height above the rail
def bog_px(i): return (3770,2500+96*i) if i<7 else (3890,3268+96*(i-7))
def bog_uv(n): x,y=bog_px(BOGT.index(n)); return ((x+4)/W,(y+4)/W,(x+200)/W,(y+84)/W)
def strip_uv(row,c,z): return (c*PPM/W,(ROW[row]+(Z1-z)*PPM)/W)
def front_uv(y,z): return ((FRONT[0]+(y+1.55)*PPM)/W,(FRONT[1]+(Z1-z)*PPM)/W)
NZ=[(.4,.29),(.82,.285),(1.2,.285),(1.45,.285),(1.56,.305),(1.65,.335),(1.75,.375),(1.85,.415),(2.0,.475),(2.6,.7432),(3.2,1.0114),(3.7,1.2349),(3.8,1.2796),(3.86,1.355),(3.91,1.45),(3.96,1.54),(4.0,1.61),(4.03,1.66),(4.05,1.70)]   # z 2.0-3.8: the windscreen, one plane; measured on the side photo, shifted so that the coupler ends at d=0
try:
    from scipy.interpolate import PchipInterpolator,CubicSpline
    _wn=PchipInterpolator([.4,.6,.82,1.0,1.16,2.9,3.2,3.41,3.6,3.72,3.82,3.91,3.96,3.99,4.03,4.05],[1.31,1.40,1.465,1.49,1.5,1.5,1.47,1.43,1.355,1.28,1.175,1.06,.92,.80,.48,0])     # half width of the nose, smooth
    _xf=PchipInterpolator([a for a,_ in NZ],[b for _,b in NZ])
except ImportError: pass      # Blender's python: only needs the sizes
PY=[(2.0,1.0),(2.15,1.055),(2.35,1.115),(2.56,1.16),(2.8,1.195),(3.0,1.205),(3.18,1.195),(3.36,1.17),(3.5,1.115),(3.6,1.03),(3.69,.9),(3.75,.7),(3.795,.4),(3.82,0)]   # half width of the windscreen
def flat(z):      # share of the half width that is plane: the windscreen never bulges
    if z<2: return float(np.interp(z,[1.4,2.0],[0,.673]))
    return (float(np.interp(z,[a for a,_ in PY],[b for _,b in PY]))+.01)/wn(z)
def nd(s,z):
    """distance from the front end of the nose skin, s = |y| / half width"""
    f=flat(z); t=min(1,max(0,(s-f)/(1-f))); n=float(np.interp(z,[.5,1.0,1.4,1.8,2.3,3.2],[2.7,3.0,2.9,2.4,2.2,2.2]))
    d=JOINT-(JOINT-xf(z))*(1-t**n)**(1/n)
    return min(d,nd(s,2.0)) if z<2.0 else d      # below the lamps the corners drop straight down: no hollow in the outline (photos)
def wn(z): return max(.02,float(_wn(min(max(z,.4),4.05))))
def xf(z): return float(_xf(min(max(z,NZ[0][0]),NZ[-1][0])))
# seat texture (2048): 4 fabrics side by side, then the plastic shell
SEATCOL='bngr'
def fab_uv(col,a,b): k=SEATCOL.index(col[-1]); return ((32+k*512+(a+1)/2*448)/2048,(1184-b*1152)/2048)   # a -1..1 across, b 0 (front of the cushion) .. 1 (top of the back)
def shell_uv(a,b): return ((100+(a%1)*800)/2048,(1400+(b%1)*500)/2048)
L_={'lead':LEAD,'dbl':DBL+EXT,'sht':SHT}
DOORS={'lead':[4.684,14.695],'dblm':[DBL/2-4.55,DBL/2+4.55],'sht':[SHT/2-3.48,SHT/2+3.48]}
DW=.825; DZ0,DZ1=1.15,3.21      # door opening 1.65 x 2.06 m (measured on the video); sill = floor, 1.15 m above the rail
OPT={'mid':False,'m':DBL/2+EXT}      # m: middle of the saloons of the double-deck car at hand (not the middle of cars 2 and 6)
MIDW=(DBL/2+1.60,DBL/2+3.00,.86,1.97)      # middle car (side -y, strip coordinates, heights): no lower window there; its own copy of the textures, painted plain over this box
BOG={'lead':[3.78,16.55-EXT],'sht':[],'dblm':[]}      # own (motor) bogies; the end double-deck car has one, towards the lead car; the others stand on the Jakobs bogies of the short bellows
PIV={'lead':[3.78,16.55-EXT],'sht':[.05,SHT-.05],'dblm':[.05,DBL-.05]}      # points the game follows the track with (fake bogies): own bogies, else the ends at the Jakobs bogies
def voiture(mid):
    """sizes of 'dbl' for the car at hand: the middle one (car 4) or an end one (cars 2 and 6: EXT longer in front)"""
    OPT['mid']=mid; e=0 if mid else EXT; OPT['m']=DBL/2+e; L_['dbl']=DBL+e; DOORS['dbl']=[DBL/2-4.55+e,DBL/2+4.55+e]
    BOG['dbl']=[DBL/2-5.3+e]; PIV['dbl']=[DBL/2-5.3+e,DBL+e-.05]
voiture(False)

# transparent panes (d0,d1,z0,z1), d read on the texture strip (same d on both sides for 'lead')
def _w(d,z0,z1,w): return (d-w/2,d+w/2,z0,z1)
LEADWIN=((7.4045,1.1922),(9.4561,1.2001),(11.1053,1.2116),(12.770,1.2198))     # glass of the lead car windows, measured on the side photo
DZL=3.358            # top of the leaves (outside): 15 cm over the lintel, on every car (side photo)
DWK={'lead':.9335}   # end cars: wider leaves (side photo: 1.867 m)
dwk=lambda k:DWK.get(k,DW)
ENDW=.94; ENDX=1.02; ENDZ=(2.43,3.02); COURT=.43      # long end windows on both sides of the gangways 1-2 and 6-7 (measured on the whole-train photo), COURT: the others; ENDX: centre of the long one on the double-deck strip
LEADEND=LEAD-1.57; LONGX=1.60      # centres of the long windows: lead car, cars 2 and 6
WIN={'lead':[_w(d,1.851,3.044,w) for d,w in LEADWIN]+[_w(LEADEND,*ENDZ,ENDW),(2.03,2.36,2.28,3.06),(2.03,2.36,1.72,2.22)],
 'dblm':[_w(DBL/2+x,3.02,3.84,1.15) for x in (-2.2,-.73,.73,2.2)]+[_w(DBL/2+x,1.0,1.85,1.15) for x in (-2.325,-.775,.775,2.325)]+[_w(x,*ENDZ,COURT) for x in (.95,DBL-.95)],
 'sht':[_w(SHT/2+x,1.98,3.1,1.35) for x in (-1.70,0,1.70)]+[_w(x,*ENDZ,COURT) for x in (.8,SHT-.8)]}
DOORWIN=(.19,.69,1.42,3.05)
DWINK={'lead':(.22,.735,1.435,3.025)}
dwin=lambda k:DWINK.get(k,DOORWIN)
STICK={'lead':(2.385,2.645)}
stick=lambda k:STICK.get(k,(2.45,2.71))   # from the door axis (photo of the open-air door: 16 cm from the joint, 16 cm under the lintel, 27 cm over the sill)
def wins(kind,side):
    L=L_[kind]
    if kind=='dbl' and not OPT['mid']: return [(a+EXT,b+EXT,c,d) for a,b,c,d in WIN['dblm'] if not (c==ENDZ[0] and a<2)]+[_w(LONGX,*ENDZ,ENDW)]
    if kind=='dbl': kind='dblm'
    w=WIN[kind] if side>0 or kind=='lead' else [(L-b,L-a,c,d) for a,b,c,d in WIN[kind]]
    if kind=='dblm' and side<0: w=[q for q in w if not (q[3]<2 and q[0]<DBL/2-2.325<q[1])]      # middle car: the technical cabinet hides one lower window
    return w
MOT={'lead','sht'}      # power cars
