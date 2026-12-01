# -*- coding: utf-8 -*-
"""12/01 17時台 ユーザー「耳かきを追加した日予算8千円新広告で」
Meta の変更履歴（UTC 12/01＝日本時間 12/01 9時〜）・新しいキャンペーンの直読（full）・前回のキャンペーンの直読（full）・
商品（Shopify）・前回の成績（Meta 8/28〜9/4・Shopify は data/daily）から、出稿の中身と見方の線を出す。
data/budget-snapshots.csv に 2026-12-01b を足す。"""
import json, csv, os, datetime, math
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../../..')
jst = lambda t: (datetime.datetime.strptime(t[:19], '%Y-%m-%dT%H:%M:%S') + datetime.timedelta(hours=9))
out = []
def P(s=''): print(s); out.append(s)
H = json.load(open(D0 + 'meta_history_1201utc_1701_raw.json'))['data']['data']['results']['platform_change_list']
ev = [h for h in sorted(H, key=lambda x: x['timestamp']) if 'ビジュアル耳かき' in h['campaign_name'] or h['campaign_name'] == 'A']
P('■ 変更履歴（日本時間 12/01 9時〜17:01 の取得まで）')
for h in ev:
    P(f"  {jst(h['timestamp']):%H:%M:%S} {h['operation']}（{h['campaign_name']}）{h['application_name'] or 'Meta'}")
others = [h for h in H if h not in ev and h['actor_name'] != 'Meta']
assert not others, others
created = [h for h in ev if h['operation'] == 'CREATE_AD_SET'][0]
assert created['change_values']['new_value']['new_value'] == 8000
appr = [h for h in ev if h['operation'] == 'UPDATE_AD_RUN_STATUS' and h['change_values']['new_value'] == 'アクティブ']
assert appr
first = [h for h in H if h['operation'] == 'FIRST_DELIVERY_EVENT']
P(f"  最初の配信の記録: {'あり' if first else 'まだ無い（17:01 の取得時点）'}")
# 新しいキャンペーンの直読
c = json.load(open(D0 + 'direct_earpick_v2_1702_raw.json'))['data']['data']['results'][0]
ag = c['ad_groups'][0]; assert len(c['ad_groups']) == 1 and len(ag['ads']) == 1
ad = ag['ads'][0]; cr = ad['creative']; fs = cr['degrees_of_freedom_spec']['creative_features_spec']
tx = cr['headlines'] + cr['descriptions']
OTHER = ('ナノ', 'ガラス', 'ワイパー', 'グローブ', 'サンバイザー', 'インソール', 'フィルム', 'クリップ', 'ノーズ', '爪', 'ホルダー', 'ドア', 'クリーナー', 'ブラシ', 'フック', 'ブランケット', 'シート')
bad = [t for t in tx if any(k in t for k in OTHER)]   # ほかの商品の名前が入っている文
P('■ 新しいキャンペーン（直読 17:02）')
P(f"  {c['name']}（キャンペーン {c['campaign_id']}・広告セット {ag['ad_group_id']}・日予算 {ag['daily_budget']:,}・{ag['status']}）｜広告 {ad['name']}（{ad['id']}・{ad['status']}・審査 {ad['review']['status']}）")
P(f"  動画 {cr['video_title']}（素材 {cr['asset_id']}）・投稿 {ad['platform_settings']['tracking_specs'][-1].get('post', ['?'])[0]}・ボタン {cr['call_to_action']}・リンク先 {cr['final_urls'][0]}")
P(f"  見出し {len(cr['headlines'])}本・本文 {len(cr['descriptions'])}本・ほかの商品の名前が入った文 {len(bad)}本｜商品の拡張 {fs['product_extensions']['enroll_status']}・商品閲覧 {fs['product_browsing']['enroll_status']}")
assert not bad and cr['call_to_action'] == 'SHOP_NOW' and ag['daily_budget'] == 8000
# 前回
o = json.load(open(D0 + 'direct_earpick_v1_1703_raw.json'))['data']['data']['results'][0]
oa = o['ad_groups'][0]['ads'][0]; ocr = oa['creative']; ofs = ocr['degrees_of_freedom_spec']['creative_features_spec']
P('■ 前回（ビジュアル耳かき v1）')
P(f"  キャンペーン {o['campaign_id']}・{o['status']}・動画 {ocr['video_title']}（素材 {ocr['asset_id']}）・投稿 {oa['platform_settings']['tracking_specs'][-1].get('post', ['?'])[0]}・見出し {len(ocr['headlines'])}本・本文 {len(ocr['descriptions'])}本・商品の拡張 {ofs['product_extensions']['enroll_status']}・商品閲覧 {ofs['product_browsing']['enroll_status']}・ボタン {ocr['call_to_action']}")
assert ocr['asset_id'] != cr['asset_id']
m = json.load(open(D0 + 'meta_v1_0828_0904_raw.json'))['data']['data'].split('\n')[1].strip().split(',')
mc, mi, mk, mlpv, matc, mp = [float(x) for x in m[2:]]
ad_d = {}; sl = {}
for r in csv.DictReader(open('data/daily/daily_ad.csv', encoding='utf-8')):
    if r['campaign'] == 'ビジュアル耳かき': ad_d[r['date']] = float(r['cost'])
for r in csv.DictReader(open('data/daily/daily_sales.csv', encoding='utf-8')):
    if r['name'] == 'ビジュアル耳かき' and r['date'] <= '2026-09-04' and float(r['gross']) > 0: sl[r['date']] = (float(r['gross']), float(r['disc']))
pr = json.load(open(D0 + 'product_earpick_1702_raw.json'))['data']['products']['nodes'][0]
price = float(pr['variants']['nodes'][0]['price']); cost = float(pr['variants']['nodes'][0]['inventoryItem']['unitCost']['amount'])
assert all(float(v['price']) == price and float(v['inventoryItem']['unitCost']['amount']) == cost for v in pr['variants']['nodes'])
g = sum(x[0] for x in sl.values()); ds = sum(x[1] for x in sl.values()); q = g / price; assert q == round(q)
A1 = sum(ad_d.values())
bai = (g - ds - q * cost) / A1
P(f"  広告を出した日 {min(ad_d)}〜{max(ad_d)}（{len(ad_d)}日）・広告費 {A1:,.0f}（Meta 8/28〜9/4 の合計 {mc:,.0f}）・表示 {mi:,.0f}・クリック {mk:,.0f}（クリック率 {mk/mi:.2%}・クリック1回 {mc/mk:.0f}円）・来訪 {mlpv:,.0f}・カート（Meta）{matc:.0f}・購入（Meta）{mp:.0f}")
P(f"  Shopify: {'・'.join(f'{d[5:]} {x[0]/price:.0f}個' for d, x in sorted(sl.items()))}＝{q:.0f}個・売上（値引後）{g-ds:,.0f}・倍率 {bai:.2f}・利益 {g-ds-q*cost-A1:+,.0f}（今の原価 {cost:,.0f} で計算。8/31 の記録は 0.79・−6,453）")
cpg = (g - ds - q * cost) / mk
P(f"  クリック1回の粗利 {cpg:.0f}円（前回）→ 同じ買われ方なら クリック1回 {cpg/1.25:.0f}円まで 倍率 1.25・{cpg/1.5:.0f}円まで 1.5（前回は {mc/mk:.0f}円）")
P('■ 商品と見方の線')
gp = price - cost
P(f"  {pr['title']}｜{pr['status']}・在庫 {pr['totalInventory']:,}・売価 {price:,.0f}（2色）・原価 {cost:,.0f}（{cost/price:.1%}）・1個の粗利 {gp:,.0f}")
P(f"  事故停止（購入0のまま 粗利×3）{gp*3:,.0f}円｜広告費1万円あたり 倍率 1.25 ＝ {12500/gp:.1f}個・1.5 ＝ {15000/gp:.1f}個・1.94 ＝ {19400/gp:.1f}個")
P(f"  判定: 2日目の確認 12/3 朝（12/2 の終日まで・基準5 のクリック率）・丸2日の通算 12/4 朝・7日 12/8 朝（12/1〜12/7）")
# 予算の記録
rows = list(csv.reader(open('data/budget-snapshots.csv', newline='')))
assert not any(r and r[0] == '2026-12-01b' for r in rows)
lat = {}
for r in rows[1:]:
    if r and r[0] in ('2026-12-01', '2026-12-01a'): lat[(r[1], r[2])] = int(r[3])
tot = sum(lat.values()); assert tot == 194500, tot
with open('data/budget-snapshots.csv', 'a', newline='') as f: csv.writer(f, lineterminator='\r\n').writerow(['2026-12-01b', 'ビジュアル耳かきv2', 'ビジュアル耳かきv2', '8000'])
P(f"  日予算の合計 {tot:,} → {tot+8000:,}・配信中 13本 → 14本")
open(D0 + 'record_earpick_v2.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
