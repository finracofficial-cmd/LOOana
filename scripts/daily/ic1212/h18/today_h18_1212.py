# -*- coding: utf-8 -*-
"""12/12 18:4x ユーザー「急に悪くなったね、時間帯になんでパフォはこんなにぶれるんだ？？」。日中の数字＝予算の提案はしない。
入力（18:4x の取得そのまま）: shop_hourly_1120_1212_h18_raw.json（s＝来訪の時間別・o＝売上の時間別〔時刻は UTC 表記〕）
・meta_hourly_1120_1212_h18_raw.json（アカウントの時間別・カートつき・18時台は途中）。数字はこのスクリプトに書かない。"""
import json, datetime, collections, math, statistics as st, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open('shop_hourly_1120_1212_h18_raw.json'))['data']
M = json.load(open('meta_hourly_1120_1212_h18_raw.json'))['data']
for k in S: assert not S[k]['parseErrors'], k
H1 = 17; T = '2026-12-12'; Y = '2026-12-11'
out = []
def pr(s=''): print(s); out.append(s)
def jst(h):
    t = datetime.datetime.strptime(h, '%Y-%m-%dT%H:%M:%SZ') + datetime.timedelta(hours=9); return t.date().isoformat(), t.hour
D = collections.defaultdict(collections.Counter)
for r in S['s']['tableData']['rows']:
    d, h = jst(r['hour'])
    for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout'): D[(d, h)][k] += int(r[k])
for r in S['o']['tableData']['rows']:
    d, h = jst(r['hour']); D[(d, h)]['orders'] += int(r['orders']); D[(d, h)]['net'] += int(float(r['gross_sales'])) + int(float(r['discounts']))
for l in M.splitlines()[1:]:
    p = l.strip().split(','); d = p[0]; h = int(p[1].strip('"')[:2])
    D[(d, h)]['cost'] += float(p[2]); D[(d, h)]['imp'] += float(p[3]); D[(d, h)]['clk'] += float(p[4]) if p[4] != 'null' else 0.0; D[(d, h)]['atc'] += float(p[5]) if p[5] != 'null' else 0.0
def win(d, h0, h1):
    c = collections.Counter()
    for h in range(h0, h1 + 1): c.update(D[(d, h)])
    return c
days = [(datetime.date(2026, 12, 12) - datetime.timedelta(days=i)).isoformat() for i in range(1, 22)]   # 11/21〜12/11
ple = lambda k, l: min(1.0, sum(math.exp(-l + x * math.log(l) - math.lgamma(x + 1)) for x in range(int(k) + 1)))
ROWS = [('注文', lambda c: c['orders'], '{:.0f}'), ('来訪', lambda c: c['sessions'], '{:.0f}'), ('広告費', lambda c: c['cost'], '{:,.0f}'),
        ('売上÷広告費', lambda c: c['net'] / c['cost'] if c['cost'] else 0, '{:.2f}'),
        ('1人呼ぶ値段', lambda c: c['cost'] / c['clk'] if c['clk'] else 0, '{:.0f}'),
        ('カートに入れる%', lambda c: 100 * c['sessions_with_cart_additions'] / c['sessions'] if c['sessions'] else 0, '{:.2f}'),
        ('決済画面→完了%', lambda c: 100 * c['sessions_that_completed_checkout'] / c['sessions_that_reached_checkout'] if c['sessions_that_reached_checkout'] else 0, '{:.1f}'),
        ('来訪あたり購入%', lambda c: 100 * c['orders'] / c['sessions'] if c['sessions'] else 0, '{:.2f}')]
def block(h0, h1, label):
    t = win(T, h0, h1); y = win(Y, h0, h1); P = [win(d, h0, h1) for d in days]
    pr(f'■ {label}（{h0}〜{h1}時台・過去21日 {days[-1][5:]}〜{days[0][5:]} の同じ時刻）: 今日｜昨日｜21日の最小〜最大（中央値・今日より低い日）')
    for name, f, fmt in ROWS:
        v = [f(p) for p in P]
        pr(f'  {name}: ' + fmt.format(f(t)) + '｜' + fmt.format(f(y)) + '｜' + fmt.format(min(v)) + '〜' + fmt.format(max(v)) + '（' + fmt.format(st.median(v)) + f'・{sum(1 for x in v if x < f(t))}/21）')
    r = st.median([p['orders'] / p['cost'] for p in P]); e = r * t['cost']; k = t['orders']
    pr(f'  注文の見込み: 広告費から {e:.1f}件 → {k}件以下 {ple(k, e):.0%}・{k}件以上 {1 - ple(k - 1, e):.0%}｜来訪×3% ＝ {0.03 * t["sessions"]:.1f}件 → {k}件以下 {ple(k, 0.03 * t["sessions"]):.0%}')
    return t, P
block(0, H1, '今日 0〜17時台')
pr('')
block(0, 13, '内訳: 0〜13時台')
pr('')
block(14, H1, '内訳: 14〜17時台')
pr('')
pr('■ 時間ごと（今日｜21日の平均）: 来訪・カート・注文・広告費')
for h in range(0, H1 + 1):
    c = D[(T, h)]; av = {k: st.mean(D[(d, h)][k] for d in days) for k in ('sessions', 'sessions_with_cart_additions', 'orders', 'cost')}
    pr(f"  {h:2d}時台 来訪 {c['sessions']:3d}｜{av['sessions']:5.1f}・カート {c['sessions_with_cart_additions']:2d}｜{av['sessions_with_cart_additions']:4.1f}・注文 {c['orders']:2d}｜{av['orders']:4.1f}・広告費 {c['cost']:,.0f}｜{av['cost']:,.0f}")
# ---- なぜ時間帯でぶれるか（21日 11/21〜12/11） ----
pr('')
pr('■ 時間帯ごとのぶれ（21日）: 注文の平均・日ごとの標準偏差 ↔ 数の少なさだけで出る幅（√平均）・売上÷広告費の最小〜最大（中央値）')
BL = [(0, 8), (9, 13), (14, 17), (18, 23), (0, 23)]
for h0, h1 in BL:
    P = [win(d, h0, h1) for d in days]; o = [p['orders'] for p in P]; m = st.mean(o); sd = st.pstdev(o)
    r = [p['net'] / p['cost'] for p in P]
    pr(f'  {h0:2d}〜{h1:2d}時台: 注文 平均 {m:.1f}・標準偏差 {sd:.1f} ↔ √平均 {math.sqrt(m):.1f}（比 {sd / math.sqrt(m):.2f}・±{100 * math.sqrt(m) / m:.0f}%）｜売上÷広告費 {min(r):.2f}〜{max(r):.2f}（{st.median(r):.2f}）')
def corr(a, b):
    ma, mb = st.mean(a), st.mean(b); sa, sb = st.pstdev(a), st.pstdev(b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / len(a) / sa / sb
ra = lambda c: c['net'] / c['cost']
pr('')
pr('■ ある時間帯の良し悪しは、次の時間帯を教えるか（21日の相関・売上÷広告費）')
for (a0, a1), (b0, b1) in [((0, 13), (14, 17)), ((0, 13), (14, 23)), ((9, 13), (14, 17)), ((14, 17), (18, 23))]:
    A_ = [ra(win(d, a0, a1)) for d in days]; B_ = [ra(win(d, b0, b1)) for d in days]
    hi = sorted(range(21), key=lambda i: A_[i])
    lo7, hi7 = hi[:7], hi[-7:]
    pr(f'  {a0}〜{a1}時台 → {b0}〜{b1}時台: 相関 {corr(A_, B_):+.2f}｜前が良かった7日の後 {st.mean(B_[i] for i in hi7):.2f}・悪かった7日の後 {st.mean(B_[i] for i in lo7):.2f}')
pr('')
pr('■ 14〜17時台で「前の時間帯がとても良かった日」（0〜13時台の売上÷広告費が21日の上から5日）の 14〜17時台')
A_ = [(ra(win(d, 0, 13)), d) for d in days]
for v, d in sorted(A_, reverse=True)[:5]:
    c = win(d, 14, 17); pr(f'  {d[5:]}: 0〜13時台 {v:.2f} → 14〜17時台 {ra(c):.2f}・注文 {c["orders"]}')
pr('')
pr('■ 1時間ごとの注文 0件の頻度（21日・14〜17時台の各時間）')
for h in range(14, 18):
    z = sum(1 for d in days if D[(d, h)]['orders'] == 0); pr(f'  {h}時台: 0件の日 {z}/21・平均 {st.mean(D[(d, h)]["orders"] for d in days):.1f}件')
open('today_h18_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
