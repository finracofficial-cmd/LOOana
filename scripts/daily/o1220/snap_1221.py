# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-12-21 の全体スナップショット（＝12/20 の最終の日予算）を足す。
もと＝2026-12-20（全体）に 12/20 の部分の記録 a・b を当てる。
確かめ方: ①配信中のキャンペーンの一覧（campaigns_enabled_1221_raw.json・12/21 00:0x 直読）と同じ
②変更履歴（meta_history_1220utc_0005_raw.json＝UTC 12/20〜＝12/20 09:00〜12/21 00:0x JST）の予算の変更と作成が b だけで、ほかに無い（a は 12/20 00:27〜00:41＝UTC 12/19 で、12/20 朝に変更履歴と直読で確かめ済み）
③data_query の日予算（budgets_1221_raw.json）は取り込みが遅れて 12/20a の前の値のままなので比べない"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'
src = open(D + '../o1213/snap_1214.py', encoding='utf-8').read(); REN = eval(src.split('REN = ', 1)[1].split('\n', 1)[0])
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == '2026-12-21' for r in rows), '追記済み'
state = collections.OrderedDict(((r['campaign'], r['adset']), int(r['daily_budget'])) for r in rows if r['snapshot_date'] == '2026-12-20')
n0 = len(state)
for lab in ('2026-12-20a', '2026-12-20b'):
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
h = json.load(open(D + 'meta_history_1220utc_0005_raw.json'))['data']['data']['results']['platform_change_list']
bud = sorted((x['timestamp'], x['campaign_name'], x['change_values']['old_value']['old_value'], x['change_values']['new_value']['new_value']) for x in h if x['operation'] == 'UPDATE_AD_SET_BUDGET')
assert bud == [], bud
cr = [(x['campaign_name'], x['change_values']['new_value']['new_value']) for x in h if x['operation'] == 'CREATE_AD_SET']
assert cr == [('伸縮式2WAY洗車モップ', 8000)], cr
stop = [(x['campaign_name'], x['change_values']['new_value']) for x in h if x['operation'] == 'UPDATE_CAMPAIGN_RUN_STATUS']
assert stop == [], stop
assert max(x['timestamp'] for x in h) < '2026-12-20T15:00', '12/21 0時以降の変更がある'
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1221_raw.json'))['data']['data']['results']}
assert {k[0] for k, v in state.items() if v > 0} == enabled, (enabled ^ {k[0] for k, v in state.items() if v > 0})
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    [w.writerow(['2026-12-21', k[0], k[1], v]) for k, v in state.items()]
tot = sum(state.values())
print('2026-12-21', len(state), '行（もと', n0, '）・合計', tot, '・配信中', len(enabled), 'キャンペーン')
for k, v in state.items():
    if v: print('  ', k, v)
