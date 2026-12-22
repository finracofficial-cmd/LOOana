# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-12-23 の全体スナップショット（＝12/22 の最終の日予算）を足す。
もと＝2026-12-22（全体）に 12/22 の部分の記録 a を当てる。
確かめ方: ①配信中のキャンペーンの一覧（campaigns_enabled_1223_raw.json・12/23 00:1x 直読）と同じ
②変更履歴（meta_history_1222utc_0010_raw.json＝12/22 09:00〜12/23 00:1x JST）に予算の変更・広告セットの作成・キャンペーンの停止が無い（a は 06:03〜06:09＝12/22 朝に変更履歴と直読で確かめ済み）
③data_query の日予算（budgets_1223_raw.json）は1日ほど古い値が出るので、違いは表示だけ"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'
src = open(D + '../o1213/snap_1214.py', encoding='utf-8').read(); REN = eval(src.split('REN = ', 1)[1].split('\n', 1)[0])
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == '2026-12-23' for r in rows), '追記済み'
state = collections.OrderedDict(((r['campaign'], r['adset']), int(r['daily_budget'])) for r in rows if r['snapshot_date'] == '2026-12-22')
n0 = len(state)
for lab in ('2026-12-22a',):
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
h = json.load(open(D + 'meta_history_1222utc_0010_raw.json'))['data']['data']['results']['platform_change_list']
bud = sorted((x['timestamp'], x['campaign_name'], x['change_values']['old_value']['old_value'], x['change_values']['new_value']['new_value']) for x in h if x['operation'] == 'UPDATE_AD_SET_BUDGET')
assert bud == [], bud
cr = [(x['campaign_name'], x['change_values']['new_value']['new_value']) for x in h if x['operation'] == 'CREATE_AD_SET']
assert cr == [], cr
stop = [(x['campaign_name'], x['change_values']['new_value']) for x in h if x['operation'] == 'UPDATE_CAMPAIGN_RUN_STATUS']
assert stop == [], stop
assert max(x['timestamp'] for x in h) < '2026-12-22T15:00', '12/23 0時以降の変更がある'
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1223_raw.json'))['data']['data']['results']}
assert {k[0] for k, v in state.items() if v > 0} == enabled, (enabled ^ {k[0] for k, v in state.items() if v > 0})
bq = {}
for l in json.load(open(D + 'budgets_1223_raw.json'))['data']['data'].split('\n')[1:]:
    p = [x.strip() for x in l.split(',')]
    if len(p) >= 4 and p[2] == 'ACTIVE': bq[p[1]] = int(p[3])
mine = {k[1]: v for k, v in state.items() if v > 0}
print('data_query との違い（古い値）', sorted(set(bq.items()) ^ set(mine.items())))
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    [w.writerow(['2026-12-23', k[0], k[1], v]) for k, v in state.items()]
tot = sum(state.values())
print('2026-12-23', len(state), '行（もと', n0, '）・合計', tot, '・配信中', len(enabled), 'キャンペーン')
for k, v in state.items():
    if v: print('  ', k, v)
