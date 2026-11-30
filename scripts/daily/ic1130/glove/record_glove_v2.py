# -*- coding: utf-8 -*-
"""11/30 17:4x ユーザー「グローブを新規CRで再度広告セットしたわん」。変更履歴・直読・商品から記録する（結果はそのまま保存した raw から読む）"""
import json, os, datetime, csv
D = os.path.dirname(os.path.abspath(__file__)) + '/'
out = []
def P(s=''): print(s); out.append(s)
H = json.load(open(D + 'meta_history_1130utc_1744_raw.json'))['data']['data']['results']['platform_change_list']
jst = lambda t: (datetime.datetime.fromisoformat(t.replace('+0000', '+00:00')) + datetime.timedelta(hours=9)).strftime('%m/%d %H:%M:%S')
P('■ 変更履歴（UTC 11/30＝日本時間 11/30 9時〜・取得 17:44）')
for h in sorted(H, key=lambda h: h['timestamp']):
    if h['operation'] == 'AD_ACCOUNT_BILLING_CHARGE': P(f"  {jst(h['timestamp'])} 課金 {h['change_values']['new_value']:,}"); continue
    if h['operation'] in ('CREATE_CAMPAIGN_GROUP', 'CREATE_AD_SET', 'CREATE_AD', 'UPDATE_AD_CREATIVE', 'UPDATE_AD_RUN_STATUS', 'UPDATE_AD_SET_RUN_STATUS', 'FIRST_DELIVERY_EVENT'):
        cv = h['change_values']; nv = cv.get('new_value'); nv = nv.get('new_value') if isinstance(nv, dict) else nv
        extra = ''
        if h['operation'] == 'UPDATE_AD_CREATIVE': extra = f"（creative {cv['old_value'][-1]} → {cv['new_value'][-1]}・見出し1本目と本文1本目は同じ）"
        elif h['operation'] in ('UPDATE_AD_RUN_STATUS', 'UPDATE_AD_SET_RUN_STATUS'): extra = f"（{cv['old_value']} → {cv['new_value']}）"
        elif nv not in (None, '') and not isinstance(nv, list): extra = f'（{nv}）'
        P(f"  {jst(h['timestamp'])} {h['operation']} {h['campaign_name']} {extra}・{h['application_name'] or h['actor_name']}")
others = [h for h in H if h['operation'] != 'AD_ACCOUNT_BILLING_CHARGE' and 'グローブ' not in h['campaign_name'] and h['campaign_name'] != 'A']
P(f'  グローブ以外の操作: {len(others)}件（予算の変更・停止なし）')
R = json.load(open(D + 'direct_glove_v2_1745_raw.json'))['data']['data']['results'][0]
ag = R['ad_groups'][0]; ad = ag['ads'][0]; cr = ad['creative']; fs = cr['degrees_of_freedom_spec']['creative_features_spec']
P('■ 直読（17:45）')
P(f"  キャンペーン {R['campaign_id']}「{R['name']}」{R['status']}・広告セット {ag['ad_group_id']} 日予算 {ag['daily_budget']:,}・最適化 {ag['promoted_object']['custom_event_type']}・Advantage+ セールス")
P(f"  広告 {ad['name']} {ad['id']}（{ad['status']}・審査 {ad['review']['status']}・配信 {ad['delivery_status']}）・creative {ad['creative_id']}・動画 {cr['video_title']}（素材 {cr['asset_id']}）・ボタン {cr['call_to_action']}")
post = [t['post'][0] for t in ad['platform_settings']['tracking_specs'] if 'post' in t][0]
P(f"  投稿 {post}・リンク先 {cr['final_urls'][0].split('/products/')[-1]}")
bad = [x for x in cr['headlines'] + cr['descriptions'] if 'グローブ' not in x and '手袋' not in x and '手元' not in x and '裏起毛' not in x]
P(f"  見出し {len(cr['headlines'])}本・本文 {len(cr['descriptions'])}本（グローブの言葉を含まない文: {len(bad)}本 {bad}）")
P(f"  商品の拡張 {fs['product_extensions']['enroll_status']}・商品閲覧 {fs['product_browsing']['enroll_status']}・サイトの拡張 {fs['site_extensions']['enroll_status']}・Advantage+ クリエイティブ {fs['advantage_plus_creative']['enroll_status']}")
P('  前回（v1・11/17 18時台〜11/18 21時台）: 動画 1117.mp4（素材 1170142738695120）・投稿 122165686275157201・商品の拡張 OFF（product_tabs の EVENTS）→ 今回は動画・投稿が新しい＝型 D。商品の拡張 OFF → ON')
p = json.load(open(D + 'product_glove_1746_raw.json'))['data']['products']['nodes'][0]
vs = p['variants']['nodes']
P(f"■ 商品: {p['status']}・{len(vs)}色（全部 販売可: {all(v['availableForSale'] for v in vs)}）・売価 {set(v['price'] for v in vs)}・原価 {set(v['inventoryItem']['unitCost']['amount'] for v in vs)}")
price, cost = 3980, 778; g = price - cost
P(f'■ 判定の線（1個の粗利 {g:,}円）: 事故停止＝購入0のまま {g * 3:,}円｜広告費1万円あたり 倍率1.25 ＝ {1.25e4 / g:.1f}個・1.5 ＝ {1.5e4 / g:.1f}個・1.94 ＝ {1.94e4 / g:.1f}個（1個ずつ売れた場合。2個まとめは10%OFFで少し下がる）')
ads = {r['date']: float(r['cost']) for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad.csv', encoding='utf-8')) if r['campaign'] == '裏起毛タッチ防寒グローブ'}
sal = [(r['date'], float(r['gross']), float(r['disc'])) for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_sales.csv', encoding='utf-8')) if r['name'] == '裏起毛タッチ防寒グローブ']
q = sum(s[1] / price for s in sal); net = sum(s[1] - s[2] for s in sal); a = sum(ads.values())
P(f"■ 前回の数字（daily CSV）: 広告費 {a:,.0f}（{'・'.join(f'{d[5:]} {v:,.0f}' for d, v in sorted(ads.items()))}）・売れた {q:.0f}個（{'・'.join(f'{d[5:]} {g_ / price:.0f}個' for d, g_, _ in sal)}。11/19 は止めたあと）・倍率 {(net - q * cost) / a:.2f}")
open(D + 'record_glove_v2.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
