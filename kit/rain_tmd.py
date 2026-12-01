"""Add TMD daily rain (station ประจวบคีรีขันธ์ 500201) into rain.json.
usage: python3 rain_tmd.py rain.json YYYY-MM-DD:mm[:ytd] [YYYY-MM-DD:mm[:ytd] ...]
dates are Thai calendar dates (Gregorian) of the TMD 07:00 record; only dates after rain.json['date'] are added."""
import sys,json,datetime
p=sys.argv[1];R=json.load(open(p,encoding="utf-8"));last=datetime.date.fromisoformat(R["date"]);added=[]
for a in sorted(sys.argv[2:]):
    parts=a.split(":");d=datetime.date.fromisoformat(parts[0]);mm=float(parts[1] or 0)
    if d<=last: continue
    y=d.year+543;Y=next((x for x in R["years"] if x["year"]==y),None)
    if Y is None: Y={"year":y,"vals":[None]*12};R["years"].append(Y)
    Y["vals"][d.month-1]=round((Y["vals"][d.month-1] or 0)+mm,1);R["date"]=d.isoformat();added.append((d.isoformat(),mm))
    if len(parts)>2 and parts[2]: R["tmdYtd"]=float(parts[2]);R["tmdYtdDate"]=d.isoformat()
json.dump(R,open(p,"w",encoding="utf-8"),ensure_ascii=False)
tot=sum(v for v in next(x for x in R["years"] if x["year"]==datetime.date.fromisoformat(R["date"]).year+543)["vals"] if v)
print("rain(TMD): added",added,"-> date",R["date"],"| year total",round(tot,1),"| TMD ytd",R.get("tmdYtd"))
