# -*- coding: utf-8 -*-
"""12/02 07:5x ユーザー「ガラスクリーナーの予算下げた」→ 変更履歴（UTC 12/01〜02）と直読（07:5x）で確かめ、budget-snapshots に 2026-12-02b を足す"""
import json, csv, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D + '../../../..')
H = json.load(open(D + 'meta_history_1201_1202utc_0800_raw.json'))['data']['data']['results']['platform_change_list']
t0 = '2026-12-01T16:45'   # 01:45 JST（前の記録 2026-12-02a のあと）
new = [h for h in H if h['timestamp'] > t0 and h['operation'] in ('UPDATE_AD_SET_BUDGET', 'UPDATE_CAMPAIGN_BUDGET', 'UPDATE_CAMPAIGN_RUN_STATUS', 'CREATE_AD_SET')]
jst = lambda t: f"{(int(t[11:13]) + 9) % 24:02d}:{t[14:16]}:{t[17:19]}"
got = {h['campaign_name']: (h['change_values']['old_value']['old_value'], h['change_values']['new_value']['new_value'], jst(h['timestamp'])) for h in new}
assert set(got) == {'伸縮ガラスクリーナー sabu', '伸縮ガラスクリーナー'} and len(new) == 2, got
assert got['伸縮ガラスクリーナー sabu'][:2] == (19000, 15000) and got['伸縮ガラスクリーナー'][:2] == (18000, 14000)
ag = {a['name']: a['daily_budget'] for a in json.load(open(D + 'direct_glass_0800_raw.json'))['data']['data']['results'][0]['ad_groups']}
assert ag == {'伸縮ガラスクリーナー sabu': 15000, '伸縮ガラスクリーナー': 14000}, ag
rows = list(csv.reader(open('data/budget-snapshots.csv', newline='')))
assert not any(r and r[0] == '2026-12-02b' for r in rows)
state = {}
for r in rows[1:]:
    if r and r[0] in ('2026-12-02', '2026-12-02a'): state[(r[1], r[2])] = int(r[3])
before = sum(state.values()); assert before == 204500, before
with open('data/budget-snapshots.csv', 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\r\n')
    w.writerow(['2026-12-02b', '伸縮ガラスクリーナー', '伸縮ガラスクリーナー', '14000']); w.writerow(['2026-12-02b', '伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu', '15000'])
out = [f"変更履歴: {got['伸縮ガラスクリーナー sabu'][2]} 伸縮ガラスクリーナー sabu 19,000→15,000（{15000/19000-1:+.1%}）・{got['伸縮ガラスクリーナー'][2]} 伸縮ガラスクリーナー（主）18,000→14,000（{14000/18000-1:+.1%}）・iPhone の広告マネージャ",
       f"直読 07:5x: 主 14,000・sabu 15,000＝合計 37,000 → 29,000（{29000/37000-1:+.1%}）",
       f"日予算の合計 {before:,} → {before-8000:,}"]
print('\n'.join(out)); open(D + 'record_glass_1202.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
