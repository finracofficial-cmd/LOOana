# -*- coding: utf-8 -*-
"""12/08 11:1x ユーザー「とにかくパフォーマンス悪い。いま時点で」。日中の数字＝予算の提案はしない。
入力: shop_hourly_1117_1208_raw（h＝売上の時間別・v＝来訪の時間別・p＝今日の商品別。11:1x 取得）・meta_hourly_1117_1208_raw（アカウントの時間別）・meta_adset_today_1115_raw（今日の広告セット別）
比べ方: 今日の 0〜10時台 ↔ 11/17〜12/07 の21日の同じ時刻（11時台は途中なので入れない）"""
import json, datetime, collections, statistics as st, re, math, sys
src = open('../../../product_tabs.py', encoding='utf-8').read(); i = src.index('COST = {'); COST = eval(src[i + 7:src.index('}', i) + 1])
P = lambda f: json.load(open(f))
S = P('shop_hourly_1117_1208_raw.json')['data']
j = lambda z: datetime.datetime.fromisoformat(z.replace('Z', '+00:00')) + datetime.timedelta(hours=9)
H = 10
so = collections.defaultdict(lambda: [0, 0.0]); sv = collections.defaultdict(lambda: [0, 0, 0])
for r in S['h']['tableData']['rows']:
    t = j(r['hour'])
    if t.hour <= H: x = so[t.date().isoformat()]; x[0] += int(r['orders']); x[1] += float(r['gross_sales']) + float(r['discounts'])
for r in S['v']['tableData']['rows']:
    t = j(r['hour'])
    if t.hour <= H: x = sv[t.date().isoformat()]; x[0] += int(r['sessions']); x[1] += int(r['sessions_with_cart_additions']); x[2] += int(r['sessions_that_completed_checkout'])
mc = collections.defaultdict(lambda: [0.0, 0, 0])
for d, h, c, im, cl in P('meta_hourly_1117_1208_raw.json')['data']['data'][1:]:
    if int(h[:2]) <= H: x = mc[d]; x[0] += c or 0; x[1] += im or 0; x[2] += cl or 0
T = '2026-12-08'; days = [d for d in sorted(mc) if d < T][-21:]; assert len(days) == 21 and days[0] == '2026-11-17', days
def line(name, f, fmt='{:.2f}', clicks=False):
    dd = [d for d in days if mc[d][2] > 0] if clicks else days   # 11/17 は Meta のクリックがほぼ0（記録の欠け）→ クリックを使う物差しでは外す
    v = f(T); xs = sorted(f(d) for d in dd); low = sum(1 for x in xs if x < v)
    return f"  {name}: 今日 {fmt.format(v)}｜{len(dd)}日 {fmt.format(xs[0])}〜{fmt.format(xs[-1])}・中央値 {fmt.format(st.median(xs))}・今日より低い日 {low}/{len(dd)}"
print(f'■ 今日 0〜10時台 ↔ 過去21日（{days[0][5:]}〜{days[-1][5:]}）の同じ時刻')
print(line('売上÷広告費', lambda d: so[d][1] / mc[d][0]))
print(line('注文', lambda d: so[d][0], '{:.0f}'))
print(line('売上', lambda d: so[d][1], '{:,.0f}'))
print(line('広告費', lambda d: mc[d][0], '{:,.0f}'))
print(line('来訪', lambda d: sv[d][0], '{:,.0f}'))
print(line('来訪あたり購入', lambda d: sv[d][2] / sv[d][0], '{:.2%}'))
print(line('カートに入れる割合', lambda d: sv[d][1] / sv[d][0], '{:.2%}'))
print(line('1注文の売上', lambda d: so[d][1] / so[d][0], '{:,.0f}'))
print(line('1人呼ぶ値段（クリック1回）', lambda d: mc[d][0] / mc[d][2], '{:.0f}', True))
print(line('CPM', lambda d: mc[d][0] / mc[d][1] * 1000, '{:,.0f}'))
print(line('クリック率', lambda d: mc[d][2] / mc[d][1], '{:.2%}', True))
print(line('広告費1,000円あたりの来訪', lambda d: sv[d][0] / mc[d][0] * 1000, '{:.1f}'))
# 7日（12/01〜12/07）の同じ時刻の平均と比べた分け方
d7 = days[-7:]; m = lambda f: sum(f(d) for d in d7) / 7
r_t, r_7 = so[T][1] / mc[T][0], m(lambda d: so[d][1]) / m(lambda d: mc[d][0])
v_t, v_7 = sv[T][0] / mc[T][0], m(lambda d: sv[d][0]) / m(lambda d: mc[d][0])
c_t, c_7 = so[T][0] / sv[T][0], m(lambda d: so[d][0]) / m(lambda d: sv[d][0])
a_t, a_7 = so[T][1] / so[T][0], m(lambda d: so[d][1]) / m(lambda d: so[d][0])
print(f'  7日（{d7[0][5:]}〜{d7[-1][5:]}）の同じ時刻と比べた中身: 売上÷広告費 ×{r_t/r_7:.2f} ＝ 広告費あたりの来訪 ×{v_t/v_7:.2f} × 来訪あたり注文 ×{c_t/c_7:.2f} × 1注文の売上 ×{a_t/a_7:.2f}')
exp = sv[T][0] * m(lambda d: so[d][0]) / m(lambda d: sv[d][0]); ple = sum(math.exp(-exp) * exp ** i / math.factorial(i) for i in range(so[T][0] + 1))
exp2 = mc[T][0] * m(lambda d: so[d][0]) / m(lambda d: mc[d][0]); ple2 = sum(math.exp(-exp2) * exp2 ** i / math.factorial(i) for i in range(so[T][0] + 1))
print(f'  注文 {so[T][0]}: 来訪からの見込み {exp:.1f}件（この数以下 {ple:.0%}）・広告費からの見込み {exp2:.1f}件（{ple2:.0%}）')
# 商品別（今日の 0時〜11:1x・途中の数字）
nm = lambda t: re.sub(r'【[^】]*】', '', t).replace('LOOTY', '', 1).strip()
prod = {nm(r['product_title']): r for r in S['p']['tableData']['rows'] if float(r['gross_sales'])}
CAMP = {'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', 'クリアビューレインガードフィルムv2': 'クリアビューレインガードフィルム', '快適マジックインソール v3': '快適マジックインソール'}
ad = collections.defaultdict(lambda: [0.0, 0, 0, 0])
for c, a, cost, im, cl, atc, pur in P('meta_adset_today_1115_raw.json')['data']['data'][1:]:
    k = CAMP.get(c, c); x = ad[k]; x[0] += cost or 0; x[1] += cl or 0; x[2] += atc or 0; x[3] += pur or 0
print('■ 商品別（今日 0時〜11:1x・途中の数字）: 注文・個数・売上・広告費・倍率（粗利÷広告費）・Meta のカート')
tot_gp = 0; tot_ad = sum(v[0] for v in ad.values())
for k, v in sorted(ad.items(), key=lambda kv: -kv[1][0]):
    if v[0] < 50: continue
    r = prod.get(k); o = int(r['orders']) if r else 0; q = int(r['net_items_sold']) if r else 0; s = (float(r['gross_sales']) + float(r['discounts'])) if r else 0
    c = 752 if k == 'ナノガラス脱毛パッド' else COST.get(k, 0); gp = s - q * c if r else 0; tot_gp += gp
    print(f"  {k}: {o}注文 {q}個 {s:,.0f}円・広告費 {v[0]:,.0f}・クリック {v[1]}（1人 {v[0]/max(1,v[1]):.0f}円）・倍率 {gp/v[0]:.2f}・カート {v[2]}" if k != 'カタログ全部（テスト）' else f"  {k}: 広告費 {v[0]:,.0f}・クリック {v[1]}・Meta 購入 {v[3]}（商品の行に入る）")
for k, r in prod.items():
    if k not in ad and not k.startswith('VIP'):
        s = float(r['gross_sales']) + float(r['discounts']); tot_gp += s - int(r['net_items_sold']) * COST.get(k, 0); print(f"  広告なし: {k} {r['orders']}注文 {r['net_items_sold']}個 {s:,.0f}円")
print(f'  店全体（途中）: 粗利 {tot_gp:,.0f}・広告費 {tot_ad:,.0f}・倍率 {tot_gp/tot_ad:.2f}・利益 {tot_gp-tot_ad:+,.0f}')
