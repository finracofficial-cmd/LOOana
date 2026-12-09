import json, collections, statistics as st
d=json.load(open('ad_daily_video_1001_1209_raw.json'))['data']['data'].split('\n')
num=lambda x: 0.0 if x in ('null','') else float(x)
R=collections.defaultdict(dict); NAME={}
import csv, io
for l in d[1:]:
    c=next(csv.reader(io.StringIO(l.strip())))
    dt,camp,aset,ad,aid=c[:5]; v=[num(x) for x in c[5:]]
    R[aid][dt]=v; NAME[aid]=(camp,aset,ad)
print(len(R),'ads')
rows=[]
for aid,days in R.items():
    ds=sorted(x for x in days if days[x][1]>0)
    if not ds: continue
    camp=NAME[aid][0]
    if 'カタログ' in camp: continue
    f=ds[0]
    if f<='2026-10-02': continue
    first2=ds[:2]
    s=[sum(days[x][i] for x in first2) for i in range(5)]
    cost,imp,clk,v3,pur=s
    if imp<2000 or v3==0: continue
    tot=[sum(days[x][i] for x in ds) for i in range(5)]
    rows.append((f,camp,NAME[aid][1],NAME[aid][2],aid,cost,imp,clk,v3,v3/imp,clk/v3,cost/clk if clk else 0,cost/imp*1000,tot[0],tot[2] and tot[0]/tot[2]))
rows.sort()
for r in rows: print(f"{r[0]} {r[1][:18]:<18} {r[3][:6]:<6} 費{r[5]:>7.0f} 表{r[6]:>6.0f} 3秒{r[9]:.1%} 押{r[10]:.1%} 1人{r[11]:>4.0f} CPM{r[12]:>5.0f} 通算費{r[13]:>8.0f} 通算1人{r[14]:>4.0f}")
a=[r[9] for r in rows]; b=[r[10] for r in rows]; c=[r[11] for r in rows]
q=lambda x: [round(v,3) for v in st.quantiles(x,n=4)]
print('n',len(rows),'3秒 四分位',q(a),'押 四分位',q(b),'1人',q(c))
print('3秒>=45%',sum(x>=0.45 for x in a),'押>=8%',sum(x>=0.08 for x in b),'両方',sum(x>=0.45 and y>=0.08 for x,y in zip(a,b)))
print()
G=collections.defaultdict(list)
for r in rows:
    g=('両方' if r[9]>=0.45 and r[10]>=0.08 else '3秒だけ' if r[9]>=0.45 else '押すだけ' if r[10]>=0.08 else 'どちらも届かず')
    G[g].append(r)
for g,v in G.items():
    print(g,len(v),'最初2日の1人 中央',round(st.median(x[11] for x in v)),'通算の1人 中央',round(st.median(x[14] for x in v)),'通算費10万以上',sum(x[13]>=100000 for x in v),'名',[x[1][:8]+x[3][:2] for x in v])
# correlation of log CPC with log 3s and log push, controlling CPM
import math
X=[(math.log(r[9]),math.log(r[10]),math.log(r[12]),math.log(r[11])) for r in rows]
def corr(a,b):
    ma,mb=st.mean(a),st.mean(b); return sum((x-ma)*(y-mb) for x,y in zip(a,b))/math.sqrt(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b))
print('corr log1人 vs log3秒',round(corr([x[3] for x in X],[x[0] for x in X]),2),' vs log押',round(corr([x[3] for x in X],[x[1] for x in X]),2),' vs logCPM',round(corr([x[3] for x in X],[x[2] for x in X]),2))
print('corr 3秒 vs 押',round(corr([x[0] for x in X],[x[1] for x in X]),2),' 3秒 vs CPM',round(corr([x[0] for x in X],[x[2] for x in X]),2))
