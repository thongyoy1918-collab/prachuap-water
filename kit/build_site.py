#!/usr/bin/env python3
"""Build the "ข้อมูลน้ำประจวบฯ" dashboard page from the Rule Curve workbooks and one daily report.
usage: python3 build_site.py <rc_dir> <daily_report.xlsx> <site_template.html> <out.html> [<reports_dir>]
 - rc_dir: the 9 workbooks "0. ...ปราณบุรี...xlsx" and "1..8.กราฟRC...xlsx" with cached (recalculated) values
 - daily report: รายงานประจำวันที่ DD <month> YY.xlsx (sheets "1.0" and "รวม")
 - reports_dir (optional): folder with recent daily reports; the 7 latest up to the report date feed the
   7-day storage trend (sheet "1.0" storage and % per reservoir). Without it the trend falls back to the RC files.
Data sources (agreed with the user):
 - 8 medium reservoirs, sheet Table: E URC, F LRC, G LBC, I forecast storage, J actual storage,
   Q inflow plan, R inflow actual, S outflow plan, T outflow actual
 - เขื่อนปราณบุรี, sheet Table: E/F/G, M actual storage, O daily inflow actual, W daily outflow actual,
   monthly block Z = คาดการณ์ Inflow, AB = Inflow จริง, AC = แผนการระบาย (rows 6-17)
 - daily report sheet "1.0": capacity, storage, %, รับน้ำได้อีก, inflow, total release ("รวมน้ำระบาย" column, found by header),
   rain x3 + 3-day rain (found by header dates / "ฝนสะสม"), stream gauges (trend = first text after col 10)
 - daily report sheet "รวม": water level (ม.รทก.), cumulative yearly rain, stream levels of yesterday
 - <reports_dir>/../small: newest "(d-m-yy) รายงานข้อมูลน้ำในอ่างเก็บน้ำขนาดเล็ก.xlsx" (33 small reservoirs, จ.ประจวบฯ)
 - pr_alloc.json (next to this script): sub-items of เขื่อนปราณบุรี outlet allocation, typed from the project image; shown only for its date
 - hw_hist.json (next to this script, published as kit/hw_hist.json): daily ฝนหัวงาน history (sheet รวม of each report), merged and rewritten each run
 - rain.json (next to this script): monthly rain of the TMD Prachuap station (avg + last 4 years) for the ฝนสะสม section
"""
import openpyxl, glob, os, sys, re, json, calendar, datetime as dt

TH = ['ม.ค.','ก.พ.','มี.ค.','เม.ย.','พ.ค.','มิ.ย.','ก.ค.','ส.ค.','ก.ย.','ต.ค.','พ.ย.','ธ.ค.']
# order = report order; key = substring in names; id/name/type/amp for the page
RESV = [('ปราณบุรี','pranburi','เขื่อนปราณบุรี','large'),('ไทรงาม','saingam','ห้วยไทรงาม','mid'),
        ('มงคล','mongkol','ห้วยมงคล','mid'),('ยางชุม','yangchum','ยางชุม','mid'),('วังเต็น','wangten','ห้วยวังเต็น','mid'),
        ('คลองบึง','khlongbueng','คลองบึง','mid'),('อ่างหิน','anghin','ห้วยอ่างหิน','mid'),
        ('ช่องลม','chonglom','คลองช่องลม','mid'),('จะกระ','chakra','คลองจะกระ','mid')]

def isnum(v): return isinstance(v,(int,float)) and not isinstance(v,bool)
def n(v,d=4):
    try: return round(float(v),d)
    except (TypeError,ValueError): return 0.0

def rc_file(rc_dir, idx):
    fs=[f for f in glob.glob(os.path.join(rc_dir,'*.xlsx')) if os.path.basename(f).split('.')[0].strip()==str(idx)]
    if len(fs)!=1: raise SystemExit(f'expected one workbook starting with "{idx}." in {rc_dir}, found {fs}')
    return fs[0]

def year_rows(ws):
    rows=[r for r in ws.iter_rows(min_row=6,values_only=True) if isinstance(r[0],dt.datetime)]
    y0=rows[0][0].year
    return [r for r in rows if r[0].year==y0 and not (r[0].month==2 and r[0].day==29)]

def read_rc(rc_dir):
    out=[]
    for idx in range(1,9):
        ws=openpyxl.load_workbook(rc_file(rc_dir,idx),read_only=True,data_only=True)['Table']
        rows=year_rows(ws)
        d={k:[] for k in ['urc','lrc','lbc','fc','act','inf','out','infPlan','outPlan']}
        for r in rows:
            d['urc'].append(n(r[4],3));d['lrc'].append(n(r[5],3));d['lbc'].append(n(r[6],3))
            d['fc'].append(n(r[8],3) if isnum(r[8]) else None);d['act'].append(n(r[9],3) if isnum(r[9]) else None)
            d['infPlan'].append(n(r[16]));d['inf'].append(n(r[17],3) if isnum(r[17]) else None)
            d['outPlan'].append(n(r[18]));d['out'].append(n(r[19],3) if isnum(r[19]) else None)
        last=max(i for i,v in enumerate(d['act']) if v)
        for k in ['act','inf','out']: d[k]=[v if (v is not None or k=='act') else 0 for v in d[k][:last+1]]   # act: ช่องว่างคง None ไม่ลากเส้นลง 0
        d['max'],d['nor'],d['min']=n(rows[0][1],3),n(rows[0][2],3),n(rows[0][3],3)
        d['last']=last
        out.append(d)
    # เขื่อนปราณบุรี
    ws=openpyxl.load_workbook(rc_file(rc_dir,0),read_only=True,data_only=True)['Table']
    rows=year_rows(ws)
    d={'urc':[n(r[4],3) for r in rows],'lrc':[n(r[5],3) for r in rows],'lbc':[n(r[6],3) for r in rows]}
    act=[r[12] for r in rows]; last=max(i for i,v in enumerate(act) if isnum(v) and v)
    d['act']=[n(v,3) for v in act[:last+1]]
    d['inf']=[n(r[14],3) for r in rows[:last+1]]; d['out']=[n(r[22],3) for r in rows[:last+1]]
    d['fc']=d['act']+[None]*(len(rows)-last-1)
    d['max'],d['nor'],d['min']=n(rows[0][1],3),n(rows[0][2],3),n(rows[0][3],3)
    mrows=list(ws.iter_rows(min_row=6,max_row=17,values_only=True))
    Z=[n(r[25],3) for r in mrows]; AB=[n(r[27],3) for r in mrows]; AC=[n(r[28],3) for r in mrows]
    d['monthly']={'infPlan':Z,'inf':AB,'outPlan':AC}
    ip=[];op=[]
    for m in range(12):
        dm=calendar.monthrange(2026,m+1)[1]; ip+=[round(Z[m]/dm,5)]*dm; op+=[round(AC[m]/dm,5)]*dm
    d['infPlan']=ip[:365]; d['outPlan']=op[:365]; d['id']='pr'; d['last']=last
    # คาดการณ์สิ้นปี = ปริมาณน้ำล่าสุด + แผน Inflow (คอลัมน์ N) − แผน Outflow (คอลัมน์ V) ถึง 31 ธ.ค.
    d['fcEnd']=n(d['act'][last]+sum(n(r[13],5) for r in rows[last+1:])-sum(n(r[21],5) for r in rows[last+1:]),3)
    fl=[d['act'][last]]
    for r in rows[last+1:]: fl.append(round(fl[-1]+n(r[13],5)-n(r[21],5),3))
    d['fcLine']=fl   # day index last .. 364: storage forecast from plan inflow (N) − plan outflow (V)
    out.append(d)   # index 8 = ปราณบุรี
    return out

def read_report(path):
    wb=openpyxl.load_workbook(path,read_only=True,data_only=True)
    ws=wb['1.0']; rows=list(ws.iter_rows(values_only=True))
    date=None; weekday=''
    for r in rows[:4]:
        for c in r:
            if isinstance(c,dt.datetime) and date is None: date=c
            if isinstance(c,str) and 'ประจำวัน' in c and 'ที่' in c and not weekday:
                weekday=c.split('ประจำวัน')[-1].split('ที่')[0].strip()
    if date is None: raise SystemExit('report date not found in sheet 1.0')
    rain_dates=[]; res={}; streams=[]
    # column positions are found from the header rows (the report layout gained 4 columns on 8 Oct 69)
    c_rel=c_rain3=None; c_rain=[]
    for r in rows[:12]:
        for i,c in enumerate(r):
            if isinstance(c,str) and 'รวมน้ำระบาย' in c and c_rel is None: c_rel=i
            if isinstance(c,str) and 'ฝนสะสม' in c and c_rain3 is None:
                c_rain3=i; c_rain=[k for k,v in enumerate(r) if isinstance(v,dt.datetime)][:3]
                rain_dates=[r[k] for k in c_rain]
    if c_rel is None or c_rain3 is None or len(c_rain)!=3: raise SystemExit(f'header columns not found in sheet 1.0 (release {c_rel}, rain {c_rain}, rain3 {c_rain3})')
    for r in rows:
        name=r[2] if len(r)>2 else None
        if isnum(r[1] if len(r)>1 else None) and isinstance(name,str):
            if name.strip().startswith('สถานี'):
                m=re.match(r'สถานี\s+(\S+)\s+(.*)',name.strip())
                tr=[c for c in r[10:] if isinstance(c,str) and c.strip()]
                streams.append({'id':m.group(1),'loc':m.group(2).strip(),'qmax':n(r[4],3),'q':n(r[6],3),'bank':n(r[8],3),'today':n(r[9],3),'trend':tr[0].strip() if tr else ''})
                continue
            for key,_id,_nm,_t in RESV:
                if key in name:
                    amp=re.search(r'(อ\.\S+)',name); amp=amp.group(1) if amp else ''
                    amp=amp.replace('อ.เมืองฯ','อ.เมืองประจวบฯ')
                    res[key]={'amp':amp,'cap':n(r[3],3),'cur':n(r[4],3),'pct':n(r[5],3),'recv':n(r[7],3),'inf':n(r[8],3),
                              'rel':n(r[c_rel],3),'cms':n(r[c_rel+1],3),'ra':round(sum((r[k] if isnum(r[k]) else 0) for k in range(9,c_rel,2)),3),'ra2':round(sum((r[k] if isnum(r[k]) else 0) for k in (9,11,15,17) if k<c_rel),4),'rain':[n(r[k],1) for k in c_rain],'rain3':n(r[c_rain3],1)}
    for key,v in res.items():  # ช่อง 'รวมน้ำระบาย' บางอ่างไม่รวมน้ำประปา (เช่น ห้วยมงคล) → ใช้ผลรวมรายประเภทถ้ามากกว่า
        if isnum(v.get('ra2')) and v['ra2']<5 and (not isnum(v.get('rel')) or (v['rel']<5 and v['ra2']>v['rel']+0.0005)):
            print('release sum',key,v.get('rel'),'->',round(v['ra2'],3),file=sys.stderr); v['rel']=round(v['ra2'],3)
    for key,v in res.items():  # น้ำไหลลง/ระบาย กรอกเป็น ลบ.ม. แทน ล้าน ลบ.ม. (เช่น 472 แทน 0.472) → แปลงหน่วย
        for f in ('inf','rel'):
            if isnum(v.get(f)) and v.get('cap') and abs(v[f])>max(5,v['cap']*0.2):
                print('unit fix',key,f,v[f],'->',round(v[f]/1000,3),file=sys.stderr);v[f]=round(v[f]/1000,3)
    if len(res)!=9: raise SystemExit(f'expected 9 reservoirs in sheet 1.0, found {sorted(res)}')
    # sheet รวม: level, yearly rain, stream yesterday
    ws=wb['รวม']
    for r in ws.iter_rows(values_only=True):
        c0=str(r[0] or '')
        for key in res:
            if key in c0 and isnum(r[1]):
                nums=[c for c in r[19:23] if isnum(c)]
                res[key]['lvl']=n(r[1],2); res[key]['rainYr']=n(nums[1] if len(nums)>1 else (nums[0] if nums else 0),1)
        for s in streams:
            code=s['id'].replace('.','').upper()
            if c0.replace('.','').upper()==code and 'yesterday' not in s:
                vals=list(r); idx=[i for i,c in enumerate(vals) if isinstance(c,str) and c.replace('.','').upper()==code]
                if len(idx)>1:
                    after=[c for c in vals[idx[1]+1:] if isnum(c)]
                    if after: s['yesterday']=n(after[0],2)
    for s in streams: s.setdefault('yesterday',s['today'])
    # ห้วยมงคล ตั้งแต่ 1 ธ.ค.: Outflow = ปริมาณน้ำที่หายไปจากวันก่อน + น้ำไหลลง (ตามที่ผู้ใช้กำหนด) ใช้ปริมาณน้ำวันก่อนจาก daily/hist
    v=res.get('มงคล')
    if v and isnum(v.get('cur')) and isinstance(date,dt.datetime) and date.month==12:
        pd=(date-dt.timedelta(days=1)).date().isoformat()
        hd=os.environ.get('HIST_DIR') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'daily','hist')
        try:
            pv=json.load(open(os.path.join(hd,pd+'.json'),encoding='utf-8'))['s1'].get('E12')
            if isnum(pv): v['rel']=round(max(0.0,pv-v['cur']+(v.get('inf') or 0)),3); v['cms']=round(v['rel']*1e6/86400,3)
        except Exception as e: print('mongkol diff outflow skip',e,file=sys.stderr)
    return date,weekday,rain_dates,res,streams

RAIN_DEFAULT={"title":"ปริมาณฝนประจวบคีรีขันธ์","station":"กรมอุตุนิยมวิทยา สถานีประจวบคีรีขันธ์","date":"2026-10-19",
 "avg":[24.4,21.8,71.8,55.5,126.9,86.2,109.3,99.1,99.5,227.8,154.5,15.0],
 "years":[{"year":2566,"vals":[14.2,17.7,19.8,27.4,13.4,27.5,131.2,21.9,29.0,92.0,123.9,84.0]},
          {"year":2567,"vals":[48.7,14.0,16.3,1.0,38.2,107.6,244.0,3.5,69.7,285.0,149.0,17.0]},
          {"year":2568,"vals":[0.0,54.4,67.9,49.0,143.0,67.0,109.0,57.0,107.9,158.9,119.9,16.7]},
          {"year":2569,"vals":[2.0,35.7,30.4,2.7,140.0,79.2,89.4,95.0,297.1,57.5,None,None]}]}
def read_rain():
    """monthly TMD rain: rain.json next to this script (published as kit/rain.json); falls back to RAIN_DEFAULT"""
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'rain.json')
    if os.path.isfile(f):
        try: return json.load(open(f,encoding='utf-8'))
        except Exception as e: print('rain.json unreadable, using default:',e,file=sys.stderr)
    return RAIN_DEFAULT

def read_pr(report, date):
    """เขื่อนปราณบุรี daily allocation: sheet 'รวม' rows '1.เข้าระบบ' … '6.ปริมาณการระเหย' (col C);
    sub-items of 1. (นิเวศ / ท่อส่งน้ำดิบ / อุปโภค-เกษตร) from pr_alloc.json next to this script, used only when its date = report date"""
    wb=openpyxl.load_workbook(report,read_only=True,data_only=True)
    keys=[('1.เข้าระบบ','outlet'),('2.แพสูบ','pwa'),('3.spillway','spill'),('4.ทางระบายน้ำล้นฉุกเฉิน','emerg'),('5.ลงสู่ลำน้ำเดิม','river'),('6.ปริมาณการระเหย','evap')]
    out={}
    if 'รวม' in wb.sheetnames:
        for r in wb['รวม'].iter_rows(values_only=True):
            if len(r)>2 and isinstance(r[1],str):
                lab=r[1].replace(' ','').lower()
                for k,i in keys:
                    if lab.startswith(k.lower()) and i not in out: out[i]=n(r[2],3)
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'pr_alloc.json')
    sub=None
    if os.path.isfile(f):
        try:
            j=json.load(open(f,encoding='utf-8'))
            if j.get('date')==date.date().isoformat(): sub={k:j[k] for k in ('eco','raw','agri') if k in j}
        except Exception as e: print('pr_alloc.json unreadable:',e,file=sys.stderr)
    out['sub']=sub
    return out

def read_small(small_dir):
    """อ่างเก็บน้ำขนาดเล็ก จ.ประจวบฯ: newest '(d-m-yy) รายงานข้อมูลน้ำในอ่างเก็บน้ำขนาดเล็ก.xlsx' in small_dir.
    sheet '...ส่งอนุมัติ' (else first): D name, E province, F/G lat/long, H cap (รนก.), I min (รนต.), K storage"""
    if not small_dir or not os.path.isdir(small_dir): return None
    best=None
    for f in glob.glob(os.path.join(small_dir,'*.xlsx')):
        m=re.search(r'\((\d{1,2})-(\d{1,2})-(\d{2,4})\)',os.path.basename(f))
        if not m: continue
        y=int(m.group(3)); y=y+2500 if y<100 else y
        key=(y,int(m.group(2)),int(m.group(1)),os.path.getmtime(f))
        if best is None or key>best[0]: best=(key,f)
    if not best: return None
    (y,mo,d,_),f=best
    wb=openpyxl.load_workbook(f,read_only=True,data_only=True)
    sh=[x for x in wb.sheetnames if 'ส่งอนุมัติ' in x]; appr=bool(sh); ws=wb[sh[0] if sh else wb.sheetnames[0]]
    rows=[]
    for r in ws.iter_rows(values_only=True):
        if len(r)>10 and str(r[4] or '').strip()=='ประจวบคีรีขันธ์' and str(r[3] or '').strip():
            cap=n(r[7],5); mn=n(r[8],5); st=n(r[10] if appr else r[9],5)
            rows.append({'name':re.sub(r'\s+',' ',str(r[3]).strip()),'lat':n(r[5],5),'lon':n(r[6],5),'cap':cap,'min':mn,'stor':st})
    if not rows: return None
    return {'date':f'{d} {TH[mo-1]} {y}','file':os.path.basename(f),'rows':rows}

def read_trend(reports_dir, date, RC, RES):
    days={}
    if reports_dir and os.path.isdir(reports_dir):
        for f in glob.glob(os.path.join(reports_dir,'*.xlsx')):
            try: d,_w,_rd,res,_st=read_report(f)
            except SystemExit as e: print('skip trend report',os.path.basename(f),e,file=sys.stderr); continue
            if d.date()<=date.date(): days[d.date()]=res
    # วันที่ไม่มีไฟล์รายงานในโฟลเดอร์ → เติมจากประวัติ daily/hist/<วันที่>.json (เซลล์ชีต 1.0 แถว 10–18 ตามลำดับอ่าง) ให้ครบ 7 วัน
    hd=os.environ.get('HIST_DIR') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'daily','hist')
    for i in range(8):
        k=date.date()-dt.timedelta(days=i)
        if k in days: continue
        try: h=json.load(open(os.path.join(hd,k.isoformat()+'.json'),encoding='utf-8'))['s1']
        except Exception: continue
        res={}
        for j,(key,_id,_nm,_t) in enumerate(RESV):
            e=h.get(f'E{10+j}');f=h.get(f'F{10+j}')
            if isinstance(e,(int,float)): res[key]={'cur':round(e,3),'pct':round(f*100 if isinstance(f,(int,float)) and f<=1.5 else (f or 0),3)}
        if len(res)==len(RESV): days[k]=res
    keys=sorted(k for k in days if k>=date.date()-dt.timedelta(days=7))[-8:]  # วันฐาน + 7 วัน (เช่น 11–18) ตรงกับรายงานประจำสัปดาห์
    if len(keys)>=2:
        out={'src':'report','dates':[k.isoformat() for k in keys],'v':{},'p':{}}
        for key,_id,_nm,_t in RESV:
            out['v'][_id]=[days[k][key]['cur'] for k in keys]; out['p'][_id]=[days[k][key]['pct'] for k in keys]
            v=out['v'][_id];cap=days[keys[-1]][key].get('cap')
            med=sorted(v)[len(v)//2]
            for i in range(len(v)):  # ค่าผิดปกติในรายงาน (เช่น พิมพ์ผิด) ต่างจากค่ากลาง 7 วันเกิน 15% → ใช้ค่าเฉลี่ยวันข้างเคียงที่ปกติ
                if med and abs(v[i]-med)/med>0.15:
                    nb=[v[j] for j in (i-1,i+1) if 0<=j<len(v) and abs(v[j]-med)/med<=0.15];m=round(sum(nb)/len(nb),3) if nb else med
                    print('trend outlier',_nm,keys[i],v[i],'->',m,file=sys.stderr);v[i]=m
                    if cap: out['p'][_id][i]=round(m/cap*100,3)
        return out
    today=(dt.date(2026,date.month,date.day)-dt.date(2026,1,1)).days
    idx=list(range(max(0,today-6),today+1))
    out={'src':'rc','dates':[(dt.date(2026,1,1)+dt.timedelta(days=i)).isoformat() for i in idx],'v':{},'p':{}}
    for e in RES:
        act=RC[e['rc']]['act']
        vals=[act[i] if i<len(act) else None for i in idx]; vals[-1]=e['cur']
        out['v'][e['id']]=vals; out['p'][e['id']]=[round(v/e['cap']*100,3) if v is not None and e['cap'] else None for v in vals]
    return out

# ---------- ฝนหัวงาน (sheet "รวม": rain columns "ฝน" x3 = today / yesterday / day before, "สมสะสม" (+1) = cumulative)
HWST=[('saingam','ไทรงาม','อ่างฯ ห้วยไทรงาม','อ.หัวหิน','res',12.581,99.702),
      ('mongkol','มงคล','อ่างฯ ห้วยมงคล','อ.หัวหิน','res',12.50,99.84),
      ('pranburi','ปราณบุรี','เขื่อนปราณบุรี','อ.ปราณบุรี','res',12.43,99.76),
      ('wangten','วังเต็น','อ่างฯ ห้วยวังเต็น','อ.กุยบุรี','res',12.16,99.63),
      ('yangchum','ยางชุม','อ่างฯ ยางชุม','อ.กุยบุรี','res',12.078,99.689),
      ('anghin','อ่างหิน','อ่างฯ ห้วยอ่างหิน','อ.เมืองประจวบฯ','res',11.90,99.73),
      ('khlongbueng','คลองบึง','อ่างฯ คลองบึง','อ.เมืองประจวบฯ','res',11.82,99.67),
      ('chonglom','ช่องลม','อ่างฯ คลองช่องลม','อ.ทับสะแก','res',11.45,99.55),
      ('chakra','จะกระ','อ่างฯ คลองจะกระ','อ.ทับสะแก','res',11.34,99.48),
      ('samroiyot','สามร้อยยอด','อำเภอสามร้อยยอด','อ.สามร้อยยอด','amp',12.235,99.86),
      ('bangsaphan','บางสะพาน','อำเภอบางสะพาน','อ.บางสะพาน','amp',11.21,99.51),
      ('bangsaphannoi','บางสะพานน้อย','อำเภอบางสะพานน้อย','อ.บางสะพานน้อย','amp',11.07,99.44)]

def read_hw_day(path):
    """-> (date, {id:[R(day-2),L(yesterday),F(today),V(cumulative or None)]}) from sheet รวม"""
    wb=openpyxl.load_workbook(path,read_only=True,data_only=True)
    if 'รวม' not in wb.sheetnames: return None,{}
    rows=list(wb['รวม'].iter_rows(values_only=True))
    date=None; c_rain=[]; c_cum=None; start=None
    for i,r in enumerate(rows[:12]):
        r=list(r)
        if date is None and str(r[0] or '').strip()=='วันนี้' and isinstance(r[1],dt.datetime):
            date=r[1]
            for k,c in enumerate(r):
                if isinstance(c,str) and 'สะสม' in c: c_cum=k+1; break
        if not c_rain and any(isinstance(c,str) and c.strip()=='ฝน' for c in r):
            c_rain=[k for k,c in enumerate(r) if isinstance(c,str) and c.strip()=='ฝน'][:3]; start=i+1
    if date is None or len(c_rain)<2: return None,{}
    def num(v):
        try: return round(float(v),1)
        except (TypeError,ValueError): return None
    out={}
    for r in rows[start:start+40]:
        nm=str(r[0] or '').strip()
        if nm.startswith('รายการ'): break
        for _id,key,*_ in HWST:
            if _id in out: continue
            if key=='บางสะพาน' and 'น้อย' in nm: continue
            if key in nm:
                v=[num(r[c]) if c<len(r) else None for c in c_rain]+[None]*(3-len(c_rain))
                cum=num(r[c_cum]) if c_cum is not None and c_cum<len(r) else None
                typ=[h[4] for h in HWST if h[0]==_id][0]
                out[_id]=[v[2],v[1],v[0],cum if typ=='res' else None]
    return date,out

def read_r24():
    """ฝนสะสม 24 ชม.: kit/r24.json (สร้างจาก snaps ของหน้า ติดตามฝนประจวบฯ ด้วย mk_r24.py)"""
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'r24.json')
    try: return json.dumps(json.load(open(p,encoding='utf-8')),ensure_ascii=False,separators=(',',':'))
    except Exception: return '{"snaps":[]}'
def build_hw(reports_dir, report, date):
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'hw_hist.json')
    hist={}
    if os.path.isfile(f):
        try: hist=json.load(open(f,encoding='utf-8')).get('days',{})
        except Exception as e: print('hw_hist.json unreadable:',e,file=sys.stderr)
    files=set(glob.glob(os.path.join(reports_dir,'*.xlsx'))) if reports_dir and os.path.isdir(reports_dir) else set()
    files.add(report)
    for p in sorted(files):
        try: d,v=read_hw_day(p)
        except Exception as e: print('skip hw',os.path.basename(p),e,file=sys.stderr); continue
        if d and v and d.date()<=date.date(): hist[d.date().isoformat()]=v
    keys=sorted(hist)
    try: json.dump({'days':{k:hist[k] for k in keys}},open(f,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    except Exception as e: print('hw_hist.json not written:',e,file=sys.stderr)
    keys=[k for k in keys if k<=date.date().isoformat()][-120:]
    return {'st':[{'id':a,'name':c,'short':b,'amp':d,'type':t,'lat':la,'lon':lo} for a,b,c,d,t,la,lo in HWST],
            'days':[[k,hist[k]] for k in keys]}

def fill_spd(html,rc_dir,date,reports_dir=None):
    """ยางชุม Inflow/Outflow (รายงานน้ำล้น หน้า 2): เติมผลจริงรายวันที่ยังว่างจากไฟล์ RC ที่คำนวณแล้ว"""
    import json,glob,datetime,openpyxl
    k=html.find('const SPD=')
    if k<0: return html
    d,end=json.JSONDecoder().raw_decode(html[k+10:])
    fs=[f for f in glob.glob(os.path.join(rc_dir,'*.xlsx')) if 'ยางชุม' in f]
    if not fs: return html
    TM={'ม.ค.':1,'ก.พ.':2,'มี.ค.':3,'เม.ย.':4,'พ.ค.':5,'มิ.ย.':6,'ก.ค.':7,'ส.ค.':8,'ก.ย.':9,'ต.ค.':10,'พ.ย.':11,'ธ.ค.':12}
    rows={}
    try:
        wb=openpyxl.load_workbook(fs[0],data_only=True,read_only=True);ws=wb['Table']
        for r in ws.iter_rows(values_only=True):
            if r and isinstance(r[0],datetime.datetime) and len(r)>19 and isinstance(r[8],(int,float)): rows[r[0].date()]=r
    except Exception as e:
        print('spd skip',e);return html
    cap=41.1;n=0
    while len(d['act'])<len(d['fc']): d['act'].append(None)
    for q,f in enumerate(d['fc']):
        try:
            dd,mm,yy=f[0].split();dt=datetime.date(int(yy)+1957,TM[mm],int(dd))
        except Exception: continue
        if dt>(date.date() if hasattr(date,"date") else date) or d["act"][q] or dt not in rows: continue
        r=rows[dt];inf=r[17] if isinstance(r[17],(int,float)) else 0.0;out=r[19] if isinstance(r[19],(int,float)) else 0.0
        d['act'][q]=[round(inf,4),round(out,4),round(r[8],3),0.0,r[8]/cap];n+=1
    # รายงานประจำวัน (ชีต 1.0 แถวยางชุม) เป็นข้อมูลจริงล่าสุด: ทับทุกวันที่มีรายงาน รวมวันที่ชีต RC ค้าง
    # คอลัมน์: 4 ปริมาณน้ำ, 8 น้ำไหลลงอ่าง, 15 ระบายท้ายอ่าง, 17 ล้น Spillway, 19 รวมน้ำระบาย (ล้าน ลบ.ม./วัน)
    rep={}
    if reports_dir and os.path.isdir(reports_dir):
        for f in glob.glob(os.path.join(reports_dir,'*.xlsx')):
            try:
                ws=openpyxl.load_workbook(f,read_only=True,data_only=True)['1.0'];rr=list(ws.iter_rows(max_row=24,values_only=True))
                dte=next(c for r in rr[:4] for c in r if isinstance(c,datetime.datetime)).date()
                y=next(r for r in rr if len(r)>19 and r[2] and 'ยางชุม' in str(r[2]))
                num=lambda v:float(v) if isinstance(v,(int,float)) else 0.0
                rep[dte]=[round(num(y[8]),4),round(num(y[19]),4),round(num(y[4]),3),round(num(y[17]),4),num(y[4])/cap]
            except Exception as e: print('spd rep skip',os.path.basename(f),e)
    m=0
    for q,f in enumerate(d['fc']):
        try:
            dd,mm,yy=f[0].split();dt=datetime.date(int(yy)+1957,TM[mm],int(dd))
        except Exception: continue
        if dt in rep and dt<=(date.date() if hasattr(date,"date") else date):
            while len(d['act'])<=q: d['act'].append(None)
            d['act'][q]=rep[dt];m+=1
    print('spd: from reports',m,'days')
    # trim trailing None
    while d['act'] and d['act'][-1] is None: d['act'].pop()
    # คาดการณ์ปริมาณน้ำต่อจากผลจริง (คอลัมน์ แผน/น้ำคาดการณ์ ในไฟล์ RC ยางชุม บน Drive)
    rcf=[]
    for q,f in enumerate(d['fc']):
        try:
            dd,mm,yy=f[0].split();dt=datetime.date(int(yy)+1957,TM[mm],int(dd))
        except Exception: continue
        if dt>(date.date() if hasattr(date,"date") else date) and dt in rows: rcf.append([q,round(rows[dt][8],3)])
    d['rcf']=rcf
    print('spd: rc forecast',len(rcf),'days',rcf[-1] if rcf else '')
    print('spd: filled',n,'days')
    return html[:k+10]+json.dumps(d,ensure_ascii=False)+html[k+10+end:]
def fill_act_gaps(RC,reports_dir,today):
    """ผลจริงในไฟล์ RC ที่เป็น 0/ว่าง (วันที่ชีต คป.ประจวบฯ ค้าง หรือไม่มีรายงาน) → ใช้ปริมาณน้ำจากชีต 1.0 ของรายงานวันนั้น
    ถ้าไม่มีรายงานให้เติมเส้นตรงระหว่างค่าก่อน-หลัง"""
    bydate={}
    if reports_dir and os.path.isdir(reports_dir):
        for f in sorted(glob.glob(os.path.join(reports_dir,'*.xlsx'))):
            try:
                dte,_,_,res,_=read_report(f)
                i=(dt.date(2026,dte.month,dte.day)-dt.date(2026,1,1)).days
                bydate[i]={k:v.get('cur') for k,v in res.items()}
            except Exception as e: print('gap-fill skip',os.path.basename(f),e,file=sys.stderr)
    for j,(key,_id,nm,t) in enumerate(RESV):
        d=RC[8 if j==0 else j-1];a=d['act'];filled=[]
        for i in range(min(len(a),today+1)):
            if not a[i] and i in bydate and bydate[i].get(key):
                v=bydate[i][key];pv=next((a[k] for k in range(i-1,-1,-1) if a[k]),None)
                if pv and abs(v-pv)/pv>0.05: print('gap-fill reject',nm,i,v,'prev',pv,file=sys.stderr);continue
                a[i]=round(v,3);filled.append(i)
        ok=[i for i,v in enumerate(a) if v]
        for i in range(ok[0] if ok else 0,len(a)):
            if not a[i]:
                lo=max([k for k in ok if k<i],default=None);hi=min([k for k in ok if k>i],default=None)
                if lo is not None and hi is not None: a[i]=round(a[lo]+(a[hi]-a[lo])*(i-lo)/(hi-lo),3);filled.append(i)
        if filled: print('gap-fill',nm,sorted(filled),file=sys.stderr)

def main(rc_dir,report,template,outp,reports_dir=None):
    RC=read_rc(rc_dir)
    date,weekday,rain_dates,res,streams=read_report(report)
    today=(dt.date(2026,date.month,date.day)-dt.date(2026,1,1)).days
    RES=[]
    for i,(key,_id,nm,t) in enumerate(RESV):
        e=dict(res[key]); e.update(id=_id,name=nm,type=t,rc=8 if i==0 else i-1)
        e.setdefault('lvl',0); e.setdefault('rainYr',0)
        RES.append(e)
        # ไฟล์ RC ยังไม่ถึงวันรายงาน → ต่อปริมาณน้ำวันนี้จากรายงานที่จุด TODAY (วันว่างระหว่างนั้นเป็น None)
        d=RC[e['rc']]
        if d['last']<today and e.get('cur') is not None:
            d['act']=d['act'][:d['last']+1]+[None]*(today-d['last']-1)+[e['cur']]
    fill_act_gaps(RC,reports_dir,today)
    ST=[[s['id'],s['loc'],s['qmax'],s['q'],s['bank'],s['yesterday'],s['today'],s['trend']] for s in streams]
    be=date.year+543 if date.year<2400 else date.year
    mon=TH[date.month-1]
    after=TH[date.month:]
    tok={
     '__RC__':json.dumps([{k:v for k,v in d.items() if k!='last'} for d in RC],separators=(',',':'),ensure_ascii=False),
     '__RES__':json.dumps(RES,ensure_ascii=False,separators=(',',':')),
     '__STREAMS__':json.dumps(ST,ensure_ascii=False,separators=(',',':')),
     '__TREND__':json.dumps(read_trend(reports_dir,date,RC,RES),ensure_ascii=False,separators=(',',':')),
     '__RAIN__':json.dumps(read_rain(),ensure_ascii=False,separators=(',',':')),
     '__SMALL__':json.dumps(read_small(os.path.join(os.path.dirname(os.path.abspath(reports_dir or os.path.dirname(report))),'small')),ensure_ascii=False,separators=(',',':')),
     '__PR__':json.dumps(read_pr(report,date),ensure_ascii=False,separators=(',',':')),
     '__HW__':json.dumps(build_hw(reports_dir,report,date),ensure_ascii=False,separators=(',',':')),
     '__R24__':read_r24(),
     '__TODAY__':str(today),'__MIDX__':str(date.month-1),
     '__DATE_TH__':f'{date.day} {mon} {be}','__DATE_TH_Y2__':f'{date.day} {mon} {str(be)[-2:]}',
     '__FILE_DATE__':f'{date.day}{mon}{str(be)[-2:]}','__DAY__':str(date.day),'__MON__':mon,'__WEEKDAY__':weekday or '',
     '__AFTER_NOTE__':(f' · {after[0]}–{after[-1]} แสดงเฉพาะแผน' if len(after)>1 else (f' · {after[0]} แสดงเฉพาะแผน' if after else '')),
    }
    rd=[f'{d.day} {TH[d.month-1]}' for d in rain_dates[:3]] or ['','','']
    tok['__RAIN1__'],tok['__RAIN2__'],tok['__RAIN3__']=rd
    tok['__RAIN_RANGE__']=f'{rain_dates[0].day}–{rain_dates[2].day} {TH[rain_dates[2].month-1]}' if len(rain_dates)==3 else ''
    html=open(template,encoding='utf-8').read()
    for k in sorted(tok,key=len,reverse=True): html=html.replace(k,tok[k])
    left=re.findall(r'__[A-Z0-9_]+__',html)
    if left: raise SystemExit(f'unreplaced tokens: {sorted(set(left))}')
    try:
        html=fill_spd(html,rc_dir,date,reports_dir)
    except Exception as e: print('spd error',e)
    open(outp,'w',encoding='utf-8').write(html)
    lag=[RESV[0 if i==8 else i+1][2] for i,d in enumerate(RC) if d['last']<today]
    print(json.dumps({'date':date.date().isoformat(),'today_index':today,'total':round(sum(r['cur'] for r in RES),3),
                      'reservoirs':[{'name':r['name'],'cur':r['cur'],'pct':r['pct']} for r in RES],
                      'rc_files_behind_report':lag,'trend_days':json.loads(tok['__TREND__'])['dates'],'trend_source':json.loads(tok['__TREND__'])['src']},ensure_ascii=False))

if __name__=='__main__': main(*sys.argv[1:6])
