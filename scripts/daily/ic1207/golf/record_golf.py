# 12/07 15:03 右打ち用グリップトレーナーの出稿と、10:40 ナノガラス爪やすりの予算の変更の記録（変更履歴・直読・Shopify の取得そのまま）
import json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
J = lambda f: json.load(open(D + f, encoding='utf-8'))
H = J('meta_history_1207utc_1504_raw.json')['data']['data']['results']['platform_change_list']
jst = lambda t: f"{(int(t[11:13]) + 9) % 24:02d}:{t[14:16]}:{t[17:19]}"
c = J('direct_golf_1505_raw.json')['data']['data']['results'][0]; g = c['ad_groups'][0]; ad = g['ads'][0]; cr = ad['creative']
pr = next(x for x in J('products_recent_1504_raw.json')['data']['products']['nodes'] if x['id'].endswith('/15617305510130'))
V = pr['variants']['nodes']
assert len({v['price'] for v in V}) == 1 and len({v['inventoryItem']['unitCost']['amount'] for v in V}) == 1
price, cost = int(V[0]['price']), round(float(V[0]['inventoryItem']['unitCost']['amount'])); gp = price - cost
en = [x['name'] for x in J('campaigns_enabled_1506_raw.json')['data']['data']['results']]
L = []; P = L.append
P('■ 右打ち用グリップトレーナー（新商品・ゴルフ＝LOOTY で初めての種類）')
for h in sorted(H, key=lambda x: x['timestamp']):
    if h['campaign_name'] in ('右打ち用グリップトレーナー', 'A'):
        P(f"  {jst(h['timestamp'])} {h['operation']}（{h['application_name']}）")
P(f"  キャンペーン {c['campaign_id']}・広告セット {g['ad_group_id']}・日予算 {g['daily_budget']:,}・広告A {ad['id']}（新規）・creative {ad['creative_id']}・動画 {cr['video_title']}（asset {cr['asset_id']}）・ボタン {cr['call_to_action']}・審査 {ad['review']['status']}（15:05 の直読）")
fs = cr['degrees_of_freedom_spec']['creative_features_spec']; txt = ''.join(cr['headlines'] + cr['descriptions'])
P(f"  見出し {len(cr['headlines'])}本（{cr['headlines'][0]}）／本文 {len(cr['descriptions'])}本（ほかの商品の名前: {sum(w in txt for w in ('ワイパー', 'ガラス', 'ナノ', 'サンバイザー', 'インソール', 'ノーズ', 'クリップ', '茶こし', '爪'))}）・リンク先 {cr['final_urls'][0]}")
P(f"  商品の拡張 {fs['product_extensions']['enroll_status']}・商品閲覧 {fs['product_browsing']['enroll_status']}・Advantage+ クリエイティブ {fs['advantage_plus_creative']['enroll_status']}・creative_stickers {fs['creative_stickers']['enroll_status']}・text_translation {fs['text_translation']['enroll_status']}")
P(f"  Shopify: 商品 {pr['id'].split('/')[-1]}・handle {pr['handle']}・{pr['createdAt']} 登録・{pr['publishedAt']} 公開（UTC）・{pr['status']}・テンプレート {pr['templateSuffix']}・色 {len(V)}つ（{'／'.join(v['title'] for v in V)}・全部 販売可）・在庫 {pr['totalInventory']:,}")
P(f"  売価 {price:,}（比較 {V[0]['compareAtPrice']}）・原価 {cost:,}（{cost/price:.1%}）・1個の粗利 {gp:,}（{gp/price:.1%}）")
P(f"  見る線: 事故停止 {gp*3:,}円・広告費1万円あたり 1.25＝{1.25e4/gp:.1f}個・1.5＝{1.5e4/gp:.1f}・1.86＝{1.86e4/gp:.1f}・1.94＝{1.94e4/gp:.1f}・利益率 30% に要る倍率 {1/(1-0.30/(gp/price)):.2f}・日予算 8,000 で利益 1万円/日 に要る倍率 {1+10000/8000:.2f}")
P(f"  1人呼ぶ値段が 136円（11/25〜12/05 に出した新しい広告の合計）なら、倍率 1.25 は {gp/1.25/136:.0f}人に1個・1.5 は {gp/1.5/136:.0f}人に1個")
P('  2日目の確認 12/09 朝（12/08 の終日まで）・丸2日の通算 12/10 朝・7日 12/14 朝（12/07〜12/13）・3-A は 12/09 朝から毎朝')
P('  公開ページ（iPhone 13・計測の通信は止めた・page_golf_text.txt）: ほかの商品の名前 0・3,980円・「カートに追加する」は押せる・「左打ち用ではありません」の質問欄あり')
P('■ ナノガラス爪やすり（今朝の一覧は 4-2 で 11,000→8,000）')
for h in sorted(H, key=lambda x: x['timestamp']):
    if h['campaign_name'] == 'ナノガラス爪やすり' and h['operation'] == 'UPDATE_AD_SET_BUDGET':
        P(f"  {jst(h['timestamp'])} {h['change_values']['old_value']['old_value']:,} → {h['change_values']['new_value']['new_value']:,}（{h['application_name']}）。次に動かせるのは 12/10 から")
P(f"■ 配信中 {len(en)}キャンペーン（15:06 の直読）: " + '・'.join(en))
P('■ 日予算の合計 177,000（12/07 10:37 の停止のあと）→ 爪やすり −2,000 → 175,000 → 右打ち用グリップトレーナー +8,000 → 183,000')
open(D + 'record_golf.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))
