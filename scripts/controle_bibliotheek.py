"""Vergelijkt de dakvlakken van de bibliotheek met de laserhoogte (AHN): python3 controle_bibliotheek.py"""
import numpy as np,os,sys
P=os.path.dirname(os.path.abspath(__file__))+'/lokaal'; sys.path.insert(0,P); import lok
D=np.load(P+'/dsm_bib.npy')-6.4; s,d=np.meshgrid(np.arange(-18,17,.25),np.arange(.4,14.2,.25)); X,Y=lok.rd(69.2+.2075*s+.9782*d,-.4-.9782*s+.2075*d); z=D[((390270-Y)*2).astype(int),((X-78490)*2).astype(int)]
A=np.array([9.25+1.2*s,9.25+1.2*(17-s),9.25+1.2*d,9.25+1.2*(14.5-d),13.6+0*s]); k=A.argmin(0); a=A.min(0); b=12.9-1.6*abs(d-10.98)
for i,n in enumerate(('noordschild','zuidschild','tuinschild','oostschild','plat dak')): m=(s>.4)&(s<16.6)&(k==i)&(b<a); q=(z-a)[m]; q=q[~np.isnan(q)]; print('%-13s'%n,len(q),'mediaan %+.2f  80%%: %+.2f .. %+.2f'%(np.median(q),*np.percentile(q,[10,90])))
for n,m in(('noordvl. west',(d>7.8)&(d<10.8)),('noordvl. oost',(d>11.2)&(d<14.2))): q=(z-b)[m&(s>-17.5)&(s<-.3)]; q=q[~np.isnan(q)]; print('%-13s'%n,len(q),'mediaan %+.2f  80%%: %+.2f .. %+.2f'%(np.median(q),*np.percentile(q,[10,90])))
