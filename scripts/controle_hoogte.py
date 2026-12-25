"""Vergelijkt de bovenkant van het model met de laserhoogtemeting (AHN). Gebruik: controle_hoogte.py map_met_lok.py [kaart.png]"""
import sys,os,json; import numpy as np; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,sys.argv[1])
from lok import H
Z=np.load(R+'/renders/scene.npz'); x0,y0,st=-4,-36,.25; nx,ny=304,304; z=np.full((ny,nx),-1.)
for i,(k,kl) in enumerate(json.loads(str(Z['meta']))):
    if not(k.startswith(('Dak','Hoekkamer','Keuken uitbouw - z','Galerij - plat','Tuingevel - kroon','Traptoren','Schoorsteen')) or k.endswith('massa')) or 'steen' in kl or 'kbak' in kl or kl[:3]=='lei' and kl[-1].isdigit() or kl[-1].isdigit(): continue
    v,f=Z['v%d'%i],Z['f%d'%i]
    for m in Z['m%d'%i]:
        for t in ((v@m[:3,:3].T+m[:3,3])/1000)[f]:
            if t[:,2].max()<2.5: continue
            a,b=int((t[:,0].min()-x0)//st),int((t[:,0].max()-x0)//st)+2; c,d=int((t[:,1].min()-y0)//st),int((t[:,1].max()-y0)//st)+2
            a,b,c,d=max(a,0),min(b,nx),max(c,0),min(d,ny)
            if a>=b or c>=d: continue
            (x1,y1,z1),(x2,y2,z2),(x3,y3,z3)=t; D=(y2-y3)*(x1-x3)+(x3-x2)*(y1-y3)
            if abs(D)<1e-6: continue
            X,Y=np.meshgrid(np.arange(a,b),np.arange(c,d)); px,py=x0+X*st,y0+Y*st
            l=((y2-y3)*(px-x3)+(x3-x2)*(py-y3))/D; q=((y3-y1)*(px-x3)+(x1-x3)*(py-y3))/D; w=1-l-q; ok=(l>=0)&(q>=0)&(w>=0); z[Y[ok],X[ok]]=np.maximum(z[Y[ok],X[ok]],(l*z1+q*z2+w*z3)[ok])
gx,gy=np.meshgrid(x0+np.arange(nx)*st,y0+np.arange(ny)*st); L=H(gx,gy)-6.4; e=z-L; m=(L>2.5)&(z>2.5)&~np.isnan(L)
for nm,(a,b,c,d) in {'straatvleugel':(.7,6,11,34),'grote zaal':(1,21,.5,10),'bottelarij':(22.5,34,.2,9.7),'keuken zuid':(35,42.5,.5,12.5),'keuken noord':(35,41.5,14.5,36),'galerij':(12,33,31,35),'galerij straat':(-1,2.8,-21,-1),'zuidvleugel':(-1,11,-29.5,-22.5),'woonvleugel':(14.2,21,-28,-1),'hoekkamer':(21.5,24.8,-31.3,-27),'garderobetoren':(22,26.3,-2.5,2.5),'traptoren noord':(9.6,13.4,-4,-.5),'traptoren zuid':(10.9,13.5,-19.8,-17.8),'hoekhuis':(1.5,8,-34,-31),'tussenlid':(43.5,50,0,3),'bakhuis':(52,68,2.5,7.5)}.items():
    q=e[m&(gx>a)&(gx<b)&(gy>c)&(gy<d)]; print('%-16s mediaan %+.2f m, 80%% binnen %.2f m, n=%d'%(nm,np.median(q),np.percentile(abs(q),80),len(q)))
if len(sys.argv)>2:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; plt.figure(figsize=(12,11)); plt.imshow(np.where(m,e,np.nan),origin='lower',extent=(x0,x0+nx*st,y0,y0+ny*st),cmap='RdBu_r',vmin=-3,vmax=3); plt.colorbar(label='model - laser (m)'); plt.grid(alpha=.3); plt.tight_layout(); plt.savefig(sys.argv[2],dpi=70)
