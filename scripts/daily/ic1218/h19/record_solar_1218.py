# -*- coding: utf-8 -*-
"""12/18 18:48 ソーラー充電式トランクセンサーライトの出稿を確かめて記録する（変更履歴・配信中の一覧・直読・Shopify の商品）。"""
import json
R = '/home/user/LOOana/'; D = R + 'scripts/daily/ic1218/h19/'
H = json.load(open(D + 'meta_history_1218utc_1945_raw.json', encoding='utf-8'))['data']['data']['results']['platform_change_list']
cg = [x for x in H if x['operation'] == 'CREATE_CAMPAIGN_GROUP' and x['campaign_name'] == 'ソーラー充電式トランクセンサーライト']
assert len(cg) == 1 and cg[0]['campaign_id'] == '52593614043412' and cg[0]['timestamp'] == '2026-12-18T09:48:40+0000'
asset = [x for x in H if x['operation'] == 'CREATE_AD_SET' and x['campaign_id'] == '52593614043212']
assert len(asset) == 1 and asset[0]['change_values']['new_value']['new_value'] == 8000
first = [x for x in H if x['operation'] == 'FIRST_DELIVERY_EVENT' and x['campaign_id'] == '52593614127212']
assert first and first[0]['timestamp'] == '2026-12-18T09:58:46+0000'
E = json.load(open(D + 'campaigns_enabled_1945_raw.json', encoding='utf-8'))['data']['data']['results']
assert len(E) == 13 and any(c['campaign_id'] == '52593614043412' for c in E)
C = json.load(open(D + 'direct_solar_1945_raw.json', encoding='utf-8'))['data']['data']['results'][0]
ag = C['ad_groups'][0]; ad = ag['ads'][0]; cr = ad['creative']
assert ag['daily_budget'] == 8000 and ad['review']['status'] == 'APPROVED' and ad['id'] == '52593614127212'
assert cr['call_to_action'] == 'SHOP_NOW' and cr['final_urls'][0].endswith('/products/solar-powered-auto-sensor-trunk-light-high-brightness-led-cargo-lamp-universal-car-rear-modification-lighting')
assert len(cr['headlines']) == 6 and len(cr['descriptions']) == 5
assert all('トランク' in t or '荷室' in t or 'LOOTY' in t for t in cr['descriptions'])
S = json.load(open(D + 'shop_h19_1218_raw.json', encoding='utf-8'))['data']['solar']['nodes'][0]
v = S['variants']['nodes'][0]
assert S['status'] == 'ACTIVE' and v['price'] == '4980' and float(v['inventoryItem']['unitCost']['amount']) == 1214.0
price, cost = 4980, 1214; gp = price - cost
out = ['■ ソーラー充電式トランクセンサーライト（12/18 18:48 作成・18:54 承認・18:58 最初の配信）',
  f"キャンペーン 52593614043412・広告セット 52593614043212・日予算 8,000・広告A 52593614127212・creative {ad['creative_id']}・動画 asset {cr['asset_id']}",
  f"見出し6本・本文5本は全部この商品の文・ボタン 購入する・商品の拡張 OFF・商品閲覧 OFF・Advantage+ クリエイティブ OFF・ads_with_benefits ON・site_extensions OFF・ショップ ON（WEBSITE_AND_SHOP）",
  f"Shopify 商品 15671957815538（12/18 17:51 登録・18:43 公開・テンプレート {S['templateSuffix']}・在庫 {S['totalInventory']:,}）・売価 {price:,}・原価 {cost:,}（{cost/price:.1%}）・1個の粗利 {gp:,}",
  f"止める線（基準6・粗利×1.5）{gp*1.5:,.0f}円・広告費1万円あたり 1.25＝{12500/gp:.2f}個・1.5＝{15000/gp:.2f}・1.86＝{18600/gp:.2f}・1.94＝{19400/gp:.2f}",
  f"利益率 30% に要る倍率 {1/(1-0.30/(gp/price)):.2f}・来た1人から残る粗利 170円なら来た {gp/170:.1f}人に1個",
  '2日目の確認 12/20 朝（12/19 の終日まで）・丸2日 12/21 朝・7日 12/25 朝（12/18〜12/24）・3-A は 12/20 朝から',
  f'日予算の合計 145,000 → 153,000・配信中 {len(E)}キャンペーン（budget-snapshots 2026-12-18d）']
F = R + 'data/budget-snapshots.csv'; LAB = '2026-12-18d'
txt = open(F, encoding='utf-8').read()
if LAB not in txt:
    open(F, 'a', encoding='utf-8').write(f'{LAB},ソーラー充電式トランクセンサーライト,ソーラー充電式トランクセンサーライト,8000\n')
open(D + 'record_solar_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
