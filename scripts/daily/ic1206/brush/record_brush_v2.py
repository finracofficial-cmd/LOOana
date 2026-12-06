# -*- coding: utf-8 -*-
"""12/06 ユーザー「ブラシもだしたお日予算8千円で。」→ 伸縮ワックス洗車ブラシ v2 の直読・前の広告との比べ・記録。保存した生の結果だけを読む。"""
import json, os
from datetime import datetime, timedelta
D = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(D, f), encoding='utf-8'))
v2 = J('direct_brush_v2_1627_raw.json')['data']['data']['results'][0]
v1 = J('direct_brush_v1_1627_raw.json')['data']['data']['results'][0]
v2b = J('direct_brush_v2_adgroup_1628_raw.json')['data']['data']['results'][0]
g = v2['ad_groups'][0]; a = g['ads'][0]; cr = a['creative']
old = [x for x in v1['ad_groups'][0]['ads'] if x['name'] == 'A'][0]; co = old['creative']
feat = lambda c: {k: v.get('enroll_status') for k, v in c['degrees_of_freedom_spec']['creative_features_spec'].items()}
fn, fo = feat(cr), feat(co)
txt = ' '.join(cr['headlines'] + cr['descriptions'])
OTHER = ['ガラスクリーナー', 'ワイパー', 'サンバイザー', 'ノーズ', '4-in-1', 'インソール', 'レインガード', '爪やすり', 'W固定', '茶こし', 'マルチクリップ', '脱毛', 'ドアクッション']
bad = [w for w in OTHER if w in txt]
post = lambda x: [s for s in x['platform_settings']['tracking_specs'] if s.get('action.type') == ['link_click']][0]['post'][0]
print('■ 伸縮ワックス洗車ブラシ v2（直読 16:27・16:28）')
print(f"  キャンペーン {v2['campaign_id']}（16:27 は PAUSED → 16:28 は {v2b['status']}・{v2b['platform_details']['delivery_status']}＝作成の途中の一時的な表示）")
print(f"  広告セット {g['ad_group_id']}・日予算 {g['daily_budget']:,}・開始 {g['platform_settings']['start_time']}")
print(f"  広告 {a['name']} {a['id']}（新規）・審査 {a['review']['status']}・配信 {a['delivery_status']}・creative {a['creative_id']}・投稿 {post(a)}")
print(f"  動画 {cr['video_title']}（asset {cr['asset_id']}）・ボタン {cr['call_to_action']}・リンク先 {cr['final_urls'][0]}")
print(f"  見出し {len(cr['headlines'])}本・本文 {len(cr['descriptions'])}本・ほかの商品の言葉: {bad or 'なし'}")
print(f"■ 前の広告A（キャンペーン {v1['campaign_id']}・{v1['status']}）との比べ")
same_video = cr['asset_id'] == co['asset_id']
print(f"  動画: {'同じ素材' if same_video else '別の素材'}（前 {co['video_title']}・asset {co['asset_id']}）＝型 {'C1（新しいキャンペーン×同じ動画素材・新しい投稿）' if same_video else 'D'}")
print(f"  投稿: 前 {post(old)} → 新 {post(a)}")
print(f"  見出し {len(co['headlines'])}→{len(cr['headlines'])}本（1本目「{cr['headlines'][0]}」は同じ: {cr['headlines'][0] == co['headlines'][0]}）・本文 {len(co['descriptions'])}→{len(cr['descriptions'])}本（1本目が同じ: {cr['descriptions'][0] == co['descriptions'][0]}・ほかは書き直し）")
for k in ['product_extensions', 'product_browsing', 'advantage_plus_creative', 'creative_stickers', 'text_translation', 'ig_video_native_subtitle']:
    print(f"  {k}: 前 {fo.get(k)} → 新 {fn.get(k)}")
assert not bad and cr['call_to_action'] == 'SHOP_NOW' and g['daily_budget'] == 8000
h = J('meta_history_1206_1627_raw.json')['data']['data']['results']['platform_change_list']
print('■ 変更履歴（12/06 15:56 以降・日本時間）')
for r in reversed(h):
    t = datetime.strptime(r['timestamp'][:19], '%Y-%m-%dT%H:%M:%S') + timedelta(hours=9)
    if t >= datetime(2026, 12, 6, 15, 56):
        v = r['change_values'].get('new_value'); v = v.get('new_value') if isinstance(v, dict) else v
        print(f"  {t:%H:%M:%S} {r['operation']} {r['campaign_name']} {r['campaign_id']} {v if isinstance(v, (str, int)) else ''}")
P, C = 4980, 1600
print(f"\n売価 {P}・原価 {C}（{C/P:.1%}）・1個の粗利 {P-C:,}・事故停止（購入0のまま）{(P-C)*3:,}円")
for m in (1.25, 1.5, 1.86, 1.94): print(f"  倍率 {m} ＝ 広告費1万円あたり {m*10000/(P-C):.1f}個")
print('日予算の合計: 187,000 → 195,000（配信中 14キャンペーン）')
