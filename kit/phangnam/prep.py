import json,math,base64,io
from PIL import Image
R='/home/claude/prachuap-water/'
h=open(R+'royal-projects.html',encoding='utf-8').read()
D,_=json.JSONDecoder().raw_decode(h,h.index('const D = ')+10)
def utm2ll(E,N,zone=47):
    a=6378137.0;f=1/298.257223563;k0=0.9996;e2=f*(2-f);ep=e2/(1-e2);e1=(1-math.sqrt(1-e2))/(1+math.sqrt(1-e2))
    x=E-500000;M=N/k0;mu=M/(a*(1-e2/4-3*e2**2/64-5*e2**3/256))
    p1=mu+(3*e1/2-27*e1**3/32)*math.sin(2*mu)+(21*e1**2/16-55*e1**4/32)*math.sin(4*mu)+(151*e1**3/96)*math.sin(6*mu)
    C1=ep*math.cos(p1)**2;T1=math.tan(p1)**2;N1=a/math.sqrt(1-e2*math.sin(p1)**2);R1=a*(1-e2)/(1-e2*math.sin(p1)**2)**1.5;Dd=x/(N1*k0)
    lat=p1-(N1*math.tan(p1)/R1)*(Dd*Dd/2-(5+3*T1+10*C1-4*C1*C1-9*ep)*Dd**4/24+(61+90*T1+298*C1+45*T1*T1-252*ep-3*C1*C1)*Dd**6/720)
    lon=(Dd-(1+2*T1+C1)*Dd**3/6+(5-2*C1+28*T1-3*C1*C1+8*ep+24*T1*T1)*Dd**5/120)/math.cos(p1)
    return round(math.degrees(lon)+99,5),round(math.degrees(lat),5)
E0,N1=D['frame'][0],D['frame'][1]
g=lambda x,y:utm2ll(E0+x*10,N1-y*10)
amp=[a for a in json.load(open(R+'flood-monitor/amphoe.json'))]
print(set(a['p'] for a in amp),[a['n'] for a in amp if a['p']=='77'])
sea=[g(*p) for p in D['sea']]
rv=json.load(open(R+'flood-monitor/rivers_77.json'))
res=json.load(open(R+'flood-monitor/reservoirs.json'))
P=[p for p in D['P'] if p.get('E')]
for p in P: p['lon'],p['lat']=utm2ll(p['E'],p['N'])
nb=[{'n':n['n'],'p':[[g(*q) for q in r] for r in n['p']]} for n in D['nb']]
im=Image.open(R+'daily/assets/terrain.webp').convert('RGBA');b=io.BytesIO();im.save(b,'WEBP',quality=92)
out={'amp':amp,'sea':sea,'riv':rv,'lm':res['large_medium'],'small':res['small'],'date':res.get('date_ls'),'date_small':res.get('date_small'),'P':P,'nb':nb,
     'terr':'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode(),
     'logo':'data:image/png;base64,'+base64.b64encode(open(R+'daily/assets/rid_logo_w.png','rb').read()).decode(),
     'fonts':json.load(open(R+'daily/assets/sarabun.json'))}
json.dump(out,open('data.json','w'),ensure_ascii=False)
print(res.get('date_ls'),res.get('date_small'),len(sea))
