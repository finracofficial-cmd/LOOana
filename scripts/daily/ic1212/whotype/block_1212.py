# -*- coding: utf-8 -*-
"""12/12 20時 ユーザー「なんでそう言う客が中心になったのかを聞いてんだよ分析しろよ」。
時間のかたまりごと（0〜8・9〜11・12〜17・18〜21・22〜23時台）に、Meta の届き方（見せる値段・押す割合・1人呼ぶ値段・
クリックあたりカート〔Meta〕・クリックあたり来訪）と、Shopify の来た人の動き（カート・購入）を並べ、
「買わない人が多かったかたまり」で広告の側の何が違ったかを見る。基準＝同じかたまりの他の日の中央値。
入力: ../h18/meta_hourly_1120_1212_h18_raw.json・../h18/shop_hourly_1120_1212_h18_raw.json"""
import json, datetime, collections, math, statistics as st
m = json.load(open('../h18/meta_hourly_1120_1212_h18_raw.json'))['data'].splitlines()[1:]
s = json.load(open('../h18/shop_hourly_1120_1212_h18_raw.json'))['data']
f = lambda x: 0.0 if x in ('null', '') else float(x)
M = {}
for line in m:
    p = [x.strip().strip('"') for x in line.strip().split(',')]
    M[(p[0], int(p[1][:2]))] = [f(p[2]), f(p[3]), f(p[4]), f(p[5])]  # cost, imp, clk, atc
S = {}
for r in s['s']['tableData']['rows']:
    t = datetime.datetime.fromisoformat(r['hour'].replace('Z', '+00:00')) + datetime.timedelta(hours=9)
    S[(t.date().isoformat(), t.hour)] = [int(r[k] or 0) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')]
O = {}
for r in s['o']['tableData']['rows']:
    t = datetime.datetime.fromisoformat(r['hour'].replace('Z', '+00:00')) + datetime.timedelta(hours=9)
    O[(t.date().isoformat(), t.hour)] = int(r['orders'] or 0)
LAST = max(k for k in M if M[k][2] > 0)
blocks = [(0, 8, '0〜8'), (9, 11, '9〜11'), (12, 17, '12〜17'), (18, 21, '18〜21'), (22, 23, '22〜23')]
days = sorted({k[0] for k in M})
R = {}
for d in days:
    for a, b, n in blocks:
        hs = [(d, h) for h in range(a, b + 1)]
        if any(k > (LAST[0], LAST[1] - 1) for k in hs):  # 途中の時間を含むかたまりは除く
            continue
        mm = [sum(M.get(k, [0] * 4)[i] for k in hs) for i in range(4)]
        ss = [sum(S.get(k, [0] * 4)[i] for k in hs) for i in range(4)]
        if mm[2] == 0 or ss[0] == 0: continue
        R[(d, n)] = dict(cost=mm[0], imp=mm[1], clk=mm[2], atc=mm[3], ses=ss[0], cart=ss[1], chk=ss[2], buy=ss[3],
                         cpm=mm[0] / mm[1] * 1000, ctr=mm[2] / mm[1], cpc=mm[0] / mm[2], matc=mm[3] / mm[2],
                         spc=ss[0] / mm[2], crt=ss[1] / ss[0], br=ss[3] / ss[0], cpb=mm[0] / max(ss[3], 0.5))
# 同じかたまりの他の日の中央値（±7日）との比
keys = ['cpm', 'ctr', 'cpc', 'matc', 'spc', 'crt', 'br']
def rel(d, n, k):
    dd = datetime.date.fromisoformat(d)
    ref = [R[(x, n)][k] for x in days if (x, n) in R and x != d and abs((datetime.date.fromisoformat(x) - dd).days) <= 7]
    return R[(d, n)][k] / st.median(ref) if len(ref) >= 5 else None
REL = {key: {k: rel(*key, k) for k in keys} for key in R}
out = []
def pr(x=''): out.append(x)
# 全かたまりで、来た人のカート率（Shopify）の上下と、広告の側の上下の相関
def corr(a, b):
    xs = [(math.log(REL[k][a]), math.log(REL[k][b])) for k in REL if REL[k][a] and REL[k][b]]
    mx = st.mean(x for x, _ in xs); my = st.mean(y for _, y in xs)
    cov = sum((x - mx) * (y - my) for x, y in xs); vx = sum((x - mx) ** 2 for x, _ in xs); vy = sum((y - my) ** 2 for _, y in xs)
    return cov / math.sqrt(vx * vy), cov / vx, len(xs)
pr('■ 11/20〜12/12 の時間のかたまり（0〜8・9〜11・12〜17・18〜21・22〜23時台）ごとに、同じかたまりの前後7日の真ん中との比をとった')
pr('  「来た人がカートに入れる割合（Shopify）」と、ほかの数字の相関（かたまりの数）')
for k, nm in [('cpm', '1,000回見せる値段'), ('ctr', '押す割合'), ('cpc', '1人呼ぶ値段'), ('spc', 'クリックあたりの来訪'), ('matc', 'クリックあたりカート（Meta）')]:
    c, sl, n = corr('crt', k); pr(f'    {nm:<16} 相関 {c:+.2f}（{n}）')
# 悪いかたまり（カート率 ×0.75 以下）とそれ以外で、広告の側の比の中央値
bad = [k for k in REL if REL[k]['crt'] and REL[k]['crt'] <= 0.75]
good = [k for k in REL if REL[k]['crt'] and REL[k]['crt'] >= 1.25]
mid = [k for k in REL if REL[k]['crt'] and 0.75 < REL[k]['crt'] < 1.25]
pr()
pr('■ カートに入れる割合が ×0.75 以下だったかたまり ↔ ふつう ↔ ×1.25 以上（広告の側の比の真ん中）')
for k, nm in [('cpm', '見せる値段'), ('ctr', '押す割合'), ('cpc', '1人呼ぶ値段'), ('spc', 'クリックあたりの来訪'), ('matc', 'カート÷クリック（Meta）')]:
    g = lambda L: st.median([REL[x][k] for x in L if REL[x][k]])
    pr(f'  {nm:<14} 悪い ×{g(bad):.2f}（{len(bad)}）・ふつう ×{g(mid):.2f}（{len(mid)}）・良い ×{g(good):.2f}（{len(good)}）')
pr()
pr('■ 12/09〜12/12 のかたまりごと（同じかたまりの前後7日の真ん中との比）')
pr('  かたまり        来訪  カート率   見せる値段 押す割合 1人呼ぶ値段 クリックあたり来訪 カート÷クリック(Meta)')
for d in ['2026-12-08', '2026-12-09', '2026-12-10', '2026-12-11', '2026-12-12']:
    for a, b, n in blocks:
        if (d, n) not in R: continue
        r = REL[(d, n)]; x = R[(d, n)]
        if r['crt'] is None: continue
        flag = ' ←悪い' if r['crt'] <= 0.75 else (' ←良い' if r['crt'] >= 1.25 else '')
        pr(f'  {d[5:]} {n:>6}時台 {x["ses"]:>5}  {x["crt"]:.1%}(×{r["crt"]:.2f})  ×{r["cpm"]:.2f}     ×{r["ctr"]:.2f}   ×{r["cpc"]:.2f}      ×{r["spc"]:.2f}            ×{r["matc"]:.2f}{flag}')
open('block_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
