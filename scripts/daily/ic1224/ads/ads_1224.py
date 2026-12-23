# -*- coding: utf-8 -*-
"""12/24 00時台 ユーザー「広告別のパフォーマンスそれぞれみたいわ」: 弱い広告（ノーズ A・ガラス sabu）と相方を 14日・28日でも。倍率は印つきの注文・商品の粗利率で置いた目安"""
import csv,datetime
AD={'ノーズA':('52585638480212',.65),'ノーズB':('52585778170012',.65),'ガラス主A（停止）':('52565416390412',.76),'ガラス主C':('52590122221812',.76),'ガラスsabu':('52574893796212',.76)}
V=list(csv.DictReader(open('data/daily/daily_ad_video.csv',encoding='utf-8'))); U=list(csv.DictReader(open('data/daily/daily_utm_content.csv',encoding='utf-8')))
out=[]
for n,(i,gm) in AD.items():
    for days in (7,14,28):
        a=(datetime.date(2026,12,23)-datetime.timedelta(days-1)).isoformat()
        c=k=im=0
        for r in V:
            if r['ad_id']==i and r['date']>=a: c+=float(r['cost']);k+=int(float(r['link_clicks']));im+=float(r['imp'])
        o=s=0
        for r in U:
            if r['utm_content']==i and r['date']>=a: o+=int(float(r['orders']));s+=float(r['gross'])-float(r['disc'])
        if c: out.append(f"{n} {days}日: 広告費 {c:,.0f}・CPM {c/im*1000:,.0f}・CTR {k/im:.2%}・1人 {c/k:.0f}円・{o}注文（来た100人 {o/k*100:.1f}件）・倍率 {s*gm/c:.2f}・利益 {s*gm-c:+,.0f}")
open('scripts/daily/ic1224/ads/ads_1224.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
