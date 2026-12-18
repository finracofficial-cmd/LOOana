# -*- coding: utf-8 -*-
"""12/18 17:47 油膜除去＆撥水ガラスクリーナーを出稿（ユーザー「新規商品撥水のやつを日予算8千円でだした」）と、
17:52 携帯電動シェーバー v3 の停止（ユーザー「電動シェーバーV3とめたけどいい？」「いやなんかいまうれたぞ」）の記録。
確かめ方: 変更履歴（操作した人の名前は「ユーザー」に置き換えて保存）・配信中の一覧・キャンペーンの直読・Shopify の商品と注文・公開ページ（page_check.js）"""
import json, csv, os, datetime, collections, math
D = os.path.dirname(os.path.abspath(__file__)) + '/'; R = D + '../../../../'
JST = datetime.timezone(datetime.timedelta(hours=9))
H = json.load(open(D + 'meta_history_1218utc_1754_raw.json', encoding='utf-8'))['data']['data']['results']['platform_change_list']
ev = []
for x in sorted(H, key=lambda x: x['timestamp']):
    t = datetime.datetime.strptime(x['timestamp'], '%Y-%m-%dT%H:%M:%S%z').astimezone(JST)
    ev.append((t.strftime('%H:%M:%S'), x['campaign_name'], x['campaign_id'], x['operation'], x['change_values'].get('old_value'), x['change_values'].get('new_value'), x['application_name']))
stop = [e for e in ev if e[1] == '携帯電動シェーバーv3']; assert len(stop) == 1 and stop[0][3] == 'UPDATE_CAMPAIGN_RUN_STATUS' and stop[0][4:6] == ('アクティブ', 'オフ'), stop
cre = [e for e in ev if e[3] == 'CREATE_CAMPAIGN_GROUP']; assert len(cre) == 1 and cre[0][1] == '油膜除去＆撥水ガラスクリーナー' and cre[0][2] == '52593610180412'
appr = [e for e in ev if e[3] == 'UPDATE_AD_RUN_STATUS' and e[5] == 'アクティブ']; assert len(appr) == 1
en = [c['name'] for c in json.load(open(D + 'campaigns_enabled_1755_raw.json'))['data']['data']['results']]
assert len(en) == 12 and '油膜除去＆撥水ガラスクリーナー' in en and '携帯電動シェーバーv3' not in en, en

# 直読（新しいキャンペーン）
C = json.load(open(D + 'direct_yumaku_1756_raw.json'))['data']['data']['results'][0]; G = C['ad_groups'][0]; A = G['ads'][0]; cr = A['creative']
assert G['daily_budget'] == 8000 and A['review']['status'] == 'APPROVED' and cr['call_to_action'] == 'SHOP_NOW'
feat = cr['degrees_of_freedom_spec']['creative_features_spec']
texts = cr['headlines'] + cr['descriptions']
OTH = ['伸縮ガラスクリーナー', '水切りワイパー', '車載ホルダー', 'インソール', 'サンバイザー', 'マルチクリーナー', '脱毛パッド', '美顔器', 'ドアポケット', 'シェーバー', 'ヒートシーラー', 'グローブ', 'サンダル']
mixed = [w for w in OTH if any(w in t for t in texts)]
odd = [t[-40:] for t in texts if '身だしなみ' in t]

# Shopify の商品
S = json.load(open(D + 'shop_launch_1756_raw.json'))['data']
P = [p for p in S['newp']['nodes'] if '油膜除去＆撥水ガラスクリーナー' in p['title']][0]; V = P['variants']['nodes'][0]
price = int(V['price']); cost = int(float(V['inventoryItem']['unitCost']['amount'])); gp = price - cost
assert (price, cost) == (3980, 877) and P['status'] == 'ACTIVE' and V['availableForSale']

# 予算の記録（部分・2026-12-18c）
F = R + 'data/budget-snapshots.csv'; LAB = '2026-12-18c'
rows = list(csv.DictReader(open(F)))
state = collections.OrderedDict(((r['campaign'], r['adset']), int(r['daily_budget'])) for r in rows if r['snapshot_date'] == '2026-12-18')
for lab in ('2026-12-18a', '2026-12-18b'):
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
assert sum(state.values()) == 145000, sum(state.values())
K1 = ('携帯電動シェーバーv3', '携帯電動シェーバーv3'); K2 = ('油膜除去＆撥水ガラスクリーナー', '油膜除去＆撥水ガラスクリーナー')
assert state[K1] == 8000; state[K1] = 0; state[K2] = 8000
total = sum(state.values()); assert total == 145000
if not any(r['snapshot_date'] == LAB for r in rows):
    with open(F, 'a', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow([LAB, K1[0], K1[1], 0]); w.writerow([LAB, K2[0], K2[1], 8000])

# 携帯電動シェーバー v3 の通算（12/17 19:48〜12/18 17:52）
M = [l.strip().split(',') for l in json.load(open(D + 'meta_shaver_v3_1217_1218_1756_raw.json'))['data']['data'].split('\n')[1:]]
sp = sum(int(m[3]) for m in M); im = sum(int(m[4]) for m in M); ck = sum(int(m[5]) for m in M); lpv = sum(int(m[6]) for m in M); atc = sum(int(m[7]) for m in M); pur = sum(int(m[8]) for m in M); v3 = sum(int(m[9]) for m in M)
Q = json.load(open(D + 'shop_shaver_sessions_1800_raw.json'))['data']
ss = Q['sh']['tableData']['rows']; se = sum(int(r['sessions']) for r in ss); sc = sum(int(r['sessions_with_cart_additions']) for r in ss); sk = sum(int(r['sessions_that_reached_checkout']) for r in ss); sb = sum(int(r['sessions_that_completed_checkout']) for r in ss)
so = Q['so']['tableData']['rows']; units = sum(int(r['net_items_sold']) for r in so); sales = sum(int(r['gross_sales']) - int(r['discounts']) for r in so); tagged = sum(int(r['net_items_sold']) for r in so if r['order_utm_campaign'] == '52593431593812')
SC = 1764; sgp = 4980 - SC
od = [o for o in S['od']['nodes'] if any('携帯電動シェーバー' in li['title'] for li in o['lineItems']['nodes'])]
assert len(od) == 1
ot = datetime.datetime.strptime(od[0]['createdAt'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc).astimezone(JST).strftime('%H:%M:%S')
lo, hi = sp / (ck * (1 + 2 / math.sqrt(ck))), sp / (ck * (1 - 2 / math.sqrt(ck)))
out = ['# 12/18 夕方の2件（確かめ方: 変更履歴 17:54・配信中の一覧 17:55・直読 17:56・Shopify 17:56〜18:00・公開ページ 18時ごろ）',
       '',
       '■ 油膜除去＆撥水ガラスクリーナー（新商品・車まわり〔洗う・拭く・見えやすくする〕＝種類の分け方は Claude の判断）',
       f"Meta: キャンペーン {C['campaign_id']}（{C['status']}・配信 {C['platform_details']['delivery_status']}）・広告セット {G['ad_group_id']}・日予算 {G['daily_budget']:,}・開始 {G['platform_settings']['start_time']}・入札 {C['bidding_strategy']}・目標 購入",
       f"広告A {A['id']}（{A['status']}・審査 {A['review']['status']}）・creative {A['creative_id']}・動画 {cr['video_title']}（asset {cr['asset_id']}）・ボタン {cr['call_to_action']}・リンク先 {cr['final_urls'][0]}",
       f"見出し {len(cr['headlines'])}本・本文 {len(cr['descriptions'])}本・ほかの商品の名前 {'・'.join(mixed) or 'なし'}・合わない言い回し: {odd or 'なし'}",
       '  ' + '・'.join(f"{k} {feat[k]['enroll_status']}" for k in ('product_extensions', 'product_browsing', 'advantage_plus_creative', 'ads_with_benefits', 'site_extensions', 'creative_stickers', 'text_translation')),
       '変更履歴: ' + '／'.join(f'{e[0]} {e[3]}' for e in ev if e[2] in ('52593610180412', '52593610180612', '52593610209012') and e[3] in ('CREATE_CAMPAIGN_GROUP', 'CREATE_AD_SET', 'CREATE_AD', 'UPDATE_AD_RUN_STATUS')),
       f"Shopify: 商品 {P['id'].split('/')[-1]}・handle {P['handle']}・作成 {P['createdAt']}・公開 {P['publishedAt']}（UTC）・{P['status']}・テンプレート {P['templateSuffix']}・在庫 {P['totalInventory']:,}・バリエーション1つ",
       f'  売価 {price:,}円・原価 {cost}円（{cost/price:.1%}＝選ぶ条件の 25%〔995円〕以内）・1個の粗利 {gp:,}円（{gp/price:.1%}）',
       '公開ページ（iPhone 13・計測の通信は止めた・カートは押していない）: HTTP 200・3,980円・2個 7,164円・「カートに追加する」は押せる状態・ほかの商品の名前 なし（「ワイパー」は一般の言葉として5か所）・「成分」「使用上の注意」「保管」の文字は 0',
       '■ 見る線',
       f'  止める線（基準6・粗利×1.5・注文0のまま）{gp*1.5:,.0f}円',
       '  広告費1万円あたり ' + '・'.join(f'{r}＝{10000*r/gp:.2f}個' for r in (1.25, 1.5, 1.86, 1.94)),
       f'  利益率30% に要る倍率 {1/(1-0.30/(gp/price)):.2f}・日予算 8,000 で利益 1万円/日に要る倍率 2.25・来た1人から残る粗利 170円なら 来た {gp/170:.1f}人に1個',
       '  2日目の確認 12/20 朝（12/19 の終日まで・12/18 の配信は約6時間）・丸2日 12/21 朝・7日 12/25 朝（12/18〜12/24）・3-A は 12/20 朝から',
       '',
       '■ 携帯電動シェーバー v3 を停止',
       f'{stop[0][0]} キャンペーン アクティブ → オフ（ユーザー・{stop[0][6]}）。同じ {ot} に携帯電動シェーバーの注文 {od[0]["name"]}（1個・Paidy）＝止めた広告から来た注文（17時台のこの広告の来訪で決済まで終えたのが1件・Meta も 12/18 の購入 1件）',
       f'出してから止めるまで（12/17 19:48〜12/18 17:52・Meta は 17:56 の取得）: 広告費 {sp:,}・表示 {im:,}・クリック {ck}・1人呼ぶ値段 {sp/ck:.0f}円（クリック数のぶれ ±2σ で {lo:.0f}〜{hi:.0f}円）・クリック率 {ck/im:.2%}・3秒まで見た {v3/im:.1%}・見た人が押す {ck/v3:.1%}・着いた数 {lpv}・Meta のカート {atc}・Meta の購入 {pur}',
       f'Shopify: この広告の来訪 {se}・カート {sc}・決済画面 {sk}・購入 {sb}／商品の注文 {len(so)}件 {units}個・売上 {sales:,}（印つき {tagged}個〔12/17 23時台〕・12/18 13時台の1個は印なしでこの広告の来訪ではない・17時台の1個は印がまだ付いていない）',
       f'  商品全体（{units}個）: 粗利 {sgp*units:,}・倍率 {sgp*units/sp:.2f}・利益 {sgp*units-sp:+,}／この広告から来た {sb}個だけ: 粗利 {sgp*sb:,}・倍率 {sgp*sb/sp:.2f}・利益 {sgp*sb-sp:+,}・来た1人から残る粗利 {sgp*sb/se:.0f}円',
       f'  いまの1人呼ぶ値段 {sp/ck:.0f}円で倍率 1.25 には 来た {sgp/(sp/ck*1.25):.1f}人に1個（v3 は {se/sb:.0f}人に1個・v2 は 約{sgp/134:.0f}人に1個〔残る粗利 134円〕・店のふだんは約33人に1個）',
       '  基準では: 注文があるので止める線（4,824円）は当たらない・2日目の確認は 12/19 朝（12/18 のクリック率 1.44% だがカートあり＝続行の側）＝基準より早い停止',
       f'日予算の合計 145,000 → {total:,}（携帯電動シェーバー v3 −8,000・油膜除去＆撥水ガラスクリーナー +8,000）・配信中 {len(en)}キャンペーン（budget-snapshots {LAB}）']
open(D + 'record_1218_evening.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
