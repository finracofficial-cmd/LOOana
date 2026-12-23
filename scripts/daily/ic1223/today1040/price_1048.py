# -*- coding: utf-8 -*-
"""12/23 10:48 ユーザー「広告の値段は今日下がってるんだろ？」: 0〜10時台の1人呼ぶ値段を、保存済みの時間別データで日ごとに並べる"""
import json,glob,collections,re,csv,statistics as st,datetime
R='/home/user/LOOana/scripts/daily/'; B={}
for f in glob.glob(R+'**/*hour*raw.json',recursive=True)+glob.glob(R+'**/meta_1046_raw.json',recursive=True):
    if 'shop' in f: continue
    try: t=json.load(open(f))['data']['data'].splitlines(); F=re.search(r'\{(.*)\}',t[0]).group(1).split(',')
    except Exception: continue
    if not {'date','hourly_stats_aggregated_by_advertiser_time_zone','cost','impressions','link_clicks'}<=set(F): continue
    m=collections.defaultdict(lambda:[0,0,0,0])
    for l in t[1:]:
        q=next(csv.reader([l.strip()]))
        if len(q)!=len(F): continue
        r=dict(zip(F,q)); hh=int(r['hourly_stats_aggregated_by_advertiser_time_zone'][:2])
        if hh<=10:
            for i,k in enumerate(('cost','impressions','link_clicks')): m[r['date']][i]+=0 if r[k]=='null' else float(r[k])
            m[r['date']][3]=max(m[r['date']][3],hh)
    for d,v in m.items():
        if v[3]==10 and v[2]>200 and (d not in B or v[0]>B[d][0]): B[d]=v
S=json.load(open(R+'ic1223/today1040/shop_1046_raw.json'))['data']; n=collections.Counter()
for r in S['sd']['tableData']['rows']:
    if int(r['hour_of_day'])<=10: n[r['day']]+=int(r['sessions'])
n['2026-12-23']=499; out=[]
for d in sorted(B):
    v=B[d]; out.append(f"{d} 広告費 {v[0]:,.0f}・1人呼ぶ値段 {v[0]/v[2]:.0f}円・1,000回 {v[0]/v[1]*1000:,.0f}円・押す割合 {v[2]/v[1]:.2%}"+(f"・来訪 {n[d]}・1来訪 {v[0]/n[d]:.0f}円・要る人 {v[0]/4013:.1f}" if n[d] else ''))
def agg(a,b,wd=True):
    x=[v for d,v in B.items() if a<=d<=b and (not wd or datetime.date.fromisoformat(d).weekday()<5)]
    return f"{len(x)}日 1人 {sum(v[0] for v in x)/sum(v[2] for v in x):.0f}円・1,000回 {sum(v[0] for v in x)/sum(v[1] for v in x)*1000:,.0f}円"
out.append('平日 11/09〜20: '+agg('2026-11-09','2026-11-20')); out.append('平日 12/01〜11: '+agg('2026-12-01','2026-12-11')); out.append('平日 12/15〜22: '+agg('2026-12-15','2026-12-22'))
open(R+'ic1223/today1040/price_1048.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
