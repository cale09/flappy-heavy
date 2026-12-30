"""Generates the Flappy Heavy materials and textures into hud/. Needs Pillow, and Arial Black for the text."""
import os,struct
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=HERE+'/../hud/materials/vgui/replay/thumbnails/flappy'; ART=HERE+'/art'
for p in(OUT,ART): os.makedirs(p,exist_ok=True)
PATH='vgui\\replay\\thumbnails\\flappy\\'
PHI,LO,RNG,GH=.618034,.27,.4,.2      # gap centre = LO+RNG*frac(k*PHI), GH = half gap
C=dict(zero=0,one=1,half=.5,id0=.5,lock=.6,y0=.4,s0=.35,g=2.6,negj=-.75,sp0=.55,spk=.012,scoff=.2,eight=8,ten=10,
       phi=PHI,lo=LO,rng=RNG,w=.2,h=GH-.055,floor=.88)
V=dict(t=0,tp=0,dt=0,d=0,idp=0,flap=0,ready=0,idle=0,start=0,a=0,y=.4,v=0,s=.35,fa=0,tmp=0,sp=.55,score=0,u=0,k=0,dist=0,gap=0,off=0,hx=0,hy=0,hit=0,dead=0,best=0)
P=[]
def op(n,r,a=None,b=None,**k): P.append((n,dict(({'srcVar1':a} if a else {}),**({'srcVar2':b} if b else {}),**k,resultVar=r)))
def le(r,a,b,x,y): op('LessOrEqual',r,a,b,lessEqualVar=x,greaterVar=y)
def program():
    P.clear(); P.append(('WaterLOD',{})); op('LinearRamp','t',rate=1,initialValue=0)
    op('Subtract','dt','t','tp'); op('Clamp','dt','dt',min=0,max=.05); op('Equals','tp','t')
    op('Subtract','d','$cheapwaterstartdistance','idp'); op('Abs','d','d'); op('Equals','idp','$cheapwaterstartdistance'); le('flap','d','id0','zero','one')
    le('ready','dead','lock','zero','one'); op('Subtract','idle','one','a'); op('Multiply','start','flap','idle'); op('Multiply','start','start','ready')
    le('y','start','zero','y','y0'); le('s','start','zero','s','s0'); op('Add','a','a','start')
    op('Multiply','tmp','g','dt'); op('Add','v','v','tmp'); op('Clamp','v','v',min=-2,max=1.5)
    op('Multiply','fa','flap','a'); le('v','fa','zero','v','negj')
    op('Multiply','tmp','v','dt'); op('Add','y','y','tmp'); op('Clamp','y','y',min=.05,max=.88)
    op('Multiply','tmp','sp','dt'); op('Multiply','tmp','tmp','a'); op('Add','s','s','tmp')
    op('Subtract','score','s','scoff'); op('Int','score','score')
    op('Multiply','sp','score','spk'); op('Add','sp','sp','sp0'); op('Clamp','sp','sp',min=.55,max=.95)
    op('Add','u','s','half'); op('Int','k','u'); op('Subtract','dist','u','k'); op('Subtract','dist','dist','half'); op('Abs','dist','dist')
    op('Divide','gap','k','eight'); op('Frac','gap','gap'); op('Multiply','gap','gap','eight'); op('Multiply','gap','gap','phi'); op('Frac','gap','gap'); op('Multiply','gap','gap','rng'); op('Add','gap','gap','lo')
    op('Subtract','off','y','gap'); op('Abs','off','off')
    le('hx','dist','w','one','zero'); le('hy','off','h','zero','one'); op('Multiply','hit','hx','hy')
    le('tmp','floor','y','one','zero'); op('Add','hit','hit','tmp'); le('a','hit','zero','a','zero')
    op('Add','dead','dead','dt'); le('dead','a','zero','dead','zero'); le('best','score','best','best','score')
def digit(src,tens):
    if tens: op('Divide','r1',src,'ten'); op('Int','r1','r1'); op('Divide','r1','r1','ten')
    else: op('Divide','r1',src,'ten')
    op('Frac','r1','r1'); op('Multiply','r1','r1','ten'); op('Multiply','r1','r1','cell'); op('Equals','pos[0]','r1')
def emit(name,tex,scale,tail,**consts):
    program(); tail(); q=lambda n:n if n.startswith('$') else '$f_'+n
    L=['// Flappy Heavy. Generated: every flappy material runs the same little game.','"UnlitGeneric"','{']
    W=lambda k,v:L.append(f'\t"{k}"\t"{v}"')
    W('$basetexture',PATH+tex)
    for k in('translucent','vertexcolor','vertexalpha','no_fullbright','ignorez'): W('$'+k,1)
    W('$cheapwaterstartdistance','0.0'); W('$cheapwaterenddistance','0.0')
    for k,v in {**C,**V,**dict(r1=0,cell=1/16),**consts}.items(): W(q(k),repr(float(v)))
    W('$f_pos','[0.0 0.0]'); W('$f_center','[0.0 0.0]'); W('$f_scale',f'[{scale[0]} {scale[1]}]')
    op('TextureTransform','$basetexturetransform',centerVar='$f_center',scaleVar='$f_scale',translateVar='$f_pos')
    L.append('\t"Proxies"\n\t{')
    for n,a in P:
        L.append(f'\t\t"{n}"\n\t\t{{')
        for k,v in a.items(): L.append(f'\t\t\t"{k}"\t"{q(v) if isinstance(v,str) else v}"')
        L.append('\t\t}')
    L.append('\t}\n}'); open(f'{OUT}/{name}.vmt','w',newline='').write('\r\n'.join(L).replace('\r\n','\n').replace('\n','\r\n')+'\r\n')
def pipes(): op('Subtract','r1','s','tenth'); op('Divide','r1','r1','eight'); op('Equals','pos[0]','r1')
def bird():
    op('Subtract','r1','tenth','y'); op('Multiply','r1','r1','five'); op('Equals','pos[1]','r1')
    le('r1','v','zero','quarter','zero'); le('r1','a','zero','half','r1'); op('Equals','pos[0]','r1')
def msg(): op('Multiply','r1','a','two'); op('Equals','pos[1]','r1')
emit('pipes','pipes',(.3,1),pipes,tenth=.1)
emit('heavy','heavy',(.25,5),bird,tenth=.1,five=5,quarter=.25)
emit('msg','msg',(1,1),msg,two=2)
for n,src,t in(('score1','score',0),('score10','score',1),('best1','best',0),('best10','best',1)): emit(n,'digits',(1/16,1),lambda:digit(src,t))
# ---- art
def vtf(im,name,wrapx=False):
    im=im.convert('RGBA'); w,h=im.size; r,g,b,a=im.split(); fl=0x100|0x200|0x2000|8|(0 if wrapx else 4)
    hd=struct.pack('<4sIIIHHIHH4x3f4xfIBiBBH',b'VTF\0',7,2,80,w,h,fl,1,0,.5,.5,.5,1.0,12,1,-1,0,0,1)
    hd=hd.ljust(80,b'\0'); assert len(hd)==80
    open(f'{OUT}/{name}.vtf','wb').write(hd+Image.merge('RGBA',(b,g,r,a)).tobytes()); im.save(f'{ART}/{name}.png')
S=4
pw,ph=1024,256; im=Image.new('RGBA',(pw*2,ph*2),(110,140,60,0)); d=ImageDraw.Draw(im)
for k in range(8):
    x=(k+.5)/8*pw*2; hw=.13*pw*2/8; c=LO+RNG*((k*PHI)%1); t,b=(c-GH)*ph*2,(c+GH)*ph*2
    for y0,y1,lip in((-9,t,(t-26,t)),(b,ph*2+9,(b,b+26))):
        for i in range(int(2*hw)):
            f=i/(2*hw); sh=1.15-.75*abs(f-.3); d.line([(x-hw+i,y0),(x-hw+i,y1)],fill=tuple(min(255,int(q*sh)) for q in(176,92,56))+(255,))
        d.rectangle([x-hw,y0,x+hw,y1],outline=(50,28,20,255),width=4); d.rectangle([x-hw-7,lip[0],x+hw+7,lip[1]],fill=(196,112,70,255),outline=(50,28,20,255),width=4)
vtf(im.resize((pw,ph),Image.LANCZOS),'pipes',True)
im=Image.new('RGBA',(512*S,128*S),(60,30,25,0)); d=ImageDraw.Draw(im)
def E(x0,y0,x1,y1,f,o=(35,22,20,255)): d.ellipse([v*S for v in(x0,y0,x1,y1)],fill=f,outline=o,width=3*S)
def R(x0,y0,x1,y1,f): d.rounded_rectangle([v*S for v in(x0,y0,x1,y1)],4*S,fill=f,outline=(35,22,20,255),width=3*S)
for i in range(4):
    X=i*128; up=i==1; dead=i>=2; skin=(226,170,130,255); red=(184,56,46,255)
    E(X+22,52,X+88,106,red); R(X+30,78,X+82,90,(60,50,48,255))
    E(X+42,18,X+90,66,skin); d.pieslice([(X+45)*S,34*S,(X+89)*S,66*S],10,170,fill=(120,96,84,255))
    if dead:
        for ex in(62,78):
            for s in(-1,1): d.line([((X+ex-4)*S,(38-4*s)*S),((X+ex+4)*S,(38+4*s)*S)],fill=(20,15,15,255),width=3*S)
        d.ellipse([(X+66)*S,52*S,(X+78)*S,60*S],fill=(40,10,10,255))
    else:
        for ex in(66,80): d.ellipse([(X+ex-4)*S,34*S,(X+ex+4)*S,42*S],fill=(255,255,255,255)); d.ellipse([(X+ex)*S,36*S,(X+ex+4)*S,40*S],fill=(20,20,30,255))
        d.line([((X+58)*S,31*S),((X+88)*S,33*S)],fill=(60,40,35,255),width=4*S); d.line([((X+64)*S,55*S),((X+82)*S,53*S)],fill=(40,10,10,255),width=3*S)
    for g in range(3): R(X+66,72+g*7,X+116,79+g*7,(120,120,128,255))
    R(X+52,68,X+76,96,(80,80,88,255))
    E(X+14,(80 if up else 40),X+50,(102 if up else 62),(250,240,225,255))
vtf(im.resize((512,128),Image.LANCZOS),'heavy')
F=lambda n:ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf',n)
im=Image.new('RGBA',(1024,128),(0,0,0,0)); d=ImageDraw.Draw(im)
for i in range(10): d.text((i*64+32,64),str(i),font=F(72),fill='white',anchor='mm',stroke_width=5,stroke_fill=(30,20,20,255))
vtf(im,'digits')
im=Image.new('RGBA',(512,128),(0,0,0,0)); d=ImageDraw.Draw(im)
d.text((256,42),'FLAPPY HEAVY',font=F(50),fill=(255,214,90),anchor='mm',stroke_width=5,stroke_fill=(30,20,20,255)); d.text((256,96),'press W to flap',font=F(32),fill='white',anchor='mm',stroke_width=4,stroke_fill=(30,20,20,255))
vtf(im,'msg')
