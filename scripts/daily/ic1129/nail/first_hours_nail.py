# -*- coding: utf-8 -*-
"""爪やすりの審査・最初の配信と、11/30 03時ごろまでの数字（途中の数字。判定には使わない）
入力: meta_history_1129utc_0300_raw.json・meta_nail_1129_1130_0300_raw.json・sales_by_variant_1129_1130_0300_raw.json・product_nail_1847_raw.json"""
import json, os, csv, datetime
D = os.path.dirname(os.path.abspath(__file__)) + '/'
out = []
def P(s): print(s); out.append(s)
J = lambda ts: datetime.datetime.strptime(ts[:19], '%Y-%m-%dT%H:%M:%S') + datetime.timedelta(hours=9)
H = json.load(open(D + 'meta_history_1129utc_0300_raw.json'))['data']['data']['results']['platform_change_list']
ev = sorted([h for h in H if str(h['change_values'].get('campaign_id', '')) == '52589489886612' or h['campaign_id'] in ('52589490013212',)], key=lambda h: h['timestamp'])
for h in ev:
    if h['operation'] in ('UPDATE_AD_RUN_STATUS', 'FIRST_DELIVERY_EVENT'):
        P(f"  {J(h['timestamp']):%m/%d %H:%M} 広告 {h['campaign_id']}: {h['change_values'].get('old_value') or ''} → {h['change_values']['new_value']}（{'Meta' if h['actor_name'] == 'Meta' else 'ユーザー'}）")
assert any(h['operation'] == 'UPDATE_AD_RUN_STATUS' and h['campaign_id'] == '52589490013212' and h['change_values']['new_value'] == 'アクティブ' for h in ev)
R = [next(csv.reader([l.strip()])) for l in json.load(open(D + 'meta_nail_1129_1130_0300_raw.json'))['data']['data'].split('\n')[1:] if l.strip()]
n = lambda x: int(x) if x not in ('', 'null') else 0
cost = sum(n(r[5]) for r in R); imp = sum(n(r[6]) for r in R); clk = sum(n(r[7]) for r in R); cart = sum(n(r[8]) for r in R); pur = sum(n(r[9]) for r in R)
P('  Meta（日別）: ' + '／'.join(f"{r[0]} 広告費 {n(r[5]):,}・表示 {n(r[6])}・クリック {n(r[7])}・カート {n(r[8])}・購入 {n(r[9])}・状態 {r[3]}・審査の指摘 {r[4] or 'なし'}" for r in R))
S = json.load(open(D + 'sales_by_variant_1129_1130_0300_raw.json'))['rows']
nail = [r for r in S if 'ナノガラス爪やすり' in r[0]]; o = sum(int(r[2]) for r in nail); g = sum(int(r[3]) for r in nail); dc = sum(int(r[4]) for r in nail); q = sum(int(r[5]) for r in nail)
cost_u = {x['title']: int(float(x['inventoryItem']['unitCost']['amount'])) for x in json.load(open(D + 'product_nail_1847_raw.json'))['data']['products']['nodes'][0]['variants']['nodes']}
cg = sum(int(r[5]) * cost_u[r[1]] for r in nail)   # 返品なし（gross ÷ 3,980 ＝ 個数）
assert all(int(r[3]) == 3980 * int(r[5]) for r in nail)
P(f"  Shopify（11/29〜11/30 03時ごろ）: 注文 {o}件・{q}本（{'・'.join(r[1] + ' ' + r[5] + '本' for r in nail)}）・売上 {g + dc:,}円（値引 {dc}）")
P(f"  ＝出してから 広告費 {cost:,}・クリック {clk}（クリック率 {clk/imp:.2%}・クリック1回 {cost/clk:.0f}円）・{q}本・倍率 {(g + dc - cg)/cost:.2f}（途中の数字・判定には使わない）")
open(D + 'first_hours_nail.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
