# -*- coding: utf-8 -*-
"""12/21 17:44 ホットビューラーの出稿を確かめて記録する（変更履歴・直読・Shopify の商品・公開ページ）。"""
import json, csv
R = '/home/user/LOOana/'; D = R + 'scripts/daily/ic1221/beauler/'
H = json.load(open(D + 'meta_history_1221utc_0845_raw.json', encoding='utf-8'))['data']['data']['results']['platform_change_list']
cg = [x for x in H if x['operation'] == 'CREATE_CAMPAIGN_GROUP' and x['campaign_name'] == 'ホットビューラー']
assert len(cg) == 1 and cg[0]['campaign_id'] == '52594099103412' and cg[0]['timestamp'] == '2026-12-21T08:44:52+0000'
aset = [x for x in H if x['operation'] == 'CREATE_AD_SET' and x['campaign_id'] == '52594099103212']
assert len(aset) == 1 and aset[0]['change_values']['new_value']['new_value'] == 8000
assert any(x['operation'] == 'CREATE_AD' and x['campaign_id'] == '52594099333012' for x in H)
assert all(x['actor_name'] in ('ユーザー', 'Meta') for x in H)
C = json.load(open(D + 'direct_beauler_1745_raw.json', encoding='utf-8'))['data']['data']['results'][0]
assert C['status'] == 'ENABLED' and C['platform_details']['delivery_status'] == 'ACTIVE'
ag = C['ad_groups'][0]; ad = ag['ads'][0]; cr = ad['creative']
assert ag['daily_budget'] == 8000 and ad['id'] == '52594099333012' and ad['review']['status'] == 'IN_REVIEW'
assert cr['call_to_action'] == 'SHOP_NOW' and cr['final_urls'][0].endswith('/products/cross-border-kimjeong-electric-eyelash-curler-portable')
assert len(cr['headlines']) == 6 and len(cr['descriptions']) == 5
fs = cr['degrees_of_freedom_spec']['creative_features_spec']
st = lambda k: fs[k]['enroll_status'].replace('OPT_IN', 'ON').replace('OPT_OUT', 'OFF')
txt_ad = ' '.join(cr['headlines'] + cr['descriptions'])
oth = [w for w in ['ガラスクリーナー', 'ワイパー', '車載ホルダー', 'インソール', 'サンバイザー', 'マルチクリーナー', '脱毛パッド', '美顔器', 'スピンスクラバー', '撥水', 'ドアポケット', 'トランク'] if w in txt_ad]
assert not oth, oth
car = sum(d.count('🚗') for d in cr['descriptions'])
S = json.load(open(D + 'shop_beauler_1745_raw.json', encoding='utf-8'))['data']['p']
vs = S['variants']['nodes']
assert S['status'] == 'ACTIVE' and len(vs) == 4 and all(v['price'] == '3980' and float(v['inventoryItem']['unitCost']['amount']) == 961.0 for v in vs)
T = open(D + 'page_beauler_text.txt', encoding='utf-8').read()
for w in ['40℃・50℃・60℃', '34mm', 'シリコン', 'レバー', '300mAh', '3分自動OFF', 'Type-C', '約4×10.5cm', '7,164', '10,149', 'カートに追加する']:
    assert w in T, w
assert 'やけど' not in T and '火傷' not in T and '注意' not in T
cur = {}; day = None
for r in csv.DictReader(open(R + 'data/budget-snapshots.csv', encoding='utf-8')):
    lab = r['snapshot_date']; k = (r['campaign'], r['adset'])
    if lab[-1].isdigit() and lab != day: day = lab; cur = {}
    if lab in ('2026-12-21c',): continue
    cur[k] = int(r['daily_budget'] or 0)
before = sum(cur.values())
LAB = '2026-12-21c'
assert before == 147000, before
price, cost = 3980, 961; gp = price - cost; rate = gp / price
out = ['■ ホットビューラー（12/21 17:44 作成・Power Editor・17:4x は審査中）',
  f"キャンペーン 52594099103412・広告セット 52594099103212・日予算 8,000・広告A 52594099333012（新規）・creative {ad['creative_id']}・動画 {cr['video_title']}（asset {cr['asset_id']}）",
  f"見出し6本・本文5本は全部この商品の文（ほかの商品の名前なし）・ボタン 購入する・リンク先はこの商品のページ・商品の拡張 {st('product_extensions')}・商品閲覧 {st('product_browsing')}・Advantage+ クリエイティブ {st('advantage_plus_creative')}・ads_with_benefits {st('ads_with_benefits')}・site_extensions {st('site_extensions')}",
  f"本文5本のうち {car} 本の終わりに 🚗（車の絵文字）が付いている＝車の商品の広告から写した形とみられる（1度だけ伝えた）",
  f"Shopify 商品 15683279323378（12/21 16:36 登録・17:33 公開・テンプレート {S['templateSuffix']}・在庫 {S['totalInventory']:,}・4色〔オレンジ・ピンク・パープル・ホワイト〕全部 3,980円・比較対照 12,800）・原価 {cost:,}（{cost/price:.1%}＝選ぶ条件の 25%〔995円〕以内）・1個の粗利 {gp:,}（{rate:.1%}）",
  '公開ページ（iPhone 13・計測とカートの通信は止めた・カートは押していない）: HTTP 200・3,980円・2個 7,164・3個 10,149・「カートに追加する」は押せる状態・ほかの商品の名前なし・広告の文の数字（40℃・50℃・60℃の3段階・幅34mm・シリコンパッド・レバー）はページにある・300mAh バッテリー・3分で自動OFF・Type-C 充電・約4×10.5cm・ページのエラー4件は前からの20分タイマー',
  'ページに無いもの: やけど・使い方の注意の文（「やけど」「火傷」「注意」の文字が0。目元に熱を当てる物なので、問い合わせ・苦情になりうる点として1度だけ伝えた）',
  f"止める線（基準6・粗利×1.5）{gp*1.5:,.0f}円・広告費1万円あたり 1.25＝{12500/gp:.2f}個・1.5＝{15000/gp:.2f}・1.86＝{18600/gp:.2f}・1.94＝{19400/gp:.2f}",
  f"利益率 30% に要る倍率 {1/(1-0.30/rate):.2f}・日予算 8,000 で利益 1万円/日 に要る倍率 2.25・来た1人から残る粗利 170円なら来た {gp/170:.1f}人に1個",
  '12/21 の配信は 17時台の終わりから＝数えない。2日目の確認 12/23 朝（12/22 の終日まで）・丸2日 12/24 朝・7日 12/28 朝（12/21〜12/27）・3-A は 12/23 朝から',
  '種類: 美容・身だしなみ（12/13 の表では 0/6 本が当たり）。値段 3,980円・原価率 24% は当たりの形の側。2個使う理由は弱い（家族・旅行用くらい）',
  f'日予算の合計 {before:,} → {before+8000:,}（budget-snapshots {LAB}）']
F = R + 'data/budget-snapshots.csv'
txt = open(F, encoding='utf-8').read()
if LAB not in txt:
    open(F, 'a', encoding='utf-8').write(f'{LAB},ホットビューラー,ホットビューラー,8000\n')
open(D + 'record_beauler_1221.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
