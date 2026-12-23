# -*- coding: utf-8 -*-
"""12/23 10:4x ユーザー「今日が過去最悪なのはなぜか？の話なんだわ」
今日 0〜9時台を 7/17〜12/22 の同じ時刻（毎日）と並べ、足りない注文を 人数 × カート × カートのあと に分ける"""
import json, math, statistics as st, datetime
S=json.load(open('shop_0909_raw.json'))['data']; T='2026-12-23'; out=[]; P=lambda s='': out.append(s)
for k in S: assert not S[k]['parseErrors'], k
rw=lambda k:S[k]['tableData']['rows']
D={r['day']:dict(n=int(r['sessions']),c=int(r['sessions_with_cart_additions']),k=int(r['sessions_that_reached_checkout']),b=int(r['sessions_that_completed_checkout']),br=float(r['bounce_rate'])) for r in rw('s')}
for r in rw('o'): D[r['day']].update(o=int(r['orders']),net=float(r['gross_sales'])+float(r['discounts']))
days=[d for d in sorted(D) if d<T and 'o' in D[d]]; t=D[T]
le=lambda k,mu: sum(math.exp(i*math.log(mu)-mu-math.lgamma(i+1)) for i in range(k+1))
P(f"今日 0〜9時台 {t}・比べる日 {days[0]}〜{days[-1]} {len(days)}日")
for lab,f in (('注文',lambda x:x['o']),('来訪',lambda x:x['n']),('カートに入れる割合%',lambda x:100*x['c']/x['n']),('カートした人のうち買った%',lambda x:100*x['b']/x['c']),('来た100人の注文',lambda x:100*x['o']/x['n']),('1注文の売上',lambda x:x['net']/x['o']),('すぐ帰った割合%',lambda x:100*x['br'])):
    vs=sorted((f(D[d]),d) for d in days); v=f(t); P(f"  {lab}: 今日 {v:,.2f}｜真ん中 {st.median(x for x,_ in vs):,.2f}・今日より小さい日 {sum(x<v for x,_ in vs)}/{len(vs)}｜小さい順 {[(d[5:],round(x,2)) for x,d in vs[:6]]}")
ref=[d for d in days if '2026-12-15'<=d<='2026-12-22' and datetime.date.fromisoformat(d).weekday()<5]
ref2=[d for d in days if '2026-12-01'<=d<='2026-12-11' and datetime.date.fromisoformat(d).weekday()<5]
for nm,ds in (('12/15〜22 の平日',ref),('12/01〜11 の平日',ref2)):
    s={k:sum(D[d][k] for d in ds) for k in 'ncko'}; n0=s['n']/len(ds); c0=s['c']/s['n']; a0=s['o']/s['c']; o0=s['o']/len(ds)
    n1,c1,a1=t['n'],t['c']/t['n'],t['o']/t['c']; L=(t['o']-o0)/math.log(t['o']/o0)
    parts=[L*math.log(n1/n0),L*math.log(c1/c0),L*math.log(a1/a0)]
    P(f"[{nm} {len(ds)}日の平均から] 注文 {o0:.1f} → {t['o']}（{t['o']-o0:+.1f}）＝ 来た人 {parts[0]:+.1f}（{n0:.0f}→{n1}）＋カートに入れる割合 {parts[1]:+.1f}（{c0:.2%}→{c1:.2%}）＋カートのあと {parts[2]:+.1f}（{a0:.0%}→{a1:.0%}）")
    P(f"   来た人は今日のまま・割合だけ見込みなら 注文 {n1*s['o']/s['n']:.1f} → この数以下 {le(t['o'],n1*s['o']/s['n']):.0%}・カート {n1*c0:.1f} → {t['c']}（この数以下 {le(t['c'],n1*c0):.1%}）")
P('時間ごと 来訪・カート・決済画面・完了: '+' '.join(f"{r['hour_of_day']}時 {r['sessions']}・{r['sessions_with_cart_additions']}・{r['sessions_that_reached_checkout']}・{r['sessions_that_completed_checkout']}" for r in rw('h')))
P('時間ごと 注文: '+' '.join(f"{r['hour_of_day']}時 {r['orders']}" for r in rw('oh')))
M={}
for r in rw('md'): M.setdefault(r['utm_medium'] or 'なし',{})[r['day']]=(int(r['sessions']),int(r['sessions_with_cart_additions']),int(r['sessions_that_completed_checkout']))
for m,v in M.items():
    if sum(x[0] for x in v.values())<60: continue
    w=[v[d] for d in ref if d in v]; P(f"  入口 {m}: 今日 {v.get(T)}｜12/15〜22 の平日の合計 {tuple(sum(x[i] for x in w) for i in range(3))}")
open('today_1040.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
