import math
from outils.mod.specs import *
from PIL import Image,ImageDraw,ImageFont
import os,sys,struct,io
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
alb=Image.new('RGB',(W,W),(60,62,66)); mga=Image.new('RGB',(W,W),(0,90,255))
hgt=Image.new('L',(W,W),128); HD=ImageDraw.Draw(hgt)      # relief
opa=Image.new('L',(W,W),255); O=ImageDraw.Draw(opa); A=ImageDraw.Draw(alb); M=ImageDraw.Draw(mga)
WHITE=(232,234,238);BLUE=(112,168,236);BLACK=(16,17,21);PINK=(196,40,120);FR=(158,164,172);GLASS=(14,18,20)
G={'paint':(0,235,255),'glass':(20,240,255),'black':(34,200,255),'metal':(140,140,255),'mat':(0,70,255)}
F=lambda s,b='arialbd.ttf':ImageFont.truetype('C:/Windows/Fonts/'+b,int(s*PPM))
import subprocess,glob
class LG:    # the user's SVG logos
    c={}; DIR=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','references','logos')
    def get(name):
        if name in LG.c: return LG.c[name]
        base=name.split(':')[0]; f=[p for p in glob.glob(LG.DIR+'/*.svg') if os.path.basename(p).lower().replace('é','e')==base.lower()+'.svg'][0]
        raw=subprocess.run(['magick','-background','none','-density','300','svg:-','-resize','3000x3000','png:-'],input=open(f,'rb').read(),capture_output=True,check=True).stdout
        im=Image.open(io.BytesIO(raw)).convert('RGBA'); im=im.crop(im.getchannel('A').point(lambda v:255*(v>20)).getbbox())
        if ':' in name:          # parts of the Île-de-France Mobilités logo
            a=np.array(im.getchannel('A'))>20; cols=np.where(~a.any(0))[0]; x=[v for v in cols if v>im.width*.7][0]
            left=a[:,:x]; rows=np.where(left.sum(1)==0)[0]; y=[v for v in rows if im.height*.35<v<im.height*.75][0]
            im={'picto':im.crop((x,0,im.width,im.height)),'word':im.crop((0,0,x,y)),'mob':im.crop((0,y,x,im.height))}[name.split(':')[1]]
            im=im.crop(im.getchannel('A').point(lambda v:255*(v>20)).getbbox())
        LG.c[name]=im; return im
    def paste(name,x,y,w,col=None):      # top-left
        im=LG.get(name); r=im.resize((max(1,round(w)),max(1,round(w*im.height/im.width))),Image.LANCZOS)
        if col: n=Image.new('RGBA',r.size,col); n.putalpha(r.getchannel('A')); r=n
        alb.paste(r.convert('RGB'),(round(x),round(y)),r.getchannel('A')); return r.height
    def put(name,cx,cy,w,col=None):
        im=LG.get(name); LG.paste(name,cx-w/2,cy-w*im.height/im.width/2,w,col)
    def side(x,cy,total,mob,c2):
        n='Logo_IdFMobilites'; W_=LG.get(n+':word'); k=total*(1-mob)            # pictogram + gap + word
        rw=W_.height/W_.width; ww=k/(1+rw*1.0+rw*.28); h=ww*rw                  # pictogram as tall as the word
        LG.paste(n+':picto',x,cy-h/2,h); LG.paste(n+':word',x+h*1.28,cy-h/2,ww)
        mw=total*mob-h*.2; m=LG.get(n+':mob'); LG.paste(n+':mob',x+total-mw,cy+h/2-mw*m.height/m.width,mw,c2)
class Strip:
    def __init__(s,row,L,flip=False): s.y=ROW[row];s.L=L;s.f=flip
    def X(s,d): return (s.L-d if s.f else d)*PPM
    def Y(s,z): return s.y+(Z1-z)*PPM
    def box(s,d0,d1,z0,z1): a,b=sorted((s.X(d0),s.X(d1))); return (a,s.Y(z1),b,s.Y(z0))
    def rect(s,d0,d1,z0,z1,c,g='paint',r=0):
        b=s.box(d0,d1,z0,z1); A.rounded_rectangle(b,r*PPM,fill=c); M.rounded_rectangle(b,r*PPM,fill=G[g])
    def rel(s,d0,d1,z0,z1,v,r=0,w=0):
        HD.rounded_rectangle(s.box(d0,d1,z0,z1),r*PPM,**({'outline':v,'width':w} if w else {'fill':v}))
    def line(s,d0,z0,d1,z1,v=70,w=3): HD.line([(s.X(d0),s.Y(z0)),(s.X(d1),s.Y(z1))],fill=v,width=w)
    def clear(s,d0,d1,z0,z1,r,a=70): O.rounded_rectangle(s.box(d0,d1,z0,z1),r*PPM,fill=a)
    def poly(s,pts,c,g='paint'):
        p=[(s.X(d),s.Y(z)) for d,z in pts]; A.polygon(p,fill=c); M.polygon(p,fill=G[g])
    def text(s,d,z,t,size,c,font='arialbd.ttf',anchor='mm'):
        A.text((s.X(d),s.Y(z)),t,font=F(size,font),fill=c,anchor=anchor)
    def picto(s,d,z,w,bg=BLUE,fg=WHITE):
        h=w/2; s.rect(d-h,d+h,z-h,z+h,bg,'paint',w*.18)
        cx,cy,u=s.X(d),s.Y(z),w*PPM
        A.ellipse((cx-.09*u,cy-.36*u,cx+.07*u,cy-.2*u),fill=fg)
        A.line([(cx-.28*u,cy+.02*u),(cx-.05*u,cy-.06*u),(cx+.24*u,cy-.2*u)],fill=fg,width=max(2,int(.06*u)),joint='curve')
        A.line([(cx-.28*u,cy+.36*u),(cx-.02*u,cy+.1*u),(cx+.12*u,cy+.15*u),(cx+.3*u,cy+.36*u)],fill=fg,width=max(2,int(.07*u)),joint='curve')
    def boxpaste(s,name,d0,d1,z0,z1,col=None):      # a logo stretched into a measured box
        im=LG.get(name); a,b=sorted((s.X(d0),s.X(d1))); w,h=max(1,round(b-a)),max(1,round(s.Y(z0)-s.Y(z1))); r=im.resize((w,h),Image.LANCZOS)
        if col: n=Image.new('RGBA',r.size,col); n.putalpha(r.getchannel('A')); r=n
        alb.paste(r.convert('RGB'),(round(a),round(s.Y(z1))),r.getchannel('A'))
    def textbox(s,t,d0,d1,zb,zc,c,font='arialbd.ttf',fit=False):       # text whose ink runs from d0 to d1, base line zb, capitals up to zc; fit: own proportions, as large as the box allows, centred
        f=ImageFont.truetype('C:/Windows/Fonts/'+font,400); x0,y0,x1,y1=f.getbbox(t,anchor='ls'); cap=-f.getbbox('M',anchor='ls')[1]
        m=Image.new('L',(x1-x0+80,y1-y0+80),0); ImageDraw.Draw(m).text((40-x0,40-y0),t,font=f,fill=255,anchor='ls')
        ix0,_,ix1,_=m.point(lambda v:255*(v>100)).getbbox(); base=40-y0      # exact ink, not the advance box
        sx=(abs(s.X(d1)-s.X(d0)))/(ix1-ix0); sy=(s.Y(zb)-s.Y(zc))/cap; a=min(s.X(d0),s.X(d1))
        if fit: f_=min(sx,sy); a+=(abs(s.X(d1)-s.X(d0))-(ix1-ix0)*f_)/2; sx=sy=f_
        m=m.resize((max(1,round(m.width*sx)),max(1,round(m.height*sy))),Image.LANCZOS)
        alb.paste(Image.new('RGB',m.size,c),(round(a-ix0*sx),round(s.Y(zb)-base*sy)),m)
    def put(s,name,d,z,w,col=None):      # centred on d
        LG.put(name,s.X(d),s.Y(z),w*PPM,col)
    def logo(s,c0,z,total,mob,c2):       # side logo: pictogram, word, 'mobilités' on one line; c0 = canvas-left in metres, mob = its relative width
        LG.side(c0*PPM,s.Y(z),total*PPM,mob,c2)
    def window(s,d,z0,z1,w,col=GLASS,txt=None,r=.12,low=None,m=.08):
        s.rect(d-w/2-m,d+w/2+m,z0-m,z1+m,FR,'metal',r+.04)
        s.rel(d-w/2-m-.02,d+w/2+m+.02,z0-m-.02,z1+m+.02,95,r+.06); s.rel(d-w/2-m,d+w/2+m,z0-m,z1+m,160,r+.04); s.rel(d-w/2,d+w/2,z0,z1,120,r)
        s.rect(d-w/2,d+w/2,z0,z1,col,'glass',r); (None if txt else s.clear(d-w/2,d+w/2,z0,z1,r))
        if txt:
            s.rect(d-w/2,d+w/2,z0,z0+(z1-z0)*.28,low or tuple(int(v*.75) for v in col),'glass',r)
            s.text(d,(z0+z1)/2+.12,'+',.34,WHITE); s.text(d,(z0+z1)/2-.1,txt,.2,WHITE)
            O.text((s.X(d),s.Y((z0+z1)/2+.12)),'+',font=F(.34),fill=255,anchor='mm'); O.text((s.X(d),s.Y((z0+z1)/2-.1)),txt,font=F(.2),fill=255,anchor='mm')
        else:  # soft reflection
            b=s.box(d-w/2+.1,d+w/2-.1,z0+.1,z1-.1)
            A.polygon([(b[0],b[3]),(b[0]+(b[2]-b[0])*.35,b[1]),(b[0]+(b[2]-b[0])*.55,b[1]),(b[0]+(b[2]-b[0])*.2,b[3])],fill=(24,30,32))
    def door(s,d,ops,kind='x'):       # ops: SNCF + RATP leaf logos, else Île-de-France Mobilités. Lead car: every size measured on the side photo
        LW=dwk(kind); ld=kind=='lead'; TOP=3.371; DWN=dwin(kind); sa,sb=stick(kind)
        bw,rw,gw=(LW+.2035,LW+.0445,LW+.0145) if ld else (LW+.16,LW+.04,LW+.012)
        s.rect(d-bw,d+bw,DZ0-.11,TOP,BLACK,'black',.228 if ld else .14); s.rect(d-bw,d+bw,.8,DZ0+.14,BLACK,'black')     # dark band round each door: part of the livery
        s.rect(d-rw,d+rw,DZ0-.03,TOP,(206,209,213),'paint',.13 if ld else .06)     # thin light grey frame round the leaves
        s.rect(d-gw,d+gw,DZ0-.02,TOP,(34,36,40),'black',.11 if ld else .05)        # gap
        s.rect(d-LW,d+LW,DZ0,DZL,WHITE,'paint',.10 if ld else .04)                 # leaves: 15 cm over the lintel
        sw_,jw=(.1855,.035) if ld else (.15,.03)
        s.rect(d-sw_,d+sw_,DZ0,DZL,BLUE); s.rect(d-jw,d+jw,DZ0,DZL,BLACK)
        for k in(-1,1):
            c=d+k*(DWN[0]+DWN[1])/2; hw=(DWN[1]-DWN[0])/2; z0,z1=DWN[2:]      # pane: rounded rectangle, thick black gasket
            s.rect(c-hw-.035,c+hw+.035,z0-.035,z1+.035,(40,42,46),'black',.15); s.rect(c-hw,c+hw,z0,z1,GLASS,'glass',.12); s.clear(c-hw,c+hw,z0,z1,.12)
            s.rect(c-.2,c+.2,sa,sb,(62,42,150),'paint',.03); zm=(sa+sb)/2
            if ld: s.rect(c-.047,c+.047,zm-.049,zm+.049,(214,40,44),'paint',.047)
            else: s.rect(c-.04,c+.04,2.54,2.62,(214,40,44),'paint',.04)
        if ld:      # brand logos on the leaves, over the panes: they open with them
            a_,b_=(d+.556,d-.521) if s.f else (d-.556,d+.521)
            if ops: LG.put('Logotype_SNCF_Voyageurs_2020',s.X(a_),s.Y(3.219),.195*PPM); LG.put('RATP_Logo',s.X(b_),s.Y(3.213),.362*PPM)
            else: LG.put('Logo_IdFMobilites',s.X(b_),s.Y(3.215),.36*PPM)
        else:
            lo,hi=sorted((s.X(d-.50),s.X(d+.50))); zl=3.216
            if ops: LG.put('Logotype_SNCF_Voyageurs_2020',lo,s.Y(zl),.17*PPM); LG.put('RATP_Logo',hi,s.Y(zl),.30*PPM)
            else: LG.put('Logo_IdFMobilites',hi,s.Y(zl),.32*PPM)
        s.rel(d-rw,d+rw,DZ0-.03,TOP,100,.06); s.rel(d-LW,d+LW,DZ0,DZL,128); s.rel(d-LW,d+LW,DZ0,DZL,60,0,5); s.line(d,DZ0,d,DZL,40,7)
        for k in(-1,1):
            c=d+k*(DWN[0]+DWN[1])/2; hw=(DWN[1]-DWN[0])/2; z0,z1=DWN[2:]; s.rel(c-hw-.045,c+hw+.045,z0-.045,z1+.045,165,.16); s.rel(c-hw,c+hw,z0,z1,118,.12); s.rel(c-.2,c+.2,sa,sb,124,.02)
        if ld:      # above the door: grey plate, framed display, rail and lamp (side photo; no yellow plate)
            pass      # the closing lamp is in relief (geo.py)
        else:
            pass      # the plate above the door is in relief now (geo.py)
    def base(s,top=3.69,blk=1.88,rl=3.93):
        s.rect(0,s.L,Z0,Z1,WHITE); s.rect(0,s.L,top,Z1,BLUE); s.rect(0,s.L,Z0,blk,BLACK,'black')
        for d in np.arange(1.9,s.L-.5,2.2): s.rect(d-.004,d+.004,3.95,4.1,(70,110,170))
        s.rect(0,s.L,rl-.004,rl+.004,(36,52,100) if rl<3.9 else (70,110,170)); s.line(0,rl,s.L,rl,60,4); s.line(0,.97,s.L,.97,70,4); s.line(0,DZ0,s.L,DZ0,108,3)
        for d in np.arange(1.9,s.L-.5,2.2): s.line(d,3.93,d,4.3,70,3)
        for d in np.arange(.6,s.L-.3,.55): s.rel(d-.012,d+.012,.905,.93,170,.01)
    def ends(s,both=True):
        for d in([0,s.L] if both else [s.L]): s.rect(max(0,d-.06),min(s.L,d+.06),Z0,3.95,(40,42,46),'mat')
def lead(row,flip):
    s=Strip(row,LEAD,flip); s.base(3.634,1.844,3.8375)      # every size below measured on the side photo (camera fitted on it)
    WAVE=[(2.645,.80),(2.7,.882),(2.75,.957),(2.8,1.045),(2.85,1.137),(2.9,1.232),(2.95,1.327),(3.0,1.427),(3.05,1.527),(3.1,1.617),(3.15,1.682),(3.2,1.73),(3.25,1.767),(3.3,1.795),(3.35,1.817),(3.4,1.832),(3.45,1.842),(3.5,1.847),(3.6,1.85)]
    s.poly([(0,Z0),(2.62,Z0)]+WAVE+[(3.6,3.634),(0,3.634)],WHITE)
    # nose: white, its blue band and lamps are geometry (face.py); hatches, door
    s.rect(0,JOINT,2.5,Z1,WHITE); s.rect(0,JOINT,Z0,2.5,WHITE); s.rect(JOINT,4.1,3.634,Z1,BLUE); s.rect(JOINT,4.1,3.8335,3.8415,(36,52,100))
    s.rect(JOINT-.01,JOINT+.012,.82,4.05,(24,26,30),'mat'); s.rect(.40,JOINT,1.161,1.169,(96,100,106)); s.line(JOINT,.82,JOINT,4.05,40,6); s.line(.40,1.165,JOINT,1.165,50,4)
    hx=[(.505,1.575),(.70,2.02),(.725,2.045),(1.0,2.045),(1.01,2.03),(.94,1.59),(.925,1.575)]; e_=lambda D,p,c,w:D.line([(s.X(a),s.Y(b)) for a,b in p+p[:1]],fill=c,width=w,joint='curve')
    e_(A,hx,(120,124,132),2); e_(HD,hx,60,4); A.ellipse((s.X(.66)-3,s.Y(1.80)-3,s.X(.66)+3,s.Y(1.80)+3),fill=(60,62,66)); s.rect(.80,.83,1.80,1.86,(176,180,186))
    px_=[(1.005,1.38),(1.03,1.49),(1.045,1.50),(1.29,1.50),(1.30,1.49),(1.30,1.38)]; e_(A,px_,(120,124,132),2); e_(HD,px_,60,4); A.ellipse((s.X(1.07)-3,s.Y(1.44)-3,s.X(1.07)+3,s.Y(1.44)+3),fill=(60,62,66))
    s.rect(1.44,1.51,1.38,1.61,(150,154,160),'paint',.015); s.rect(1.444,1.506,1.384,1.606,(222,224,228),'paint',.013)
    for z,c in ((1.56,(40,140,70)),(1.505,(190,36,40)),(1.45,(225,228,230))): A.ellipse((s.X(1.475)-4,s.Y(z)-4,s.X(1.475)+4,s.Y(z)+4),fill=c,outline=(120,124,130))
    s.rect(.675,.705,.95,1.10,(170,174,180),'paint',.012); s.rel(.675,.705,.95,1.10,70,.012)
    for k_ in range(3): s.line(1.18+k_*.03,.835+k_*.006,1.21+k_*.03,.845,90,2)
    s.put('Logo_IdFMobilites:picto',1.315,2.37,.525)
    A.text((s.X(1.04),s.Y(1.27)),'59',font=F(.21,'arial.ttf'),fill=(50,46,30),anchor='mm'); A.text((s.X(2.52),s.Y(.95)),'E01',font=F(.075,'arial.ttf'),fill=(30,30,32),anchor='mm'); A.text((s.X(2.52),s.Y(.87)),'R01',font=F(.075,'arial.ttf'),fill=(30,30,32),anchor='mm')
    s.rel(1.885,2.65,1.195,3.23,60,.14,5); s.rel(1.93,2.60,1.24,3.19,110,.11,4); s.rel(1.97,2.41,1.65,3.15,105,.06)
    s.rect(1.885,2.65,1.195,3.23,(40,42,46),'paint',.14); s.rect(1.897,2.638,1.207,3.218,WHITE,'paint',.13); s.rect(1.93,2.605,1.24,3.185,(110,114,120),'paint',.11); s.rect(1.937,2.598,1.247,3.178,WHITE,'paint',.10)
    s.rect(1.975,2.41,1.65,3.145,BLACK,'black',.06); s.rect(2.03,2.36,2.28,3.06,GLASS,'glass',.04); s.rect(2.03,2.36,1.72,2.22,GLASS,'glass',.04)
    s.clear(2.03,2.36,2.28,3.06,.04); s.clear(2.03,2.36,1.72,2.22,.04)
    s.rect(2.36,2.58,1.43,1.65,(60,64,70),'paint',.04); s.rect(2.368,2.572,1.438,1.642,(196,200,206),'paint',.035); s.rect(2.40,2.55,1.54,1.57,(120,124,130),'metal'); s.rect(2.19,2.31,1.30,1.43,(60,64,70)); s.rect(2.195,2.305,1.305,1.425,(222,224,228)); s.rect(2.45,2.57,2.05,2.18,(60,64,70)); s.rect(2.455,2.565,2.055,2.175,(222,224,228))
    s.rect(1.87,2.67,3.255,3.275,(150,154,160),'metal')
    for d in(1.858,2.711): s.rect(d-.044,d+.044,1.25,2.83,(168,178,206),'paint',.01); s.rect(d-.03,d+.03,1.3,2.8,(186,190,196),'metal')
    s.rect(2.10,2.45,1.0,1.105,(196,200,206),'paint',.02); s.rel(2.10,2.45,1.0,1.105,150,.02); s.rect(d-.02,d+.02,1.46,1.57,(220,90,30))
    for k,d in enumerate(DOORS['lead']): s.door(d,k==0,'lead')
    for n,d,z,w in (('Alstom',3.173,3.131,.430),('CAF',3.175,2.922,.235),('LOGO_SNCF_VOYAGEURS_Noir',3.173,2.702,.225),('RATP_Logo_noir',3.177,2.484,.377),('Logo_IdFMobilites_noir',3.180,2.289,.500)): s.put(n,d,z,w)
    s.boxpaste('Accessible_UFR_RVB',3.775,3.890,2.575,2.690)      # wheelchair and bicycle, on the leaf
    s.rect(3.777,3.888,2.432,2.545,(22,24,28),'paint',.006); bx,by,u=s.X(3.8325),s.Y(2.4885),.111*PPM
    for k_ in (-1,1): A.ellipse((bx+k_*.24*u-.15*u,by+.05*u-.15*u,bx+k_*.24*u+.15*u,by+.05*u+.15*u),outline=WHITE,width=max(1,int(.05*u)))
    A.line([(bx-.24*u,by+.05*u),(bx-.05*u,by-.18*u),(bx+.14*u,by-.18*u),(bx+.24*u,by+.05*u)],fill=WHITE,width=max(1,int(.05*u))); A.line([(bx-.05*u,by-.18*u),(bx,by+.05*u),(bx+.14*u,by-.18*u)],fill=WHITE,width=max(1,int(.05*u)))
    for z_ in (2.442,2.452): s.rect(3.79,3.875,z_,z_+.004,WHITE)
    # banner: square top corners against the blue band, quarter-ellipse lower corners
    arc=lambda cx,sg,rev:[(cx+sg*.40*math.cos(a),3.636-.378*math.sin(a)) for a in (np.linspace(0,math.pi/2,24)[::-1] if rev else np.linspace(0,math.pi/2,24))]
    s.poly([(5.98,3.636)]+arc(6.38,-1,False)+arc(12.90,1,True)+[(13.30,3.636)],PINK)
    s.textbox("MI20, le nouveau RER B - Train d’essai",6.491,12.770,3.352,3.573,WHITE)
    for d,w in LEADWIN: s.window(d,1.851,3.044,w,m=.085)
    s.window(17.4,2.45,3.1,ENDW['lead'])
    o0,o1=7.098,12.225      # Île-de-France Mobilités: pictogram, word, 'mobilités', in reading order on both sides (measured again on the side photo, windows as the scale)
    for n_,u0,u1,z0,z1,c_ in (('Logo_IdFMobilites:picto',0,.425,1.215,1.644,None),('Logo_IdFMobilites:word',.532,3.639,1.222,1.672,None),('Logo_IdFMobilites:mob',3.745,5.127,1.231,1.508,WHITE)):      # heights from the native proportions of the SVG
        a_,b_=(o1-u1,o1-u0) if s.f else (o0+u0,o0+u1); s.boxpaste(n_,a_,b_,z0,z1,c_)
    # the car number (94 87 0059001-1 ...): a label of each car's model (build.py), one number per car
    for t_,a_,b_ in (('KE-R-E-A-Mg',7.78,8.075),('270t',8.63,8.80),('104,16m',8.86,9.22)): s.textbox(t_,a_,b_,.945,.985,(205,208,214),'arial.ttf',fit=True)
    s.textbox('500m',10.60,10.685,.932,.958,(205,208,214),'arial.ttf',fit=True)
    for a_,b_ in ((8.83,8.835),(9.245,9.25)): s.rect(a_,b_,.935,.995,(205,208,214))
    for a_,b_ in ((9.30,9.95),(9.98,10.40)): s.rect(a_,b_,.935,.995,(205,208,214)); s.rect(a_+.006,b_-.006,.941,.989,BLACK)
    s.textbox('120 F',9.40,9.66,.945,.985,(205,208,214),'arial.ttf',fit=True)
    A.polygon([(s.X(7.705),s.Y(.965)),(s.X(7.735),s.Y(.995)),(s.X(7.765),s.Y(.965)),(s.X(7.735),s.Y(.935))],outline=(214,190,110))
    for a_ in (8.10,8.16): A.ellipse((s.X(a_)-.022*PPM,s.Y(.965)-.022*PPM,s.X(a_)+.022*PPM,s.Y(.965)+.022*PPM),outline=(214,190,110))
    for a_,b_,z0,z1,c_ in ((6.55,6.64,1.40,1.55,(222,224,228)),(6.775,6.89,1.40,1.55,(222,224,228)),(6.78,6.88,1.13,1.27,(170,176,184)),(12.50,12.60,1.385,1.535,(222,224,228)),(12.68,12.78,1.385,1.535,(222,224,228)),(6.33,6.72,.935,.985,(96,110,140))):
        s.rect(a_,b_,z0,z1,c_,'paint',.008)
    for a_,c_ in ((6.595,(60,62,66)),(6.83,(200,40,40)),(12.55,(200,40,40)),(12.73,(60,62,66))): A.ellipse((s.X(a_)-.012*PPM,s.Y(1.475)-.012*PPM,s.X(a_)+.012*PPM,s.Y(1.475)+.012*PPM),fill=c_)
    for z_ in (1.17,1.20,1.23): s.rect(6.80,6.83,z_,z_+.02,(120,220,150))
    s.textbox('FR',6.90,6.95,1.215,1.245,WHITE,'arial.ttf'); s.textbox('FI',6.90,6.93,1.165,1.195,WHITE,'arial.ttf')
    for a_ in (6.42,6.50,6.58): s.textbox('∩',a_,a_+.05,1.005,1.045,WHITE,'arial.ttf')
    for a_ in (6.40,6.52,6.64): A.ellipse((s.X(a_)-.01*PPM,s.Y(.96)-.01*PPM,s.X(a_)+.01*PPM,s.Y(.96)+.01*PPM),fill=(214,190,60))
    s.ends(False)
lead('leadL',False); lead('leadR',True)
d=Strip('dbl',DBL); d.base(); m=DBL/2
for k,x in enumerate(DOORS['dbl']): d.door(x,k==0)
for x,t,c,l in((-2.2,'performant',(158,52,140),(214,74,40)),(-.73,'accessible',(86,64,180),(92,40,140)),(.73,'confortable',(214,108,44),(222,168,36)),(2.2,'fiable',(52,128,84),(70,150,52))): d.window(m+x,3.02,3.84,1.15,c,t,low=l)      # colours of the photos: the lower band differs
for x in(-2.325,-.775,.775,2.325): d.window(m+x,1.0,1.85,1.15)
d.logo(m-2.655,2.45,5.45,.18,(30,30,34))
for x in(ENDX,DBL-ENDX): d.window(x,2.45,3.1,ENDW['dbl'])      # at both ends of the strip; the small windows read the short car's strip (geo.suv_end)
d.ends()
s=Strip('sht',SHT); s.base(); m=SHT/2
for k,x in enumerate(DOORS['sht']): s.door(x,k==1)
for x in(-1.70,0,1.70): s.window(m+x,1.98,3.10,1.35)      # three windows between the doors (photo)
s.logo(m-1.95,1.48,3.9,.28,WHITE)
for x in(.8,SHT-.8): s.window(x,2.45,3.1,.6)
s.ends()
# front face
fx,fy=FRONT; X=lambda y:fx+(y+1.55)*PPM; Y=lambda z:fy+(Z1-z)*PPM
def fp(D,pts,c): D.polygon([(X(y),Y(z)) for y,z in pts],fill=c)
def sym(p): return p+[(-y,z) for y,z in p[::-1]]
A.rectangle((X(-1.55),Y(Z1),X(1.55),Y(Z0)),fill=WHITE); M.rectangle((X(-1.55),Y(Z1),X(1.55),Y(Z0)),fill=G['paint'])
def crv(p,n=10):      # smooth curve through the points
    Q=np.array([p[0]]+list(p)+[p[-1]],float); o=[]
    for a,b,c,d in zip(Q,Q[1:],Q[2:],Q[3:]):
        for u in np.linspace(0,1,n,endpoint=False): o.append(tuple(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)))
    return o+[tuple(Q[-1])]
mk=[(0,1.63),(-.4,1.64),(-.72,1.71),(-.93,1.86),(-1.05,2.1),(-1.13,2.5),(-1.18,3.0),(-1.16,3.4),(-1.07,3.75),(-.9,4.03),(-.65,4.3)]
rg_=[(y*1.065,z-.075*max(0,min(1,(2.6-z)/.5))) for y,z in mk]; bl=[(y*1.06,z-.085) for y,z in rg_]
fp(A,sym(crv(bl[:4])+[(-1.1,1.95),(-1.55,2.2),(-1.55,4.3)]),BLUE); out=sym(crv(rg_)); fp(A,out,WHITE)
msk=sym(crv(mk)); fp(A,msk,(20,20,24)); fp(M,msk,G['glass'])
ws=sym(crv([(0,2.18),(-.6,2.185),(-.88,2.21),(-.97,2.4),(-1.03,2.75),(-1.03,3.04),(-.9,3.08),(0,3.09)])); fp(A,ws,(52,64,70)); fp(M,ws,G['glass']); fp(O,ws,62)
O.rectangle((X(-.93),Y(3.53),X(.93),Y(3.17)),fill=70)
A.rectangle((X(-.93),Y(3.53),X(.93),Y(3.17)),fill=(26,30,31))
A.rounded_rectangle((X(-.17),Y(3.85),X(.17),Y(3.65)),12,fill=(70,74,76)); A.ellipse((X(-.06),Y(3.81),X(.06),Y(3.69)),fill=(38,40,44))
LG.put('LOGO_SNCF_VOYAGEURS_Blanc',X(-.6),Y(1.87),.2*PPM); LG.put('RATP_Logo_blanc',X(.6),Y(1.87),.38*PPM)
LG.put('Logo_IdFMobilites',X(0),Y(1.87),.62*PPM,WHITE); _w=.62*PPM; _i=LG.get('Logo_IdFMobilites'); _h=_w*_i.height/_i.width
for _p,_x,_y in (('word',0,0),('picto',1,1)):
    _q=LG.get('Logo_IdFMobilites:'+_p); _k=_w*_q.width/_i.width; LG.paste('Logo_IdFMobilites:'+_p,X(0)-_w/2+_x*(_w-_k),Y(1.87)-_h/2 if _p=='word' else Y(1.87)-_h/2+(_h-_k),_k)
for k in(-1,1):
    pod=crv([(k*y,z) for y,z in ((.92,1.55),(1.12,1.60),(1.29,1.75),(1.41,1.98),(1.5,2.3),(1.52,2.5),(1.36,2.46),(1.23,2.25),(1.13,2.02),(1.02,1.80),(.92,1.63),(.90,1.57),(.92,1.55))])
    fp(A,pod,(12,12,15)); fp(M,pod,G['glass']); HD.line([(X(y),Y(z)) for y,z in pod],fill=70,width=5)
    fp(A,crv([(k*y,z) for y,z in ((1.0,1.63),(1.18,1.70),(1.30,1.88),(1.38,2.15),(1.40,2.34),(1.28,2.18),(1.17,1.95),(1.05,1.74),(1.0,1.63))]),(40,42,47))
    for r in range(4):
        for c_ in range(3-r%2):
            u,v=k*(1.10+c_*.052+(r%2)*.026+r*.022),1.79+r*.042; A.ellipse((X(u)-4,Y(v)-4,X(u)+4,Y(v)+4),fill=(150,154,160))
low=sym([(0,1.42),(-1.2,1.45),(-1.28,1.3),(-1.22,.8),(-1.0,.62),(0,.6)]); fp(A,low,(22,22,26)); fp(M,low,G['black'])
for k in(-1,1):
    for z in np.arange(.8,1.1,.07): A.line([(X(k*.65),Y(z)),(X(k*1.15),Y(z))],fill=(58,60,66),width=7)
A.rounded_rectangle((X(-.3),Y(1.22),X(.3),Y(1.08)),8,fill=(120,124,128)); A.ellipse((X(-.22),Y(1.08),X(.22),Y(.7)),fill=(50,50,54))
# relief of the front face
fp(HD,msk,112); HD.line([(X(y),Y(z)) for y,z in msk+msk[:1]],fill=70,width=6); HD.line([(X(y),Y(z)) for y,z in ws+ws[:1]],fill=80,width=5); fp(HD,low,90)
# swatches
cols={'dark':(38,40,44),'grey':(84,88,94),'lightgrey':(150,154,158),'black':(14,14,16),'white':WHITE,'blue':BLUE,'interior':(238,240,241),'grille':(62,66,72),'wheel':(74,70,66),'roof':(62,65,70),'floor':(70,74,84),'metal':(150,150,155),'seat':(44,74,140)}
for i,n in enumerate(SW):
    if i>=13: continue
    b=(i*300,SW_Y,i*300+280,SW_Y+280); A.rectangle(b,fill=cols[n]); M.rectangle(b,fill=G['metal'] if n in('metal','wheel') else G['paint'] if n in('white','blue') else (0,230,255) if n=='interior' else G['mat'])
    if n=='grille':
        for y in range(SW_Y+40,SW_Y+240,16): A.rectangle((b[0]+60,y,b[0]+220,y+7),fill=(26,28,32)); HD.rectangle((b[0]+60,y,b[0]+220,y+7),fill=60)
    if n in('grey','dark','lightgrey'):
        dk=tuple(int(v*.72) for v in cols[n])
        A.rectangle((b[0]+44,SW_Y+44,b[0]+236,SW_Y+236),outline=dk,width=5)
        HD.rectangle((b[0]+44,SW_Y+44,b[0]+236,SW_Y+236),outline=90,width=5); [HD.ellipse((x-4,y-4,x+4,y+4),fill=170) for x in (b[0]+56,b[0]+140,b[0]+224) for y in (SW_Y+56,SW_Y+224)]
        for x in(b[0]+108,b[0]+172): HD.line([(x,SW_Y+44),(x,SW_Y+236)],fill=95,width=4); A.line([(x,SW_Y+44),(x,SW_Y+236)],fill=dk,width=4)
# interior swatches
rng=np.random.default_rng(7)
def speck(c,c2,n):
    im=Image.new('RGB',(280,280),c); q=ImageDraw.Draw(im)
    for x,y in rng.integers(0,280,(n,2)): q.rectangle((x,y,x+1,y+1),fill=tuple(c2))
    return im
def fabric(c,l1,l2):
    im=speck(c,[int(v*.92) for v in c],5000); q=ImageDraw.Draw(im)
    q.line([(150,0),(150,90),(120,120),(120,190),(150,215),(150,280)],fill=l1,width=7)
    q.line([(0,120),(60,120),(95,150),(170,150),(205,110),(280,110)],fill=l2,width=6); q.line([(0,235),(60,235),(90,200),(200,200),(200,235),(280,235)],fill=l2,width=5)
    return im
def canvas(bg): 
    im=Image.new('RGB',(280,280),bg); return im,ImageDraw.Draw(im)
def ft(px,b='arialbd.ttf'): return ImageFont.truetype('C:/Windows/Fonts/'+b,px)
def fit(im,box,t,c,b='arialbd.ttf'):     # text stretched into a box (the swatch is square, the panel is not)
    f=ft(90,b); x0,y0,x1,y1=f.getbbox(t); l=Image.new('L',(x1-x0,y1-y0),0); ImageDraw.Draw(l).text((-x0,-y0),t,font=f,fill=255)
    l=l.resize((box[2]-box[0],box[3]-box[1]),Image.LANCZOS); im.paste(Image.new('RGB',l.size,c),box[:2],l)
PURP=(60,30,160)
sc,q=canvas((225,236,246)); q.rectangle((40,40,240,90),fill=(118,178,235)); fit(sc,(52,120,190,185),'Bienvenue sur la ligne',PURP); q.rounded_rectangle((200,105,230,205),8,fill=(96,170,232)); fit(sc,(207,125,223,185),'B',(255,255,255))
pl,q=canvas((222,234,245)); q.rectangle((40,40,240,60),fill=(118,178,235)); q.line([(50,185),(235,185)],fill=(118,170,232),width=14); q.line([(190,185),(212,130),(235,130)],fill=(118,170,232),width=8)
for x in range(55,235,13): q.ellipse((x-2,180,x+2,190),fill=(255,255,255)); q.line([(x,172),(x+14,110)],fill=PURP,width=2)
rb,q=canvas((16,17,20)); q.rectangle((70,95,210,185),fill=(240,244,250)); q.rectangle((70,95,210,99),fill=PURP); q.rectangle((105,55,175,78),fill=(225,80,30))
q.rounded_rectangle((95,104,185,138),8,outline=PURP,width=4); fit(rb,(108,112,172,131),'RER',PURP); q.rounded_rectangle((95,144,185,180),8,fill=(118,178,235)); fit(rb,(125,149,155,175),'B',(255,255,255))
sk,q=canvas((62,42,150)); fit(sk,(62,58,218,84),'TRAIN EN ESSAI',(255,255,255)); q.ellipse((118,98,162,168),fill=(214,40,44)); q.rectangle((124,127,156,139),fill=(255,255,255)); fit(sk,(52,190,228,216),'MONTÉE INTERDITE',(255,255,255))
X_={'seat_b':fabric((30,148,206),(26,40,120),(40,100,180)),'seat_n':fabric((34,44,112),(190,205,235),(80,140,215)),'seat_g':fabric((146,204,44),(52,120,90),(70,150,130)),'seat_r':fabric((224,48,44),(88,14,24),(214,96,120)),
 'ifloor':canvas((142,150,164))[0],'ifloor_d':canvas((72,74,78))[0],'ifloor_m':canvas((116,119,124))[0],'pane':canvas((96,110,114))[0],'ceil':canvas((232,235,238))[0],'cove':canvas((14,15,18))[0],'stair':speck((52,54,60),(110,112,118),900),
 'steel':canvas((164,166,170))[0],'shell':canvas((178,180,183))[0],'bellow':canvas((134,138,142))[0],'brass':canvas((164,150,108))[0],'screen':sc,'plan':pl,'rerb':rb,'sticker':sk}
uf=LG.get('Accessible_UFR_RVB').resize((200,200),Image.LANCZOS); u_,q=canvas((0,85,200)); u_.paste(uf,(40,40),uf); X_['ufr']=u_
pr,q=canvas((62,42,150)); fit(pr,(56,120,224,160),'PRIORITAIRE',(255,255,255)); X_['prio']=pr
X_['desk']=canvas((54,76,96))[0]; X_['yellow']=canvas((238,178,20))[0]; X_['red']=canvas((226,78,34))[0]      # desk: petrol blue measured on the photo of the desk
da,q=canvas((22,24,27))
for k,x in enumerate((46,92,138,184)):
    q.rectangle((x,70,x+38,170),fill=(44,47,51)); q.rectangle((x+5,84,x+33,156),fill=((16,22,60),(28,30,34),(16,18,22),(16,22,60))[k])
    if k in(0,3): q.rectangle((x+5,84,x+33,94),fill=(220,60,50)); q.rectangle((x+14,100,x+20,140),fill=(60,130,235)); q.rectangle((x+5,144,x+33,156),fill=(220,210,70))
    if k==2: q.ellipse((x+9,100,x+29,132),outline=(230,230,230),width=3)
for k,x in enumerate(range(50,236,20)): q.ellipse((x,190,x+9,212),fill=((200,40,40),(235,180,30),(230,230,230),(40,120,90))[k%4])
X_['dash']=da
cs,q=canvas((24,26,28)); q.rectangle((56,56,224,132),fill=(62,74,82)); q.rectangle((56,148,224,224),fill=(70,84,96)); X_['cabscreen']=cs
for n,im in X_.items():
    x,y=sw_xy(SW.index(n)); alb.paste(im,(x,y)); M.rectangle((x,y,x+280,y+279),fill=G['glass'] if n in('pane','cove','screen','plan','rerb') else G['metal'] if n=='steel' else (0,160,255) if n=='ceil' else (0,115,255) if n=='shell' else (0,165,255) if n=='sticker' else G['mat'])
# the 76 screens: long and short dynamic line maps, 'savoir voyager'
def panel(n):
    im=Image.new('RGB',PANEL[n][2:],(226,238,247)); return im,ImageDraw.Draw(im)
def badge(q,x,y,h):
    q.rounded_rectangle((x,y,x+h*1.25,y+h),h*.22,outline=PURP,width=max(2,int(h*.07)),fill=(255,255,255)); q.text((x+h*.625,y+h*.52),'RER',font=ft(int(h*.5)),fill=PURP,anchor='mm')
    q.rounded_rectangle((x+h*1.4,y,x+h*2.4,y+h),h*.22,fill=(96,170,232)); q.text((x+h*1.9,y+h*.52),'B',font=ft(int(h*.8)),fill=(255,255,255),anchor='mm')
LBL=(118,178,235)
# screen above the doors: switched off (two dark screens side by side)
im,q=panel('p_long'); q.rectangle((0,0,1040,300),fill=(16,18,21)); q.rectangle((514,0,526,300),fill=(6,6,7)); PN={'p_long':im}
def page(q,tt,x=0,y=0,w=560,h=230):           # white page: the strip in the colour of the line and the names come over it
    q.rectangle((x,y,x+w-1,y+h-1),fill=(248,250,253))      # the title is a text of the game, translated
def longpage(q,tt,x,y):                # 440 x 86: the same for the long screens of the upper saloons
    q.rectangle((x,y,x+439,y+85),fill=(248,250,253))
    q.rounded_rectangle((x+2,y+3,x+12,y+16),2,outline=PURP,width=1); q.rounded_rectangle((x+14,y+3,x+23,y+16),2,fill=LBL)
im,q=panel('p_court'); page(q,'Prochain arrêt')
PN['p_court']=im
im,q=panel('p_bienv'); q.rectangle((0,0,560,120),fill=(248,250,253)); q.rectangle((0,0,560,26),fill=LBL); q.text((28,74),'Bienvenue sur la ligne',font=ft(42),fill=PURP,anchor='lm'); q.rounded_rectangle((490,46,546,102),13,fill=(50,140,215)); q.text((518,75),'B',font=ft(46),fill=(255,255,255),anchor='mm'); PN['p_bienv']=im
for n,tt,ic in (('p_sv1',('Laissons','descendre','avant','de monter'),0),('p_sv2',('Cédons','les places','prioritaires',''),1)):
    im,q=panel(n); q.rectangle((0,0,200,84),fill=PURP); q.text((100,28),'Savoir',font=ft(30),fill=(255,255,255),anchor='mm'); q.text((100,60),'voyager',font=ft(30),fill=(255,255,255),anchor='mm')
    q.rounded_rectangle((45,104,155,214),22,fill=LBL)
    if ic: w_=LG.get('Accessible_UFR_RVB').resize((110,110),Image.LANCZOS); im.paste(w_,(45,104),w_)
    else: q.polygon([(62,150),(105,150),(105,132),(140,160),(105,188),(105,170),(62,170)],fill=(255,255,255))
    for i,l in enumerate(tt): q.text((100,246+i*33),l,font=ft(27),fill=PURP,anchor='mm')
    badge(q,54,388,38); PN[n]=im
im,q=panel('p_sv1'); q.rectangle((0,0,200,440),fill=(246,248,252)); q.rectangle((0,0,200,16),fill=PURP); q.rounded_rectangle((36,60,164,190),30,outline=PURP,width=8); q.text((100,126),'RER',font=ft(54),fill=PURP,anchor='mm'); q.rounded_rectangle((36,230,164,360),30,fill=(50,140,215)); q.text((100,297),'B',font=ft(100),fill=(255,255,255),anchor='mm'); PN['p_sv1']=im
for n,im in PN.items(): alb.paste(im,PANEL[n][:2]); x,y,w_,h_=PANEL[n]; M.rectangle((x,y,x+w_,y+h_),fill=G['glass'])
# folds of the gangway bellows: dark valley -> light ridge -> dark valley
for n,c0,c1 in (('souf',(84,86,89),(190,192,194)),('soufn',(9,10,11),(56,58,62))):
    x,y,w_,h_=PANEL[n]
    for i in range(-8,w_+8):
        k=math.sin(math.pi*min(1,max(0,i/(w_-1))))**.8; A.line([(x+i,y-6),(x+i,y+h_+6)],fill=tuple(int(a_+(b_-a_)*k) for a_,b_ in zip(c0,c1)))
    M.rectangle((x-8,y-6,x+w_+8,y+h_+6),fill=(0,95,255))
# cab panels
def cpan(n,bg=(20,21,23)):
    im=Image.new('RGB',PANEL[n][2:],bg); return im,ImageDraw.Draw(im)
def keys(q,w,h):      # soft keys round a screen
    for k in range(9):
        x=16+k*(w-32)/8
        for y in (6,h-12): q.rectangle((x-4,y,x+4,y+6),outline=(150,154,158))
    for k in range(6):
        y=26+k*(h-52)/5
        for x in (4,w-12): q.rectangle((x,y-4,x+8,y+4),outline=(150,154,158))
CP={}
for n in ('c_d1','c_d2','c_d3','c_d4'):
    im,q=cpan(n); w_,h_=im.size; keys(q,w_,h_); b=(18,20,w_-18,h_-20); q.rectangle(b,fill=(4,6,10) if n in('c_d1','c_d4') else (30,33,36))
    if n=='c_d1':
        q.rectangle((18,20,142,30),fill=(40,60,120)); [q.rectangle((20+i*14,21,30+i*14,29),fill=c) for i,c in enumerate(((220,50,50),(240,150,40),(240,200,60),(220,60,60),(240,160,60)))]
        q.rectangle((58,34,66,84),fill=(50,120,240)); q.line([(26,36),(26,84),(48,84)],fill=(220,220,220)); q.polygon([(28,84),(40,84),(28,66)],fill=(240,220,60)); q.ellipse((112,40,126,54),fill=(130,90,210)); [q.line([(50,36+i*8),(56,36+i*8)],fill=(220,220,220)) for i in range(7)]
        for i in range(9):
            for j in range(2): q.rectangle((20+i*13.6,88+j*10,31+i*13.6,96+j*10),fill=((60,70,90),(60,70,90),(230,220,70),(60,70,90),(90,200,90))[(i+2*j)%5])
    if n=='c_d4':
        q.rectangle((18,20,142,27),fill=(230,120,40)); q.rectangle((18,28,142,34),fill=(50,110,220)); q.rounded_rectangle((24,44,136,76),16,fill=(60,130,240)); q.rectangle((34,56,128,66),fill=(8,10,16)); [q.rectangle((36+i*12,46,42+i*12,54),fill=(230,235,245)) for i in range(8)]; q.rectangle((30,68,130,73),fill=(240,220,70))
        for i in range(9): q.rectangle((20+i*13.6,88,31+i*13.6,98),fill=(60,90,150)); q.rectangle((20+i*13.6,99,31+i*13.6,108),fill=(230,220,70) if i in (4,5) else (200,205,215))
    if n=='c_d3':
        for i in range(13): t_=np.radians(140+i*22); q.line([(80+30*np.cos(t_),60+30*np.sin(t_)),(80+36*np.cos(t_),60+36*np.sin(t_))],fill=(210,214,218),width=2)
        q.line([(80,60),(66,40)],fill=(235,235,235),width=3); q.ellipse((74,54,86,66),fill=(190,194,198))
    CP[n]=im
im,q=cpan('c_mid'); [q.polygon([(30,14+i*24),(40,28+i*24),(20,28+i*24)],fill=(150,26,30)) for i in range(3)]; q.ellipse((22,92,38,108),fill=(70,140,165)); q.ellipse((24,114,36,126),fill=(235,170,30)); CP['c_mid']=im
im,q=cpan('c_left'); q.rectangle((58,16,150,106),fill=(44,52,56),outline=(0,0,0),width=4); q.line([(58,112),(150,112)],fill=(230,210,40),width=5)      # outer end (u 0-45): the telephone hangs there
for i in range(7): q.rectangle((60+i*13,122,69+i*13,131),outline=(150,154,158))
q.ellipse((36,40,56,60),fill=(180,186,190)); q.ellipse((40,44,52,56),fill=(200,30,36))      # red button under its clear guard
for x_,y_,c in ((182,34,(200,30,36)),(220,34,(230,230,230)),(182,74,(30,32,34)),(220,74,(235,170,30)),(182,118,(220,40,44)),(220,118,(230,230,230))): q.ellipse((x_-13,y_-13,x_+13,y_+13),fill=(8,8,9)); q.ellipse((x_-9,y_-9,x_+9,y_+9),fill=c)
CP['c_left']=im
im,q=cpan('c_right')
for x_,a_ in ((66,220),(170,300)):
    q.ellipse((x_-48,8,x_+48,104),fill=(8,8,9),outline=(90,92,96),width=4)
    for i in range(15): t_=np.radians(135+i*19.3); q.line([(x_+34*np.cos(t_),56+34*np.sin(t_)),(x_+41*np.cos(t_),56+41*np.sin(t_))],fill=(220,220,220),width=2)
    for aa,c in ((a_,(220,40,40)),(a_-60,(235,170,30))): q.line([(x_,56),(x_+32*np.cos(np.radians(aa)),56+32*np.sin(np.radians(aa)))],fill=c,width=3)
for k,(x_,y_) in enumerate([(30+i*44,138) for i in range(9)]+[(250+i*44,44) for i in range(4)]+[(250+i*44,92) for i in range(4)]):
    c=((200,30,36),(60,62,66),(230,230,230),(60,62,66),(60,130,235),(60,62,66),(60,62,66),(230,230,230),(235,130,30))[k%9]; q.ellipse((x_-13,y_-13,x_+13,y_+13),fill=(8,8,9)); q.ellipse((x_-9,y_-9,x_+9,y_+9),fill=c); q.line([(x_-12,y_+19),(x_+12,y_+19)],fill=(150,154,158),width=2)
CP['c_right']=im
im,q=cpan('c_btn',(14,15,16))      # plate under the screens of the left wall (photo of the pillar), .27 x .20 m on 170 x 170 px: x and y scales differ
PX=lambda x,y:(x/.27*170,y/.20*170)
def bt(x,y,r,c):
    (u,v),(a_,b_)=PX(x,y),PX(r,r); q.ellipse((u-a_*1.35,v-b_*1.35,u+a_*1.35,v+b_*1.35),fill=(4,4,5),outline=(80,82,86),width=2); q.ellipse((u-a_,v-b_,u+a_,v+b_),fill=c)
    (u2,v2)=PX(x+.028,y+.006); q.line([(u2-4,v2),(u2+9,v2)],fill=(170,174,178),width=2); q.line([(u2-4,v2+5),(u2+5,v2+5)],fill=(170,174,178),width=2)
for x_,y_,c in ((.165,.065,(214,36,44)),(.165,.14,(238,180,26)),(.235,.045,(214,36,44)),(.235,.12,(238,180,26))): bt(x_,y_,.014,c)
q.line([PX(.115,.02),PX(.115,.185)],fill=(40,120,150),width=2)
u,v=PX(.05,.155); q.text((u-18,v-30),'Normal',font=ft(13),fill=(210,212,216),anchor='mm'); q.text((u+22,v-6),'Ecran 2',font=ft(13),fill=(210,212,216),anchor='lm'); q.line([(u,v-22),(u,v-16)],fill=(210,212,216),width=2)
for x_,y_ in ((.012,.012),(.258,.012),(.012,.188),(.258,.188)): u,v=PX(x_,y_); q.ellipse((u-3,v-3,u+3,v+3),fill=(150,154,158))
CP['c_btn']=im
im,q=cpan('c_wall'); im=Image.fromarray(np.linspace((62,76,82),(96,112,120),170)[:,None].repeat(220,1).astype('uint8')); CP['c_wall']=im
im,q=cpan('c_grid',(26,27,29)); [q.line([(x_,6),(x_,44)],fill=(96,99,103),width=2) for x_ in range(8,596,8)]; CP['c_grid']=im
for n,im in CP.items(): x,y,w_,h_=PANEL[n]; alb.paste(im,(x,y)); M.rectangle((x,y,x+w_,y+h_),fill=G['glass'] if n in('c_d1','c_d2','c_d3','c_d4','c_wall') else G['mat']); HD.rectangle((x,y,x+w_,y+h_),fill=128)
x,y=sw_xy(SW.index('desk')); M.rectangle((x,y,x+280,y+279),fill=(0,125,255))
# bonnet logos, coupler colours
x,y,w_,h_=PANEL['hood']; A.rectangle((x-4,y-4,x+w_+4,y+h_+4),fill=(36,38,42)); M.rectangle((x-4,y-4,x+w_+4,y+h_+4),fill=G['glass']); HD.rectangle((x-4,y-4,x+w_+4,y+h_+4),fill=128); k_=w_/1.5; cy=y+h_/2
LG.put('LOGO_SNCF_VOYAGEURS_Blanc',x+w_/2-.52*k_,cy,.17*k_); LG.put('RATP_Logo_blanc',x+w_/2+.55*k_,cy,.33*k_)
_w=.56*k_; _i=LG.get('Logo_IdFMobilites'); _h=_w*_i.height/_i.width; LG.put('Logo_IdFMobilites',x+w_/2+.02*k_,cy,_w,WHITE)
for _p in ('word','picto'):
    _q=LG.get('Logo_IdFMobilites:'+_p); _k=_w*_q.width/_i.width; x0_,y0_=x+w_/2+.02*k_-_w/2,cy-_h/2
    if _p=='picto': A.rectangle((x0_+_w-_k-1,y0_+_h-_k*_q.height/_q.width-1,x0_+_w+1,y0_+_h+1),fill=(36,38,42))
    LG.paste('Logo_IdFMobilites:'+_p,x0_+(0 if _p=='word' else _w-_k),y0_+(0 if _p=='word' else _h-_k*_q.height/_q.width),_k)
for n,c in (('olive',(74,84,56)),('hose',(150,52,30)),('smoke',(36,38,42))):
    x,y,w_,h_=PANEL[n]; A.rectangle((x-6,y-6,x+w_+6,y+h_+6),fill=c); M.rectangle((x-6,y-6,x+w_+6,y+h_+6),fill=G['glass' if n=='smoke' else 'mat'])
# bogies and wheels: painted tiles (common.BOGT); rows = height above the rail (top BZ[1], bottom BZ[0]), columns = along the bogie
BC={'dark':(38,40,44),'grey':(84,88,94),'lightgrey':(150,154,158),'black':(14,14,16),'white':WHITE,'shell':(178,180,183),'metal':(150,150,155),'wheel':(74,70,66),'brass':(164,150,108)}
_rb=np.random.default_rng(11); _yy,_xx=np.mgrid[0:88,0:204]; _zz=BZ[1]-(np.clip(_yy,4,84)-4)/80*(BZ[1]-BZ[0])      # height of each row (margins: the edge rows repeated)
def _soft(sh,k): return np.asarray(Image.fromarray((_rb.random(sh)*255).astype('uint8')).resize((204,88),Image.BICUBIC),np.float32)/127.5-1      # smooth noise, -1..1
BOGW={}      # per tile: weight of the grime (0-1), for the dirt mask
for n_ in BOGT:
    x_,y_=bog_px(BOGT.index(n_)); c_=np.array(BC[n_[2:] if n_.startswith('w_') else n_],np.float32)
    blot=_soft((4,9),0); streak=_soft((3,60),0)
    if n_.startswith('w_'):      # wheels turn: even colour, fine grain only, a little brake dust
        w_=np.full((88,204),.35,np.float32); t_=c_*(1+.035*blot[...,None])*.92+np.array((88,74,60))*.08
    else:      # brake dust and road dirt from the rail up to the axles, fading higher; blotches and runs
        w_=(np.clip((.62-_zz)/.5,0,1)**1.3*(.85+.3*blot)).clip(0,1); dust=np.array((88,74,60),np.float32)*(.6 if n_=='white' else 1)
        k_=.10 if n_ in('black',) else .30
        t_=c_*(1+.045*blot[...,None]+.03*streak[...,None]*(.4+w_[...,None]))*(1-k_*w_[...,None])+dust*k_*w_[...,None]
    BOGW[n_]=w_; alb.paste(Image.fromarray(t_.clip(0,255).astype('uint8')),(x_,y_))
alb.save(OUT+'/preview_albedo.png'); mga.save(OUT+'/preview_mga.png')
# relief -> normal map and shading of the recesses
from PIL import ImageFilter
h_=np.asarray(hgt.filter(ImageFilter.GaussianBlur(1.3)),np.float32); gy,gx=np.gradient(h_); k_=.045
nx,ny=-gx*k_,-gy*k_; nl=np.sqrt(nx*nx+ny*ny+1); NRM=Image.fromarray(np.stack([(nx/nl*127.5+127.5),(ny/nl*127.5+127.5),(1/nl*127.5+127.5)],-1).round().astype('uint8'))
pv=np.asarray(NRM).copy(); pv[...,1]=255-pv[...,1]; Image.fromarray(pv).save(OUT+'/preview_normal.png')
ao=255-np.clip((np.asarray(hgt.filter(ImageFilter.GaussianBlur(9)),np.float32)-h_)*2.2,0,130); m_=np.asarray(mga).copy(); m_[...,2]=ao.astype('uint8'); mga=Image.fromarray(m_)
# dirt (green) and rust (blue) masks; red: where the vehicle colour must not apply
cd=np.zeros((W,W,3),'uint8'); rg=np.random.default_rng(3); cl=np.asarray(Image.fromarray(rg.integers(0,255,(128,128),'uint8')).resize((W,W),Image.BICUBIC),np.float32)/255
cd[:,:,0]=255  # red = 255: never tinted by the vehicle colour
cd[(np.asarray(alb)==BLUE).all(-1),0]=0      # red = 0: the IDFM blue (band, door stripes, nose, roof edges, blue swatch) takes the vehicle colour (tested in game)
zz=(Z1-(np.arange(SW_Y-20)%SH)/PPM)[:,None]; low_=np.clip((1.7-zz)/1.1,0,1)**1.5; up=np.clip((zz-3.7)/.4,0,1)
cd[:SW_Y-20,:,1]=np.clip((low_*150+up*90+14)*(.45+.8*cl[:SW_Y-20]),0,255); cd[:SW_Y-20,:,2]=np.clip(low_**3*40*cl[:SW_Y-20],0,255)
for n in ('dark','grey','lightgrey','grille','wheel','metal','brass','roof','black','bellow'):
    x,y=sw_xy(SW.index(n)); q=cl[y:y+281,x:x+281]; cd[y:y+281,x:x+281,1]=(110*(.4+.9*q)).clip(0,255); cd[y:y+281,x:x+281,2]=(90*q if n in('dark','wheel','metal','brass') else 12*q)
m_=np.asarray(mga).copy()
for n_ in BOGT:      # painted steel, satin, duller where dusty; rubber matt; wheel treads bright metal; dirt and rust masks follow the grime
    x_,y_=bog_px(BOGT.index(n_)); w_=BOGW[n_]; gl_={'black':55,'w_metal':150,'w_dark':80,'w_wheel':90,'w_brass':95}.get(n_,125)
    m_[y_:y_+88,x_:x_+204,0]=140 if n_=='w_metal' else 0; m_[y_:y_+88,x_:x_+204,1]=(gl_*(1-.45*w_)).astype('uint8'); m_[y_:y_+88,x_:x_+204,2]=255
    cd[y_:y_+88,x_:x_+204,0]=255; cd[y_:y_+88,x_:x_+204,1]=(40+170*w_).clip(0,255).astype('uint8'); cd[y_:y_+88,x_:x_+204,2]=(25*w_).astype('uint8')
mga=Image.fromarray(m_); mga.save(OUT+'/preview_mga.png')
cdr=Image.fromarray(cd).resize((2048,2048),Image.BOX)
# seat texture
SS=2048; sa=Image.new('RGB',(SS*2,SS*2),(180,180,178)); q=ImageDraw.Draw(sa)
FB={'b':((34,150,206),(18,34,110),(30,84,168)),'n':((32,42,108),(176,192,232),(92,130,208)),'g':((142,200,44),(44,92,60),(60,130,80)),'r':((224,46,42),(92,14,20),(240,128,146))}
sg_=Image.new('RGB',(SS,SS),(0,120,255)); gq=ImageDraw.Draw(sg_); sh=np.full((SS,SS),128,np.float32)
yy,xx=np.mgrid[0:1216,0:512]; weave=14*np.sin(xx*np.pi/3)*np.sin(yy*np.pi/4)+rg.normal(0,5,(1216,512))
for k,c in enumerate(SEATCOL):
    b_,l1,l2=FB[c]; x0=k*512; q.rectangle((x0*2,0,x0*2+1023,2431),fill=b_)
    def ln(p,f,w): q.line([((x0+min(511,max(0,32+x)))*2,(32+y)*2) for x,y in p],fill=f,width=w*2,joint='curve')
    for p in ([(-32,330),(70,330),(130,265),(255,265)],[(255,300),(330,300),(392,372),(490,372)],[(-32,640),(120,640),(172,585),(255,585)],[(-32,930),(90,930),(150,990),(255,990)],[(255,1010),(350,1010),(400,950),(490,950)]): ln(p,l2,5)
    ln([(290,-32),(290,130),(225,215),(225,420),(275,490),(275,770),(225,850),(225,1190)],l1,8)
    gq.rectangle((x0,0,x0+511,1215),fill=(0,42,255)); sh[:1216,x0:x0+512]+=weave
sa=sa.resize((SS,SS),Image.LANCZOS); a_=np.asarray(sa,np.float32).copy(); a_[:1216]*=np.tile(1+weave/170,(1,4))[...,None]
fold=np.exp(-((np.arange(1216)-(1184-.38*1152))/50.)**2)[:,None]; a_[:1216]*=(1-.28*fold)[...,None]; s_=np.asarray(sg_,np.float32).copy(); s_[:1216,:,2]*=1-.35*fold
sa=Image.fromarray(a_.clip(0,255).astype('uint8')); sg_=Image.fromarray(s_.clip(0,255).astype('uint8')); gy,gx=np.gradient(sh); nx,ny=-gx*.018,-gy*.018; nl=np.sqrt(nx*nx+ny*ny+1)
sn=Image.fromarray(np.stack([nx/nl*127.5+127.5,ny/nl*127.5+127.5,127.5/nl+127.5],-1).round().astype('uint8')); sa.save(OUT+'/preview_seat.png')
# floor coverings, 1 m tiles
def floor(base,lt,dk,n):
    f=np.full((512,512,3),base,np.float32); f+=rg.normal(0,2.2,(512,512,1))
    for c,m in ((lt,n),(dk,n)):
        for x,y,w_ in zip(rg.integers(0,512,m),rg.integers(0,512,m),rg.integers(1,3,m)): f[y:y+w_,x:x+w_]=c
    return Image.fromarray(f.clip(0,255).astype('uint8'))
fa=floor((146,153,164),(172,178,187),(118,125,136),1100); fb=floor((92,94,98),(140,142,146),(66,68,72),1100); fa.save(OUT+'/preview_floor_a.png'); fb.save(OUT+'/preview_floor_b.png')
def dds(img,path,fmt,bc):
    w,h=img.size; n=w.bit_length(); data=b''
    for k in range(n):
        im=img if k==0 else img.resize((max(1,w>>k),)*2,Image.BOX)
        s=im.size[0]; 
        if s<4: im=im.resize((4,4))
        if fmt=='DXT1': p_=io.BytesIO(); im.save(p_,'PNG'); raw=subprocess.run(['magick','png:-','-define','dds:compression=dxt1','-define','dds:mipmaps=0','-define','dds:cluster-fit=true','dds:-'],input=p_.getvalue(),capture_output=True,check=True).stdout
        else: bio=io.BytesIO(); im.save(bio,'DDS',pixel_format=fmt); raw=bio.getvalue()
        p=148 if raw[84:88]==b'DX10' else 128; data+=raw[p:]
        if k==0: top=len(raw)-p
    hd=struct.pack('<4s7I44x',b'DDS ',124,0xA1007,h,w,top,0,n)+struct.pack('<2I4s5I',32,4,bc,0,0,0,0,0)+struct.pack('<5I',0x401008,0,0,0,0)
    assert len(hd)==128; open(path,'wb').write(hd+data)
x,y=sw_xy(SW.index('pane')); O.rectangle((x,y,x+139,y+279),fill=40)      # left half: clear window glass
A.rectangle((x+140,y,x+280,y+279),fill=(46,50,54)); O.rectangle((x+140,y,x+280,y+279),fill=150)   # right half: smoked glass of the stairs
gl=alb.copy(); gl.putalpha(opa); gl=gl.resize((2048,2048),Image.BOX); gl.save(OUT+'/preview_glass.png'); dds(gl,OUT+'/mi20_glass.dds','DXT5',b'DXT5')
albc=alb.copy(); Ac=ImageDraw.Draw(albc)      # commercial livery: the lead car's pink banner painted back in the white of the side
for row_,flip_ in (('leadL',False),('leadR',True)):
    s_=Strip(row_,LEAD,flip_); arc_=lambda cx,sg,rev:[(cx+sg*.40*math.cos(a),3.636-.378*math.sin(a)) for a in (np.linspace(0,math.pi/2,24)[::-1] if rev else np.linspace(0,math.pi/2,24))]
    Ac.polygon([(s_.X(d),s_.Y(z)) for d,z in [(5.97,3.634)]+arc_(6.38,-1,False)+arc_(12.90,1,True)+[(13.31,3.634)]],fill=WHITE)
    Ac.polygon([(s_.X(d),s_.Y(z)) for d,z in [(5.97,3.634),(6.38,3.25),(12.90,3.25),(13.31,3.634)]],fill=WHITE)
A_,O_=A,O; opc=opa.copy(); A,O=Ac,ImageDraw.Draw(opc); dd_=Strip('dbl',DBL)      # the four coloured panels of the upper deck become plain windows
for x_ in (-2.2,-.73,.73,2.2): dd_.window(DBL/2+x_,3.02,3.84,1.15)
A,O=A_,O_
glc=albc.copy(); glc.putalpha(opc); glc=glc.resize((2048,2048),Image.BOX); dds(glc,OUT+'/mi20c_glass.dds','DXT5',b'DXT5')
# TF2 only: glass lifted to a dark blue-grey so that the night lighting of "DayNight Cycle, Dynamic Weather & Better Shaders"
# (Krt, lighting.fs: vehicle glazing = glossy, bluish, linear blue 0.018-0.125) lights every window at night, not only the
# commercial door panes; the game's own glass (linear blue 0.005) is too dark for it. Without that mod the glass is a little lighter.

def night_glass(im,op,path):
    a=np.asarray(im).copy(); m_=np.asarray(op)<230; a[m_]=np.maximum(a[m_],np.array((30,40,56),dtype=a.dtype))      # every see-through pixel
    g_=Image.fromarray(a); g_.putalpha(op); dds(g_.resize((2048,2048),Image.BOX),path,'DXT5',b'DXT5')
night_glass(alb,opa,OUT+'/tf2_mi20_glass.dds'); night_glass(albc,opc,OUT+'/tf2_mi20c_glass.dds')
albc.save(OUT+'/preview_albedo_c.png'); dds(albc,OUT+'/mi20c_albedo.dds','DXT1',b'DXT1')
dds(alb,OUT+'/mi20_albedo.dds','DXT1',b'DXT1'); dds(mga.resize((2048,2048),Image.LANCZOS),OUT+'/mi20_metal_gloss_ao.dds','DXT1',b'DXT1')      # halved: 1-2 % of pixels differ, fine gloss detail only
dds(NRM.resize((2048,2048),Image.LANCZOS),OUT+'/mi20_normal.dds','BC5',b'BC5U'); dds(cdr.resize((1024,1024),Image.LANCZOS),OUT+'/mi20_cdr.dds','DXT1',b'DXT1')      # no visible difference measured
def plain(img):      # middle car: the double-deck strip without the lower window it never had (MIDW): every column of the box takes the plain pier column next to it
    img=img.copy(); x0,x1=round(MIDW[0]*PPM),round(MIDW[1]*PPM); y0,y1=round(ROW['dbl']+(Z1-MIDW[3])*PPM),round(ROW['dbl']+(Z1-MIDW[2])*PPM); c_=img.crop((x0-10,y0,x0-9,y1))
    for x_ in range(x0,x1): img.paste(c_,(x_,y0))
    return img
dds(plain(alb),OUT+'/mi20m_albedo.dds','DXT1',b'DXT1'); dds(plain(albc),OUT+'/mi20cm_albedo.dds','DXT1',b'DXT1'); plain(alb).save(OUT+'/preview_albedo_m.png')
dds(plain(mga).resize((2048,2048),Image.LANCZOS),OUT+'/mi20m_metal_gloss_ao.dds','DXT1',b'DXT1'); dds(plain(NRM).resize((2048,2048),Image.LANCZOS),OUT+'/mi20m_normal.dds','BC5',b'BC5U')
dds(sa,OUT+'/mi20_seat_albedo.dds','DXT1',b'DXT1'); dds(sg_.resize((512,512),Image.LANCZOS),OUT+'/mi20_seat_mga.dds','DXT1',b'DXT1'); dds(sn.resize((1024,1024),Image.LANCZOS),OUT+'/mi20_seat_normal.dds','BC5',b'BC5U')
dds(fa,OUT+'/mi20_floor_a.dds','DXT1',b'DXT1'); dds(fb,OUT+'/mi20_floor_b.dds','DXT1',b'DXT1'); dds(Image.new('RGB',(64,64),(0,120,255)),OUT+'/mi20_floor_mga.dds','DXT1',b'DXT1'); dds(Image.new('RGB',(64,64),(10,235,70)),OUT+'/mi20_verte.dds','DXT1',b'DXT1'); _bl=Image.new('RGB',(64,64),(255,255,255)); _bl.paste((20,255,90),(0,0,8,8)); _bl.paste((20,255,90),(0,56,8,64)); dds(_bl,OUT+'/mi20_blanc.dds','DXT1',b'DXT1')      # green corner: lights by the doors
dds(Image.new('RGB',(64,64),(128,128,255)),OUT+'/mi20_flat.dds','BC5',b'BC5U')      # flat normal map (mi20_num.mtl)

# second page of the saloon screens ("Destination") and its letters; colours of the game's lines
import zipfile,re,json
PS="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-'./&()éèêàâçôîûëïÉÈÀ"
im=Image.new('RGB',(1024,1024),(248,250,253)); q=ImageDraw.Draw(im); page(q,'Destination'); page(q,'Prochain arrêt',0,240); longpage(q,'Destination',570,0); longpage(q,'Prochain arrêt',570,92); f_=ft(50); x,y,gl=4,480,{}
for c in PS+' ':
    w=int(round(f_.getlength(c)))
    if x+w+6>1020: x,y=4,y+68
    q.text((x,y+32),c,font=f_,fill=PURP,anchor='lm'); gl[c]=(x,y,w); x+=w+8
import subprocess as _sp,io as _io
svg=open(LG.DIR+'/Accessible_UFR_RVB.svg',encoding='utf8').read().replace('#0055c8','#000000')
pic=Image.open(_io.BytesIO(_sp.run(['magick','-background','black','-density','150','svg:-','-resize','64x64','png:-'],input=svg.encode(),capture_output=True,check=True).stdout)).convert('RGB')
pic=Image.merge('RGB',[pic.convert('L').point(lambda v:v*c//255) for c in (10,235,70)]); im.paste(pic,(572,190)); assert y<955,y; im.save(OUT+'/page.png'); dds(im,OUT+'/mi20_page.dds','DXT1',b'DXT1'); json.dump(gl,open(OUT+'/page.json','w'))      # wheelchair pictogram: green on black
src=zipfile.ZipFile('C:/Games/Transport Fever 3/base/content/gui.zip').read('gui/line_vehicle_mgmt/line_colors.gres.lua').decode()
cols=[tuple(map(int,m)) for m in re.findall(r'RGBa\((\d+), (\d+), (\d+)',src)]; assert len(cols)<=63
im=Image.new('RGB',(256,256)); q=ImageDraw.Draw(im)
for i,c in enumerate(cols): q.rectangle((i%8*32,i//8*32,i%8*32+31,i//8*32+31),fill=c)
json.dump(cols,open(OUT+'/lignes.json','w'))
# car numbers, painted: one row of 1024 x 128 px per car (1 to 7), light grey like the other markings, alpha = ink
# (build.py lays a small transparent plate on each side over the row of its car; capitals 64 px high, base line at 96 px)
NUMC=(205,208,214); na=Image.new('L',(1024,1024),0); nq=ImageDraw.Draw(na); nf=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',100)
ncap=-nf.getbbox('9',anchor='ls')[1]; nf=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',round(100*64/ncap))
for i_ in range(7):
    t_=f"94 87 00590{'02' if i_==6 else '01'}-{i_+1}"; nq.text((512,i_*128+96),t_,font=nf,fill=255,anchor='ms')
nim=Image.new('RGB',(1024,1024),NUMC); nim.putalpha(na); nim.save(OUT+'/preview_num.png'); dds(nim,OUT+'/mi20_num.dds','DXT5',b'DXT5')
