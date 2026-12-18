#!/usr/bin/env python3
"""Rule Curve daily update pipeline (คป.ประจวบ).
usage: python3 rc_pipeline.py <rc_dir> <report_dir> <out_dir>
 - rc_dir: the 8 กราฟRC xlsx files (name starts with 1..8)
 - report_dir: รายงานประจำวันที่ *.xlsx files
 - out_dir: receives xlsx/ (patched workbooks, same filenames), and PNGs in
   'รูปกราฟใหม่', 'รูปกราฟ Inflow', 'รูปกราฟ Outflow', plus summary.json
Fills Table!J (storage), R (inflow), T (outflow) only for dates whose J is still empty.
"""
import openpyxl, glob, os, sys, re, json, zipfile, shutil, subprocess, math, datetime as dt
import matplotlib; matplotlib.use('svg')
import matplotlib.pyplot as plt, matplotlib.dates as mdates, numpy as np
import matplotlib.patches as mp
from matplotlib.lines import Line2D
plt.rcParams.update({'svg.fonttype':'none','font.family':'Loma','font.size':13,'axes.unicode_minus':False})
TH=['ม.ค.','ก.พ.','มี.ค.','เม.ย.','พ.ค.','มิ.ย.','ก.ค.','ส.ค.','ก.ย.','ต.ค.','พ.ย.','ธ.ค.']
THF=['มกราคม','กุมภาพันธ์','มีนาคม','เมษายน','พฤษภาคม','มิถุนายน','กรกฎาคม','สิงหาคม','กันยายน','ตุลาคม','พฤศจิกายน','ธันวาคม']
INK='#0b0b0b'; INK2='#52514e'; MUTE='#8a8984'; GRID='#e6e5e0'; SURF='#ffffff'; RULE='#c9c8c2'
C_ST='#2a78d6'; C_URC='#e34948'; C_LRC='#eb6834'; C_LBC='#008300'; C_REF='#6b6a66'
def num(v): return isinstance(v,(int,float)) and not isinstance(v,bool)
# columns in sheet Table: storage, inflow, outflow (file 0 = เขื่อนปราณบุรี: M,O,W ; data only, no charts)
COLS={0:('M','O','W')}
for _i in range(1,9): COLS[_i]=('J','R','T')
SCOL={'J':9,'M':12}
# ห้วยมงคล: ตั้งแต่ 1 ธ.ค. Outflow จริง = ปริมาณน้ำที่หายไปจากวันก่อน (+ น้ำไหลลง) ตามที่ผู้ใช้กำหนด
DIFF_OUT={2:(12,1)}
KEY={0:'ปราณบุรี',1:'ไทรงาม',2:'มงคล',3:'ยางชุม',4:'วังเต็น',5:'คลองบึง',6:'อ่างหิน',7:'ช่องลม',8:'จะกระ'}
PNG={0:'0.กราฟปริมาณน้ำอ่างฯปราณบุรี',1:'1.กราฟRCอ่างฯห้วยไทรงาม+51',2:'2.กราฟRCอ่างฯห้วยมงคล+51',3:'3.กราฟRCน้ำอ่างฯยางชุม+51+ปรับเเผน',4:'4.กราฟRCอ่างฯวังเต็น+51+ปรับแผน',
     5:'5.กราฟRCอ่างฯคลองบึง+51+ปรับเเผน',6:'6.กราฟRCอ่างฯห้วยอ่างหิน+51',7:'7.กราฟRCอ่างฯช่องลม+51+ปรับเเผน',8:'8.กราฟRCอ่างฯคลองจะกระ+51+ปรับเผน'}
KINDS={'inflow':dict(plan=16,act=17,folder='รูปกราฟ Inflow',title='ปริมาณน้ำไหลลงอ่าง (Inflow) รายเดือน',pl='คาดการณ์ Inflow',al='Inflow จริง',c='#2a78d6',cp='#b9d3f2',word='ไหลลงอ่าง',pword='คาดการณ์'),
       'outflow':dict(plan=18,act=19,folder='รูปกราฟ Outflow',title='ปริมาณน้ำออกจากอ่าง (Outflow) รายเดือน',pl='แผนการระบาย',al='ระบายจริง',c='#eb6834',cp='#f7cdb9',word='ระบายออก',pword='แผน')}

# ---------- read daily reports ----------
def read_reports(report_dir):
    data={}
    for p in sorted(glob.glob(os.path.join(report_dir,'*.xlsx'))):
        try:
            ws=openpyxl.load_workbook(p,data_only=True,read_only=True)['ข้อมูล คป.ประจวบฯ']
        except Exception as e:
            print('skip report',p,e); continue
        rows=list(ws.iter_rows(min_row=1,max_row=60,values_only=True))
        d=rows[3][12]
        # วันที่ตามชื่อไฟล์ (รายงานประจำวันที่ 25 พ.ย. 69) มาก่อนวันที่ในเซลล์ ซึ่งบางวันลืมแก้
        TM=['ม.ค.','ก.พ.','มี.ค.','เม.ย.','พ.ค.','มิ.ย.','ก.ค.','ส.ค.','ก.ย.','ต.ค.','พ.ย.','ธ.ค.']
        mf=re.search(r'(\d{1,2})\s*('+'|'.join(re.escape(t) for t in TM)+r')\s*(\d{2})',os.path.basename(p))
        if mf:
            fd=dt.datetime(2500+int(mf.group(3))-543,TM.index(mf.group(2))+1,int(mf.group(1)))
            if isinstance(d,dt.datetime) and d.date()!=fd.date():
                # แผ่น 'ข้อมูล คป.ประจวบฯ' ยังเป็นของวันก่อน (ลืมอัปเดต) → ไม่ใช้ไฟล์นี้เติม RC กันข้อมูลซ้ำ/ผิดวัน
                print('stale sheet, skip',os.path.basename(p),'file',fd.date(),'cell',d.date()); continue
            d=fd
        if not isinstance(d,dt.datetime): print('no date in',p); continue
        day=(d.month,d.day); vals={}
        for r in rows[28:45]:
            nm=str(r[2] or '')
            for i,k in KEY.items():
                if k in nm and num(r[17]):
                    vals[i]=dict(J=round(r[17],3),R=round(r[22] or 0,3),T=round(r[25] or 0,3))
        try:  # รวมน้ำระบายในแผ่น 'ข้อมูล' บางอ่างไม่รวมน้ำประปา → ใช้ผลรวม ส่งเข้าระบบ+ประปา+ลำน้ำเดิม+Spillway จากแผ่น 1.0 ถ้ามากกว่า
            s1=list(openpyxl.load_workbook(p,data_only=True,read_only=True)['1.0'].iter_rows(min_row=10,max_row=18,max_col=20,values_only=True))
            for i in vals:
                rr=s1[i];tot=round(sum((rr[c] if num(rr[c]) else 0) for c in (9,11,15,17)),4)
                if tot>vals[i]['T']+0.0005 and tot<5: vals[i]['T']=round(tot,4)
        except Exception as e: print('release sum skip',os.path.basename(p),e)
        data[day]=dict(date=d,vals=vals,file=os.path.basename(p))
    return data

def setcell(x,ref,val):
    pat=re.compile(r'<c r="'+ref+r'"( s="\d+")?(?: t="\w+")?\s*(/>|>.*?</c>)',re.S)
    m=pat.search(x)
    if not m:
        rown=re.sub(r'\D','',ref); mr=re.search(r'(<row r="'+rown+r'"[^>]*>)(.*?)(</row>)',x,re.S)
        raise RuntimeError('cell not found '+ref)
    return x[:m.start()]+f'<c r="{ref}"{m.group(1) or ""}><v>{val}</v></c>'+x[m.end():]

def patch(f,reports,outpath):
    idx=int(os.path.basename(f).split('.')[0])
    ws=openpyxl.load_workbook(f,data_only=True,read_only=True)['Table']
    cS,cI,cO=COLS[idx]; si=SCOL[cS]
    rowof={}; jempty={}; jval={}
    for i,r in enumerate(ws.iter_rows(min_row=1,max_row=400,max_col=13,values_only=True),1):
        d=r[0]
        if isinstance(d,dt.datetime): rowof[(d.month,d.day)]=i; jempty[(d.month,d.day)]=not num(r[si]); jval[(d.month,d.day)]=r[si] if num(r[si]) else None
    z=zipfile.ZipFile(f); rels=z.read('xl/_rels/workbook.xml.rels').decode(); wbx=z.read('xl/workbook.xml').decode()
    rid=re.search(r'<sheet name="Table" sheetId="\d+" r:id="(rId\d+)"',wbx).group(1)
    target='xl/'+re.search(r'Id="'+rid+r'"[^>]*Target="([^"]+)"',rels).group(1).lstrip('/').replace('xl/','',1)
    x=z.read(target).decode('utf-8'); filled=[]
    for day,rep in sorted(reports.items()):
        if day in rowof and jempty.get(day) and idx in rep['vals']:
            v=rep['vals'][idx]; r=rowof[day]
            v=dict(v); jval[day]=v['J']
            if idx in DIFF_OUT and (day[0],day[1])>=DIFF_OUT[idx]:
                pd=(dt.date(2026,*day)-dt.timedelta(days=1)); pv=jval.get((pd.month,pd.day))
                if num(pv): v['T']=round(max(0.0,pv-v['J']+(v['R'] or 0)),4)
            for col,key in zip((cS,cI,cO),'JRT'): x=setcell(x,f'{col}{r}',v[key])
            filled.append(f'{day[1]}/{day[0]}')
    # latest date with data after patch
    lastday=max([d for d,e in jempty.items() if not e]+[tuple(map(int,s.split('/')[::-1])) for s in filled])
    ss=z.read('xl/sharedStrings.xml').decode('utf-8')
    ss=re.sub(r'ข้อมูล วันที่\s*\d+\s+\S+\s+25\d\d',f'ข้อมูล วันที่ {lastday[1]} {THF[lastday[0]-1]} 2569',ss)
    wbx2=re.sub(r'<calcPr([^/]*)/>',lambda m:'<calcPr'+m.group(1)+(' fullCalcOnLoad="1"' if 'fullCalcOnLoad' not in m.group(1) else '')+'/>',wbx)
    with zipfile.ZipFile(outpath,'w',zipfile.ZIP_DEFLATED) as zo:
        for it in z.infolist():
            b=z.read(it.filename)
            if it.filename==target: b=x.encode('utf-8')
            elif it.filename=='xl/sharedStrings.xml': b=ss.encode('utf-8')
            elif it.filename=='xl/workbook.xml': b=wbx2.encode('utf-8')
            zo.writestr(it,b)
    return filled

def recalc(xdir,rdir):
    # fast path: evaluate the Table formulas in Python (~10 s); LibreOffice (~80 s) only as fallback
    try:
        import fastcalc; fastcalc.recalc(xdir,rdir); return
    except Exception as e: print('fastcalc fallback to soffice:',e)
    os.makedirs(rdir,exist_ok=True)
    prof='file:///tmp/lo_profile_rc'
    files=sorted(glob.glob(os.path.join(os.path.abspath(xdir),'*.xlsx')))
    subprocess.run(['soffice','-env:UserInstallation='+prof,'--headless','--calc','--convert-to','xlsx','--outdir',os.path.abspath(rdir)]+files,
                   check=True,timeout=900,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

# ---------- table under chart ----------
def fx(fig,ax,x):
    return fig.transFigure.inverted().transform(ax.transData.transform((x,0)))[0]
def draw_table(fig,ax,xcenters,headers,rows,total_x,top=0.335,rh=0.040,label_x=0.014):
    """rows: list of (label,color,values[12],total). xcenters in data coords."""
    xs=[fx(fig,ax,x) for x in xcenters]
    left=label_x-0.004; right=total_x+0.04
    y=top-rh/2
    fig.add_artist(mp.Rectangle((left,top-rh),right-left,rh,transform=fig.transFigure,color='#f4f3ef',lw=0,zorder=0))
    fig.text(label_x,y,'ล้าน ลบ.ม.',ha='left',va='center',fontsize=11.5,color=INK2)
    for x,h in zip(xs,headers): fig.text(x,y,h,ha='center',va='center',fontsize=13,color=INK2,fontweight='bold')
    fig.text(total_x,y,'รวม',ha='center',va='center',fontsize=13,color=INK,fontweight='bold')
    for i,(lab,col,vals,tot) in enumerate(rows):
        yy=top-rh*(i+1.5)
        fig.add_artist(mp.Rectangle((label_x,yy-0.007),0.012,0.014,transform=fig.transFigure,color=col,lw=0))
        fig.text(label_x+0.018,yy,lab,ha='left',va='center',fontsize=12.5,color=INK)
        for x,v in zip(xs,vals):
            fig.text(x,yy,'–' if (v is None or (isinstance(v,float) and math.isnan(v))) else f'{v:,.3f}',ha='center',va='center',fontsize=12.5,color=INK if not (v is None or v!=v) else '#a8a7a2')
        fig.text(total_x,yy,f'{tot:,.3f}',ha='center',va='center',fontsize=12.5,color=INK,fontweight='bold')
    for k in range(len(rows)+2):
        yl=top-rh*k
        fig.add_artist(Line2D([left,right],[yl,yl],transform=fig.transFigure,color=RULE if k in (0,len(rows)+1) else GRID,lw=1))
    # separator before total column
    xsep=total_x-0.028
    fig.add_artist(Line2D([xsep,xsep],[top,top-rh*(len(rows)+1)],transform=fig.transFigure,color=GRID,lw=1))
    return top-rh*(len(rows)+1)


MONTHLY_PLAN={}
MONTHLY_ACT={}
def load_table(f):
    """Return (name, asof, rows) with rows in the standard 20-column layout of files 1-8:
    A date, B-G levels/curves, I forecast, J storage, Q inflow plan, R inflow actual, S outflow plan, T outflow actual."""
    wb=openpyxl.load_workbook(f,data_only=True,read_only=True); ws=wb['Table']
    idx=int(os.path.basename(f).split('.')[0])
    raw=[r for r in ws.iter_rows(min_row=1,max_row=372,max_col=30,values_only=True)]
    name=str(raw[0][0]).strip()
    if idx!=0:
        return name,str(raw[1][0]).strip(),[r[:20] for r in raw[5:]]
    fl=lambda v: float(v) if num(v) else (float(v) if isinstance(v,str) and v.strip().replace('.','',1).isdigit() else None)
    rows=[]; last=None
    for r in raw[5:]:
        if not isinstance(r[0],dt.datetime): rows.append((r[0],)+(None,)*19); continue
        rows.append([r[0],r[1],r[2],r[3],r[4],r[5],r[6],None,None,fl(r[12]),None,None,None,None,None,None,fl(r[13]),fl(r[14]),fl(r[21]),fl(r[22])])
        if num(r[12]): last=len(rows)-1
    # forecast I: actual up to last, then storage + inflow plan - outflow plan
    cur=None
    for i,r in enumerate(rows):
        if not isinstance(r[0],dt.datetime): continue
        if last is not None and i<=last: r[8]=r[9]; cur=r[9]
        elif cur is not None: cur=cur+(r[16] or 0)-(r[18] or 0); r[8]=cur
    d=rows[last][0]
    # monthly inflow forecast for the Inflow chart = column Z rows 6-17 (คาดการณ์ เฉลี่ย)
    # actual monthly inflow for the Inflow chart = column AB rows 6-17 ('Inflow จริง'), evaluated as Excel would:
    # =SUM(Oa:Ob) is summed from the (updated) daily O values; any other formula/link keeps its cached value.
    fws=openpyxl.load_workbook(f,read_only=True)['Table']
    abf=[r[0] for r in fws.iter_rows(min_row=6,max_row=17,min_col=28,max_col=28,values_only=True)]
    abv=[]
    for m,fx_ in enumerate(abf):
        mm=re.fullmatch(r'=SUM\(O(\d+):O(\d+)\)',str(fx_ or '').replace('$',''))
        if mm: abv.append(sum(fl(raw[k-1][14]) or 0.0 for k in range(int(mm.group(1)),int(mm.group(2))+1) if k-1<len(raw)))
        else: abv.append(fl(raw[5+m][27]) or 0.0)
    MONTHLY_ACT[os.path.abspath(f)]={'inflow':abv}
    MONTHLY_PLAN[os.path.abspath(f)]={'inflow':[fl(raw[5+m][25]) or 0.0 for m in range(12)],   # column Z
                                   'outflow':[fl(raw[5+m][28]) or 0.0 for m in range(12)]}  # column AC แผนการระบาย
    return name,f'ข้อมูล วันที่ {d.day} {THF[d.month-1]} 2569',[tuple(r) for r in rows]

# ---------- RC chart ----------
def rc_chart(f,outpath):
    name,asof,TROWS=load_table(f)
    D=[];cols={k:[] for k in 'BCDEFGIJ'}
    RT=[]
    for r in TROWS:
        d=r[0]
        if not isinstance(d,dt.datetime) or (d.month==2 and d.day==29): continue
        D.append(dt.datetime(2026,d.month,d.day)); RT.append((d.month,r[17] if num(r[17]) else 0,r[19] if num(r[19]) else 0))
        for k,i in zip('BCDEFGIJ',[1,2,3,4,5,6,8,9]): cols[k].append(r[i] if num(r[i]) and not (k in 'EFGI' and r[i]==0) else float('nan'))
    J=cols['J']; last=max(i for i,v in enumerate(J) if v==v)
    today=D[last]; st=J[last]; cap=cols['C'][0]; mx=cols['B'][0]; mn=cols['D'][0]
    pct=st/cap*100; urc=cols['E'][last]; lrc=cols['F'][last]
    status = 'สูงกว่าเกณฑ์ควบคุมบน (URC)' if st>urc else ('ต่ำกว่าเกณฑ์ควบคุมล่าง (LRC)' if st<lrc else 'อยู่ในช่วงเกณฑ์ควบคุม')
    if outpath is None: return dict(name=name,date=today.date().isoformat(),storage=st,pct=pct,status=status)
    fig=plt.figure(figsize=(16,10),dpi=100,facecolor=SURF)
    ax=fig.add_axes([0.125,0.36,0.74,0.44],facecolor=SURF)
    # band
    ax.fill_between(D,cols['F'],cols['E'],color=C_ST,alpha=0.07,lw=0,zorder=1)
    # reference lines
    for v,lab in [(mx,'ระดับเก็บกักสูงสุด'),(cap,'ระดับเก็บกักปกติ'),(mn,'ระดับเก็บกักต่ำสุด')]:
        ax.axhline(v,color=C_REF,lw=1.2,ls=(0,(6,4)),zorder=2)
        ax.annotate(f'{lab}  {v:,.2f}',xy=(D[-1],v),xytext=(10,0),textcoords='offset points',va='center',ha='left',fontsize=12,color=INK2,annotation_clip=False)
    ax.plot(D,cols['E'],color=C_URC,lw=2.2,zorder=3,label='เกณฑ์ควบคุมบน (URC)')
    ax.plot(D,cols['F'],color=C_LRC,lw=2.2,zorder=3,label='เกณฑ์ควบคุมล่าง (LRC)')
    ax.plot(D,cols['G'],color=C_LBC,lw=1.6,ls=(0,(2,2.5)),zorder=3,label='ค่าเฉลี่ยระยะยาว (LBC)')
    fI=[(d,v) for d,v in zip(D[last:],cols['I'][last:]) if v==v]
    if fI:
        fI=[(today,st)]+fI[1:]
        ax.plot([a for a,_ in fI],[b for _,b in fI],color=C_ST,lw=2.2,ls=(0,(1.2,2.2)),dash_capstyle='round',zorder=4,label='ปริมาณน้ำคาดการณ์')
    ax.plot(D[:last+1],J[:last+1],color=C_ST,lw=3.2,solid_capstyle='round',zorder=5,label='ปริมาณน้ำในอ่าง (ผลจริง)')
    # direct labels right
    for k,lab,c in [('E','URC',C_URC),('F','LRC',C_LRC),('G','LBC',C_LBC)]:
        pass
    # today marker
    ax.axvline(today,color=INK2,lw=1,ls=':',zorder=2)
    ax.scatter([today],[st],s=110,color=C_ST,edgecolor=SURF,linewidth=2.5,zorder=6)
    ymax=mx*1.12
    ax.text(today,ymax,f'  {today.day} {TH[today.month-1]}  ',ha='right',va='top',fontsize=12,color=INK2)
    ax.text(today,ymax,f'  {st:,.2f} ล้าน ลบ.ม. ({pct:.0f}%)',ha='left',va='top',fontsize=13,color=INK,fontweight='bold')
    ax.set_ylim(0,ymax); ax.set_xlim(D[0],D[-1])
    ax.xaxis.set_major_locator(mdates.MonthLocator()); ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x,p: TH[mdates.num2date(x).month-1]))
    ax.xaxis.set_minor_locator(mdates.MonthLocator(bymonthday=16))
    ax.xaxis.set_major_formatter(plt.NullFormatter())
    ax.xaxis.set_minor_formatter(plt.NullFormatter())
    ax.tick_params(axis='x',which='minor',length=0,pad=8,labelsize=13,labelcolor=INK2)
    ax.tick_params(axis='x',which='major',length=5,color=GRID)
    ax.tick_params(axis='y',length=0,labelsize=12,labelcolor=INK2,pad=8)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x,p: f'{x:,.0f}' if mx>=10 else f'{x:,.1f}'))
    ax.grid(axis='y',color=GRID,lw=1,zorder=0); ax.set_axisbelow(True)
    for s in ['top','right','left']: ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color('#c9c8c2')
    ax.set_ylabel('ปริมาณน้ำ (ล้าน ลบ.ม.)',fontsize=13,color=INK2,labelpad=10)
    # header
    fig.text(0.065,0.945,name,fontsize=26,fontweight='bold',color=INK,va='baseline')
    fig.text(0.065,0.905,f'เกณฑ์การเก็บกักน้ำ (Rule Curve) ปี 2569  ·  {asof}',fontsize=14,color=INK2,va='baseline')
    fig.text(0.065,0.866,f'ปริมาณน้ำปัจจุบัน {st:,.2f} ล้าน ลบ.ม. ({pct:.0f}% ของความจุเก็บกัก {cap:,.2f})  —  {status}',fontsize=14,color=INK,va='baseline')
    # legend
    h,l=ax.get_legend_handles_labels()
    import matplotlib.patches as mp
    h.append(mp.Patch(color=C_ST,alpha=0.12)); l.append('ช่วงเกณฑ์ควบคุม (LRC–URC)')
    h.append(plt.Line2D([],[],color=C_REF,lw=1.2,ls=(0,(6,4)))); l.append('ระดับเก็บกัก สูงสุด / ปกติ / ต่ำสุด')
    order=[4,3,0,1,2,5,6] if fI else list(range(len(h)))
    fig.legend([h[i] for i in order],[l[i] for i in order],loc='lower left',bbox_to_anchor=(0.058,0.095),ncol=4,frameon=False,fontsize=12.5,handlelength=2.6,columnspacing=2.2,labelcolor=INK2)
    tm=today.month; inf=np.zeros(12); out=np.zeros(12)
    for i,(m,rv,tv) in enumerate(RT[:last+1]): inf[m-1]+=rv; out[m-1]+=tv
    vi=[inf[m] if m<tm else float('nan') for m in range(12)]; vo=[out[m] if m<tm else float('nan') for m in range(12)]
    mids=[mdates.date2num(dt.datetime(2026,m+1,15)) for m in range(12)]
    draw_table(fig,ax,mids,[t+('*' if i==tm-1 else '') for i,t in enumerate(TH)],
        [('Inflow จริง','#2a78d6',vi,float(np.nansum(vi))),('Outflow จริง','#eb6834',vo,float(np.nansum(vo)))],total_x=0.935)
    fig.text(0.065,0.02,f'* เดือน{TH[tm-1]} เป็นข้อมูลจริงถึงวันที่ {today.day}   หน่วย: ล้าน ลบ.ม.   ที่มา: ข้อมูลชีต Table  โครงการชลประทานประจวบคีรีขันธ์',fontsize=11,color=MUTE)
    fig.savefig(outpath,facecolor=SURF); plt.close(fig)
    return dict(name=name,date=today.date().isoformat(),storage=st,pct=pct,status=status)

# ---------- inflow/outflow charts ----------
def flow_charts(f,outpaths):
    name,asof,TROWS=load_table(f)
    rows=[r for r in TROWS if isinstance(r[0],dt.datetime)]
    lastJ=max(i for i,r in enumerate(rows) if num(r[9])); today=rows[lastJ][0]; tm=today.month
    for k,K in KINDS.items():
        plan=np.zeros(12); act=np.zeros(12)
        for i,r in enumerate(rows):
            m=r[0].month-1
            if num(r[K['plan']]): plan[m]+=r[K['plan']]
            if i<=lastJ and num(r[K['act']]): act[m]+=r[K['act']]
        ov=MONTHLY_PLAN.get(os.path.abspath(f),{}).get(k)
        if ov: plan=np.array(ov,dtype=float)
        oa=MONTHLY_ACT.get(os.path.abspath(f),{}).get(k)
        if oa: act=np.array(oa,dtype=float)
        act_m=[act[m] if m<tm else np.nan for m in range(12)]
        ytd=np.nansum(act_m); pytd=plan[:tm-1].sum()+plan[tm-1]*today.day/ [31,28,31,30,31,30,31,31,30,31,30,31][tm-1]
        fig=plt.figure(figsize=(16,10),dpi=100,facecolor=SURF)
        ax=fig.add_axes([0.125,0.36,0.76,0.44],facecolor=SURF)
        x=np.arange(12); w=0.36
        ax.bar(x-w/2-0.01,plan,w,color=K['cp'],label=K['pl'],zorder=3)
        ax.bar(x+w/2+0.01,act_m,w,color=K['c'],label=K['al']+f' (ถึง {today.day} {TH[tm-1]})',zorder=3)
        ymax=max(np.nanmax(plan),np.nanmax(np.nan_to_num(act_m)),0.01)*1.18
        fmt=(lambda v:f'{v:,.2f}') if ymax<10 else (lambda v:f'{v:,.1f}')
        ax.set_ylim(0,ymax); ax.set_xlim(-0.6,11.6)
        ax.set_xticks(x); ax.set_xticklabels([])
        ax.tick_params(axis='x',length=0,pad=8); ax.tick_params(axis='y',length=0,labelsize=12,labelcolor=INK2,pad=8)
        ax.grid(axis='y',color=GRID,lw=1,zorder=0); ax.set_axisbelow(True)
        for s in ['top','right','left']: ax.spines[s].set_visible(False)
        ax.spines['bottom'].set_color('#c9c8c2')
        ax.set_ylabel('ปริมาณน้ำ (ล้าน ลบ.ม.)',fontsize=13,color=INK2,labelpad=10)
        fig.text(0.065,0.945,name,fontsize=26,fontweight='bold',color=INK,va='baseline')
        fig.text(0.065,0.905,f'{K["title"]} ปี 2569  ·  {asof}',fontsize=14,color=INK2,va='baseline')
        pct=(f' ({ytd/pytd*100:.0f}% ของ{K["pword"]}ช่วงเดียวกัน {pytd:,.2f})' if pytd>0 else '')
        fig.text(0.065,0.866,f'น้ำ{K["word"]}สะสม 1 ม.ค. – {today.day} {TH[tm-1]} {ytd:,.2f} ล้าน ลบ.ม.{pct}   ·   {K["pword"]}ทั้งปี {plan.sum():,.2f} ล้าน ลบ.ม.',fontsize=14,color=INK,va='baseline')
        fig.legend(loc='lower left',bbox_to_anchor=(0.058,0.13),ncol=2,frameon=False,fontsize=13,labelcolor=INK2,handlelength=1.6,columnspacing=2.5)
        fig.text(0.065,0.02,f'* เดือน{["มกราคม","กุมภาพันธ์","มีนาคม","เมษายน","พฤษภาคม","มิถุนายน","กรกฎาคม","สิงหาคม","กันยายน","ตุลาคม","พฤศจิกายน","ธันวาคม"][tm-1]}เป็นข้อมูลจริงถึงวันที่ {today.day} เท่านั้น   หน่วย: ล้าน ลบ.ม.   ที่มา: รวมรายวันจากชีต Table  โครงการชลประทานประจวบคีรีขันธ์',fontsize=11,color=MUTE)
        draw_table(fig,ax,list(x),[t+('*' if i==tm-1 else '') for i,t in enumerate(TH)],
            [(K['pl'],K['cp'],list(plan),float(plan.sum())),(K['al'],K['c'],act_m,float(np.nansum(act_m)))],total_x=0.935)
        fig.savefig(outpaths[k],facecolor=SURF); plt.close(fig)

def render(svgs):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={'width':1600,'height':1000},device_scale_factor=2)
        for s,png in svgs:
            svg=open(s,encoding='utf-8').read()
            pg.set_content('<html><body style="margin:0;background:#fff">'+svg.replace('<svg ','<svg style="width:1600px;height:1000px;display:block" ',1)+'</body></html>')
            pg.wait_for_timeout(200)
            pg.screenshot(path=png,clip={'x':0,'y':0,'width':1600,'height':1000})
        b.close()

MAKE_PNG=os.environ.get('RC_PNG')=='1'   # chart PNGs are no longer used by the website; set RC_PNG=1 to render them
def main(rc_dir,report_dir,out):
    xdir=os.path.join(out,'xlsx'); rdir=os.path.join(out,'_recalc'); sdir=os.path.join(out,'_svg')
    for d in (xdir,sdir): os.makedirs(d,exist_ok=True)
    reports=read_reports(report_dir)
    print('reports:',sorted(f'{d[1]}/{d[0]}' for d in reports))
    summ={'reports':sorted(r['file'] for r in reports.values()),'reservoirs':[]}
    for f in sorted(glob.glob(os.path.join(rc_dir,'*.xlsx'))):
        filled=patch(f,reports,os.path.join(xdir,os.path.basename(f)))
        print(os.path.basename(f),'filled',filled)
        summ['reservoirs'].append({'file':os.path.basename(f),'filled':filled})
    recalc(xdir,rdir)
    svgs=[]
    for d in ('รูปกราฟใหม่','รูปกราฟ Inflow','รูปกราฟ Outflow'): os.makedirs(os.path.join(out,d),exist_ok=True)
    byfile={r['file']:r for r in summ['reservoirs']}
    for f in sorted(glob.glob(os.path.join(rdir,'*.xlsx'))):
        idx=int(os.path.basename(f).split('.')[0])
        ent=byfile.get(os.path.basename(f),{})
        if idx not in PNG:
            ws=openpyxl.load_workbook(f,data_only=True,read_only=True)['Table']
            last=None
            for r in ws.iter_rows(min_row=6,max_row=372,max_col=13,values_only=True):
                if isinstance(r[0],dt.datetime) and num(r[12]): last=r
            if last: ent.update(name='เขื่อนปราณบุรี',date=last[0].date().isoformat(),storage=last[12],pct=last[12]/last[2]*100 if num(last[2]) else None,status='(อัปเดตเฉพาะข้อมูล ไม่มีกราฟ)')
            continue
        if not MAKE_PNG: ent.update(rc_chart(f,None)); continue
        base=PNG[idx]
        s1=os.path.join(sdir,f'rc{idx}.svg'); info=rc_chart(f,s1)
        so={'inflow':os.path.join(sdir,f'in{idx}.svg'),'outflow':os.path.join(sdir,f'out{idx}.svg')}
        flow_charts(f,so)
        svgs+= [(s1,os.path.join(out,'รูปกราฟใหม่',base+'.png')),(so['inflow'],os.path.join(out,'รูปกราฟ Inflow',base+'.png')),(so['outflow'],os.path.join(out,'รูปกราฟ Outflow',base+'.png'))]
        ent.update(info)
    if svgs: render(svgs)
    json.dump(summ,open(os.path.join(out,'summary.json'),'w'),ensure_ascii=False,indent=1,default=str)
    print(json.dumps(summ,ensure_ascii=False,indent=1,default=str))

def lastdate(rc_dir):
    best=None
    for f in glob.glob(os.path.join(rc_dir,'*.xlsx')):
        idx=int(os.path.basename(f).split('.')[0]); si=SCOL[COLS[idx][0]]
        ws=openpyxl.load_workbook(f,data_only=True,read_only=True)['Table']
        last=None
        for r in ws.iter_rows(min_row=6,max_row=372,max_col=13,values_only=True):
            if isinstance(r[0],dt.datetime) and num(r[si]): last=(r[0].month,r[0].day)
        best=last if best is None or (last and last<best) else best
    return best  # earliest 'last filled day' across the 8 files

if __name__=='__main__':
    if sys.argv[1]=='lastdate':
        m,d=lastdate(sys.argv[2]); print(f'LASTDATE {d}/{m}')
    else:
        main(*sys.argv[1:4])
