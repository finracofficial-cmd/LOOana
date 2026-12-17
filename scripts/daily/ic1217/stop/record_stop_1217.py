# -*- coding: utf-8 -*-
"""12/17 の停止2本の記録（健康サンダルv2 10:24・静電気ペット毛取りグローブ 10:27〜10:33 の間）。
数字は保存した取得結果から読む。"""
import json
f = lambda v: float(v) if v not in ('null', '', None) else 0.0
out = []; P = out.append
g = json.load(open('direct_glove_1033_raw.json'))['data']['data']['results'][0]
assert g['campaign_id'] == '52593243969412'
P(f"静電気ペット毛取りグローブ: 直読（10:33）キャンペーン {g['status']}・配信 {g['platform_details']['delivery_status']}・広告セット {g['ad_groups'][0]['delivery_status']}・日予算 {g['ad_groups'][0]['daily_budget']:,}")
rows = [l.strip().split(',') for l in json.load(open('meta_glove_daily_1033_raw.json'))['data']['data'].splitlines()[1:]]
assert len(rows) == 2 and all(r[1] == '静電気ペット毛取りグローブ' for r in rows)
co = sum(f(r[3]) for r in rows); im = sum(f(r[4]) for r in rows); cl = sum(f(r[5]) for r in rows); lp = sum(f(r[6]) for r in rows); vv = sum(f(r[7]) for r in rows)
ca = sum(f(r[8]) for r in rows); pu = sum(f(r[9]) for r in rows)
GP = 3980 - 582; line = GP * 1.5
P(f"出してから（12/16 22時台〜12/17 10:3x）: 広告費 {co:,.0f}（止める線 {line:,.0f}円の {co/line:.0%}）・表示 {im:,.0f}・クリック {cl:.0f}・1人呼ぶ値段 {co/cl:,.0f}円・押す割合 {cl/im:.2%}・1,000回見せる値段 {co/im*1000:,.0f}円")
P(f"  3秒まで見た {vv/im:.1%}・見た人が押す {cl/vv:.1%}・ページに着いた {lp:.0f}・Meta のカート {ca:.0f}・購入 {pu:.0f}")
for r in rows: P(f"  {r[0]}: 広告費 {f(r[3]):,.0f}・表示 {f(r[4]):.0f}・クリック {f(r[5]):.0f}")
sh = json.load(open('../glove/shop_newads_1028_raw.json'))['data']
v2 = sh['v2']['tableData']['rows']
P(f"Shopify（10:28）: 印つきの来訪 {sum(int(r['sessions']) for r in v2)}・カート {sum(int(r['sessions_with_cart_additions']) for r in v2)}・商品の注文 {len(sh['s2']['tableData']['rows'])}件")
h = json.load(open('meta_history_1217utc_1027_raw.json'))['data']['data']['results']['platform_change_list']
P(f"変更履歴（10:27・10:33 の取得とも）: 12/17 の行は {len(h)}件＝健康サンダルv2 の停止（UTC {h[0]['timestamp']}）だけ。グローブの停止は履歴にまだ出ていない → 直読で確認")
P("日予算の合計: 171,000 → 163,000（健康サンダルv2）→ 155,000（静電気ペット毛取りグローブ）・配信中 12キャンペーン")
open('record_stop_1217.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
