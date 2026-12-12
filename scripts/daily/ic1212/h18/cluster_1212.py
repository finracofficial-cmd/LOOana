# -*- coding: utf-8 -*-
"""12/12 18:5x ユーザー「なんでよくなってる時は集中してるんだ？」。
入力: shop_hourly_1120_1212_h18_raw.json（来訪・注文の時間別・UTC 表記）・shop_today_hour_split_1855_raw.json（今日の時間×商品・時間×広告の印）。数字はここに書かない。"""
import json, datetime, collections, math, statistics as st, re, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open('shop_hourly_1120_1212_h18_raw.json'))['data']
X = json.load(open('shop_today_hour_split_1855_raw.json'))['data']
out = []
def pr(s=''): print(s); out.append(s)
def jst(h):
    t = datetime.datetime.strptime(h, '%Y-%m-%dT%H:%M:%SZ') + datetime.timedelta(hours=9); return t.date().isoformat(), t.hour
D = collections.defaultdict(collections.Counter)
for r in S['s']['tableData']['rows']:
    d, h = jst(r['hour']); D[(d, h)]['s'] += int(r['sessions']); D[(d, h)]['c'] += int(r['sessions_with_cart_additions'])
for r in S['o']['tableData']['rows']:
    d, h = jst(r['hour']); D[(d, h)]['o'] += int(r['orders'])
T = '2026-12-12'
days = [(datetime.date(2026, 12, 12) - datetime.timedelta(days=i)).isoformat() for i in range(1, 22)]
rate = sum(D[(d, h)]['o'] for d in days for h in range(24)) / sum(D[(d, h)]['s'] for d in days for h in range(24))
pge = lambda k, l: 1 - sum(math.exp(-l) * l ** x / math.factorial(x) for x in range(k))
res = {}
for d in days + [T]:
    for h in range(24):
        e = D[(d, h)]['s'] * rate
        if e > 0: res[(d, h)] = (D[(d, h)]['o'] - e) / math.sqrt(e)
pr(f'■ 21日（{days[-1][5:]}〜{days[0][5:]}）の1時間ごとの注文: 来訪×{100*rate:.2f}% を見込みとして')
z = [res[(d, h)] ** 2 for d in days for h in range(24) if (d, h) in res]
pr(f'  ばらつき（見込みとの差の2乗 ÷ 見込み の平均）{st.mean(z):.2f}（1.0 ＝ 偶然だけのばらつき）・{len(z)}時間')
def corr(pairs):
    a = [p[0] for p in pairs]; b = [p[1] for p in pairs]; ma, mb = st.mean(a), st.mean(b)
    return sum((x - ma) * (y - mb) for x, y in pairs) / len(pairs) / st.pstdev(a) / st.pstdev(b)
for lag in (1, 2, 3):
    pairs = [(res[(d, h)], res[(d, h + lag)]) for d in days for h in range(7, 24 - lag) if (d, h) in res and (d, h + lag) in res]
    pr(f'  良い時間のあと{lag}時間目も良いか: 相関 {corr(pairs):+.3f}（{len(pairs)}組）')
for th in (2, 3):
    per = [sum(1 for h in range(24) if res.get((d, h), -9) >= th) for d in days]
    pr(f'  見込みより {th}σ 以上多い時間: 21日で {sum(per)}回（1日 {st.mean(per):.2f}回）・1日に2回以上あった日 {sum(1 for x in per if x >= 2)}/21')
pr('')
pr('■ 今日（0〜18時台・18時台は途中）')
tot_o = tot_e = 0
for h in range(0, 19):
    e = D[(T, h)]['s'] * rate; o = D[(T, h)]['o']; tot_o += o; tot_e += e
    flag = f'  ← この数以上 {pge(o, e):.1%}' if o >= e + 2 * math.sqrt(e) else ''
    pr(f'  {h:2d}時台 来訪 {D[(T,h)]["s"]:3d}・カート {D[(T,h)]["c"]:2d}・注文 {o:2d}（見込み {e:.1f}）{flag}')
spk = [h for h in range(0, 19) if res.get((T, h), 0) >= 2]
so = sum(D[(T, h)]['o'] for h in spk); se = sum(D[(T, h)]['s'] * rate for h in spk)
pr(f'  合計 注文 {tot_o}（見込み {tot_e:.1f}）／多かった時間 {spk} だけで {so}件（見込み {se:.1f}）／それ以外 {tot_o-so}件（見込み {tot_e-se:.1f}）')
def jh(h): return jst(h)[1]
def short(t): return re.sub(r'【[^】]*】', '', t).replace('LOOTY', '').strip() if t else '(なし)'
for h in spk:
    P = collections.Counter(); U = collections.Counter()
    for r in X['p']['tableData']['rows']:
        if jh(r['hour']) == h and int(r['orders']) and r['product_title'] and 'VIP' not in r['product_title']: P[short(r['product_title'])] += int(r['orders'])
    for r in X['u']['tableData']['rows']:
        if jh(r['hour']) == h and int(r['orders']): U[(r['order_utm_content'] or '印なし')] += int(r['orders'])
    pr(f'  {h}時台の中身: 商品 {len(P)}種類 {dict(P)}')
    pr(f'           広告の印 {len(U)}種類 {dict(U)}')
open('cluster_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
