# -*- coding: utf-8 -*-
"""12/13 16時台 ユーザー「ヒートクッションを日予算8千円で追加した」。
入力（どれもツールの返り値をそのまま保存したもの）:
  meta_history_1213utc_1618_raw.json（変更履歴・操作した人は「ユーザー」に置き換え済み）
  direct_heatseat_1618_raw.json（キャンペーンの直読）
  shop_product_heatseat_raw.json（Shopify の商品）
  page_check.js の出力（公開ページ）は page_heatseat_text.txt
基準の線（1.25・1.5・1.86・1.94・利益率 30%・粗利の3倍／1.5倍・来た1人から残る粗利 170円）は CLAUDE.md の決まり。"""
import json, datetime, csv, collections
D = 'scripts/daily/ic1213/heatseat/'
JST = datetime.timezone(datetime.timedelta(hours=9))
H = json.load(open(D + 'meta_history_1213utc_1618_raw.json', encoding='utf-8'))['data']['data']['results']['platform_change_list']
C = json.load(open(D + 'direct_heatseat_1618_raw.json', encoding='utf-8'))['data']['data']['results'][0]
P = json.load(open(D + 'shop_product_heatseat_raw.json', encoding='utf-8'))['data']['p']
PAGE = open(D + 'page_heatseat_text.txt', encoding='utf-8').read()
CID = C['campaign_id']
out = []
pr = out.append
pr('■ 変更履歴（このキャンペーンの分）')
ids = {CID} | {g['ad_group_id'] for g in C['ad_groups']} | {a['id'] for g in C['ad_groups'] for a in g['ads']}
for r in sorted(H, key=lambda r: r['timestamp']):
    if r['campaign_id'] in ids or str(r['change_values'].get('campaign_id', {}).get('new') if isinstance(r['change_values'].get('campaign_id'), dict) else '') in ids:
        t = datetime.datetime.strptime(r['timestamp'], '%Y-%m-%dT%H:%M:%S%z').astimezone(JST)
        nv = r['change_values'].get('new_value', '')
        if isinstance(nv, dict): nv = nv.get('new_value', '')
        pr(f"  {t:%m/%d %H:%M:%S} {r['actor_name']} {r['application_name']} {r['operation']} {r['campaign_name']} {nv if not isinstance(nv, list) else ''}")
pr('')
pr('■ 直読（キャンペーン・広告セット・広告）')
pr(f"  キャンペーン {CID} {C['name']} {C['status']} 配信 {C['platform_details']['delivery_status']}")
for g in C['ad_groups']:
    pr(f"  広告セット {g['ad_group_id']} {g['name']} {g['status']} 日予算 {g['daily_budget']} 開始 {g['platform_settings']['start_time']} 最適化 {g['optimization_goal']}")
    for a in g['ads']:
        cr = a['creative']; fs = cr['degrees_of_freedom_spec']['creative_features_spec']
        pr(f"  広告 {a['id']} {a['name']} {a['status']} 審査 {a['review']['status']} 配信 {a['delivery_status']}")
        pr(f"    creative {a['creative_id']} 動画 {cr['video_title']}（asset {cr['asset_id']}）ボタン {cr['call_to_action']}")
        pr(f"    リンク先 {cr['final_urls'][0]}")
        pr(f"    見出し {len(cr['headlines'])}本／本文 {len(cr['descriptions'])}本")
        for h in cr['headlines']: pr(f"      見出し: {h}")
        for k in ('product_extensions', 'product_browsing', 'advantage_plus_creative', 'site_extensions', 'ads_with_benefits', 'creative_stickers'):
            pr(f"    {k}: {fs[k]['enroll_status']}")
        text = ' '.join(cr['headlines'] + cr['descriptions'])
        OTHER = ['ガラスクリーナー', 'ワイパー', 'サンバイザー', 'インソール', 'ナノ', 'スマホホルダー', 'マルチクリップ', 'マルチクリーナー', 'ノーズ', 'レインガード', 'ガラスクロス', '凍結防止', 'チェア', 'ディスペンサー', '茶こし']
        pr(f"    ほかの商品の名前: {[w for w in OTHER if w in text] or 'なし'}")
        pr(f"    「LOOTY」表記 {text.count('LOOTY')} 回・「LOTTY」{text.count('LOTTY')} 回")
pr('')
pr('■ Shopify の商品')
pid = P['id'].split('/')[-1]
pr(f"  商品 {pid} {P['status']} 登録 {datetime.datetime.strptime(P['createdAt'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc).astimezone(JST):%m/%d %H:%M} 公開 {datetime.datetime.strptime(P['publishedAt'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc).astimezone(JST):%m/%d %H:%M} テンプレート {P['templateSuffix']} 在庫 {P['totalInventory']}")
V = P['variants']['nodes']
prices = {int(float(v['price'])) for v in V}; costs = {float(v['inventoryItem']['unitCost']['amount']) for v in V}
assert len(prices) == 1 and len(costs) == 1, (prices, costs)
price = prices.pop(); cost = costs.pop(); gp = price - cost
for v in V: pr(f"    {v['title']} {v['price']} 円・原価 {v['inventoryItem']['unitCost']['amount']}・在庫 {v['inventoryQuantity']}・販売可 {v['availableForSale']}")
pr(f"  売価 {price}・原価 {cost:.0f}（{cost / price:.1%}）・1個の粗利 {gp:.0f}（{gp / price:.1%}）")
pr(f"  選ぶ条件の原価 25% の線 {price / 4:.0f} 円 → {'内' if cost <= price / 4 else f'{cost - price / 4:.0f} 円超える'}")
pr('')
pr('■ 見る線')
pr(f"  事故停止（今の基準6＝購入0のまま 1個の粗利×3）: {gp * 3:,.0f} 円／返事待ちの案（×1.5）: {gp * 1.5:,.0f} 円")
for r in (1.25, 1.5, 1.86, 1.94):
    pr(f"  倍率 {r}: 広告費1万円あたり {r * 10000 / gp:.2f} 個")
m = gp / price
pr(f"  利益率 30% に要る倍率 {1 / (1 - 0.30 / m):.2f}・日予算 {C['ad_groups'][0]['daily_budget']} で利益 1万円/日 に要る倍率 {1 + 10000 / C['ad_groups'][0]['daily_budget']:.2f}")
pr(f"  来た1人から残る粗利 170 円（12/13 の当たりの線）＝ 来た {gp / 170:.1f} 人に 1 個")
pr('')
pr('■ 公開ページ（iPhone 13・計測の通信は止めた・page_check.js）')
for w in ('ヒートシートクッション', 'カートに追加する', 'USB', 'モバイルバッテリー', '5V', '12V', 'シガー', 'PSE', '充電'):
    pr(f"  「{w}」 {PAGE.count(w)} 回")
pr('  ほかの商品の名前: ' + str([w for w in ('ガラスクリーナー', 'ワイパー', 'サンバイザー', 'インソール', 'ナノ', '凍結防止', 'ディスペンサー') if w in PAGE] or 'なし') + '（「チェア」はオフィスチェアなどの使い方の文）')
pr('')
pr('■ 日予算の合計（budget-snapshots の最後の行の日付＋この広告セット）')
rows = list(csv.DictReader(open('data/budget-snapshots.csv', encoding='utf-8')))
last = rows[-1]['snapshot_date']
tot = sum(int(r['daily_budget']) for r in rows if r['snapshot_date'] == last)
pr(f"  {last} の合計 {tot:,} ＋ {C['ad_groups'][0]['daily_budget']:,} ＝ {tot + C['ad_groups'][0]['daily_budget']:,}")
open(D + 'record_heatseat_1213.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
