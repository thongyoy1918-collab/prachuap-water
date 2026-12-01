"""Add daily rain from daily reports (sheet 'ข้อมูล คป.ประจวบฯ', station โครงการชลประทานประจวบฯ)
into rain.json monthly totals for days after rain.json['date'].
usage: python3 rain_update.py rain.json <reports_dir>"""
import sys,json,glob,datetime,openpyxl,warnings
warnings.filterwarnings("ignore")
rp,rd=sys.argv[1],sys.argv[2]
R=json.load(open(rp,encoding="utf-8"))
last=datetime.date.fromisoformat(R["date"])
day={}
for f in sorted(glob.glob(rd+"/*.xlsx")):
    try:
        wb=openpyxl.load_workbook(f,read_only=True,data_only=True);ws=wb["ข้อมูล คป.ประจวบฯ"]
        rows=[list(r) for r in ws.iter_rows(min_row=1,max_row=40,values_only=True)]
    except Exception as e:
        print("skip",f,e);continue
    for i,r in enumerate(rows):
        if any(isinstance(c,str) and c.strip()=="โครงการชลประทานประจวบฯ" for c in r):
            ds=None
            for j in range(i-1,max(-1,i-4),-1):
                dd=[c for c in rows[j] if isinstance(c,(datetime.datetime,datetime.date))]
                if len(dd)>=3: ds=dd[:3];break
            k=[n for n,c in enumerate(r) if isinstance(c,str) and c.strip()=="โครงการชลประทานประจวบฯ"][0]
            vals=[c for c in r[k+1:] if isinstance(c,(int,float))][:3]
            if ds and len(vals)==3:
                for d,v in zip(ds,vals):
                    d=d.date() if isinstance(d,datetime.datetime) else d
                    day[d]=float(v or 0)
            break
new=sorted(d for d in day if d>last)
if not new:
    print("rain: no new days (data to",R["date"],")");sys.exit(0)
# make sure there is no gap between last and the first new day
gap=[last+datetime.timedelta(n) for n in range(1,(new[0]-last).days)]
for d in new:
    y=d.year+543;Y=next((x for x in R["years"] if x["year"]==y),None)
    if Y is None:
        Y={"year":y,"vals":[None]*12};R["years"].append(Y)
    m=d.month-1;Y["vals"][m]=round((Y["vals"][m] or 0)+day[d],1)
R["date"]=new[-1].isoformat()
if "คป.ประจวบ" not in R.get("station",""):
    R["station"]=R.get("station","")+f" · หลัง {last.day}/{last.month} สะสมเพิ่มจากสถานี คป.ประจวบฯ (รายงานประจำวัน)"
json.dump(R,open(rp,"w",encoding="utf-8"),ensure_ascii=False)
print("rain: added",[(d.isoformat(),day[d]) for d in new],"gap days without data:",[d.isoformat() for d in gap],"-> date",R["date"])
