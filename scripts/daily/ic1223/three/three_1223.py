# -*- coding: utf-8 -*-
"""12/23 09:3x ユーザー「なにがどうしてこんなわるくなったこの3日で」
12/21・12/22（終日・保存済み）と 12/23（9時台途中まで）を、先週末 12/19〜20・その前の平日・11月の平日と比べ、
利益の差を 人数・1人の広告費・買う割合・1注文の粗利 に分ける。商品ごとの差も出す。"""
import io, contextlib, json, math, collections, re, csv, datetime
R='/home/user/LOOana/'
src=open(R+'scripts/daily/o1222/why_1223.py',encoding='utf-8').read()
G={'__file__':R+'scripts/daily/o1222/why_1223.py','__name__':'x'}
import os; cwd=os.getcwd(); os.chdir(R+'scripts/daily/o1222')
src_=src[:src.index("open(B + 'o1222/why_1223.txt'")]
with contextlib.redirect_stdout(io.StringIO()): exec(src_,G)
os.chdir(cwd)
agg=G['agg']
out=[]
def P(s=''): out.append(s); print(s)
le=lambda k,mu: sum(math.exp(-mu)*mu**i/math.factorial(i) for i in range(k+1))
def d(m,x): return f'2026-{m:02d}-{x:02d}'
SET={'先週末 12/19〜20':[d(12,19),d(12,20)],'先週の平日 12/15〜18':[d(12,x) for x in (15,16,17,18)],'12/07〜18 の平日':[d(12,x) for x in (7,8,9,10,11,15,16,17,18)],'11/09〜20 の平日':[d(11,x) for x in (9,10,11,12,13,16,17,18,19,20)],'10/05〜30 の平日':[d(10,x) for x in (5,6,7,8,9,13,14,15,16,19,20,21,22,23,26,27,28,29,30)]}
C=[d(12,21),d(12,22)]
f=lambda q: q['ses']*q['cvr']*q['gpo']-q['ses']*q['cost']
def split(A,B):
    import itertools
    ks=['ses','cost','cvr','gpo']; r=dict.fromkeys(ks,0.0); n=0
    for p in itertools.permutations(ks):
        q={k:A[k] for k in ks}; v=f(q); n+=1
        for k in p:
            q[k]=B[k]; w=f(q); r[k]+=w-v; v=w
    return {k:v/n for k,v in r.items()}
b=agg(C); P(f"■ 12/21〜22 の2日: 利益/日 {b['prof']:,.0f}・倍率 {b['mer']:.2f}・広告費/日 {b['ad']:,.0f}・{b['ses']:,.0f}人・1人 {b['cost']:.0f}円・買う {b['cvr']:.2%}・注文 {b['ord']:.1f}・1注文の粗利 {b['gpo']:,.0f}")
for nm,ds in SET.items():
    a=agg(ds); s=split(a,b)
    P(f"  {nm}: 利益/日 {a['prof']:,.0f}・倍率 {a['mer']:.2f}・広告費 {a['ad']:,.0f}・{a['ses']:,.0f}人・1人 {a['cost']:.0f}円・買う {a['cvr']:.2%}・注文 {a['ord']:.1f}・1注文の粗利 {a['gpo']:,.0f} → 差 {b['prof']-a['prof']:+,.0f}＝人数 {s['ses']:+,.0f}・1人の広告費 {s['cost']:+,.0f}・買う割合 {s['cvr']:+,.0f}・1注文の粗利 {s['gpo']:+,.0f}")
S=json.load(open('shop_h09_raw.json'))['data']
for k in S: assert not S[k]['parseErrors']
n,o,ca,net=[collections.Counter() for _ in range(4)]
for r in S['sh']['tableData']['rows']:
    if int(r['hour_of_day'])<=8: n[r['day']]+=int(r['sessions']); ca[r['day']]+=int(r['sessions_with_cart_additions'])
for r in S['oh']['tableData']['rows']:
    if int(r['hour_of_day'])<=8: o[r['day']]+=int(r['orders']); net[r['day']]+=float(r['gross_sales'])+float(r['discounts'])
wd=[x for x in sorted(n) if x<'2026-12-21' and x!='2026-12-14' and datetime.date.fromisoformat(x).weekday()<5]
P(); P('■ 朝 0〜8時台どうし（平日 12/01〜18）')
bs=sum(o[x] for x in wd)/sum(n[x] for x in wd); bc=sum(ca[x] for x in wd)/sum(n[x] for x in wd)
P(f"  平日 {len(wd)}日の平均: 来訪 {sum(n[x] for x in wd)/len(wd):.0f}・注文 {sum(o[x] for x in wd)/len(wd):.1f}・買う {bs:.2%}・カート {bc:.2%}")
for x in ('2026-12-21','2026-12-22','2026-12-23'):
    P(f"  {x[5:]}: 来訪 {n[x]}・カート {ca[x]}（見込み {n[x]*bc:.1f}・この数以下 {le(ca[x],n[x]*bc):.0%}）・注文 {o[x]}（見込み {n[x]*bs:.1f}・この数以下 {le(o[x],n[x]*bs):.0%}）")
m=collections.defaultdict(lambda:[0,0,0]); tot=[0,0,0]; h9=[0,0,0]
for l in json.load(open('meta_h09_raw.json'))['data']['data'].splitlines()[1:]:
    q=next(csv.reader([l.strip()])); v=[0 if z=='null' else float(z) for z in q[3:6]]
    for i in range(3):
        tot[i]+=v[i]; m[re.sub(r'\s*v\d+$','',q[2],flags=re.I)][i]+=v[i]
        if int(q[1][:2])<=8: h9[i]+=v[i]
P(f"  12/23 Meta 0〜8時台: 広告費 {h9[0]:,.0f}・見せる値段 {h9[0]/h9[1]*1000:,.0f}・押す {h9[2]/h9[1]:.2%}・1人 {h9[0]/h9[2]:.0f}円（9時台途中まで 広告費 {tot[0]:,.0f}）")
# 3日の注文
B=.0281; v=[1651,1415,sum(int(r['sessions']) for r in S['sh']['tableData']['rows'] if r['day']=='2026-12-23')]; oo=[48,35,sum(int(r['orders']) for r in S['oh']['tableData']['rows'] if r['day']=='2026-12-23')]
P(f"  3日（12/23 は 9:28 まで）: 来訪 {sum(v)}・ふだんの平日 2.81% なら {sum(v)*B:.1f}件 → 実際 {sum(oo)}（この数以下 {le(sum(oo),sum(v)*B):.0%}）")
P('  OS（3日）: '+' / '.join(f"{r['day'][5:]} {r['session_device_os']} {r['sessions']}人・カート {r['sessions_with_cart_additions']}・購入 {r['sessions_that_completed_checkout']}" for r in S['os']['tableData']['rows']))
i=[r for r in S['os']['tableData']['rows'] if r['session_device_os']=='iOS']; a_=[r for r in S['os']['tableData']['rows'] if r['session_device_os']=='Android']
for lab,z,base in (('iPhone',i,.0306),('Android',a_,.0254)):
    s=sum(int(r['sessions']) for r in z); k=sum(int(r['sessions_that_completed_checkout']) for r in z); P(f"  {lab} 3日: {s}人・購入 {k}（ふだんの平日 {base:.2%} なら {s*base:.1f}・この数以下 {le(k,s*base):.1%}）")
# 商品ごと
P(); P('■ 商品ごと 利益/日: 先週の平日 12/15〜18・先週末 → 12/21〜22')
def day(x):
    fn=f"{R}scripts/daily/o12{x}/prod_profit_12{x}.txt"; z={}
    for l in open(fn,encoding='utf-8').read().split('\n\n')[0].splitlines()[1:]:
        q=l.strip().split('｜'); num=lambda t: 0.0 if t in ('—','') else float(t.replace(',','').replace('+',''))
        if q[0]=='合計': continue
        z[q[0]]=(num(q[1]) if q[1]!='—' else 0,num(q[2]),num(q[3]),num(q[4]))
    return z
def mean(xs):
    z=collections.defaultdict(lambda:[0,0,0,0])
    for x in xs:
        for k,v in day(x).items():
            for i_ in range(4): z[k][i_]+=v[i_]/len(xs)
    return z
W=mean((16,17,18)); E=mean((19,20)); N=mean((21,22)); pf=lambda t: t[1]-t[2]-t[3]
def lab(t): return f"{pf(t):+,.0f}（{t[0]:.1f}個・広告費 {t[3]:,.0f}{'・'+format((t[1]-t[2])/t[3],'.2f') if t[3]>500 else ''}）"
Z=[0,0,0,0]
P(f"  合計: 平日 12/16〜18 {sum(pf(t) for t in W.values()):+,.0f}・先週末 {sum(pf(t) for t in E.values()):+,.0f}・12/21〜22 {sum(pf(t) for t in N.values()):+,.0f}")
for k in sorted(set(W)|set(E)|set(N),key=lambda k: pf(N.get(k,Z))-pf(E.get(k,Z))):
    P(f"  {k}: 平日 {lab(W.get(k,Z))}｜先週末 {lab(E.get(k,Z))}｜12/21〜22 {lab(N.get(k,Z))}｜先週末との差 {pf(N.get(k,Z))-pf(E.get(k,Z)):+,.0f}｜平日との差 {pf(N.get(k,Z))-pf(W.get(k,Z)):+,.0f}")
P(); P('■ 1日ごと: 利益・倍率・広告費・来訪・1人の広告費・買う・注文')
for x in ('2026-12-15','2026-12-16','2026-12-17','2026-12-18','2026-12-19','2026-12-20','2026-12-21','2026-12-22'):
    a=agg([x]); P(f"  {x[5:]}: {a['prof']:,.0f}・{a['mer']:.2f}・{a['ad']:,.0f}・{a['ses']:,.0f}・{a['cost']:.0f}円・{a['cvr']:.2%}・{a['ord']:.0f}")
open('three_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
