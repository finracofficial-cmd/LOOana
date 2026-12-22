# -*- coding: utf-8 -*-
"""「11〜14時台にほとんど買われなかった」は、人数の少なさだけでも起きるのか。
12/01〜12/21（12/14 を除く20日）の時間ごとの来訪はそのまま、カートと注文だけを ふだんの割合で引き直して 3,000回まわす（買う割合は毎日ずっと同じ、と置いた場合）。出力 chance_1222.txt"""
import json, math, random, statistics as st
random.seed(1222)
D = '/home/user/LOOana/scripts/daily/ic1222/'
d = json.load(open(D + 'h14/shop_dayhour_1201_1222_raw.json')); d = d.get('data', d)
I = lambda x: int(float(x or 0)); hh = {}
for r in d['dh']['tableData']['rows']: hh[(r['day'], I(r['hour_of_day']))] = [I(r[k]) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_completed_checkout')]
days = sorted({k[0] for k in hh if k[0] not in ('2026-12-14', '2026-12-22')}); assert len(days) == 20
hr = {h: [sum(hh.get((x, h), [0] * 3)[j] for x in days) for j in range(3)] for h in range(24)}
LE = {}
def le(k, m):
    key = (k, round(m, 1))
    if key not in LE: LE[key] = sum(math.exp(-key[1]) * key[1] ** i / math.factorial(i) for i in range(k + 1))
    return LE[key]
def binom(n, p):
    return sum(random.random() < p for _ in range(n))
E = {x: [[hh.get((x, h), [0] * 3)[0] * hr[h][j] / hr[h][0] for h in range(24)] for j in (1, 2)] for x in days}
def scan(C, O, lim_c, lim_o):
    """1日の中に、カート p≤lim_c または 注文 p≤lim_o の4時間があるか"""
    n = 0
    for x in days:
        for a in range(21):
            ec = sum(E[x][0][a:a + 4])
            if ec < 8: continue
            if le(sum(C[x][a:a + 4]), ec) <= lim_c or le(sum(O[x][a:a + 4]), sum(E[x][1][a:a + 4])) <= lim_o: n += 1; break
    return n
C0 = {x: [hh.get((x, h), [0] * 3)[1] for h in range(24)] for x in days}; O0 = {x: [hh.get((x, h), [0] * 3)[2] for h in range(24)] for x in days}
real = scan(C0, O0, .02, .02); deep = scan(C0, O0, .0025, 0)
K = 600; s1 = []; s2 = []
for _ in range(K):
    C, O = {}, {}
    for x in days:
        C[x] = []; O[x] = []
        for h in range(24):
            n = hh.get((x, h), [0] * 3)[0]; pc = hr[h][1] / hr[h][0]; q = hr[h][2] / hr[h][1]
            c = binom(n, pc); C[x].append(c); O[x].append(binom(c, min(q, 1)))
    s1.append(scan(C, O, .02, .02)); s2.append(scan(C, O, .0025, 0))
out = [f'■ 20日のうち、カートか注文が「この数以下 2%」の4時間があった日: 実際 {real} 日｜割合がずっと同じでも（人数の少なさだけで） 平均 {st.mean(s1):.1f} 日（95% の幅 {sorted(s1)[int(K*.025)]}〜{sorted(s1)[int(K*.975)]} 日）・実際の日数以上になる回 {sum(x >= real for x in s1)/K:.0%}',
       f'■ 今日と同じ深さ（カート 0.25% 以下）の4時間があった日: 実際 {deep} 日｜人数の少なさだけで 平均 {st.mean(s2):.2f} 日／20日 ＝ 約 {20/st.mean(s2) if st.mean(s2) else 0:.0f} 日に1回']
open(D + 'why15/chance_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
