# 12/26 18:10 ユーザー「cpmは広告毎にたか買ったりする系？」: 今日（途中）のCPMと、同じ商品の中の広告ごとのCPM（12/11〜12/24・終日）
import csv,collections,json
O=[]
s=json.load(open('scripts/daily/ic1226/h18/meta_1810_raw.json'))['data']['data']
R=[]
for l in s.splitlines()[1:]:
    p=l.strip().split(',')
    if p[2]=='null' or int(p[2])<500: continue
    R.append((p[0],float(p[1]),int(p[2]),int(p[3])))
O.append('今日 0時〜18:10（途中）: CPM｜CTR｜1人')
for n,c,i,k in sorted(R,key=lambda r:-r[1]/r[2]): O.append(f'  {n} {c/i*1000:,.0f}円｜{k/i:.2%}｜{c/k:.0f}円')
A=collections.defaultdict(lambda:[0,0,0])
for r in csv.DictReader(open('data/daily/daily_ad_video.csv')):
    if '2026-12-11'<=r['date']<='2026-12-24':
        a=A[(r['campaign'],r['adset'],r['ad'])]; a[0]+=float(r['cost']);a[1]+=int(r['imp']);a[2]+=int(r['link_clicks'])
O.append('同じ商品の広告どうし 12/11〜12/24（14日・3,000円以上）: CPM｜CTR｜1人')
g=collections.defaultdict(list)
for k,v in A.items():
    if v[0]>=3000 and v[2]: g[k[0]].append((k,v))
for c,L in g.items():
    if len(L)<2: continue
    for k,v in sorted(L,key=lambda x:-x[1][0]/x[1][1]): O.append(f'  {k[0]}｜{k[1]}｜{k[2]}: {v[0]/v[1]*1000:,.0f}円｜{v[2]/v[1]:.2%}｜{v[0]/v[2]:.0f}円')
open('scripts/daily/ic1226/h18/cpm_ad.txt','w').write('\n'.join(O)+'\n'); print('\n'.join(x[:120] for x in O))
