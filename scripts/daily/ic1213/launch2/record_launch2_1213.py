# -*- coding: utf-8 -*-
"""12/13 11:2x ユーザー「ガラスクロスとインソールの広告をそれぞれ日予算8千円でだしたお」。
変更履歴と直読（保存した raw）から、新しい広告の中身と前の広告との違いを並べる。"""
import json, glob, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def ads(path):
    d = json.load(open(path, encoding='utf-8'))
    out = []
    for c in d['data']['data']['results']:
        for g in c.get('ad_groups', []):
            for a in g.get('ads', []):
                out.append((c, g, a))
    return out
def feats(a):
    f = a['creative']['degrees_of_freedom_spec']['creative_features_spec']
    return {k: f.get(k, {}).get('enroll_status') for k in ('product_extensions', 'product_browsing', 'advantage_plus_creative', 'text_translation', 'creative_stickers')}
def show(tag, c, g, a):
    cr = a['creative']
    print(f"■ {tag}: キャンペーン {c['name']}（{c['campaign_id']}・{c['status']}）／広告セット {g['name']}（{g['ad_group_id']}・{g['daily_budget']:,}円・開始 {g['platform_settings'].get('start_time')}）")
    print(f"  広告 {a['name']} {a['id']}・{a['status']}・審査 {a['review']['status']}・配信 {a['delivery_status']}・creative {a['creative_id']}")
    print(f"  動画 {cr.get('video_title')}（asset {cr.get('asset_id')}）・ボタン {cr['call_to_action']}・リンク先 {cr['final_urls'][0].split('/products/')[1][:60]}")
    print(f"  見出し {len(cr['headlines'])}本・本文 {len(cr['descriptions'])}本・設定 {feats(a)}")
    return cr
hist = json.load(open('meta_history_1213utc_0221_raw.json', encoding='utf-8'))['data']['data']['results']['platform_change_list']
print('■ 変更履歴（12/13・日本時間）')
for r in sorted(hist, key=lambda r: r['timestamp']):
    from datetime import datetime, timedelta
    t = (datetime.strptime(r['timestamp'][:19], '%Y-%m-%dT%H:%M:%S') + timedelta(hours=9)).strftime('%H:%M:%S')
    print(f"  {t} {r['actor_name']} {r['operation']} {r['campaign_name']}（{r['campaign_id']}） {json.dumps(r.get('change_values'), ensure_ascii=False)[:120]}")
(c4, g4, a4), = [x for x in ads('../../ic1212/launch/direct_insole_v4_1820_raw.json')]
(c42, g42, a42), = ads('direct_insole_v4_2_1121_raw.json')
old = show('快適マジックインソール v4（12/12 18:20 の直読）', c4, g4, a4)
new = show('快適マジックインソール v4-2（12/13 11:21 の直読）', c42, g42, a42)
print('  見出しが v4 と同じ:', [h in old['headlines'] for h in new['headlines']])
print('  本文が v4 と同じ:', [h in old['descriptions'] for h in new['descriptions']])
print('  動画が v4 と同じ:', old.get('asset_id') == new.get('asset_id'))
(cc, gc, ac), = ads('direct_cloth_v2_1121_raw.json')
newc = show('クリア仕上げガラスクロス v2（12/13 11:21 の直読）', cc, gc, ac)
camp = json.load(open('direct_cloth_v2_campaign_1122_raw.json', encoding='utf-8'))['data']['data']['results'][0]
print(f"  11:22 の直読: キャンペーン {camp['status']}・配信 {camp['platform_details']['delivery_status']}")
for p in sorted(glob.glob('../../ic1127/cloth/*direct*raw.json')):
    try: o = ads(p)
    except Exception: continue
    for c, g, a in o:
        if 'クロス' in c['name']:
            oc = show(f'前のクリア仕上げガラスクロス（{os.path.basename(p)}）', c, g, a)
            print('  見出しが前と同じ:', [h in oc['headlines'] for h in newc['headlines']])
            print('  本文が前と同じ:', [h in oc['descriptions'] for h in newc['descriptions']])
            print('  動画が前と同じ:', oc.get('asset_id') == newc.get('asset_id'))
    break
words = ['車', 'フロント', 'ミラー', '窓', 'キッチン', '鏡']
print('  本文・見出しの言葉（v2）:', {w: sum(w in t for t in newc['headlines'] + newc['descriptions']) for w in words})
