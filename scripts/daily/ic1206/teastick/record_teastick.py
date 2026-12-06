# 12/06 14:50 スライド式スティック茶こしの出稿と、14:44 ワイパーリフレッシュツールの停止の記録（変更履歴・直読・Shopify の取得そのまま）
import json, math, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
J = lambda f: json.load(open(D + f, encoding='utf-8'))
H = J('meta_history_1205_1206utc_1452_raw.json')['data']['data']['results']['platform_change_list']
jst = lambda t: f"{(int(t[11:13]) + 9) % 24:02d}:{t[14:16]}:{t[17:19]}"
c = J('direct_teastick_1453_raw.json')['data']['data']['results'][0]; g = c['ad_groups'][0]; ad = g['ads'][0]; cr = ad['creative']
pr = J('product_teastick_1455_raw.json')['data']['productByIdentifier']; v = pr['variants']['nodes'][0]
price, cost = int(v['price']), round(float(v['inventoryItem']['unitCost']['amount'])); gp = price - cost
en = J('campaigns_enabled_1452_raw.json')['data']['data']['results']
L = []; P = L.append
P('■ スライド式スティック茶こし（新商品・台所の道具）')
for h in sorted(H, key=lambda x: x['timestamp']):
    if h['campaign_name'] in ('スライド式スティック茶こし', 'A') and h['timestamp'] >= '2026-12-06T05:4':
        P(f"  {jst(h['timestamp'])} {h['operation']}（{h['application_name']}）")
P(f"  キャンペーン {c['campaign_id']}・広告セット {g['ad_group_id']}・日予算 {g['daily_budget']:,}・広告A {ad['id']}（新規）・creative {ad['creative_id']}・動画 {cr['video_title']}（asset {cr['asset_id']}）・ボタン {cr['call_to_action']}・審査 {ad['review']['status']}（14:53 の直読）")
fs = cr['degrees_of_freedom_spec']['creative_features_spec']
P(f"  見出し {len(cr['headlines'])}本／本文 {len(cr['descriptions'])}本（ほかの商品の名前: {sum(w in ''.join(cr['headlines'] + cr['descriptions']) for w in ('ワイパー', 'ガラス', 'ナノ', 'サンバイザー', 'インソール', 'ノーズ', 'クリップ'))}）・リンク先 {cr['final_urls'][0]}")
P(f"  商品の拡張 {fs['product_extensions']['enroll_status']}・商品閲覧 {fs['product_browsing']['enroll_status']}・Advantage+ クリエイティブ {fs['advantage_plus_creative']['enroll_status']}・text_translation {fs['text_translation']['enroll_status']}")
P(f"  Shopify: 商品 {pr['id'].split('/')[-1]}・{pr['createdAt']} 登録（UTC）・{pr['status']}・バリアント「{v['title']}」1つ・在庫 {v['inventoryQuantity']:,}・テンプレート {pr['templateSuffix']}・売価 {price:,}・原価 {cost:,}（{cost/price:.1%}）・1セット（2個入り）の粗利 {gp:,}（{gp/price:.1%}）")
P(f"  見る線: 事故停止 {gp*3:,}円・広告費1万円あたり 1.25＝{1.25e4/gp:.1f}セット・1.5＝{1.5e4/gp:.1f}・1.86＝{1.86e4/gp:.1f}・1.94＝{1.94e4/gp:.1f}・利益率 30% に要る倍率 {1/(1-0.30/(gp/price)):.2f}・日予算 8,000 で利益 1万円/日 に要る倍率 {1+10000/8000:.2f}")
P('  2日目の確認 12/08 朝（12/07 の終日まで）・丸2日の通算 12/09 朝・7日 12/13 朝（12/06〜12/12）・3-A は 12/08 朝から毎朝')
P('■ ワイパーリフレッシュツール 停止')
for h in H:
    if h['campaign_name'] == 'ワイパーリフレッシュツール': P(f"  {jst(h['timestamp'])} {h['operation']} {h['change_values'].get('old_value')} → {h['change_values'].get('new_value')}（{h['application_name']}）")
m = [x.split(',') for x in J('meta_refresh_tea_1202_1206_raw.json')['data']['data'].split('\n')[1:]]
m = [[x.strip() for x in r] for r in m if 'リフレッシュ' in r[1]]
a = sum(int(r[2]) for r in m); im = sum(int(r[3]) for r in m); ck = sum(int(r[4]) for r in m); atc = sum(int(r[5]) if r[5] != 'null' else 0 for r in m)
S = J('sales_refresh_1202_1206_raw.json')['data']['s']['tableData']['rows']
o = sum(int(r['orders']) for r in S); gr = sum(int(r['gross_sales']) for r in S); dc = -sum(int(r['discounts']) for r in S); q = gr // price if False else sum(int(r['net_items_sold']) for r in S)
assert gr % 3980 == 0 and gr // 3980 == q, (gr, q)
sal = gr - dc; RC = 617; prof = sal - q * RC - a
P('  日ごと（Meta 広告費・クリック／Shopify 注文）: ' + '・'.join(f"{r[0][5:]} {int(r[2]):,}円・{r[4]}クリック・{next((x['orders'] for x in S if x['day'] == r[0]), '0')}注文" for r in m))
P(f"  出してから（12/02 19:35〜12/06 14:44・12/06 は fresh の取得）: 広告費 {a:,}・表示 {im:,}・{ck}クリック（クリック率 {ck/im:.2%}・クリック1回 {a/ck:.0f}円）・カート（Meta）{atc}・{o}注文 {q}セット・売上 {sal:,}・倍率 {(sal-q*RC)/a:.2f}・利益 {prof:+,}")
P(f"  クリック1回の粗利 {(sal-q*RC)/ck:.0f}円 ↔ クリック1回 {a/ck:.0f}円。12/06 は 0時〜14:44 に 5,612円・39クリック・注文 0")
P(f"■ 配信中 {len(en)}キャンペーン: " + '・'.join(x['name'] for x in en))
open(D + 'record_teastick.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))
