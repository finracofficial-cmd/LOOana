# -*- coding: utf-8 -*-
"""12/20 21:47 伸縮式2WAY洗車モップの出稿を確かめて記録する（変更履歴・直読・Shopify の商品・公開ページ）。"""
import json, csv
R = '/home/user/LOOana/'; D = R + 'scripts/daily/ic1220/mop/'
H = json.load(open(D + 'meta_history_1220utc_2150_raw.json', encoding='utf-8'))['data']['data']['results']['platform_change_list']
cg = [x for x in H if x['operation'] == 'CREATE_CAMPAIGN_GROUP' and x['campaign_name'] == '伸縮式2WAY洗車モップ']
assert len(cg) == 1 and cg[0]['campaign_id'] == '52593963428612' and cg[0]['timestamp'] == '2026-12-20T12:47:29+0000'
aset = [x for x in H if x['operation'] == 'CREATE_AD_SET' and x['campaign_id'] == '52593963428812']
assert len(aset) == 1 and aset[0]['change_values']['new_value']['new_value'] == 8000
assert any(x['operation'] == 'CREATE_AD' and x['campaign_id'] == '52593963462012' for x in H)
assert all(x['actor_name'] in ('ユーザー', 'Meta') for x in H)
C = json.load(open(D + 'direct_mop_2150_raw.json', encoding='utf-8'))['data']['data']['results'][0]
assert C['status'] == 'ENABLED' and C['platform_details']['delivery_status'] == 'ACTIVE'
ag = C['ad_groups'][0]; ad = ag['ads'][0]; cr = ad['creative']
assert ag['daily_budget'] == 8000 and ad['id'] == '52593963462012' and ad['review']['status'] == 'IN_REVIEW'
assert cr['call_to_action'] == 'SHOP_NOW' and cr['final_urls'][0].endswith('/products/car-long-handled-telescopic-soft-bristle-car-wash-mop')
assert len(cr['headlines']) == 6 and len(cr['descriptions']) == 5
fs = cr['degrees_of_freedom_spec']['creative_features_spec']
st = lambda k: fs[k]['enroll_status'].replace('OPT_IN', 'ON').replace('OPT_OUT', 'OFF')
txt_ad = ' '.join(cr['headlines'] + cr['descriptions'])
oth = [w for w in ['伸縮ガラスクリーナー', 'ワイパー', '車載ホルダー', 'インソール', 'サンバイザー', 'マルチクリーナー', '脱毛パッド', '美顔器', 'スピンスクラバー', '撥水', 'ワックス'] if w in txt_ad]
assert not oth, oth
S = json.load(open(D + 'shop_mop_2150_raw.json', encoding='utf-8'))['data']['productByIdentifier']
v = S['variants']['nodes'][0]
assert S['status'] == 'ACTIVE' and v['price'] == '5980' and float(v['inventoryItem']['unitCost']['amount']) == 2035.0 and len(S['variants']['nodes']) == 1
T = open(D + 'page_mop_text.txt', encoding='utf-8').read()
for w in ['最長140cm', '90°可動ヘッド', 'マイクロファイバー', '吸水性のあるマイクロファイバー', '約56〜140cm', '約30×17.5cm', '¥5,980', '¥10,764', '¥15,249', 'カートに追加する']:
    assert w in T, w
others = [w for w in ['伸縮ガラスクリーナー', 'ワイパー', '車載ホルダー', 'インソール', 'サンバイザー', 'マルチクリーナー', '脱毛パッド', '美顔器', 'スピンスクラバー', '撥水', 'ワックス洗車ブラシ'] if w in T]
assert not others, others
# 日予算の合計（budget-snapshots を頭から読み直す。日付のラベルが変わったら、その日の全部の行で入れ直す）
cur = {}; day = None
for r in csv.DictReader(open(R + 'data/budget-snapshots.csv', encoding='utf-8')):
    lab = r['snapshot_date']; k = (r['campaign'], r['adset'])
    if lab[-1].isdigit() and lab != day: day = lab; cur = {}
    if lab in ('2026-12-20b',): continue
    cur[k] = int(r['daily_budget'] or 0)
before = sum(cur.values())
LAB = '2026-12-20b'
assert before == 152000, before
price, cost = 5980, 2035; gp = price - cost; rate = gp / price
out = ['■ 伸縮式2WAY洗車モップ（12/20 21:47 作成・Power Editor・21:5x は審査中）',
  f"キャンペーン 52593963428612・広告セット 52593963428812・日予算 8,000・広告A 52593963462012（新規）・creative {ad['creative_id']}・動画 asset {cr['asset_id']}・投稿 122169120231157201",
  f"見出し6本・本文5本は全部この商品の文（ほかの商品の名前なし）・ボタン 購入する・リンク先はこの商品のページ・商品の拡張 {st('product_extensions')}・商品閲覧 {st('product_browsing')}・Advantage+ クリエイティブ {st('advantage_plus_creative')}・ads_with_benefits {st('ads_with_benefits')}・site_extensions {st('site_extensions')}・ショップ ON",
  f"Shopify 商品 15681252032754（12/20 21:19 登録・21:31 公開・テンプレート {S['templateSuffix']}・在庫 {S['totalInventory']:,}・バリエーション1つ）・売価 {price:,}（比較対照 12,800）・原価 {cost:,}（{cost/price:.1%}＝選ぶ条件の 25%〔{price*0.25:,.0f}円〕を {cost-price*0.25:,.0f}円超える）・1個の粗利 {gp:,}",
  '公開ページ（iPhone 13・計測とカートの通信は止めた・カートは押していない）: HTTP 200・5,980円・2個 10,764・3個 15,249・「カートに追加する」は押せる状態・ほかの商品の名前なし・広告の文の数字（最長140cm・90°可動ヘッド・吸水性のあるマイクロファイバー）はページにある・約56〜140cm（4段）・ヘッド約30×17.5cm・水洗いでくり返し使える・トランクに収納・スクリプトのエラー 4（前からの20分タイマーの分）',
  'ページに無いもの: 重さ・替えのモップ（パッド）の有無（交換の文字なし）',
  f"止める線（基準6・粗利×1.5）{gp*1.5:,.0f}円・広告費1万円あたり 1.25＝{12500/gp:.2f}個・1.5＝{15000/gp:.2f}・1.86＝{18600/gp:.2f}・1.94＝{19400/gp:.2f}",
  f"利益率 30% に要る倍率 {1/(1-0.30/rate):.2f}・日予算 8,000 で利益 1万円/日 に要る倍率 2.25・来た1人から残る粗利 170円なら来た {gp/170:.1f}人に1個",
  '12/20 の配信は 21時台の終わりから2時間ほど＝数えない。2日目の確認 12/22 朝（12/21 の終日まで）・丸2日 12/23 朝・7日 12/27 朝（12/20〜12/26）・3-A は 12/22 朝から',
  '種類: 車まわり「洗う・拭く」（10/1 以降の当たりがいちばん多い種類）。年末の洗車の山（外の記事では 12/29〜1/4）の前。値段 5,980円・原価率 34% は当たりの形（3,980円前後・25% 以下）から外れる',
  f'日予算の合計 {before:,} → {before+8000:,}（budget-snapshots {LAB}）']
F = R + 'data/budget-snapshots.csv'
txt = open(F, encoding='utf-8').read()
if LAB not in txt:
    open(F, 'a', encoding='utf-8').write(f'{LAB},伸縮式2WAY洗車モップ,伸縮式2WAY洗車モップ,8000\n')
open(D + 'record_mop_1220.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
