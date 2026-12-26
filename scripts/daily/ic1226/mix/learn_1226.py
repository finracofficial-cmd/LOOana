# -*- coding: utf-8 -*-
"""12/26 「Meta の配信AIの問題か」: 広告セットごとの週の購入（Meta 計上・12/18〜12/24＝保存済みの最後の7日）と、
Meta の目安（広告セット1つで週 約50件）に対して今の予算で何本支えられるか。"""
import csv,collections
A=collections.defaultdict(lambda:[0,0,0])
for r in csv.DictReader(open('data/daily/daily_ad_video.csv',encoding='utf-8')):
    if '2026-12-18'<=r['date']<='2026-12-24':
        k=(r['campaign'],r['adset']); A[k][0]+=float(r['cost'] or 0); A[k][1]+=float(r['purchases'] or 0); A[k][2]+=1
o=['広告セットごとの7日（12/18〜12/24・Meta 計上の購入）: 広告費｜購入｜1件売る広告費']
tot=[0,0]; n50=n25=n=0
for k,(c,p,d) in sorted(A.items(),key=lambda x:-x[1][1]):
    if c<3000: continue
    n+=1; n50+=p>=50; n25+=p>=25; tot[0]+=c; tot[1]+=p
    o.append(f"  {k[1]}: {c:,.0f}円｜{p:.0f}件｜{(c/p if p else 0):,.0f}円")
cpa=tot[0]/tot[1]
o.append(f"広告費3,000円以上の広告セット {n}・週50件以上 {n50}・週25件以上 {n25}・合計 {tot[0]:,.0f}円・{tot[1]:.0f}件・1件 {cpa:,.0f}円")
B=133000
o.append(f"今の日予算の合計 {B:,}円 × 7日 ÷（50件 × {cpa:,.0f}円）＝ 週50件に届く広告セットは 約{B*7/(50*cpa):.1f}本（計算上の目安）・1本あたり 1日 約{50*cpa/7:,.0f}円")
open('scripts/daily/ic1226/mix/learn_1226.txt','w',encoding='utf-8').write('\n'.join(o)+'\n'); print('\n'.join(o))
