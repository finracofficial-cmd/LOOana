# -*- coding: utf-8 -*-
"""12/28 ユーザー「こんなにブレるのは年末だけ？」 月ごとの日ぶれ（売上÷広告費）と、注文数だけで出るぶれの比"""
import csv,collections,math,statistics as st
S=collections.Counter(); A=collections.Counter(); O={}
for r in csv.DictReader(open('data/daily/daily_sales.csv')): S[r['date']]+=float(r['gross'])-float(r['disc'])
for r in csv.DictReader(open('data/daily/daily_ad.csv')): A[r['date']]+=float(r['cost'])
for r in csv.DictReader(open('data/daily/daily_order_bands.csv')): O[r['date']]=int(r['orders'])
D=sorted(d for d in S if A[d]>0 and d<='2026-12-27' and d!='2026-12-14')
M=collections.defaultdict(list)
for d in D:
    k=d[:7] if d<'2026-12-15' else '2026-12後半'
    if d>='2026-12-01' and d<'2026-12-15': k='2026-12前半'
    M[k].append(d)
out=['月｜日数｜売上÷広告費 平均｜日ぶれ(±%)｜前日比の真ん中(±%)｜注文/日｜注文数だけで出るぶれ(±%)｜比']
for k,ds in M.items():
    r=[S[d]/A[d] for d in ds]
    m=st.mean(r); cv=st.pstdev(r)/m
    ch=st.median([abs(math.log(r[i]/r[i-1])) for i in range(1,len(r))]) if len(r)>2 else 0
    o=[O[d] for d in ds if d in O]
    no=1/math.sqrt(st.mean(o)) if o else float('nan')
    out.append(f"{k}｜{len(ds)}｜{m:.2f}｜{cv:.0%}｜{ch:.0%}｜{st.mean(o) if o else float('nan'):.0f}｜{no:.0%}｜{cv/no:.2f}" if o else f"{k}｜{len(ds)}｜{m:.2f}｜{cv:.0%}｜{ch:.0%}｜—｜—｜—")
open('scripts/daily/ic1228/swing/swing_month.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
