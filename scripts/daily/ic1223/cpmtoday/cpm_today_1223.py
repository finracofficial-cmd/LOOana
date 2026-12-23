# -*- coding: utf-8 -*-
"""12/23 17時台 ユーザー「呼ぶ値段がやすくなってるということはCPMやすくなっている説がある？？」
新しい取得なし（h16b・h17 の保存ファイルと daily_ad_video.csv）。今日は途中。"""
import json, csv, collections, statistics as st
R='/home/user/LOOana/'; out=[]; P=out.append
num=lambda s: 0.0 if s in ('null','') else float(s)
H={}
for f in ('scripts/daily/ic1223/h16b/meta_hour_1201_1223_raw.json','scripts/daily/ic1223/h17/meta_hour_1734_raw.json'):
    L=json.load(open(R+f))['data']['data'].splitlines(); cols=L[0][L[0].index('{')+1:L[0].index('}')].split(',')
    for l in csv.reader(x.strip() for x in L[1:]):
        r=dict(zip(cols,l)); H[(r['date'],int(r['hourly_stats_aggregated_by_advertiser_time_zone'][:2]))]=(num(r['cost']),num(r['impressions']),num(r['link_clicks']))
def s(ds,a,b):
    v=[H[(d,h)] for d in ds for h in range(a,b+1) if (d,h) in H]; c,i,k=(sum(x[j] for x in v) for j in range(3)); return c/i*1000,k/i*1000,c/k
days=sorted({d for d,_ in H}); hol=lambda d:d in('2026-12-05','2026-12-06','2026-12-12','2026-12-13','2026-12-14','2026-12-19','2026-12-20')
wd=[d for d in days if not hol(d) and d!='2026-12-23']
P('■ 同じ時間どうし（0〜16時台）: CPM｜1,000回で押す人｜1人呼ぶ値段')
for lab,ds in (('12/01〜04・07〜11 の平日',[d for d in wd if d<='2026-12-11']),('12/15〜18',[d for d in wd if '2026-12-15'<=d<='2026-12-18']),('12/21',['2026-12-21']),('12/22',['2026-12-22']),('12/23 今日',['2026-12-23'])):
    a=s(ds,0,16); P(f'  {lab}｜{a[0]:,.0f}円｜{a[1]:.1f}人｜{a[2]:.0f}円')
t=s(['2026-12-23'],0,16); b=s(wd,0,16)
P(f'  今日 ÷ 平日15日: CPM ×{t[0]/b[0]:.2f}・押す人 ×{t[1]/b[1]:.2f}・1人 ×{t[2]/b[2]:.2f}')
P('  日ごとの CPM（0〜16時台）: '+' '.join(f'{d[5:]} {s([d],0,16)[0]:,.0f}' for d in days if (d,16) in H))
P('  日ごとの 押す人: '+' '.join(f'{d[5:]} {s([d],0,16)[1]:.1f}' for d in days if (d,16) in H))
# 同じ広告セットどうし
T={}
L=json.load(open(R+'scripts/daily/ic1223/h17/meta_adset_1734_raw.json'))['data']['data'].splitlines()
for l in csv.reader(x.strip() for x in L[1:]): T[(l[1],l[2])]=(num(l[3]),num(l[4]),num(l[5]))
C=collections.defaultdict(lambda: collections.defaultdict(lambda:[0,0,0]))
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv')):
    x=C[r['date']][(r['campaign'],r['adset'])]; x[0]+=float(r['cost']); x[1]+=int(r['imp']); x[2]+=int(r['link_clicks'])
def base(ds):
    B=collections.defaultdict(lambda:[0,0,0])
    for d in ds:
        for k,v in C[d].items():
            for j in range(3): B[k][j]+=v[j]
    return B
stop={'ホットビューラー','電動スピンスクラバー'}
P('■ 同じ広告セットどうし（今日 0時〜17時台の途中 ↔ 終日）: 今日の表示の割合にそろえた比 CPM・押す人・1人呼ぶ値段')
for lab,ds in (('12/21〜22',['2026-12-21','2026-12-22']),('12/22',['2026-12-22']),('12/15〜18',['2026-12-15','2026-12-16','2026-12-17','2026-12-18']),('11/18〜24',[f'2026-11-{d}' for d in range(18,25)])):
    B=base(ds); K=[k for k in T if k in B and B[k][1]>=300 and B[k][2]>=5 and k[0] not in stop]
    c=sum(T[k][0] for k in K); ce=sum(T[k][1]*B[k][0]/B[k][1] for k in K); q=sum(T[k][2] for k in K); qe=sum(T[k][1]*B[k][2]/B[k][1] for k in K)
    P(f'  ↔ {lab}（{len(K)}本）: CPM ×{c/ce:.2f}・押す人 ×{q/qe:.2f}（クリック {q:.0f} ↔ 見込み {qe:.0f}）・1人 ×{(c/ce)/(q/qe):.2f}')
B=base(['2026-12-21','2026-12-22'])
P('■ 広告セットごと 今日（途中）↔ 12/21〜22: CPM・押す人・1人')
for k,v in sorted(T.items(),key=lambda x:-x[1][0]):
    if k in B and B[k][2]>0 and v[2]>0: b=B[k]; P(f'  {k[1]}｜{v[0]/v[1]*1000:,.0f} ↔ {b[0]/b[1]*1000:,.0f}｜{v[2]/v[1]*1000:.1f} ↔ {b[2]/b[1]*1000:.1f}｜{v[0]/v[2]:.0f} ↔ {b[0]/b[2]:.0f}円')
open('cpm_today_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
