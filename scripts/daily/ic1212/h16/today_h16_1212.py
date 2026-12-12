# -*- coding: utf-8 -*-
"""12/12 17:1x ユーザー「今日のパフォーマンスわるいの？」。日中の数字＝予算の提案はしない。
入力（17:1x の取得そのまま）: shop_hourly_1120_1212_h16_raw.json（s＝来訪の時間別・o＝売上の時間別〔時刻は UTC 表記〕・p＝今日の商品別・u＝今日の広告の印別）
・meta_hourly_1120_1212_h16_raw.json（アカウントの時間別・カートつき）・meta_adset_today_1715_raw.json（今日の広告セット別・途中）。数字はこのスクリプトに書かない。"""
import json, datetime, collections, math, statistics as st, re, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
src = open('../../../product_tabs.py', encoding='utf-8').read(); i = src.index('COST = {'); COST = eval(src[i + 7:src.index('}', i) + 1])
S = json.load(open('shop_hourly_1120_1212_h16_raw.json'))['data']
M = json.load(open('meta_hourly_1120_1212_h16_raw.json'))['data']
A = json.load(open('meta_adset_today_1715_raw.json'))['data']
for k in S: assert not S[k]['parseErrors'], k
H1 = 16; T = '2026-12-12'; Y = '2026-12-11'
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
        ('売上（値引後）', lambda c: c['net'], '{:,.0f}'), ('売上÷広告費', lambda c: c['net'] / c['cost'] if c['cost'] else 0, '{:.2f}'),
        ('1人呼ぶ値段', lambda c: c['cost'] / c['clk'] if c['clk'] else 0, '{:.0f}'), ('クリック率%', lambda c: 100 * c['clk'] / c['imp'] if c['imp'] else 0, '{:.2f}'),
        ('見せる値段（CPM）', lambda c: 1000 * c['cost'] / c['imp'] if c['imp'] else 0, '{:,.0f}'),
        ('広告費1000円あたり来訪', lambda c: 1000 * c['sessions'] / c['cost'] if c['cost'] else 0, '{:.1f}'),
        ('カートに入れる%', lambda c: 100 * c['sessions_with_cart_additions'] / c['sessions'], '{:.2f}'), ('Meta のカート÷クリック%', lambda c: 100 * c['atc'] / c['clk'] if c['clk'] else 0, '{:.1f}'),
        ('決済画面→完了%', lambda c: 100 * c['sessions_that_completed_checkout'] / c['sessions_that_reached_checkout'] if c['sessions_that_reached_checkout'] else 0, '{:.1f}'),
        ('来訪あたり購入%', lambda c: 100 * c['orders'] / c['sessions'], '{:.2f}'), ('1注文の売上', lambda c: c['net'] / c['orders'] if c['orders'] else 0, '{:,.0f}')]
def block(h0, h1, label):
    t = win(T, h0, h1); y = win(Y, h0, h1); P = [win(d, h0, h1) for d in days]
    pr(f'■ {label}（{h0}〜{h1}時台・過去21日 {days[-1][5:]}〜{days[0][5:]} の同じ時刻）: 今日｜昨日｜21日の最小〜最大（中央値・今日より低い日）')
    for name, f, fmt in ROWS:
        v = [f(p) for p in P]
        pr(f'  {name}: ' + fmt.format(f(t)) + '｜' + fmt.format(f(y)) + '｜' + fmt.format(min(v)) + '〜' + fmt.format(max(v)) + '（' + fmt.format(st.median(v)) + f'・{sum(1 for x in v if x < f(t))}/21）')
    r = st.median([p['orders'] / p['cost'] for p in P]); e = r * t['cost']; k = t['orders']
    pr(f'  注文の見込み: 広告費から {e:.1f}件 → {k}件以下 {ple(k, e):.0%}・{k}件以上 {1 - ple(k - 1, e):.0%}｜来訪×3% ＝ {0.03 * t["sessions"]:.1f}件｜昨日の同じ時刻 {y["orders"]}件（来訪×3% ＝ {0.03 * y["sessions"]:.1f}）')
    return t, y, P
t, y, P = block(0, H1, '今日 0〜16時台')
pr('')
block(0, 13, '内訳: 0〜13時台')
pr('')
block(14, H1, '内訳: 14〜16時台')
pr('')
pr('■ 時間ごと（今日｜昨日）: 来訪・カート・注文・広告費・1人呼ぶ値段')
for h in range(0, H1 + 1):
    c = D[(T, h)]; z = D[(Y, h)]
    pr(f"  {h:2d}時台 来訪 {c['sessions']:3d}｜{z['sessions']:3d}・カート {c['sessions_with_cart_additions']:2d}｜{z['sessions_with_cart_additions']:2d}・注文 {c['orders']:2d}｜{z['orders']:2d}・広告費 {c['cost']:,.0f}｜{z['cost']:,.0f}・1人 {c['cost']/max(c['clk'],1):.0f}｜{z['cost']/max(z['clk'],1):.0f}円")
# ---- 何が昨日までと変わったか: 同じ 0〜16時台で 今日 ↔ 悪かった3日（12/09〜11）↔ その前の7日（12/02〜08） ----
pr('')
pr('■ 何が変わったか（0〜16時台どうし）: 今日｜12/11｜12/10｜12/09｜12/02〜08 の7日の合計')
def agg(ds):
    c = collections.Counter()
    for d in ds: c.update(win(d, 0, H1))
    return c
W7 = [f'2026-12-{i:02d}' for i in range(2, 9)]; B3 = ['2026-12-09', '2026-12-10', '2026-12-11']
cols = [win(T, 0, H1), win('2026-12-11', 0, H1), win('2026-12-10', 0, H1), win('2026-12-09', 0, H1), agg(W7)]
for name, f, fmt in ROWS:
    if name in ('注文', '来訪', '広告費', '売上（値引後）'):
        vals = [f(c) for c in cols[:4]] + [f(cols[4]) / 7]
    else: vals = [f(c) for c in cols]
    pr(f'  {name}: ' + '｜'.join(fmt.format(v) for v in vals))
b3 = agg(B3); w7 = cols[4]
pr('  今日 ÷ 悪かった3日（0〜16時台）: ' + '・'.join(f'{name} ×{f(cols[0]) / f(b3):.2f}' for name, f, _ in ROWS if name in ('売上÷広告費', '1人呼ぶ値段', 'クリック率%', '見せる値段（CPM）', '広告費1000円あたり来訪', 'カートに入れる%', 'Meta のカート÷クリック%', '決済画面→完了%', '来訪あたり購入%', '1注文の売上')))
pr('  今日 ÷ その前の7日（0〜16時台）: ' + '・'.join(f'{name} ×{f(cols[0]) / f(w7):.2f}' for name, f, _ in ROWS if name in ('売上÷広告費', '1人呼ぶ値段', 'クリック率%', '見せる値段（CPM）', '広告費1000円あたり来訪', 'カートに入れる%', 'Meta のカート÷クリック%', '決済画面→完了%', '来訪あたり購入%', '1注文の売上')))
# 買う割合の差は偶然か: 悪かった3日の割合（0〜16時台）を今日の来訪に当てる
p3 = b3['orders'] / b3['sessions']; e3 = p3 * cols[0]['sessions']; k = cols[0]['orders']
p7 = w7['orders'] / w7['sessions']; e7 = p7 * cols[0]['sessions']
pr(f"  今日の注文 {k}件: 悪かった3日の買う割合（{p3:.2%}）なら {e3:.1f}件 → {k}件以上 {1 - ple(k - 1, e3):.1%}｜その前の7日の割合（{p7:.2%}）なら {e7:.1f}件 → {k}件以下 {ple(k, e7):.0%}・以上 {1 - ple(k - 1, e7):.0%}")
c3 = b3['sessions_with_cart_additions'] / b3['sessions']; kc = cols[0]['sessions_with_cart_additions']; ec = c3 * cols[0]['sessions']
c7 = w7['sessions_with_cart_additions'] / w7['sessions']; ec7 = c7 * cols[0]['sessions']
pr(f"  今日のカート {kc}件: 悪かった3日の割合（{c3:.2%}）なら {ec:.1f}件 → {kc}件以上 {1 - ple(kc - 1, ec):.1%}｜その前の7日の割合（{c7:.2%}）なら {ec7:.1f}件 → 以下 {ple(kc, ec7):.0%}・以上 {1 - ple(kc - 1, ec7):.0%}")
# ---- ぶれ ----
pr('')
pr('■ ぶれの大きさ（21日・0〜16時台）')
o = [p['orders'] for p in P]; m = st.mean(o); sd = st.pstdev(o)
ro = [p['net'] / p['cost'] for p in P]; cv = st.pstdev(ro) / st.mean(ro)
pr(f'  注文: 平均 {m:.1f}件・最小〜最大 {min(o)}〜{max(o)}・日ごとの標準偏差 {sd:.1f}件 ↔ 数の少なさだけで出る幅 √平均 ＝ {math.sqrt(m):.1f}件（比 {sd/math.sqrt(m):.2f}）＝ ±{100/math.sqrt(m):.0f}%')
pr(f'  売上÷広告費: {min(ro):.2f}〜{max(ro):.2f}（日ごとの変動 ±{cv:.0%}）')
full = [(d, win(d, 0, 23)) for d in days]; fo = [c['orders'] for _, c in full]; fm = st.mean(fo); fs = st.pstdev(fo)
fr = [c['net'] / c['cost'] for _, c in full]
pr(f'■ ぶれの大きさ（21日・終日）: 注文 平均 {fm:.1f}件・{min(fo)}〜{max(fo)}・標準偏差 {fs:.1f}件 ↔ √平均 {math.sqrt(fm):.1f}件（比 {fs/math.sqrt(fm):.2f}）｜売上÷広告費 {min(fr):.2f}〜{max(fr):.2f}（±{st.pstdev(fr)/st.mean(fr):.0%}）')
pr('  終日の注文（直近10日）: ' + '・'.join(f"{d[5:]} {c['orders']}" for d, c in reversed(full[:10])))
# 0〜16時台と残り（17〜23時台）のつながり
mo = [p['net'] / p['cost'] for p in P]; rest = [win(d, H1 + 1, 23) for d in days]; rr = [c['net'] / c['cost'] for c in rest]
mx, my = st.mean(mo), st.mean(rr); cor = sum((a - mx) * (b - my) for a, b in zip(mo, rr)) / (len(mo) * st.pstdev(mo) * st.pstdev(rr))
pr(f'  0〜16時台と残り（17〜23時台）の売上÷広告費の相関 {cor:+.2f}（21日）')
hi = sorted(zip(mo, rr), reverse=True)[:7]; lo = sorted(zip(mo, rr))[:7]
pr(f'  朝が良かった7日の残り: 中央値 {st.median(b for _, b in hi):.2f}｜朝が悪かった7日の残り: 中央値 {st.median(b for _, b in lo):.2f}')
# ---- 商品別（今日 0時〜17:1x・途中） ----
pr('')
nm = lambda s: re.sub(r'【[^】]*】', '', s).replace('LOOTY', '', 1).strip()
prod = {nm(r['product_title']): r for r in S['p']['tableData']['rows'] if r['product_title'] and float(r['gross_sales'])}
CAMP = {'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', 'クリアビューレインガードフィルムv2': 'クリアビューレインガードフィルム', '快適マジックインソール v3': '快適マジックインソール',
        '防風あったか裏起毛パンツv2': '防風あったか裏起毛パンツ', 'むくみ取りかっさv2': 'むくみ取りかっさ'}
ad = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])
for l in A.splitlines()[1:]:
    q = l.strip().split(','); k = CAMP.get(q[1], q[1]); f = lambda s: 0.0 if s == 'null' else float(s)
    x = ad[k]; x[0] += f(q[3]); x[1] += f(q[5]); x[2] += f(q[6]); x[3] += f(q[7])
pr('■ 商品別（今日 0時〜17:1x・途中の数字）: 注文・個数・売上・広告費・クリック（1人呼ぶ値段）・粗利÷広告費')
tg = 0; ta = sum(v[0] for v in ad.values()); miss = []
for k, v in sorted(ad.items(), key=lambda kv: -kv[1][0]):
    r = prod.get(k); oo = int(r['orders']) if r else 0; q = int(r['net_items_sold']) if r else 0; s = (float(r['gross_sales']) + float(r['discounts'])) if r else 0
    c = 752 if k == 'ナノガラス脱毛パッド' else COST.get(k)
    if r and c is None: miss.append(k); c = 0
    gp = s - q * (c or 0); tg += gp
    pr(f"  {k}: {oo}注文{q}個・{s:,.0f}円・広告費 {v[0]:,.0f}・クリック {v[1]:.0f}（{v[0]/max(1,v[1]):.0f}円）・{(gp/v[0] if v[0] else 0):.2f}" if k != 'カタログ全部（テスト）' else f"  {k}: 広告費 {v[0]:,.0f}・クリック {v[1]:.0f}（{v[0]/max(1,v[1]):.0f}円）・Meta 購入 {v[3]:.0f}（売上は商品の行に入る）")
for k, r in prod.items():
    if k not in ad:
        s = float(r['gross_sales']) + float(r['discounts']); c = COST.get(k)
        if c is None: miss.append(k); c = 0
        tg += s - int(r['net_items_sold']) * c; pr(f"  広告なし: {k} {r['orders']}注文{r['net_items_sold']}個・{s:,.0f}円")
pr(f'  店全体（0時〜17:1x・途中）: 粗利 {tg:,.0f}・広告費 {ta:,.0f}・倍率 {tg/ta:.2f}・利益 {tg-ta:+,.0f}' + (f'｜原価表に無い商品（原価 0 で計算）: {miss}' if miss else ''))
un = [r for r in S['u']['tableData']['rows'] if not r['order_utm_campaign']]
pr(f"  広告の印が無い注文（今日ここまで）: {sum(int(r['orders']) for r in un)}件")
open('today_h16_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
