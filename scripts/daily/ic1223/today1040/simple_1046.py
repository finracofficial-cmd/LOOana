# -*- coding: utf-8 -*-
"""12/23 10:46 ユーザー「今日の悪さは何がどうなってるかよく理解できない」: 呼んだ人数・買った人数・要る人数だけで置き直す"""
import json,csv,collections,math
S=json.load(open('shop_1046_raw.json'))['data']; M=json.load(open('meta_1046_raw.json'))['data']['data'].splitlines()[1:]
rw=lambda k:S[k]['tableData']['rows']; out=[]
n=sum(int(r['sessions']) for r in rw('h')); c=sum(int(r['sessions_with_cart_additions']) for r in rw('h')); o=sum(int(r['orders']) for r in rw('oh')); net=sum(float(r['gross_sales'])+float(r['discounts']) for r in rw('oh'))
sp=cl=im=0
for l in M:
    q=next(csv.reader([l.strip()])); f=lambda x:0 if x=='null' else float(x); sp+=f(q[3]); im+=f(q[4]); cl+=f(q[5])
N,K,O=[collections.Counter() for _ in range(3)]
import datetime
for r in rw('sd'):
    if int(r['hour_of_day'])<=10 and r['day']!='2026-12-14' and datetime.date.fromisoformat(r['day']).weekday()<5: N['n']+=int(r['sessions']); N['c']+=int(r['sessions_with_cart_additions'])
for r in rw('od'):
    if int(r['hour_of_day'])<=10 and r['day']!='2026-12-14' and datetime.date.fromisoformat(r['day']).weekday()<5: N['o']+=int(r['orders'])
rt=N['o']/N['n']; GP=4013; gp=26620
out.append(f"今日 10:46 まで: 来訪 {n}・カート {c}・注文 {o}・売上 {net:,.0f}・粗利 {gp:,}・広告費 {sp:,.0f}（1来訪 {sp/n:.0f}円・1クリック {sp/cl:.0f}円・1,000回 {sp/im*1000:,.0f}円・押す割合 {cl/im:.2%}）・利益 {gp-sp:+,.0f}")
out.append(f"12月の平日の同じ時間（0〜10時台）: 来た100人の注文 {rt:.2%}・カート {N['c']/N['n']:.2%} → 今日の人数なら注文 {n*rt:.1f}・カート {n*N['c']/N['n']:.1f}")
out.append(f"赤字にならない注文数 {sp/GP:.1f}（1注文の粗利 {GP:,}）・ふだんどおり買われた場合の利益 {n*rt*GP-sp:+,.0f}")
out.append(f"11/09〜20 の1来訪 77円なら 広告費 {77*n:,.0f}・赤字にならない注文数 {77*n/GP:.1f}・ふだんどおりなら利益 {n*rt*GP-77*n:+,.0f}・今日の8件なら {gp-77*n:+,.0f}")
out.append('直近の注文: '+' '.join(f"{x['createdAt'][11:16]}(UTC)" for x in S['od2']['nodes']))
open('simple_1046.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
