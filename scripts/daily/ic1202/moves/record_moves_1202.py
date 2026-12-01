# -*- coding: utf-8 -*-
"""12/02 01:5x ユーザー「こうこくひもちょうせいしたお」→ 変更履歴（UTC 12/01）と直読で確かめ、budget-snapshots に 2026-12-02a を足す"""
import json, csv, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D + '../../../..')
H = json.load(open(D + 'meta_history_1201utc_0153_raw.json'))['data']['data']['results']['platform_change_list']
t0 = '2026-12-01T15:00'   # 12/02 00:00 JST
new = [h for h in H if h['timestamp'] > t0]
bud = [h for h in new if h['operation'] in ('UPDATE_AD_SET_BUDGET', 'UPDATE_CAMPAIGN_BUDGET', 'UPDATE_CAMPAIGN_RUN_STATUS', 'CREATE_AD_SET')]
assert len(bud) == 1 and bud[0]['campaign_name'] == 'スマートノーズEMS美顔器v2', [(h['timestamp'], h['operation'], h['campaign_name']) for h in bud]
cv = bud[0]['change_values']; o, n = cv['old_value']['old_value'], cv['new_value']['new_value']; assert (o, n) == (12000, 14000)
a4 = json.load(open(D + 'direct_4in1_0154_raw.json'))['data']['data']['results'][0]['ad_groups'][0]['daily_budget']
an = json.load(open(D + 'direct_nose_0154_raw.json'))['data']['data']['results'][0]['ad_groups'][0]['daily_budget']
assert (a4, an) == (11000, 14000)
en = len(json.load(open(D + 'campaigns_enabled_0153_raw.json'))['data']['data']['results']); assert en == 14
rows = list(csv.reader(open('data/budget-snapshots.csv', newline='')))
assert not any(r and r[0] == '2026-12-02a' for r in rows)
tot = sum(int(r[3]) for r in rows if r and r[0] == '2026-12-02'); assert tot == 202500
with open('data/budget-snapshots.csv', 'a', newline='') as f: csv.writer(f, lineterminator='\r\n').writerow(['2026-12-02a', 'スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2', '14000'])
out = [f"変更履歴（UTC 12/01・12/02 01:53 取得）: 12/02 0時以降の予算・停止・出稿は 01:41 スマートノーズEMS美顔器 v2 12,000→14,000（iPhone の広告マネージャ）の1件だけ",
       f"直読 01:54: ノーズ v2 {an:,}・4-in-1マルチクリーナー {a4:,}（変えていない）・配信中 {en}本",
       f"日予算の合計 {tot:,} → {tot+2000:,}"]
print('\n'.join(out)); open(D + 'record_moves_1202.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
