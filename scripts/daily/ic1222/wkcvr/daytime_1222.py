# -*- coding: utf-8 -*-
import json,collections,math,datetime,statistics as st,random
S=json.load(open('shop_hourly_1005_1222_raw.json'))['data']; out=[]; P=lambda s='': out.append(s)
N=collections.defaultdict(lambda: collections.defaultdict(lambda:[0,0,0,0]))
for k in ('h1','h2'):
    for r in S[k]['tableData']['rows']: N[r['day']][int(r['hour_of_day'])]=[int(r[c]) for c in ('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')]
HOL={'2026-10-12','2026-11-03','2026-11-23','2026-12-14'}; wd=lambda d: datetime.date.fromisoformat(d).weekday()
def agg(ds,hs):
    a=[0]*4
    for d in ds:
        for h in hs:
            for i in range(4): a[i]+=N[d][h][i]
    return a
def z(a,b): p=(a[0]+b[0])/(a[1]+b[1]); return (a[0]/a[1]-b[0]/b[1])/math.sqrt(p*(1-p)*(1/a[1]+1/b[1]))
past=[d for d in sorted(N) if d<'2026-12-19' and d not in HOL]; we=[d for d in past if wd(d)>=5]; wk=[d for d in past if wd(d)<5]
DAY=range(6,15); REST=[h for h in range(24) if h not in DAY]
P('■ 昼（6〜14時台）とそれ以外に分ける（12/19〜22 は除いた 10/05〜12/18）')
for n,hs in (('昼 6〜14時台',DAY),('それ以外',REST)):
    a,b=agg(we,hs),agg(wk,hs); P(f"  {n}: 土日 {a[0]:,}人 {100*a[3]/a[0]:.2f}件・カート{100*a[1]/a[0]:.2f}%・完了{100*a[3]/a[2]:.0f}%｜平日 {b[0]:,}人 {100*b[3]/b[0]:.2f}件・カート{100*b[1]/b[0]:.2f}%・完了{100*b[3]/b[2]:.0f}%｜×{(a[3]/a[0])/(b[3]/b[0]):.2f}（z {z((a[3],a[0]),(b[3],b[0])):+.1f}）")
P('■ 直近（同じ区切り・12/22 は 17時台まで）')
for n,hs in (('昼 6〜14時台',DAY),('それ以外',REST)):
    a=agg(['2026-12-19','2026-12-20'],hs); b=[x+y for x,y in zip(agg(['2026-12-21'],hs),agg(['2026-12-22'],[h for h in hs if h<18]))]
    P(f"  {n}: 土日 {a[0]:,}人・カート{a[1]}（{100*a[1]/a[0]:.2f}%）・決済{a[2]}・購入{a[3]}（{100*a[3]/a[0]:.2f}件・完了{100*a[3]/a[2]:.0f}%）｜月火 {b[0]:,}人・カート{b[1]}（{100*b[1]/b[0]:.2f}%）・決済{b[2]}・購入{b[3]}（{100*b[3]/b[0]:.2f}件・完了{100*b[3]/b[2]:.0f}%）｜z {z((a[3],a[0]),(b[3],b[0])):+.1f}")
# 昼の割合の順位
r=sorted((100*agg([d],DAY)[3]/agg([d],DAY)[0],d) for d in past+['2026-12-19','2026-12-20','2026-12-21','2026-12-22'])
P(f"  昼の100人あたり購入の順位（低いほうから・{len(r)}日）: "+' '.join(f"{d[5:]} {x:.2f}（{i+1}番目）" for i,(x,d) in enumerate(r) if d>='2026-12-15'))
# 平日昼の週ごと
P('■ 平日昼（6〜14時台）と土日昼を週ごと')
W=collections.defaultdict(lambda:{'we':[0]*4,'wk':[0]*4,'wko':[0]*4})
for d in past+['2026-12-19','2026-12-20','2026-12-21','2026-12-22']:
    D=datetime.date.fromisoformat(d); m=(D-datetime.timedelta(D.weekday())).isoformat(); a=agg([d],DAY); k='we' if wd(d)>=5 else 'wk'
    for i in range(4): W[m][k][i]+=a[i]
for m,x in sorted(W.items()):
    f=lambda a: f"{a[0]:,}人 {100*a[3]/a[0]:.2f}" if a[0] else '-'
    P(f"  {m}: 平日昼 {f(x['wk'])}｜土日昼 {f(x['we'])}")
# 時間を選んだ分の割引: 9時間の連続窓すべてで土日/平日の差を見て、最大の窓がどれか＋曜日の並べ替え
random.seed(1); ds=we+wk
def best(E,K):
    m=0;w=None
    for s in range(0,24):
        hs=[(s+i)%24 for i in range(9)]; a,b=agg(E,hs),agg(K,hs); v=z((a[3],a[0]),(b[3],b[0]))
        if v>m: m=v;w=s
    return m,w
m,w=best(we,wk); cnt=0; T=300
for _ in range(T):
    q=ds[:]; random.shuffle(q)
    if best(q[:len(we)],q[len(we):])[0]>=m: cnt+=1
P(f"■ 9時間の窓を全部試したとき、土日と平日の差がいちばん大きいのは {w}時からの9時間（z {m:+.1f}）。土日と平日の札を {T}回混ぜて、これ以上の差が出たのは {cnt/T:.1%}")
# 昼のページごと・入口ごと
Q=json.load(open('shop_daytime_raw.json'))['data']; K=('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')
M=collections.defaultdict(lambda:[0]*4)
for r in Q['b']['tableData']['rows']:
    d=r['day']
    if d in HOL: continue
    g=('土日直' if d in ('2026-12-19','2026-12-20') else '月火直' if d>='2026-12-21' else '土日' if wd(d)>=5 else '平日'); m='広告' if r['utm_medium']=='paid' else '印なし' if not r['utm_medium'] else 'ほか'
    for i,c in enumerate(K): M[(g,m)][i]+=int(r[c])
P('■ 昼（6〜14時台）の入口ごと')
for m in ('広告','印なし'): P('  '+m+': '+'｜'.join(f"{g} {M[(g,m)][0]:,}人 カート{100*M[(g,m)][1]/M[(g,m)][0]:.2f} 購入{100*M[(g,m)][3]/M[(g,m)][0]:.2f}" for g in ('土日','平日','土日直','月火直')))
L=collections.defaultdict(lambda:[0]*4)
for r in Q['a']['tableData']['rows']:
    d=r['day']; g='土日直' if d in ('2026-12-19','2026-12-20') else '月火直' if d>='2026-12-21' else None
    if g:
        for i,c in enumerate(K): L[(g,r['landing_page_path'])][i]+=int(r[c])
P('■ 昼（6〜14時台）のページごと: 土日 12/19-20 ↔ 月火 12/21-22')
for k in sorted({k for g,k in L},key=lambda k:-(L[('土日直',k)][0]+L[('月火直',k)][0]))[:13]:
    a,b=L[('土日直',k)],L[('月火直',k)]; P(f"  {k[-44:]}: 土日 {a[0]}人 {a[1]}→{a[3]}件｜月火 {b[0]}人 {b[1]}→{b[3]}件")
# 買った人の動き
J=json.load(open('journey_1219_1222_raw.json'))['data']; JST=datetime.timedelta(hours=9)
P('■ 買った人の動き（注文ごと）')
for n in ('sat','sun','mon','tue'):
    ns=J[n]['nodes']; nr=[x for x in ns if x['customerJourneySummary'] and x['customerJourneySummary']['ready']]
    T0=lambda s: datetime.datetime.fromisoformat(s.replace('Z','+00:00'))+JST
    prev=0; mins=[]; rep=0; same=0; pw=0
    for x in nr:
        c=x['customerJourneySummary']; fv=c['firstVisit']; t=T0(x['createdAt'])
        if c['customerOrderIndex'] and c['customerOrderIndex']>=1:
            rep+=1; same+= c['daysToConversion']==1
        if fv:
            dt=(t-T0(fv['occurredAt'])).total_seconds()/60; mins.append(dt)
            if T0(fv['occurredAt']).date()<t.date():
                prev+=1; pw+= T0(fv['occurredAt']).weekday()<5
    P(f"  {n}: 注文 {len(ns)}・記録あり {len(nr)}・前の日までに初めて来ていた {prev}（うち平日 {pw}）・初めて来てから30分以内に買った {sum(m<=30 for m in mins)}/{len(mins)}・買うまでの真ん中 {st.median(mins):.0f}分・2回目以上（番号1以上） {rep}")
    P('     番号の内訳 '+str(collections.Counter(x['customerJourneySummary']['customerOrderIndex'] for x in nr)))
open('daytime_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
