# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-12-22 の全体スナップショット（＝12/21 の最終の日予算）を足す。
もと＝2026-12-21（全体）に 12/21 の部分の記録 a・b・c を当てる。
確かめ方: ①配信中のキャンペーンの一覧（campaigns_enabled_1222_raw.json・12/22 00:1x 直読）と同じ
②変更履歴（meta_history_1221utc_0016_raw.json＝UTC 12/21〜＝12/21 09:00〜12/22 00:1x JST）の予算の変更・作成・停止が b（モップ停止）と c（ホットビューラー作成）だけで、ほかに無い（a は 12/21 00:16〜00:28＝UTC 12/20 で、12/21 朝に変更履歴と直読で確かめ済み）
③data_query の日予算（budgets_1222_raw.json）とも比べる"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'
src = open(D + '../o1213/snap_1214.py', encoding='utf-8').read(); REN = eval(src.split('REN = ', 1)[1].split('\n', 1)[0])
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == '2026-12-22' for r in rows), '追記済み'
state = collections.OrderedDict(((r['campaign'], r['adset']), int(r['daily_budget'])) for r in rows if r['snapshot_date'] == '2026-12-21')
n0 = len(state)
for lab in ('2026-12-21a', '2026-12-21b', '2026-12-21c'):
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
h = json.load(open(D + 'meta_history_1221utc_0016_raw.json'))['data']['data']['results']['platform_change_list']
bud = sorted((x['timestamp'], x['campaign_name'], x['change_values']['old_value']['old_value'], x['change_values']['new_value']['new_value']) for x in h if x['operation'] == 'UPDATE_AD_SET_BUDGET')
assert bud == [], bud
cr = [(x['campaign_name'], x['change_values']['new_value']['new_value']) for x in h if x['operation'] == 'CREATE_AD_SET']
assert cr == [('ホットビューラー', 8000)], cr
stop = [(x['campaign_name'], x['change_values']['new_value']) for x in h if x['operation'] == 'UPDATE_CAMPAIGN_RUN_STATUS']
assert stop == [('伸縮式2WAY洗車モップ', 'オフ')], stop
assert max(x['timestamp'] for x in h) < '2026-12-21T15:00', '12/22 0時以降の変更がある'
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1222_raw.json'))['data']['data']['results']}
assert {k[0] for k, v in state.items() if v > 0} == enabled, (enabled ^ {k[0] for k, v in state.items() if v > 0})
bq = {}
for l in json.load(open(D + 'budgets_1222_raw.json'))['data']['data'].split('\n')[1:]:
    p = [x.strip() for x in l.split(',')]
    if len(p) >= 4 and p[2] == 'ACTIVE': bq[p[1]] = int(p[3])
mine = {k[1]: v for k, v in state.items() if v > 0}
assert bq == mine, sorted(set(bq.items()) ^ set(mine.items()))
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    [w.writerow(['2026-12-22', k[0], k[1], v]) for k, v in state.items()]
tot = sum(state.values())
print('2026-12-22', len(state), '行（もと', n0, '）・合計', tot, '・配信中', len(enabled), 'キャンペーン')
for k, v in state.items():
    if v: print('  ', k, v)
