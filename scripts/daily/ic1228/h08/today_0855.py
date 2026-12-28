# -*- coding: utf-8 -*-
"""12/28（月）0〜7時台（8時台は途中）を 12月の平日の同じ時間と比べる。偶然の範囲かも出す。"""
import csv,json,collections,math,datetime,re
R='/home/user/LOOana/'; D=R+'scripts/daily/ic1228/h08/'; out=[]; P=lambda s: out.append(s)
S=json.load(open(D+'shop_0855_raw.json'))['data']
H=collections.defaultdict(dict)
for r in csv.DictReader(open(R+'data/daily/daily_sessions_hour.csv')): H[r['date']][int(r['hour'])]=[int(r[k]) for k in ('visits','cart','checkout','buy')]
t='2026-12-28'
for r in S['h']['tableData']['rows']:
    k=[c for c in r if 'hour' in c][0]; H[t][int(r[k])]=[int(r[c]) for c in ('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')]
M=collections.defaultdict(dict)
for l in json.load(open(D+'meta_hour_1201_1228_raw.json'))['data']['data'].splitlines()[1:]:
    x=next(csv.reader([l.strip()])); M[x[0]][int(x[1][:2])]=[0.0 if v in ('','null') else float(v) for v in x[2:]]
HOL={'2026-11-03','2026-11-23'}
def wk(d): return datetime.date.fromisoformat(d).weekday()<5 and d not in HOL
def ag(d,a,b): 
    s=[sum(H[d].get(h,[0]*4)[i] for h in range(a,b)) for i in range(4)]; m=[sum(M[d].get(h,[0]*5)[i] for h in range(a,b)) for i in range(5)]; return s,m
le=lambda k,m: sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
DW=[d for d in sorted(H) if '2026-12-01'<=d<='2026-12-23' and wk(d) and d!='2026-12-14']
def line(nm,ds,a,b):
    s=[0]*4; m=[0]*5
    for d in ds:
        x,y=ag(d,a,b); s=[p+q for p,q in zip(s,x)]; m=[p+q for p,q in zip(m,y)]
    n=len(ds); P(f"{nm}｜来た人 {s[0]/n:.0f}｜カート {s[1]/s[0]:.1%}｜CVR {s[3]/s[0]:.2%}｜買った {s[3]/n:.1f}｜広告費 {m[0]/n:,.0f}｜CPM {1000*m[0]/m[1]:,.0f}｜押す {m[2]/m[1]:.2%}｜1人 {m[0]/m[2]:.0f}円｜Metaカート÷押した {m[3]/m[2]:.1%}"); return s,m,n
for a,b in ((0,9),(0,8)):
    P(f"■ {a}〜{b-1}時台"); s,m,n=line(f"12月の平日{len(DW)}日の平均",DW,a,b)
    for d in ('2026-12-21','2026-12-22','2026-12-23','2026-12-24','2026-12-25','2026-12-26','2026-12-27',t): line(d[5:],[d],a,b)
    x,y=ag(t,a,b); ec=x[0]*s[1]/s[0]; eb=x[0]*s[3]/s[0]
    P(f"今日: カート {x[1]} ↔ 見込み {ec:.1f}（この数以下 {le(x[1],ec):.1%}）・買った {x[3]} ↔ 見込み {eb:.1f}（{le(x[3],eb):.1%}）")
    rk=sorted((ag(d,a,b)[0][3]/max(1,ag(d,a,b)[0][0]),d) for d in H if d<t and d>='2026-11-02'); v=x[3]/x[0]; P(f"  11/02〜の{len(rk)}日の朝で CVR が今日以下の日: {sum(1 for q,_ in rk if q<=v)}日・下から3日 "+'・'.join(f"{d[5:]} {q:.2%}" for q,d in rk[:3]))
    low=[d for q,d in rk if q<0.018]; P(f"  朝の CVR が 1.8% 未満だった日の そのあと（{b}時〜）の CVR: "+'・'.join(f"{d[5:]} {ag(d,b,24)[0][3]/ag(d,b,24)[0][0]:.2%}" for d in sorted(low))+f"｜全部の日 {sum(ag(d,b,24)[0][3] for _,d in rk)/sum(ag(d,b,24)[0][0] for _,d in rk):.2%}")
P('■ 1日ぜんぶ（24時間）'); 
line('12月の平日の平均',DW,0,24)
for d in ('2026-12-24','2026-12-25','2026-12-26','2026-12-27'): line(d[5:],[d],0,24)
P('■ 2週間 広告から来た人の すぐ帰った割合（0〜8時台）はサマリーのとおり')
open(D+'today_0855.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
