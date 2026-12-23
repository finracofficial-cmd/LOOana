# -*- coding: utf-8 -*-
"""今日 0〜18時台を、着いたページごとに 12/15〜22 の平日6日の割合と比べる。印つきの注文も広告ごとに。"""
import json,collections,datetime,math,csv
D=json.load(open('lp_ut_raw.json'))['data']; out=[]; P=out.append
N={'washable-reusable-fuzz':'ナノガラス脱毛パッド','high-end-nose':'スマートノーズEMS美顔器','vacuum-adsorption':'W固定スマホ車載ホルダー','anti-freeze-glass':'油膜除去＆撥水ガラスクリーナー','soft-silicone-car':'ワイド水切りワイパー','nano-fine-fiber':'伸縮ガラスクリーナー','portable-small-wireless':'4-in-1マルチクリーナー','soft-super-sports':'快適マジックインソール','solar-powered':'ソーラー充電式トランクセンサーライト','thickened-magic':'クリア仕上げガラスクロス'}
def nm(p):
    for k,v in N.items():
        if k in p: return v
    return p.replace('/products/','')[:40]
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(k+1)) if m>0 else 1
t=collections.defaultdict(lambda:[0,0,0]); b=collections.defaultdict(lambda:[0,0,0])
for r in D['lp']['tableData']['rows']:
    d=r['day']; q=t if d=='2026-12-23' else b if datetime.date.fromisoformat(d).weekday()<5 else None
    if q is None or not r['landing_page_path']: continue
    for i,k in enumerate(('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')): q[nm(r['landing_page_path'])][i]+=int(r[k])
P('ページ｜来訪｜カート（見込み）｜買った（見込み）｜12/15〜22 の平日のカート率→今日'); e=[0,0,0,0,0]
for k,v in sorted(t.items(),key=lambda x:-x[1][0]):
    w=b.get(k)
    if not w or v[0]<15: continue
    ec,eb=v[0]*w[1]/w[0],v[0]*w[2]/w[0]
    for i,x in enumerate((v[0],v[1],ec,v[2],eb)): e[i]+=x
    P(f'  {k}｜{v[0]}｜{v[1]}（{ec:.1f}）｜{v[2]}（{eb:.1f}）｜{w[1]/w[0]:.1%}→{v[1]/v[0]:.1%}')
P(f'  合計 {e[0]}｜{e[1]}（{e[2]:.1f}・この数以下 {le(e[1],e[2]):.1%}）｜{e[3]}（{e[4]:.1f}・{le(e[3],e[4]):.0%}）')
P('広告ごとの印つきの注文（今日 19:4x まで）')
A={}
for l in json.load(open('meta_ad_1942_raw.json'))['data']['data'].split('\n')[1:]:
    p=[x.strip().strip('"') for x in l.strip().split(',')]; A[p[4]]=(p[2]+' '+p[3],p[5])
for r in D['ut']['tableData']['rows']:
    if int(r['orders'] or 0): P(f"  {A.get(r['order_utm_content'],(r['order_utm_campaign'] or '印なし','-'))}｜{r['order_utm_content']}｜{r['orders']}件・{r['net_items_sold']}個・{float(r['gross_sales'])+float(r['discounts']):,.0f}")
# 平日のカート率の流れ（0〜18時台）
SS=collections.defaultdict(lambda:[0,0,0])
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_sessions_hour.csv')):
    if int(r['hour'])<=18 and datetime.date.fromisoformat(r['date']).weekday()<5 and r['date'] not in ('2026-12-14','2026-11-03','2026-11-23'):
        for i,k in enumerate(('visits','cart','buy')): SS[r['date']][i]+=int(r[k])
for lb,x,y in (('11/09〜20','2026-11-09','2026-11-20'),('12/01〜11','2026-12-01','2026-12-11'),('12/15〜18','2026-12-15','2026-12-18'),('12/21〜22','2026-12-21','2026-12-22')):
    z=[v for d,v in SS.items() if x<=d<=y]; s=[sum(v[i] for v in z) for i in range(3)]
    P(f'平日 0〜18時台 {lb}: 来た人 {s[0]/len(z):,.0f}/日・カート {s[1]/s[0]:.2%}・CVR {s[2]/s[0]:.2%}')
open('pages_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
