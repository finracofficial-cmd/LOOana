# -*- coding: utf-8 -*-
"""12/07 10:37 の停止2件（スライド式スティック茶こし・伸縮ワックス洗車ブラシ v2）を、取得ファイルから数えて記録する（数字は手で写さない）。
入力: meta_history_1206_1207utc_1037_raw.json（変更履歴 UTC 12/06〜07）・campaigns_enabled_1037_raw.json・meta_tea_brush_1206_1207_raw.json（data_query fresh・12/06〜12/07 10:3x）
      shopify_tea_brush_1038_raw.json（ShopifyQL: utm_campaign 別・商品別・着いたページ別）・direct_*_1038_raw.json（予算の直読）"""
import json, datetime
J = lambda f: json.load(open(f))
H = J('meta_history_1206_1207utc_1037_raw.json')['data']['data']['results']['platform_change_list']
jst = lambda t: (datetime.datetime.fromisoformat(t.replace('+0000', '+00:00')) + datetime.timedelta(hours=9)).strftime('%m/%d %H:%M')
ev = [x for x in H if x['timestamp'] >= '2026-12-06T15:00' and x['operation'] in ('UPDATE_CAMPAIGN_RUN_STATUS', 'UPDATE_AD_SET_BUDGET', 'CREATE_AD_SET')]
out = ['■ 12/07 00:00 のあとの予算・停止の操作（変更履歴・UTC 12/06〜07）']
for x in sorted(ev, key=lambda x: x['timestamp']):
    cv = x['change_values']; v = f"{cv['old_value']['old_value']:,}→{cv['new_value']['new_value']:,}" if x['operation'] == 'UPDATE_AD_SET_BUDGET' else f"{cv.get('old_value')}→{cv.get('new_value')}"
    out.append(f"  {jst(x['timestamp'])} {x['operation']} {x['campaign_name']}: {v}（{'iPhone の広告マネージャ' if 'iOS' in x['application_name'] else x['application_name']}・{'Meta' if x['actor_name'] == 'Meta' else 'ユーザー'}）")
assert [(x['operation'], x['campaign_name']) for x in sorted(ev, key=lambda x: x['timestamp'])] == [('UPDATE_AD_SET_BUDGET', 'スマートノーズEMS美顔器v2'), ('UPDATE_CAMPAIGN_RUN_STATUS', '伸縮ワックス洗車ブラシv2'), ('UPDATE_CAMPAIGN_RUN_STATUS', 'スライド式スティック茶こし')]
en = sorted(c['name'] for c in J('campaigns_enabled_1037_raw.json')['data']['data']['results'])
assert 'スライド式スティック茶こし' not in en and '伸縮ワックス洗車ブラシv2' not in en
out.append(f"  配信中のキャンペーン（10:3x の直読）{len(en)}: " + '・'.join(en))
B = {}
for k, f in (('nail', 'direct_nail_1038_raw.json'), ('glass', 'direct_glass_1038_raw.json'), ('nano', 'direct_nano_1038_raw.json'), ('nose', 'direct_nose_1038_raw.json')):
    for g in J(f)['data']['data']['results'][0]['ad_groups']:
        if g['status'] == 'ENABLED': B[g['name']] = g['daily_budget']
out.append('  予算の直読（10:38）: ' + '・'.join(f'{k} {v:,}' for k, v in B.items()))
assert B == {'ナノガラス爪やすり': 11000, '伸縮ガラスクリーナー sabu': 12000, '伸縮ガラスクリーナー': 12000, 'ナノガラス脱毛パッド２冬テスト': 8000, 'ナノガラス脱毛パッド２': 21000, 'スマートノーズEMS美顔器v2': 14000}, B
# Meta
rows = [l.strip().split(',') for l in J('meta_tea_brush_1206_1207_raw.json')['data']['data'].split('\n')[1:] if l.strip()]
z = lambda x: 0 if x in ('null', '') else int(x)
M = {}
for r in rows:
    m = M.setdefault(r[1], {}); m[r[0]] = [z(x) for x in r[4:10]]
S = J('shopify_tea_brush_1038_raw.json')['data']
prod = {}
for r in S['prod_1207_tea_brush']['tableData']['rows']:
    n = 'スライド式スティック茶こし' if '茶こし' in r['product_title'] else '伸縮ワックス洗車ブラシ'; p = prod.setdefault(n, {}); p[r['day']] = (int(r['orders']), int(r['gross_sales']) + int(r['discounts']), int(r['net_items_sold']))
utm = {}
for r in S['utm_1207_tea_brush']['tableData']['rows']: utm.setdefault(r['order_utm_campaign'], {})[r['day']] = int(r['orders'])
lp = {}
for r in S['lp_1207_tea_brush']['tableData']['rows']:
    n = 'スライド式スティック茶こし' if 'tea' in r['landing_page_path'] else '伸縮ワックス洗車ブラシ'; lp.setdefault(n, {})[r['day']] = [int(r[k]) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')]
COST = {'スライド式スティック茶こし': 918, '伸縮ワックス洗車ブラシ': 1600}
for n, camp, cid, start, line in (('スライド式スティック茶こし', 'スライド式スティック茶こし', '52591062716012', '12/06 14:50（最初の配信 15:04）', '事故停止 9,186円（購入0のまま）・2日目の確認 12/08 朝（12/07 のクリック率）・丸2日 12/09 朝・7日 12/13 朝'),
                                   ('伸縮ワックス洗車ブラシ', '伸縮ワックス洗車ブラシv2', '52591068441212', '12/06 16:25（最初の配信 16:34）', '事故停止 10,140円・12/08 朝に1人呼ぶ値段 110円以下で続け／137円超で止め・丸2日 12/09 朝・7日 12/13 朝')):
    m = M[camp]; t = [sum(v[i] for v in m.values()) for i in range(6)]; o = sum(v[0] for v in prod[n].values()); s_ = sum(v[1] for v in prod[n].values()); q = sum(v[2] for v in prod[n].values())
    gp = s_ - q * COST[n]
    out.append(f"■ {n}（{camp}・{start} → 12/07 10:37 停止）")
    for d in sorted(m): out.append(f"  {d}: 広告費 {m[d][0]:,}・表示 {m[d][1]:,}・クリック {m[d][2]}（クリック率 {m[d][2]/m[d][1]:.2%}・1人呼ぶ値段 {m[d][0]/m[d][2]:.0f}円）・LPV {m[d][3]}・カート（Meta）{m[d][4]}・購入（Meta）{m[d][5]}｜Shopify {prod[n].get(d, (0,0,0))[0]}注文（utm がこのキャンペーン {utm.get(cid, {}).get(d, 0)}件）・商品ページから入った来訪 {lp[n].get(d, [0])[0]}・カート {lp[n].get(d, [0,0])[1]}・購入 {lp[n].get(d, [0,0,0,0])[3]}")
    out.append(f"  通算: 広告費 {t[0]:,}・クリック {t[2]}（クリック率 {t[2]/t[1]:.2%}・1人呼ぶ値段 {t[0]/t[2]:.0f}円）・{o}注文 {q}個・売上 {s_:,}・原価 {q*COST[n]:,}・倍率 {gp/t[0]:.2f}・利益 {gp-t[0]:+,}｜来た1人から残る粗利 {gp/t[2]:.0f}円")
    out.append(f"  見る線（出したときに伝えたもの）: {line}")
open('record_stop_1207.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
