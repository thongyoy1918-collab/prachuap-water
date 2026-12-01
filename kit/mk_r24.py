import json,glob,sys,os
A=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'r24_aff.json')))
def conv(doc):
    out=[]
    for l in doc['rows'].strip().split('\n'):
        a=l.split('|')
        if len(a)<8:continue
        x=A['cx'][0]*float(a[7])+A['cx'][1];y=A['cy'][0]*float(a[6])+A['cy'][1]
        out.append([float(a[0]),a[1],a[2],a[3],a[4],a[5],round(x,1),round(y,1)])
    out.sort(key=lambda r:-r[0]);return {'t':doc['t'],'s':out}
d=sys.argv[1] if len(sys.argv)>1 else '/home/claude/r24/snaps/snaps'
docs=[json.load(open(f)) for f in glob.glob(d+'/*.json')]
docs=sorted(docs,key=lambda x:x['t'])[-12:]
json.dump({'snaps':[conv(x) for x in docs]},open(sys.argv[2] if len(sys.argv)>2 else '/home/claude/r24/r24.json','w'),ensure_ascii=False,separators=(',',':'))
