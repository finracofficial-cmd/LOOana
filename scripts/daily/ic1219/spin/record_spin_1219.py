# -*- coding: utf-8 -*-
"""12/19 16:37 電動スピンスクラバーの出稿を確かめて記録する（変更履歴・直読・Shopify の商品・公開ページ）。"""
import json, csv, collections
R = '/home/user/LOOana/'; D = R + 'scripts/daily/ic1219/spin/'
H = json.load(open(D + 'meta_history_1219utc_1640_raw.json', encoding='utf-8'))['data']['data']['results']['platform_change_list']
cg = [x for x in H if x['operation'] == 'CREATE_CAMPAIGN_GROUP' and x['campaign_name'] == '電動スピンスクラバー']
assert len(cg) == 1 and cg[0]['campaign_id'] == '52593798714612' and cg[0]['timestamp'] == '2026-12-19T07:37:09+0000'
aset = [x for x in H if x['operation'] == 'CREATE_AD_SET' and x['campaign_id'] == '52593798715012']
assert len(aset) == 1 and aset[0]['change_values']['new_value']['new_value'] == 8000
assert any(x['operation'] == 'CREATE_AD' and x['campaign_id'] == '52593798792412' for x in H)
C = json.load(open(D + 'direct_spin_1640_raw.json', encoding='utf-8'))['data']['data']['results'][0]
assert C['status'] == 'ENABLED' and C['platform_details']['delivery_status'] == 'ACTIVE'
ag = C['ad_groups'][0]; ad = ag['ads'][0]; cr = ad['creative']
assert ag['daily_budget'] == 8000 and ad['id'] == '52593798792412' and ad['review']['status'] == 'IN_REVIEW'
assert cr['call_to_action'] == 'SHOP_NOW' and cr['final_urls'][0].endswith('/products/long-handle-telescopic-multi-functional-electric-household-cleaning-brush')
assert len(cr['headlines']) == 6 and len(cr['descriptions']) == 6
fs = cr['degrees_of_freedom_spec']['creative_features_spec']
st = lambda k: fs[k]['enroll_status'].replace('OPT_IN', 'ON').replace('OPT_OUT', 'OFF')
S = json.load(open(D + 'shop_spin_1640_raw.json', encoding='utf-8'))['data']['products']['nodes'][0]
v = S['variants']['nodes'][0]
assert S['status'] == 'ACTIVE' and v['price'] == '7980' and float(v['inventoryItem']['unitCost']['amount']) == 2605.0 and len(S['variants']['nodes']) == 1
T = open(D + 'page_spin_text.txt', encoding='utf-8').read()
for w in ['最大500回転/分', '7種類の交換ヘッド', '2段階', 'USB充電式', 'LEDディスプレイ', '着脱式ロングハンドル', '¥7,980', '¥14,364', '¥20,349']:
    assert w in T, w
others = [w for w in ['伸縮ガラスクリーナー', 'ワイパー', '車載ホルダー', 'インソール', 'サンバイザー', 'マルチクリーナー', '脱毛パッド', '美顔器', 'シャワーヘッド', '撥水'] if w in T]
assert not others, others
# 日予算の合計（budget-snapshots を頭から読み直す）
stt = {}
for r in csv.DictReader(open(R + 'data/budget-snapshots.csv', encoding='utf-8')):
    lab = r['snapshot_date']
    if lab[-1].isdigit() and lab not in stt: stt[lab] = {}
    stt.setdefault(lab, {})
labs = []
for r in csv.DictReader(open(R + 'data/budget-snapshots.csv', encoding='utf-8')):
    labs.append(r)
cur = {}; day = None
for r in labs:
    lab = r['snapshot_date']; k = (r['campaign'], r['adset'])
    if lab[-1].isdigit():
        if lab != day: day = lab; cur = {}
    cur[k] = int(r['daily_budget'] or 0)
before = sum(cur.values())
LAB = '2026-12-19d'
assert before == 147000, before
price, cost = 7980, 2605; gp = price - cost; rate = gp / price
out = ['■ 電動スピンスクラバー（12/19 16:37 作成・Power Editor・16:4x は審査中）',
  f"キャンペーン 52593798714612・広告セット 52593798715012・日予算 8,000・広告A 52593798792412（新規）・creative {ad['creative_id']}・動画 asset {cr['asset_id']}・投稿 122168998041157201",
  f"見出し6本・本文6本は全部この商品の文（ほかの商品の名前なし）・ボタン 購入する・リンク先はこの商品のページ・商品の拡張 {st('product_extensions')}・商品閲覧 {st('product_browsing')}・Advantage+ クリエイティブ {st('advantage_plus_creative')}・ads_with_benefits {st('ads_with_benefits')}・site_extensions {st('site_extensions')}・creative_stickers {st('creative_stickers')}・ショップ ON",
  f"Shopify 商品 15676287484146（12/19 15:51 登録・16:21 公開・テンプレート {S['templateSuffix']}・在庫 {S['totalInventory']:,}・バリエーション1つ）・売価 {price:,}（比較対照 19,800）・原価 {cost:,}（{cost/price:.1%}＝選ぶ条件の 25%〔{price*0.25:,.0f}円〕を {cost-price*0.25:,.0f}円超える）・1個の粗利 {gp:,}（{rate:.1%}）",
  '公開ページ（iPhone 13・計測とカートの通信は止めた・カートは押していない）: HTTP 200・7,980円・2個 14,364・3個 20,349・「カートに追加する」は押せる状態・ほかの商品の名前なし・広告の文の数字（最大500回転/分〔通常400〕・7種類の交換ヘッド・2段階・USB充電式・LEDディスプレイ・着脱式ロングハンドル）はページにある',
  'ページに無いもの: 防水の等級（IPX など）・電池の容量・1回の充電で使える時間（お風呂で使う物・充電式＝問い合わせになりうる点として1度だけ伝えた）',
  f"止める線（基準6・粗利×1.5）{gp*1.5:,.0f}円・広告費1万円あたり 1.25＝{12500/gp:.2f}個・1.5＝{15000/gp:.2f}・1.86＝{18600/gp:.2f}・1.94＝{19400/gp:.2f}",
  f"利益率 30% に要る倍率 {1/(1-0.30/rate):.2f}・日予算 8,000 で利益 1万円/日 に要る倍率 2.25・来た1人から残る粗利 170円なら来た {gp/170:.1f}人に1個（1個の粗利が大きいので、3,980円の商品〔約18人に1個〕より少ない売れ方でよい）",
  '2日目の確認 12/21 朝（12/20 の終日まで）・丸2日 12/22 朝・7日 12/26 朝（12/19〜12/25）・3-A は 12/21 朝から',
  f'日予算の合計 {before:,} → {before+8000:,}（budget-snapshots {LAB}）']
F = R + 'data/budget-snapshots.csv'
txt = open(F, encoding='utf-8').read()
if LAB not in txt:
    open(F, 'a', encoding='utf-8').write(f'{LAB},電動スピンスクラバー,電動スピンスクラバー,8000\n')
open(D + 'record_spin_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
