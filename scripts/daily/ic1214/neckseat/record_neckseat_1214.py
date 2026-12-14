# -*- coding: utf-8 -*-
"""12/14 20時 ユーザー「もう1つ高級～というやつもだした」＝高級車用ヘッドレスト＆腰用サポート（新商品）の記録。
入力: direct_neckseat_2000_raw.json（Meta の直読）・shop_product_neckseat_raw.json（Shopify の商品）・page_neckseat_text.txt（公開ページ）"""
import json, math
D = json.load(open('direct_neckseat_2000_raw.json'))['data']['data']['results'][0]
P = json.load(open('shop_product_neckseat_raw.json'))['data']['p']
ag = D['ad_groups'][0]; ad = ag['ads'][0]; cr = ad['creative']
fs = cr['degrees_of_freedom_spec']['creative_features_spec']
V = P['variants']['nodes']
price = float(V[0]['price']); cost = float(V[0]['inventoryItem']['unitCost']['amount'])
assert all(float(v['price']) == price and float(v['inventoryItem']['unitCost']['amount']) == cost for v in V)
gp = price - cost; gr = gp / price
out = []
pr = out.append
pr('■ 高級車用ヘッドレスト＆腰用サポート（新商品・12/14）')
pr(f"Meta: キャンペーン {D['campaign_id']}（{D['status']}・{D['platform_details']['delivery_status']}）・広告セット {ag['ad_group_id']}・日予算 {ag['daily_budget']}・開始 {ag['platform_settings']['start_time']}")
pr(f"広告A {ad['id']}（{ad['status']}・審査 {ad['review']['status']}）・creative {ad['creative_id']}・動画 {cr['video_title']}（asset {cr['asset_id']}）")
post = [s['post'][0] for s in ad['platform_settings']['tracking_specs'] if 'post' in s][0]
pr(f"投稿 {post}・ボタン {cr['call_to_action']}・リンク先 {cr['final_urls'][0]}")
pr(f"見出し {len(cr['headlines'])}本・本文 {len(cr['descriptions'])}本（1本目の見出し: {cr['headlines'][0]}）")
for k in ['product_extensions', 'product_browsing', 'advantage_plus_creative', 'ads_with_benefits', 'site_extensions', 'creative_stickers']:
    pr(f"  {k}: {fs[k]['enroll_status']}")
pr(f"Shopify: 商品 {P['id'].split('/')[-1]}・作成 {P['createdAt']}（UTC）・公開 {P['publishedAt']}（UTC）・{P['status']}・テンプレート {P['templateSuffix']}・在庫 {P['totalInventory']}")
for v in V: pr(f"  {v['title']}: {int(float(v['price'])):,}円（比較価格 {v['compareAtPrice']}）・原価 {int(float(v['inventoryItem']['unitCost']['amount'])):,}・在庫 {v['inventoryQuantity']}")
pr(f"1個の粗利 {gp:,.0f}円（粗利率 {gr:.1%}・原価率 {cost/price:.1%}）")
T = open('page_neckseat_text.txt', encoding='utf-8').read()
pr(f"公開ページ: ほかの商品の名前 なし（page_check.js の出力）・「全車種対応」の記載 {T.count('全車種対応')}か所・取り付けは純正ヘッドレストにベルトで留める形")
pr('■ 見る線')
pr(f"事故停止（基準6・粗利×3）{gp*3:,.0f}円／返事待ちの案（粗利×1.5）{gp*1.5:,.0f}円")
for m in (1.25, 1.5, 1.86, 1.94):
    pr(f"  倍率 {m}: 広告費1万円あたり {m*10000/gp:.2f}個")
mr = 1 / (1 - 0.30 / gr)
pr(f"利益率30% に要る倍率 {mr:.2f}")
pr(f"来た1人から残る粗利 170円なら 来た {gp/170:.1f}人に1個／1人呼ぶ値段 136円なら倍率 1.25 に来た {gp/(1.25*136):.1f}人に1個")
pr('2日目の確認 12/16 朝（12/15 の終日まで）・丸2日 12/17 朝・7日 12/21 朝（12/14〜12/20）・3-A は 12/16 朝から')
open('record_neckseat_1214.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
