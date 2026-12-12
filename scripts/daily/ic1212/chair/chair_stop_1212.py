# -*- coding: utf-8 -*-
"""12/12 11:15 ユーザーが姿勢サポートチェアを停止 → 出してから止めるまでの数字（記録用）
入力: meta_chair_1208_1212_raw.json（12/08〜12/11 の日ごと）・meta_chair_1212_stop_raw.json（12/12・止めたあと 11:1x の取り直し）
・shop_chair_1208_1212_stop_raw.json（Shopify・11:1x）・meta_history_1212utc_1118_raw.json（変更履歴・操作した人は「ユーザー」に置き換え済み）
原価は scripts/product_tabs.py の COST。数字はここに書かない"""
import json, os, re, datetime
os.chdir(os.path.dirname(os.path.abspath(__file__)))
out = []
def P(s=''): print(s); out.append(s)
f = lambda s: 0.0 if s in ('null', '') else float(s)
COSTU = int(re.search(r"'姿勢サポートチェア'\s*:\s*(\d+)", open('../../../product_tabs.py', encoding='utf-8').read()).group(1))
M = {}
for l in json.load(open('meta_chair_1208_1212_raw.json'))['data']['data'].splitlines()[1:]:
    q = l.strip().split(',')
    if q[0] < '2026-12-12': M[q[0]] = (f(q[3]), f(q[4]), f(q[5]))
for l in json.load(open('meta_chair_1212_stop_raw.json'))['data']['data'].splitlines()[1:]:
    q = l.strip().split(','); M[q[0]] = (f(q[3]), f(q[4]), f(q[5]))
S = json.load(open('shop_chair_1208_1212_stop_raw.json'))['data']
SAL = {r['day']: r for r in S['p']['tableData']['rows']}; SES = {r['day']: r for r in S['s']['tableData']['rows']}
h = json.load(open('meta_history_1212utc_1118_raw.json'))['data']['data']['results']['platform_change_list']
for c in h:
    t = datetime.datetime.strptime(c['timestamp'][:19], '%Y-%m-%dT%H:%M:%S') + datetime.timedelta(hours=9)
    P(f"変更履歴: {t:%m/%d %H:%M:%S} {c['campaign_name']} {c['change_values'].get('old_value')} → {c['change_values'].get('new_value')}（{c['actor_name']}・{c['application_name']}）")
d = json.load(open('direct_chair_1118_raw.json'))['data']['data']['results'][0]
P(f"直読: {d['name']} status {d['status']}・delivery {d['platform_details']['delivery_status']}")
en = json.load(open('campaigns_enabled_1118_raw.json'))['data']['data']['results']
P(f"配信中のキャンペーン {len(en)}本: " + '・'.join(c['name'] for c in en))
tot = 0
for fn in ('direct_visor_1119_raw.json', 'direct_nose_1119_raw.json', 'direct_wfix_1119_raw.json'):
    c = json.load(open(fn))['data']['data']['results'][0]
    P(f"直読: {c['name']} " + '・'.join(f"{g['name']} {g['daily_budget']:,}（{g['status']}）" for g in c['ad_groups']))
days = sorted(M); cost = sum(M[x][0] for x in days); clk = sum(M[x][2] for x in days)
units = sum(int(r['net_items_sold']) for r in SAL.values()); orders = sum(int(r['orders']) for r in SAL.values())
sales = sum(float(r['gross_sales']) + float(r['discounts']) for r in SAL.values()); gp = sales - units * COSTU
P(f"■ 姿勢サポートチェア 出してから止めるまで（12/08 15:24〜12/12 11:15）")
for x in days:
    s = SAL.get(x); se = SES.get(x, {})
    P(f"  {x[5:]}: 広告費 {M[x][0]:,.0f}・クリック {M[x][2]:.0f}・来訪 {se.get('sessions','0')}・カート {se.get('sessions_with_cart_additions','0')}・注文 {s['orders'] if s else 0}件 {s['net_items_sold'] if s else 0}個")
P(f"  合計: 広告費 {cost:,.0f}・クリック {clk:.0f}（1人呼ぶ値段 {cost/clk:.0f}円）・{orders}注文 {units}個・売上 {sales:,.0f}・粗利 {gp:,.0f}・倍率 {gp/cost:.2f}・利益 {gp-cost:,.0f}・来た1人から残る粗利 {gp/clk:.0f}円")
d2 = [x for x in days if x <= '2026-12-09']; c2 = sum(M[x][0] for x in d2)
g2 = sum(float(SAL[x]['gross_sales']) + float(SAL[x]['discounts']) - int(SAL[x]['net_items_sold']) * COSTU for x in d2 if x in SAL)
P(f"  1〜2日目（12/08〜12/09）: 広告費 {c2:,.0f}・粗利 {g2:,.0f}・倍率 {g2/c2:.2f}")
last = max(SAL); aft = [x for x in days if x > last]
P(f"  最後に売れた {last[5:]} のあと: 広告費 {sum(M[x][0] for x in aft):,.0f}・クリック {sum(M[x][2] for x in aft):.0f}・カート {sum(int(SES[x]['sessions_with_cart_additions']) for x in aft if x in SES)}・注文 0")
open('chair_stop_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
