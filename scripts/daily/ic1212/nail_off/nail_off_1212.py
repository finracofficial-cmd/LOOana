# -*- coding: utf-8 -*-
"""12/12 17時台 ユーザー「爪やすりは消したよ」の記録。入力: data/daily/*.csv（〜12/11 の終日・scripts/daily/w1211.py）・
../h16/meta_adset_today_1715_raw.json（12/12 の広告費とクリック・17:1x 取得＝止めたあとの数字）・../h16/shop_hourly_1120_1212_h16_raw.json の p（12/12 の商品別）・
meta_history_1212utc_1720_raw.json（変更履歴）。数字はこのスクリプトに書かない。"""
import io, contextlib, json, os, re, datetime, csv, collections
os.chdir('/home/user/LOOana'); out = []
def P(s=''): print(s); out.append(s)
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1211.py').read(), g)
WIN, agg, A, ALLD, COST, PRICE = g['WIN'], g['agg'], g['A'], g['ALLD'], g['COST'], g['PRICE']
n = 'ナノガラス爪やすり'
def W(a, b):
    days = [d for d in ALLD if a <= d <= b]; key = 'nail' + a + b; WIN[key] = days; N, DC, Q, K = agg(days, key)
    return dict(s=N.get(n, 0), q=Q.get(n, 0), gp=N.get(n, 0) - K.get(n, 0), a=A(days, n))
H = json.load(open('scripts/daily/ic1212/nail_off/meta_history_1212utc_1720_raw.json'))['data']
h = [x for x in H if x['campaign_name'] == n and x['operation'] == 'UPDATE_CAMPAIGN_RUN_STATUS'][0]
t = datetime.datetime.strptime(h['timestamp'], '%Y-%m-%dT%H:%M:%S%z').astimezone(datetime.timezone(datetime.timedelta(hours=9)))
P(f"■ 停止: {t:%Y-%m-%d %H:%M} JST・{h['change_values']['old_value']} → {h['change_values']['new_value']}・{h['application_name']}・操作 {h['actor_name']}")
ad = [l.split(',') for l in json.load(open('scripts/daily/ic1212/h16/meta_adset_today_1715_raw.json'))['data'].splitlines()[1:]]
row = [q for q in ad if q[1].strip() == n][0]; f = lambda s: 0.0 if s == 'null' else float(s)
tc, tk, tatc = f(row[3]), f(row[5]), f(row[6])
nm = lambda s: re.sub(r'【[^】]*】', '', s).replace('LOOTY', '', 1).strip()
p = [r for r in json.load(open('scripts/daily/ic1212/h16/shop_hourly_1120_1212_h16_raw.json'))['data']['p']['tableData']['rows'] if nm(r['product_title'] or '') == n]
ts = sum(float(r['gross_sales']) + float(r['discounts']) for r in p); tq = sum(int(r['net_items_sold']) for r in p)
al = W('2026-11-29', '2026-12-11'); w7 = W('2026-11-29', '2026-12-05'); la = W('2026-12-06', '2026-12-11')
V = collections.Counter()
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    if r['campaign'] == n: V['cost'] += float(r['cost'] or 0); V['clk'] += float(r['link_clicks'] or 0)
gp = al['gp'] + ts - tq * COST[n]; a = al['a'] + tc; clk = V['clk'] + tk
P(f"■ 12/12（0時〜停止）: 広告費 {tc:,.0f}・クリック {tk:.0f}（1人 {tc/tk:.0f}円）・Meta のカート {tatc:.0f}・注文 {len([r for r in p if int(r['orders'])])}件 {tq}個")
P(f"■ 出してから止めるまで（11/29 19:07〜12/12）: 広告費 {a:,.0f}・{al['q'] + tq}個・粗利 {gp:,.0f}・倍率 {gp/a:.2f}・利益 {gp-a:+,.0f}・クリック {clk:.0f}（1人呼ぶ値段 {a/clk:.0f}円・来た1人から残る粗利 {gp/clk:.0f}円）")
P(f"  最初の7日（11/29〜12/05）: 倍率 {w7['gp']/w7['a']:.2f}・利益 {w7['gp']-w7['a']:+,.0f}（{w7['q']}個）｜そのあと（12/06〜12/11）: {la['gp']/la['a']:.2f}・{la['gp']-la['a']:+,.0f}（{la['q']}個）")
B = collections.OrderedDict()   # 12/12 朝の記録（2026-12-12）に、その日の差分（12a・12b…）を順に重ねる
for r in csv.DictReader(open('data/budget-snapshots.csv', encoding='utf-8')):
    if r['snapshot_date'].startswith('2026-12-12'): B[(r['campaign'], r['adset'])] = int(float(r['daily_budget']))
tot = sum(B.values()); nail = B[(n, n)]; live = {c for (c, s_), v in B.items() if v}
P(f"■ 日予算（記録から）: 止める前 {tot:,}・配信中 {len(live)}キャンペーン → 止めたあと {tot - nail:,}・{len(live) - 1}キャンペーン（爪やすり {nail:,}）")
open('scripts/daily/ic1212/nail_off/nail_off_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
