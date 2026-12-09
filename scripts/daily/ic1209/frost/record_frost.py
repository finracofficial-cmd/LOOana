# 12/09 11:45 車用フロントガラス凍結防止カバーの出稿の記録（変更履歴・直読・Shopify の取得そのまま）と、70本目の記事
import json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
J = lambda f: json.load(open(D + f, encoding='utf-8'))
H = J('meta_history_1208_1209utc_raw.json')['data']['data']['results']['platform_change_list']
jst = lambda t: f"{(int(t[11:13]) + 9) % 24:02d}:{t[14:16]}:{t[17:19]}"
c0 = J('direct_frost_1150_raw.json')['data']['data']['results'][0]
c = J('direct_frost_1205_raw.json')['data']['data']['results'][0]; g = c['ad_groups'][0]; ad = g['ads'][0]; cr = ad['creative']
pr = J('product_frost_1150_raw.json')['data']['productByIdentifier']; v = pr['variants']['nodes'][0]
price, cost = int(v['price']), round(float(v['inventoryItem']['unitCost']['amount'])); gp = price - cost
en = J('campaigns_enabled_1200_raw.json')['data']['data']['results']
art = J('article_created_1209_raw.json')['data']['articleCreate']['article']
L = []; P = L.append
P('■ 車用フロントガラス凍結防止カバー（新商品・車まわり〔冬の朝の窓〕）')
for h in sorted(H, key=lambda x: x['timestamp']):
    if h['campaign_id'] in (c['campaign_id'], g['ad_group_id'], ad['id']) or h.get('campaign_name') == c['name'] and h['timestamp'] >= '2026-12-09T02:4':
        P(f"  {jst(h['timestamp'])} {h['resource_type']} {h['operation']}（{h['application_name']}）")
P(f"  キャンペーン {c['campaign_id']}・広告セット {g['ad_group_id']}・日予算 {g['daily_budget']:,}・配信開始 {g['platform_settings']['start_time']}・広告A {ad['id']}（新規）・creative {ad['creative_id']}・動画 {cr['video_title']}（asset {cr['asset_id']}）・ボタン {cr['call_to_action']}")
P(f"  審査: 11:50 の直読 {c0['ad_groups'][0]['ads'][0]['review']['status']} → 12:0x の直読 {ad['review']['status']}・配信 {ad['delivery_status']}")
fs = cr['degrees_of_freedom_spec']['creative_features_spec']
txt = ''.join(cr['headlines'] + cr['descriptions'])
P(f"  見出し {len(cr['headlines'])}本／本文 {len(cr['descriptions'])}本（ほかの商品の名前: {sum(w in txt for w in ('ワイパー', 'クリーナー', 'ナノ', 'サンバイザー', 'インソール', 'ノーズ', 'クリップ', 'ホルダー', 'チェア', 'ディスペンサー', '爪'))}・LOTTY 表記 {txt.count('LOTTY')}）・リンク先 {cr['final_urls'][0]}")
P(f"  商品の拡張 {fs['product_extensions']['enroll_status']}（カルーセル {fs['product_extensions']['customizations']['pe_carousel']['enroll_status']}）・商品閲覧 {fs['product_browsing']['enroll_status']}・Advantage+ クリエイティブ {fs['advantage_plus_creative']['enroll_status']}・creative_stickers {fs['creative_stickers']['enroll_status']}・text_translation {fs['text_translation']['enroll_status']}")
P(f"  Shopify: 商品 {pr['id'].split('/')[-1]}・{pr['createdAt']} 登録・{pr['publishedAt']} 公開（UTC）・{pr['status']}・バリアント1つ・在庫 {v['inventoryQuantity']:,}・テンプレート {pr['templateSuffix']}・売価 {price:,}・原価 {cost:,}（{cost/price:.1%}＝選ぶ条件の 25%〔{price//4:,}円〕を {cost-price//4:,}円超える）・1個の粗利 {gp:,}（{gp/price:.1%}）")
P('  公開ページ（iPhone 13・計測の通信は止めた・page_frost_text.txt）: ほかの商品の名前なし・4,980円・2個 8,964／3個 12,699・「カートに追加する」は押せてカートに入った。商品ページの説明と広告の文に「マグネット」の文字は無く、5か所の内蔵マグネット・ミラー部分・左右の耳をドアに挟む固定は商品画像にだけある')
P(f"  見る線: 事故停止 {gp*3:,}円・広告費1万円あたり 1.25＝{1.25e4/gp:.1f}個・1.5＝{1.5e4/gp:.1f}・1.86＝{1.86e4/gp:.1f}・1.94＝{1.94e4/gp:.1f}・利益率 30% に要る倍率 {1/(1-0.30/(gp/price)):.2f}・日予算 8,000 で利益 1万円/日 に要る倍率 {1+10000/8000:.2f}・1人呼ぶ値段 136円なら 1.25 は {gp/1.25/136:.1f}人に1個")
P('  2日目の確認 12/11 朝（12/10 の終日まで）・丸2日の通算 12/12 朝・7日 12/16 朝（12/09〜12/15）・3-A は 12/11 朝から毎朝')
P(f"■ 商品紹介記事 70本目: {art['id'].split('/')[-1]}・公開 {art['publishedAt']}（UTC）・https://looty-japan.com/blogs/{art['blog']['handle']}/{art['handle']}（確かめた結果は verify_frost_article.txt）")
P(f"■ 配信中 {len(en)}キャンペーン: " + '・'.join(x['name'] for x in en))
open(D + 'record_frost.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))
