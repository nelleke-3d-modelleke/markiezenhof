"""Maakt windvaan.npz: omtrek, relief en schildkleuren van de zeeridder uit referentie/RM_9244_Markiezenhof_windvaan.JPG (Hans Wareman, CC BY-SA 3.0 nl)."""
import os,numpy as np; from PIL import Image; from scipy import ndimage as nd
R=os.path.dirname(os.path.abspath(__file__)); im=np.asarray(Image.open(R+'/../referentie/RM_9244_Markiezenhof_windvaan.JPG').convert('RGB')).astype(int); r,g,b=im[...,0],im[...,1],im[...,2]
m=~((b>r+25)&(b>g+15)&(b>95)); m[905:]=0; lab,n=nd.label(m); m=lab==np.argmax(np.bincount(lab[lab>0])); H,W=m.shape
d=nd.distance_transform_edt(m); dd=np.minimum(d,60); h=np.sqrt(dd*120-dd**2)*.6; L=nd.gaussian_filter(im.sum(2)/3.,3)-nd.gaussian_filter(im.sum(2)/3.,16); h=np.where(d>6,h+np.clip(L,-35,35)*.09,h); h=nd.gaussian_filter(h,3.5)*m
yy,xx=np.mgrid[0:H,0:W]; sch=(xx>262)&(xx<465)&(yy>545)&(yy<828)&m; f=np.zeros((H,W),np.uint8)
for k,q in((1,sch&(r>g*1.6)&(r>70)),(2,sch&(g>r)&(g>=b)&(r<90)),(3,sch&(im.sum(2)<170)&~((g>r)&(g>=b)&(r<90)))): f[nd.binary_opening(q,iterations=2)]=k
np.savez_compressed(R+'/windvaan.npz',h=h[::3,::3].astype(np.float32),m=m[::3,::3],f=f[::3,::3],s=3)
