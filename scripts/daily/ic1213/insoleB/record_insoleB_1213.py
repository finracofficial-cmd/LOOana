# -*- coding: utf-8 -*-
"""12/13 15時台 ユーザー「インソールに２つめの動画をいれた」。
快適マジックインソール v4-2 の広告セットに足された広告B を、直読・変更履歴・今日の数字で記録する。
入力: direct_insole_1548_raw.json（直読）・meta_history_1213utc_1548_raw.json（変更履歴・操作した人は置き換え済み）・
      meta_insole_ads_1213_1548_raw.json（12/13 の広告ごとの数字・途中）。数字は全部ファイルから読む。"""
import json, datetime, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
out = []
d = json.load(open('direct_insole_1548_raw.json', encoding='utf-8'))['data']['data']['results'][0]
out.append(f"■ 直読（15:48）: キャンペーン {d['name']}（{d['campaign_id']}・{d['status']}）")
ads = {}
for g in d['ad_groups']:
    out.append(f"  広告セット {g['name']}（{g['ad_group_id']}・日予算 {g['daily_budget']:,}円・開始 {g['start_date']}）")
    for a in g['ads']:
        c = a['creative']; f = c['degrees_of_freedom_spec']['creative_features_spec']
        ads[a['name']] = a
        out.append(f"  広告 {a['name']} {a['id']}・{a['status']}・審査 {a['review']['status']}・配信 {a['delivery_status']}・creative {a['creative_id']}")
        out.append(f"    動画 {c['video_title']}（asset {c['asset_id']}）・ボタン {c['call_to_action']}・リンク先 {c['final_urls'][0].split('/')[-1]}")
        out.append(f"    見出し {len(c['headlines'])}本・本文 {len(c['descriptions'])}本")
A, B = ads['A']['creative'], ads['B']['creative']
out.append(f"■ A と B の違い: 見出しが同じ {A['headlines'] == B['headlines']}・本文が同じ {A['descriptions'] == B['descriptions']}・動画が同じ {A['asset_id'] == B['asset_id']}")
fa = A['degrees_of_freedom_spec']['creative_features_spec']; fb = B['degrees_of_freedom_spec']['creative_features_spec']
for k in sorted(set(fa) | set(fb)):
    va = (fa.get(k) or {}).get('enroll_status'); vb = (fb.get(k) or {}).get('enroll_status')
    if va != vb:
        out.append(f"  設定が違う: {k} A {va} ↔ B {vb}")
h = json.load(open('meta_history_1213utc_1548_raw.json', encoding='utf-8'))['data']['data']['results']['platform_change_list']
out.append('■ 変更履歴（広告B・日本時間）')
for r in sorted(h, key=lambda r: r['timestamp']):
    if str(r['campaign_id']) != ads['B']['id']: continue
    t = datetime.datetime.strptime(r['timestamp'], '%Y-%m-%dT%H:%M:%S%z') + datetime.timedelta(hours=9)
    out.append(f"  {t:%H:%M:%S} {r['actor_name']} {r['operation']} {r['change_values'].get('new_value', '')}")
m = json.load(open('meta_insole_ads_1213_1548_raw.json', encoding='utf-8'))['data']['data'].splitlines()[1:]
out.append('■ 12/13 の数字（15:48 の取得・途中）')
for line in m:
    p = [x.strip() for x in line.strip().split(',')]
    cost = float(p[4]); imp = 0 if p[5] == 'null' else int(p[5]); clk = 0 if p[6] == 'null' else int(p[6]); v3 = 0 if p[7] == 'null' else int(p[7])
    if not cost: continue
    s = f"  {p[2]} / 広告 {p[3]}: 広告費 {cost:,.0f}・表示 {imp}・クリック {clk}"
    if clk: s += f"・1人呼ぶ値段 {cost/clk:.0f}円・クリック率 {clk/imp:.2%}"
    if v3: s += f"・3秒まで見た {v3/imp:.1%}・見た人が押す {clk/v3:.1%}"
    out.append(s)
open('record_insoleB_1213.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
