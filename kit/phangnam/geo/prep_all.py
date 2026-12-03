import json,sys,math,csv
import numpy as np
from scipy.spatial import Voronoi
from matplotlib.path import Path
sys.path.insert(0,'/home/claude/wm')
G=open('/home/claude/wm/gen_spec.py').read().split("if __name__=='__main__' and len(sys.argv)>2")[0]
exec(G)
TVM='/tmp/tvm/docs/data/processed/tambon/'
import glob
def one(T):
 tn=T['tambon_th']; acode=T['pcode'][2:6]
 rings=[r for r in (T['rings'] if isinstance(T['rings'][0][0][0],float) else [rr for p in T['rings'] for rr in p])]
 TP=[Path(r) for r in rings]
 inT=lambda p: any(P.contains_point(p) for P in TP)
 # villages with moo numbers
 mno={}
 for r in csv.DictReader(open('/home/claude/prachuap-water/kit/phangnam/villages_77.csv',encoding='utf-8')):
   if r['ตำบล']==tn and r['อำเภอ']==T['amphoe_th']: mno[r['ชื่อหมู่บ้าน']]=int(r['หมู่ที่'])
 V=[dict(n=v['name'],lon=v['lon'],lat=v['lat'],m=mno.get(v['name'])) for v in T['villages']]
 V.sort(key=lambda v:v['m'] or 99)
 for v in V:
   if v['m'] is None: v['m']='–'
 # voronoi (in km space)
 P=np.array([[v['lon']*KX,v['lat']*KY] for v in V])
 cx,cy=P.mean(0); far=np.array([[cx+500,cy+500],[cx-500,cy+500],[cx+500,cy-500],[cx-500,cy-500]])
 vor=Voronoi(np.vstack([P,far]))
 edges=[]
 for (a,b),rv in zip(vor.ridge_points,vor.ridge_vertices):
   if a>=len(V) or b>=len(V) or -1 in rv: continue
   p1,p2=vor.vertices[rv[0]],vor.vertices[rv[1]]
   edges.append([[p1[0]/KX,p1[1]/KY],[p2[0]/KX,p2[1]/KY]])
 # areas by raster (~40 m)
 lo=[p[0] for r in rings for p in r]; la=[p[1] for r in rings for p in r]
 xs=np.arange(min(lo),max(lo),0.0004); ys=np.arange(min(la),max(la),0.0004)
 gx,gy=np.meshgrid(xs,ys); pts=np.c_[gx.ravel(),gy.ravel()]
 mask=np.zeros(len(pts),bool)
 for Pp in TP: mask|=Pp.contains_points(pts)
 pin=pts[mask]; cell=(0.0004*KX)*(0.0004*KY)
 d=((pin[:,None,0]*KX-P[None,:,0])**2+(pin[:,None,1]*KY-P[None,:,1])**2); own=d.argmin(1)
 for i,v in enumerate(V): v['area']=round(float((own==i).sum()*cell),2)
 tot=round(float(mask.sum()*cell),2)
 # rivers in view
 pad=0.03; bb=[min(lo)-pad,min(la)-pad,max(lo)+pad,max(la)+pad]
 riv=[]
 for k in ('main','sec','canal'):
   for s in D['riv'][k]:
     c=s['c']
     if any(bb[0]<p[0]<bb[2] and bb[1]<p[1]<bb[3] for p in c): riv.append({'k':k,'n':s['n'],'c':c})
 # stream lengths inside tambon, and per village
 L={}
 for s in riv:
   for i in range(len(s['c'])-1):
     a,b=s['c'][i],s['c'][i+1]; m=((a[0]+b[0])/2,(a[1]+b[1])/2)
     if inT(m):
       dd=dist(a,b); L.setdefault(s['n'] or '(ไม่มีชื่อ)',0); L[s['n'] or '(ไม่มีชื่อ)']+=dd
       vi=int((((m[0]*KX-P[:,0])**2+(m[1]*KY-P[:,1])**2)).argmin())
       V[vi].setdefault('st',{}); V[vi]['st'][s['n']]=V[vi]['st'].get(s['n'],0)+dd
 for v in V:
   st=sorted((v.get('st') or {}).items(),key=lambda x:-x[1]); v['st']=[n for n,l in st if n and l>0.3][:3]
 # reservoirs
 out,res=build(tn,TP,acode,rmin=0.8,tmin=0.5,lvl='tam')
 RS=[]
 for r in res:
   vi=int((((r['lon']*KX-P[:,0])**2+(r['lat']*KY-P[:,1])**2)).argmin())
   RS.append(dict(n=r['n'],cap=r['cap'],lon=r['lon'],lat=r['lat'],kind=r['kind'],v=V[vi]['m']))
 # neighbours
 nb=[]
 for f in glob.glob(TVM+'TH77*.json'):
   d=json.load(open(f))
   if d['tambon_th']==tn and d['amphoe_th']==T['amphoe_th']: continue
   b=d['bbox']
   if b[2]<bb[0]-0.05 or b[0]>bb[2]+0.05 or b[3]<bb[1]-0.05 or b[1]>bb[3]+0.05: continue
   rr=d['rings'] if isinstance(d['rings'][0][0][0],float) else [x for p in d['rings'] for x in p]
   nb.append({'t':d['tambon_th'],'a':d['amphoe_th'],'r':[[[round(x,5),round(y,5)] for x,y in r[::2]] for r in rr]})
 spec=dict(en=T['tambon_en'],key=T['pcode'],tn=tn,an=T['amphoe_th'],rings=rings,V=V,edges=edges,riv=riv,L=sorted([[n,round(l,1)] for n,l in L.items() if l>=0.3],key=lambda x:-x[1]),res=RS,nb=nb,bbox=[min(lo),min(la),max(lo),max(la)],area=tot)
 json.dump(spec,open('/home/claude/wm/geo/specs/%s.json'%T['pcode'],'w'),ensure_ascii=False)
 print(T['pcode'],T['amphoe_th'],tn,len(V),'nomoo',sum(1 for v in V if v['m']=='–'),'streams',len(spec['L']),'res',len(RS))

import os
os.makedirs('/home/claude/wm/geo/specs',exist_ok=True)
for f in sorted(glob.glob(TVM+'TH77*.json')):
  one(json.load(open(f)))
