# -*- coding: utf-8 -*-
# 12/23 19時台 ユーザー「やっぱよるセールの追い込みで売れ行き弱いのかな」: 今日の時間帯ごとの CVR を、12月のほかの平日・いまのセール（12/17〜22）の同じ時間と並べる（19時台は 19:28 まで＝途中）
import csv, json, math, collections
H = {(r['date'], int(r['hour'])): [int(r[k]) for k in ('visits', 'cart', 'checkout', 'buy')] for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_sessions_hour.csv'))}
D = json.load(open('shop_1928_raw.json'))['data']
T = {int(r['hour_of_day']): [int(r[k]) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')] for r in D['h']['tableData']['rows']}
O = {int(r['hour_of_day']): int(r['orders']) for r in D['o']['tableData']['rows']}
import datetime as dt
hol = {'2026-11-03', '2026-11-23'}
wd = [d for d in sorted({k[0] for k in H}) if '2026-12-01' <= d <= '2026-12-22' and dt.date.fromisoformat(d).weekday() < 5 and d != '2026-12-14']
al = [d for d in sorted({k[0] for k in H}) if d >= '2026-11-02' and d != '2026-12-14']
le = lambda k, m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(k+1))
out = []; P = out.append
def S(ds, hs): return [sum(H.get((d, h), [0]*4)[i] for d in ds for h in hs) for i in range(4)]
P(f'今日 0時〜19:28（途中）: 来訪 {sum(v[0] for v in T.values()):,}・カート {sum(v[1] for v in T.values())}・買った来訪 {sum(v[3] for v in T.values())}・注文 {sum(O.values())}')
for n, hs in (('0〜11時台', range(12)), ('12〜15時台', range(12, 16)), ('16〜18時台', range(16, 19)), ('16〜19時台（途中）', range(16, 20)), ('12〜18時台', range(12, 19))):
    t = [sum(T.get(h, [0]*4)[i] for h in hs) for i in range(4)]; b = S(wd, hs); a = S(al, hs); m = t[0]*b[3]/b[0]; mc = t[0]*b[1]/b[0]
    P(f'  {n}: 来訪 {t[0]}（平日の平均 {b[0]/len(wd):.0f}）｜カート {t[1]/t[0]:.1%}（{t[1]}・平日 {b[1]/b[0]:.1%}・見込み {mc:.1f}・この数以下 {le(t[1], mc):.0%}）｜CVR {t[3]/t[0]:.2%}（{t[3]}件・平日 {b[3]/b[0]:.2%}・見込み {m:.1f}・この数以下 {le(t[3], m):.0%}）')
P('夜 20〜23時台（1晩ずつ・来訪｜買った｜CVR）: ' + '・'.join(f"{d[5:]} {S([d], range(20,24))[0]}｜{S([d], range(20,24))[3]}｜{S([d], range(20,24))[3]/S([d], range(20,24))[0]:.1%}" for d in al if d >= '2026-12-10'))
b = S([d for d in al if d <= '2026-12-16'], range(20, 24)); s = S([d for d in al if d >= '2026-12-17'], range(20, 24))
P(f'  ふだん（11/02〜12/16）{b[3]/b[0]:.2%}・いまのセール 12/17〜22 {s[3]/s[0]:.2%}（{s[0]}人で{s[3]}件）')
v = S(['2026-12-21', '2026-12-22'], range(20, 24))[0]/2
P(f'  今夜の見込み（来訪を 12/21〜22 の平均 {v:.0f}人と置く）: ふだんの割合なら {v*b[3]/b[0]:.1f}件・この6日の割合なら {v*s[3]/s[0]:.1f}件')
M = json.load(open('meta_1928_raw.json'))['data']['data'].splitlines()[1:]
c = collections.defaultdict(lambda: [0, 0, 0])
for l in M:
    x = l.strip().split(','); h = int(x[1].strip('"')[:2]); c[h] = [float(q) for q in x[2:5]]
for n, hs in (('0〜11', range(12)), ('12〜15', range(12, 16)), ('16〜18', range(16, 19))):
    q = [sum(c[h][i] for h in hs) for i in range(3)]; P(f'  Meta {n}時台: 広告費 {q[0]:,.0f}・CPM {q[0]/q[1]*1000:,.0f}・CTR {q[2]/q[1]:.2%}・1人 {q[0]/q[2]:.0f}円')
P(f'  広告費 合計 {sum(x[0] for x in c.values()):,.0f}')
open('eve_1223.txt', 'w', encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
