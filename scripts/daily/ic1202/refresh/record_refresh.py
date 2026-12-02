# -*- coding: utf-8 -*-
"""12/02 19:22 ワイパーリフレッシュツールの出稿（ユーザー）の記録。売価・原価は Shopify の直読（19:2x）、広告は Meta の直読（direct_refresh_1925_raw.json）と変更履歴。"""
import json, os
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'
PRICE, COST = 3980, 617
gp = PRICE - COST
c = json.load(open(D0 + 'direct_refresh_1925_raw.json'))['data']['data']['results'][0]
ag = c['ad_groups'][0]; ad = ag['ads'][0]; cr = ad['creative']; f = cr['degrees_of_freedom_spec']['creative_features_spec']
L = []
P = lambda s='': (print(s), L.append(s))
P(f"キャンペーン {c['name']} {c['campaign_id']}・広告セット {ag['ad_group_id']}・日予算 {ag['daily_budget']:,}・開始 {ag['platform_settings']['start_time']}")
P(f"広告 {ad['name']} {ad['id']}・{ad['status']}・審査 {ad['review']['status']}・creative {ad['creative_id']}・動画 {cr['video_title']}（asset {cr['asset_id']}）")
P(f"ボタン {cr['call_to_action']}・リンク先 {cr['final_urls'][0]}")
P(f"見出し {len(cr['headlines'])}本・本文 {len(cr['descriptions'])}本（全部「ワイパーリフレッシュツール」の文か: {all('ワイパーリフレッシュツール' in d for d in cr['descriptions'])}）")
P(f"商品の拡張 {f['product_extensions']['enroll_status']}・商品閲覧 {f['product_browsing']['enroll_status']}・Advantage+ クリエイティブ {f['advantage_plus_creative']['enroll_status']}・text_translation {f['text_translation']['enroll_status']}")
P(f"売価 {PRICE:,}・原価 {COST}（{COST/PRICE:.1%}）・1セット（3個入り）の粗利 {gp:,}（粗利率 {gp/PRICE:.1%}）")
P(f"事故停止（購入0のまま（売価−原価）×3）{gp*3:,}円")
for b in (1.25, 1.5, 1.86, 1.94):
    P(f"  倍率 {b}: 広告費1万円あたり {b*10000/gp:.1f}セット")
P(f"利益率 30% に要る倍率 {1/(1-0.30/(gp/PRICE)):.2f}｜日予算 8,000 で 利益 1万円/日 に要る倍率 {1+10000/8000:.2f}")
open(D0 + 'record_refresh.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
