# -*- coding: utf-8 -*-
"""12/24 ユーザー「ナノガラス脱毛は新CRでだしてもいいのかな」: ページのカート・CVR が戻ったか／広告ごと（来訪の印）／前と比べた幅。12/24 は途中"""
import json, math
d=json.load(open('shop_nano_raw.json')); d=d.get('data',d)
I=lambda r,k:int(r[k] or 0)
D=d['d']['tableData']['rows']; A=d['a']['tableData']['rows']
out=[]; P=out.append
def ci(k,n):
    p=k/n; z=1.96; c=(p+z*z/2/n)/(1+z*z/n); h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n); return c-h,c+h
P('# ① ナノガラス脱毛パッドのページに着いた人（全部の入口・12/24 は途中）')
for n,a,b in (('11/20〜11/30','2026-11-20','2026-11-30'),('12/01〜12/15','2026-12-01','2026-12-15'),('12/16〜12/20','2026-12-16','2026-12-20'),('12/21〜12/23','2026-12-21','2026-12-23'),('12/24 途中','2026-12-24','2026-12-24')):
    R=[r for r in D if a<=r['day']<=b]; s=sum(I(r,'sessions') for r in R); c=sum(I(r,'sessions_with_cart_additions') for r in R); o=sum(I(r,'sessions_that_completed_checkout') for r in R)
    P(f"  {n}: 来た人 {s:,}・カート {c}（{c/s:.2%}）・買った {o}（{o/s:.2%}）")
P('# ② 広告ごと（来訪の印）')
N={'6982375685008':'ナノガラス脱毛パッド２ 広告A','52591064841012':'冬テスト 広告A'}
for a,b in (('2026-12-06','2026-12-15'),('2026-12-16','2026-12-20'),('2026-12-21','2026-12-23'),('2026-12-06','2026-12-23')):
    for k,n in N.items():
        R=[r for r in A if r['utm_content']==k and a<=r['day']<=b]; s=sum(I(r,'sessions') for r in R); c=sum(I(r,'sessions_with_cart_additions') for r in R); o=sum(I(r,'sessions_that_completed_checkout') for r in R)
        l,h=ci(o,s); P(f"  {a[5:]}〜{b[5:]} {n}: 来た人 {s:,}・カート {c/s:.1%}・CVR {o/s:.2%}（{o}件・幅 {l:.1%}〜{h:.1%}）")
open('nanocr_1224.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
