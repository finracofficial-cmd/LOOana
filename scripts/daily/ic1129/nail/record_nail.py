# -*- coding: utf-8 -*-
"""11/29 18:4x「つめやすりを日予算8千円で追加」: 変更履歴（meta_history_1129utc_1845_raw.json）・直読（direct_nail_1846_raw.json）・
商品（product_nail_1847_raw.json）から、①budget-snapshots.csv に 2026-11-29b ②判定の線 を出す。金額・ID は取得ファイルから読む"""
import csv, os, json, collections, datetime
D = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D + '../../../..')
out = []
def P(s): print(s); out.append(s)
J = lambda ts: datetime.datetime.strptime(ts[:19], '%Y-%m-%dT%H:%M:%S') + datetime.timedelta(hours=9)
H = json.load(open(D + 'meta_history_1129utc_1845_raw.json'))['data']['data']['results']['platform_change_list']
c = json.load(open(D + 'direct_nail_1846_raw.json'))['data']['data']['results'][0]; assert len(c['ad_groups']) == 1; ag = c['ad_groups'][0]; assert len(ag['ads']) == 1; ad = ag['ads'][0]; cr = ad['creative']
mk = [h for h in H if h['operation'] == 'CREATE_AD_SET' and h['campaign_name'] == c['name']]; assert len(mk) == 1 and mk[0]['change_values']['new_value']['new_value'] == ag['daily_budget']
t0 = J(mk[0]['timestamp'])
assert any(h['operation'] == 'CREATE_CAMPAIGN_GROUP' and h['campaign_id'] == c['campaign_id'] for h in H) and any(h['operation'] == 'CREATE_AD' and h['campaign_id'] == ad['id'] for h in H)   # キャンペーンも広告も新規（複製ではない）
# 08:32 の記録より後の操作: 13:17・13:35 の再審査（記録済み）・爪やすりの出稿・課金だけか
oth = [h for h in H if J(h['timestamp']) > datetime.datetime(2026, 11, 29, 8, 32) and h['campaign_name'] not in (c['name'], ad['name'], 'LOOTY SHOP')]
assert not oth, [(J(h['timestamp']), h['campaign_name'], h['operation']) for h in oth]
re_rv = [h for h in H if h['operation'] == 'UPDATE_AD_RUN_STATUS']; assert len(re_rv) == 4   # 13:17〜13:37 の再審査4件（recheck_1129.txt）
bill = [h for h in H if h['operation'] == 'AD_ACCOUNT_BILLING_CHARGE']
pr = json.load(open(D + 'product_nail_1847_raw.json'))['data']['products']['nodes']; assert len(pr) == 1; pr = pr[0]; assert pr['handle'] == cr['final_urls'][0].split('/')[-1]
v = pr['variants']['nodes']; prices = {int(float(x['price'])) for x in v}; assert len(prices) == 1; price = prices.pop(); costs = {x['title']: int(float(x['inventoryItem']['unitCost']['amount'])) for x in v}; hi = max(costs.values())
inv = {x['title']: x['inventoryQuantity'] for x in v}
f = cr['degrees_of_freedom_spec']['creative_features_spec']; txt = cr['headlines'] + cr['descriptions']
othw = [w for w in ('ノーズ', 'フック', 'インソール', 'ワイパー', 'ガラスクリーナー', 'スマホホルダー', 'ブラシ', 'クッション', 'サンバイザー', 'クロス', 'フィルム', '脱毛') if any(w in t for t in txt)]
own = sum(1 for t in cr['descriptions'] if '爪' in t)
P(f"■ 出稿（変更履歴・{t0:%m/%d %H:%M}）: キャンペーン {c['name']}（{c['campaign_id']}・新規）・広告セット {ag['ad_group_id']}・日予算 {ag['daily_budget']:,}円・広告{ad['name']}（{ad['id']}・新規）・{mk[0]['application_name']}")
P(f"  直読（18:46）: 審査 {ad['review']['status']}・配信 {ad['delivery_status']}・ボタン {cr['call_to_action']}・リンク先 /products/{pr['handle']}・動画 {cr['video_title']}（素材 {cr['asset_id']}）・見出し {len(cr['headlines'])}本・本文 {len(cr['descriptions'])}本（「爪」を含む本文 {own}本・他の商品の言葉 {othw or 'なし'}）・商品の拡張 {f['product_extensions']['enroll_status']}・商品閲覧 {f['product_browsing']['enroll_status']}")
P(f"  見出し: " + '／'.join(cr['headlines']))
BL = '・'.join(f"{J(h['timestamp']):%H:%M} {h['change_values']['new_value']:,}円" for h in bill)
P(f"  08:32 より後の変更（UTC 11/29）: 爪やすりの出稿のほかは 13:17〜13:37 の再審査4件（記録済み）と課金 {BL} だけ")
P(f"■ 商品: {pr['id'].split('/')[-1]}・テンプレート {pr['templateSuffix']}・売価 {price:,}円・原価 " + '・'.join(f'{k} {x:,}' for k, x in costs.items()) + f"（原価の割合 {hi/price:.1%}・1本の粗利 {price-hi:,}円）・登録 {J(pr['createdAt']):%m/%d %H:%M}・公開 {J(pr['publishedAt']):%m/%d %H:%M}・在庫 " + '・'.join(f'{k} {x:,}' for k, x in inv.items()))
zero = [k for k, x in inv.items() if x <= 0]
if zero: P(f"  在庫 0 の色: {zero}（在庫切れのとき売らない設定〔inventory_policy deny〕。公開ページの products/….js でも available=False＝商品ページでは選べない）")
P(f"■ 判定の線（原価 {hi:,}円で計算）: 事故停止（基準6・購入0のまま）{(price-hi)*3:,}円｜倍率 1.25 ＝ 広告費1万円あたり {10000*1.25/(price-hi):.1f}本・1.5 ＝ {10000*1.5/(price-hi):.1f}本・1.94 ＝ {10000*1.94/(price-hi):.1f}本")
P(f"  2日目の確認 12/1 朝（11/30 の終日まで。11/29 は出稿が {t0:%H:%M} で、審査が通ってからの配信は数時間）・丸2日の通算 12/2 朝・7日 12/6 朝（11/29〜12/5）・3-A は 12/1 朝から毎朝（出して10日以内）")
F = 'data/budget-snapshots.csv'; LAB = '2026-11-29b'; rows = list(csv.DictReader(open(F)))
st = collections.OrderedDict(((r['campaign'], r['adset']), int(r['daily_budget'])) for r in rows if r['snapshot_date'] == '2026-11-29')
for r in rows:
    if r['snapshot_date'] == '2026-11-29a': st[(r['campaign'], r['adset'])] = int(r['daily_budget'])
k = (c['name'], ag['name']); before = sum(st.values())
if not any(r['snapshot_date'] == LAB for r in rows):
    assert k not in st
    with open(F, 'a', newline='') as fo: csv.writer(fo, lineterminator='\r\n').writerow([LAB, k[0], k[1], ag['daily_budget']])
st[k] = ag['daily_budget']
P(f"■ 予算の記録 {LAB}: {k[1]} {ag['daily_budget']:,}・合計 {before:,} → {sum(st.values()):,}・配信中のキャンペーン {len({a for (a, b), x in st.items() if x > 0})}")
open(D + 'record_nail.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
