"""usage: build_icons.py <mod folder> <render folder>"""
import sys,os,json
from PIL import Image
M,R=sys.argv[1:3]; D=M+'/content/vehicle/train/mi20/icons'; os.makedirs(D,exist_ok=True)
def tga(im,p): im.save(p,'TGA',orientation=-1)
def store(src,k,dst):      # shop picture: three-quarter render cropped to the train, one scale for every car (as in the base game)
    p=f'{src}/{k}_store34.png'
    if not os.path.exists(p): i=Image.open(f'{src}/{k}_store.png').convert('RGBA'); tga(i.resize((428,287),Image.LANCZOS),dst); return
    i=Image.open(p).convert('RGBA'); i=i.crop(i.getchannel('A').getbbox()); tga(i.resize((round(i.width*.33),round(i.height*.33)),Image.LANCZOS),dst)
for k in ('lead','dbl','sht'):
    store(R,k,f'{D}/mi20_{k}_store.tga')
    for n,o,h in (('small','icon_small',112),('icon20','icon20',40)):
        i=Image.open(f'{R}/{k}_{n}.png').convert('RGBA'); s=(i.size[0]//2,h); i=i.resize(s,Image.LANCZOS)
        tga(i,f'{D}/mi20_{k}_{o}@2x.tga'); tga(Image.new('L',s,0),f'{D}/mi20_{k}_{o}_cblend@2x.tga')
import shutil
RC=sys.argv[3] if len(sys.argv)>3 else None      # renders with the commercial livery
for k in ('lead','dbl','sht'):
    src=RC or R
    store(src,k,f'{D}/mi20c_{k}_store.tga')
    for n,o,h in (('small','icon_small',112),('icon20','icon20',40)):
        i=Image.open(f'{src}/{k}_{n}.png').convert('RGBA'); s=(i.size[0]//2,h); i=i.resize(s,Image.LANCZOS)
        tga(i,f'{D}/mi20c_{k}_{o}@2x.tga'); tga(Image.new('L',s,0),f'{D}/mi20c_{k}_{o}_cblend@2x.tga')
for a,b in (('lead','lead_essai'),('dbl','dbl_essai'),('dbl','dblm'),('c_dbl','c_dblm')):
    for f in ('store','icon_small@2x','icon_small_cblend@2x','icon20@2x','icon20_cblend@2x'): shutil.copy(f'{D}/mi20{a[:1] if a.startswith("c_") else ""}_{a[2:] if a.startswith("c_") else a}_{f}.tga',f'{D}/mi20{b[:1] if b.startswith("c_") else ""}_{b[2:] if b.startswith("c_") else b}_{f}.tga')
from PIL import ImageDraw
for b in ('souf','souf2','souf3'):     # the bellows between two cars: a narrow dark strip, not a whole car
    shutil.copy(f'{D}/mi20_sht_store.tga',f'{D}/mi20_{b}_store.tga')
    for o,pm,h in (('icon_small',15.7,112),('icon20',5.6,40)):
        w=max(3,round(.5*pm)); im=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(im).rectangle((0,round(h-(3.9+.1)*pm),w-1,round(h-(1.05+.1)*pm)),fill=(40,42,46,255))
        tga(im,f'{D}/mi20_{b}_{o}@2x.tga'); tga(Image.new('L',(w,h),0),f'{D}/mi20_{b}_{o}_cblend@2x.tga')
c=M+'/content'; fs=sorted(os.path.relpath(os.path.join(r,f),c).replace('\\','/') for r,_,x in os.walk(c) for f in x)
with open(M+'/_content.json','w',newline='\n') as f: json.dump({"archives":None,"files":fs},f,indent=4)
cv=os.path.join(os.path.dirname(R),'vit','couverture.png')
if os.path.exists(cv): Image.open(cv).convert('RGB').resize((1920,1080)).save(M+'/_metadata/0.png')
else:
    lead=Image.open(f'{R}/rame_34.png').convert('RGB').resize((1920,960)); t=Image.new('RGB',(1920,1080),lead.getpixel((2,2))); t.paste(lead,(0,60)); t.save(M+'/_metadata/0.png')
print(len(fs))
