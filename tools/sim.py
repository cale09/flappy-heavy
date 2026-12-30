"""Runs the generated .vmt files outside TF2 with a bot playing. Run build.py first.
sim.py: play test. sim.py --gif: also renders images/preview.gif. Needs Pillow and numpy."""
import re,math,random,sys,os
from PIL import Image
import numpy as np
f32=lambda x:float(np.float32(x)); HERE=os.path.dirname(os.path.abspath(__file__)); D=HERE+'/../hud/materials/vgui/replay/thumbnails/flappy/'
def parse(t):
    tk=re.findall(r'"([^"]*)"|([{}])',re.sub(r'//.*','',t)); i=0
    def blk():
        nonlocal i; o=[]
        while i<len(tk) and tk[i][1]!='}':
            k=tk[i][0]; i+=1
            if tk[i][1]=='{': i+=1; o.append((k,blk())); i+=1
            else: o.append((k,tk[i][0])); i+=1
        return o
    return blk()
class Mat:
    def __init__(m,n):
        body=parse(open(D+n+'.vmt').read())[0][1]; m.v={}; m.p=[]
        for k,v in body:
            if k=='Proxies': m.p=[(a,dict(b)) for a,b in v]
            elif k!='$basetexture': m.v[k]=[float(x) for x in v[1:-1].split()] if v[0]=='[' else float(v)
        m.tex=dict((k,v) for k,v in body if isinstance(v,str))['$basetexture'].split('\\')[-1]
        for n,a in m.p:
            for k,x in a.items():
                if x[0]=='$' and x!='$basetexturetransform': assert x.split('[')[0] in m.v,(n,x)
    def bind(m,t,start):
        v=m.v
        for n,a in m.p:
            A,B=v.get(a.get('srcVar1')),v.get(a.get('srcVar2'))
            if n=='WaterLOD': v['$cheapwaterstartdistance']=start; continue
            if n=='TextureTransform': continue
            r={'LinearRamp':lambda:float(a['rate'])*t+float(a['initialValue']),'Subtract':lambda:A-B,'Add':lambda:A+B,'Multiply':lambda:A*B,'Divide':lambda:A/B if B else A,
               'Equals':lambda:A,'Abs':lambda:abs(A),'Int':lambda:float(int(A)),'Frac':lambda:A-int(A),'Clamp':lambda:min(max(A,float(a['min'])),float(a['max'])),
               'LessOrEqual':lambda:v[a['lessEqualVar']] if A<=B else v[a['greaterVar']]}[n]()
            q=a['resultVar']
            if '[' in q: v[q[:-3]][int(q[-2])]=f32(r)
            else: v[q]=f32(r)
        return v
N=['pipes','heavy','msg','score1','score10','best1','best10']
def shot(ms):
    W,H=720,450; im=Image.new('RGBA',(W,H),(120,170,205,255))
    for n,(x,y,w,h) in dict(pipes=(0,0,240,150),ground=(0,142,240,8),heavy=(45,0,30,150),score10=(106,4,14,28),score1=(120,4,14,28),best10=(210,2,9,18),best1=(219,2,9,18),msg=(40,45,160,40)).items():
        if n=='ground': im.paste((96,72,48,255),(0,426,720,450)); continue
        m=ms[n]; tx=np.asarray(Image.open(HERE+'/art/'+m.tex+'.png').convert('RGBA')); th,tw=tx.shape[:2]; s,p=m.v['$f_scale'],m.v['$f_pos']
        X=((np.arange(w*3)+.5)/(w*3)*s[0]+p[0])*tw; Y=((np.arange(h*3)+.5)/(h*3)*s[1]+p[1])*th
        X=X.astype(int)%tw if n=='pipes' else np.clip(X,0,tw-1).astype(int); im.alpha_composite(Image.fromarray(tx[np.clip(Y,0,th-1).astype(int)][:,X]),(x*3,y*3))
    return im.convert('RGB').resize((480,300),Image.LANCZOS)
def play(fps,secs,seed,jit=0,t0=3000.,every=0,frames=None):
    R=random.Random(seed); ms={n:Mat(n) for n in N}; t=t0; c=0; last=-9; res=[]; pa=0; bad=0; i=0
    while t<t0+secs:
        o=ms['heavy'].v; a,y,vv,s=(o['$f_'+k] for k in('a','y','v','s'))
        k=math.ceil(s-.2) if a else 1; gap=.27+.4*((k%8*.618034)%1)
        if (not a and o['$f_dead']>1) or (a and y>gap+.055+R.uniform(-jit,jit) and vv>-.1): c=c%4+1
        for m in ms.values(): m.bind(t,1000.+c)
        st={tuple(m.v['$f_'+k] for k in('a','y','v','s','score','best','dead')) for m in ms.values()}; bad+=len(st)>1
        a2=ms['heavy'].v['$f_a']
        if pa and not a2: res.append(int(ms['heavy'].v['$f_score']))
        pa=a2; i+=1
        if every and i%every==0: frames.append(shot(ms))
        t+=1/fps*R.uniform(.7,1.3)
    return res,int(o['$f_score']),int(o['$f_best']),bad
if __name__=='__main__':
    for fps in(60,144,300): print(fps,'perfect-ish bot: deaths at',*play(fps,60,1),'(last two: best, desynced frames)')
    for j in(.05,.1): print('sloppy bot',j,play(144,60,2,j))
    if '--gif' in sys.argv:
        fr=[]; play(60,9,4,.09,every=3,frames=fr)
        fr[0].save(HERE+'/../images/preview.gif',save_all=True,append_images=fr[1:],duration=50,loop=0,optimize=True)
