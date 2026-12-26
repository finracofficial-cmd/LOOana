# -*- coding: utf-8 -*-
"""12/26 22時 ユーザー「広告単位でブレがあるのはわかるが全体的に少ないってのが違和感」
今日の全体の少なさ（カート率・CVR・0〜21時台・途中）が、11/02〜12/25 の全部の日の中でどの位置か。日ごとのばらつきは人数の少なさだけの何倍か。"""
import csv, collections, math, random
D = collections.defaultdict(lambda: [0, 0, 0])
for r in csv.DictReader(open('data/daily/daily_sessions_hour.csv', encoding='utf-8')):
    if int(r['hour']) <= 21 and r['date'] != '2026-12-14':
        for i, k in enumerate(('visits', 'cart', 'buy')): D[r['date']][i] += int(r[k])
# 12/25・12/26 は 12/26 22:02 の取得から転記（0〜21時台）: 来た人・カート・買った（時間ごと）
Y = dict(n=[45,27,20,18,25,27,53,58,62,82,76,71,92,52,48,48,44,112,46,68,69,82], c=[3,2,2,1,3,0,5,4,3,8,4,2,6,5,2,5,2,2,3,4,7,6], b=[3,2,0,1,3,0,3,3,2,7,2,2,1,1,1,2,1,2,3,3,5,5])
T = dict(n=[38,39,26,19,17,39,70,82,105,127,101,114,85,93,89,87,74,72,72,78,74,73], c=[2,0,1,2,2,2,6,1,6,5,6,2,2,2,2,3,2,7,4,2,5,1], b=[1,0,0,1,2,0,5,0,3,3,2,2,2,2,2,0,1,3,2,1,1,0])
D['2026-12-25'] = [sum(Y[k]) for k in 'ncb']; D['2026-12-26'] = [sum(T[k]) for k in 'ncb']
o = []; H = {d: v for d, v in D.items() if d < '2026-12-26'}
for nm, i in (('カートに入れた割合', 1), ('買った割合', 2)):
    p = sum(v[i] for v in H.values()) / sum(v[0] for v in H.values())
    z = {d: (v[i] - v[0]*p) / math.sqrt(v[0]*p*(1-p)) for d, v in D.items()}
    t = D['2026-12-26']; y = D['2026-12-25']; m = t[0]*p
    le = sum(math.exp(-m + k*math.log(m) - math.lgamma(k+1)) for k in range(t[i]+1))
    zz = sorted((x, d) for d, x in z.items()); rk = [d for _, d in zz].index('2026-12-26') + 1
    sd = math.sqrt(sum(x*x for d, x in z.items() if d in H) / len(H))
    o.append(f"{nm}: ふだん {p:.2%}（{len(H)}日）｜昨日 {y[i]}/{y[0]}＝{y[i]/y[0]:.2%}（{z['2026-12-25']:+.1f}σ）｜今日 {t[i]}/{t[0]}＝{t[i]/t[0]:.2%}（{z['2026-12-26']:+.1f}σ・見込み {m:.1f}・この数以下 {le:.1%}）・{len(D)}日で下から{rk}番目・日ごとのばらつきは人数だけの {sd:.2f}倍")
    o.append('   下から6日: ' + '・'.join(f"{d[5:]} {D[d][i]/D[d][0]:.2%}" for _, d in zz[:6]))
    low = [d for x, d in zz if x <= -1.5 and d < '2026-12-26']
    import datetime
    nx = [str(datetime.date.fromisoformat(d) + datetime.timedelta(1)) for d in low]
    G = [D[d] for d in nx if d in H]
    if G: o.append(f"   −1.5σ以下だった {len(low)}日の翌日（{len(G)}日）: {sum(g[i] for g in G)/sum(g[0] for g in G):.2%}")
ds = sorted(H); df = [abs((D[b][2]/D[b][0]) - (D[a][2]/D[a][0])) for a, b in zip(ds, ds[1:]) if (datetime.date.fromisoformat(b)-datetime.date.fromisoformat(a)).days == 1]
g = abs(D['2026-12-26'][2]/D['2026-12-26'][0] - D['2026-12-25'][2]/D['2026-12-25'][0])
o.append(f"前の日との差（CVR）: 今日 {g*100:.2f}ポイント・これ以上動いた日 {sum(x >= g for x in df)}/{len(df)}回")
# 時間のかたまり
for a, b in ((0,5),(6,11),(12,16),(17,21)):
    f = lambda X, k: sum(X[k][a:b+1]); h = [0,0]
    for r in csv.DictReader(open('data/daily/daily_sessions_hour.csv', encoding='utf-8')):
        if a <= int(r['hour']) <= b: h[0] += int(r['visits']); h[1] += int(r['cart'])
    o.append(f"{a}〜{b}時台: カート 今日 {f(T,'c')}/{f(T,'n')}＝{f(T,'c')/f(T,'n'):.1%}｜ふだん {h[1]/h[0]:.1%}・買った {f(T,'b')}")
open('scripts/daily/ic1226/allday/allday_2202.txt', 'w', encoding='utf-8').write('\n'.join(o) + '\n'); print('\n'.join(o))
