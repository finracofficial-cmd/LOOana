# -*- coding: utf-8 -*-
"""12/22 ユーザー「なんで土日めっちゃcvrよくて今日昨日のcvr下がってるの？深く分析して答え見つかるまで」
① 時間帯×土日／平日（10/05〜12/20・12週）② 直近の土日 ↔ 月火 を段ごと・時間帯ごとに"""
import json,collections,math,datetime,statistics as st
S=json.load(open('shop_hourly_1005_1222_raw.json'))['data']; out=[]; P=lambda s='': out.append(s)
N=collections.defaultdict(lambda: collections.defaultdict(lambda:[0,0,0,0]))
for k in ('h1','h2'):
    for r in S[k]['tableData']['rows']:
        N[r['day']][int(r['hour_of_day'])]=[int(r[c]) for c in ('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')]
HOL={'2026-10-12','2026-11-03','2026-11-23'}; BAD={'2026-12-14'}
wd=lambda d: datetime.date.fromisoformat(d).weekday()
days=[d for d in sorted(N) if d<'2026-12-21' and d not in HOL and d not in BAD]
WE=[d for d in days if wd(d)>=5]; WK=[d for d in days if wd(d)<5]
def agg(ds,hs): 
    a=[0]*4
    for d in ds:
        for h in hs:
            for i in range(4): a[i]+=N[d][h][i]
    return a
def z(a,b): # 2割合の差
    p=(a[0]+b[0])/(a[1]+b[1]); return (a[0]/a[1]-b[0]/b[1])/math.sqrt(p*(1-p)*(1/a[1]+1/b[1]))
BL=[('0〜5時台',range(0,6)),('6〜8時台',range(6,9)),('9〜11時台',range(9,12)),('12〜14時台',range(12,15)),('15〜17時台',range(15,18)),('18〜20時台',range(18,21)),('21〜23時台',range(21,24)),('1日',range(24))]
P(f'■ 時間帯ごとの 来た100人の購入（10/05〜12/20・土日 {len(WE)}日 ↔ 平日 {len(WK)}日・来た時間で数える）')
P('時間帯｜土日 来訪・カート%・決済画面→購入%・購入/100人｜平日 同じ｜比（購入/100人）・z｜カート%の比｜完了の比')
for n,hs in BL:
    a=agg(WE,hs); b=agg(WK,hs)
    P(f"{n}｜{a[0]:,}・{a[1]/a[0]:.2%}・{a[3]/a[2]:.1%}・{100*a[3]/a[0]:.2f}｜{b[0]:,}・{b[1]/b[0]:.2%}・{b[3]/b[2]:.1%}・{100*b[3]/b[0]:.2f}｜×{(a[3]/a[0])/(b[3]/b[0]):.2f}・{z((a[3],a[0]),(b[3],b[0])):+.1f}｜×{(a[1]/a[0])/(b[1]/b[0]):.2f}｜×{(a[3]/a[2])/(b[3]/b[2]):.2f}")
P(); P('■ 直近4週だけ（11/24〜12/20）')
R=[d for d in days if d>='2026-11-24']; we=[d for d in R if wd(d)>=5]; wk=[d for d in R if wd(d)<5]
for n,hs in BL:
    a=agg(we,hs); b=agg(wk,hs)
    P(f"{n}｜土日 {a[0]:,}人 {100*a[3]/a[0]:.2f}｜平日 {b[0]:,}人 {100*b[3]/b[0]:.2f}｜×{(a[3]/a[0])/(b[3]/b[0]):.2f}（z {z((a[3],a[0]),(b[3],b[0])):+.1f}）")
P(); P('■ 直近: 12/19・12/20（土日） ↔ 12/21（月）・12/22（火・17時台まで）')
def line(n,ds,hs):
    a=agg(ds,hs); P(f"  {n}: 来訪 {a[0]:,}・カート {a[1]}（{a[1]/a[0]:.2%}）・決済画面 {a[2]}（カートのうち {a[2]/a[1]:.0%}）・購入 {a[3]}（完了 {a[3]/a[2]:.0%}）・100人 {100*a[3]/a[0]:.2f}件"); return a
for d in ('2026-12-12','2026-12-13','2026-12-15','2026-12-16','2026-12-17','2026-12-18','2026-12-19','2026-12-20','2026-12-21'): line(d+'月火水木金土日'[10-10:0]+'（'+'月火水木金土日'[wd(d)]+'）',[d],range(24))
line('12/22（火）0〜17時台',['2026-12-22'],range(18))
A=agg(['2026-12-19','2026-12-20'],range(24)); B=[x+y for x,y in zip(agg(['2026-12-21'],range(24)),agg(['2026-12-22'],range(18)))]
P(f"  土日 {A} ↔ 月火 {B}: 購入 z {z((A[3],A[0]),(B[3],B[0])):+.2f}・カート z {z((A[1],A[0]),(B[1],B[0])):+.2f}・完了 z {z((A[3],A[2]),(B[3],B[2])):+.2f}")
P('  時間帯ごと（100人あたり購入・購入数/来訪）: ')
for n,hs in BL[:-1]:
    a=agg(['2026-12-19','2026-12-20'],hs); b1=agg(['2026-12-21'],hs); b2=agg(['2026-12-22'],[h for h in hs if h<18])
    P(f"    {n}: 土日 {a[3]}/{a[0]}（{100*a[3]/a[0]:.1f}）｜月 {b1[3]}/{b1[0]}（{100*b1[3]/max(b1[0],1):.1f}）｜火 {b2[3]}/{b2[0]}（{100*b2[3]/max(b2[0],1):.1f}）")
# 週ごと: 土日 ↔ 次の月火
P(); P('■ 週ごと: 土日の100人あたり購入 → 次の月火')
import itertools
w=[]
for d in days:
    if wd(d)==5:
        D=datetime.date.fromisoformat(d); sat=[d,(D+datetime.timedelta(1)).isoformat()]; mt=[(D+datetime.timedelta(i)).isoformat() for i in (2,3)]
        mt=[x for x in mt if x in N and x not in HOL|BAD and x<'2026-12-22']
        if not mt: continue
        a=agg(sat,range(24)); b=agg(mt,range(24)); ra=100*a[3]/a[0]; rb=100*b[3]/b[0]; w.append(rb/ra); P(f"  {d}〜: {ra:.2f} → {rb:.2f}（×{rb/ra:.2f}・{len(mt)}日）")
P(f"  真ん中 ×{st.median(w):.2f}・下がった週 {sum(x<1 for x in w)}/{len(w)}")
# 日ごとの散らばり: 土日/平日 それぞれ
for n,ds in (('土日',WE),('平日',WK)):
    r=[100*agg([d],range(24))[3]/agg([d],range(24))[0] for d in ds]; P(f"  {n}の1日ごとの 100人あたり購入: 平均 {st.mean(r):.2f}・標準偏差 {st.pstdev(r):.2f}・{min(r):.2f}〜{max(r):.2f}")
open('hour_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
