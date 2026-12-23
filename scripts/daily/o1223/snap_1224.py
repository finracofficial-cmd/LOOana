# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-12-24 の全体スナップショット（＝12/23 の最終の日予算）を足す。
もと＝2026-12-23（全体）に 12/23 の部分の記録 a・b を当て、12/23 22:36 に始まった コードレス毛玉クリーナーv3（8,000・直読で確認）を足す。
確かめ方: 配信中のキャンペーンの一覧と data_query の日予算（budgets_1224.txt・ACTIVE の全部）と同じ"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'
src = open(D + '../o1213/snap_1214.py', encoding='utf-8').read(); REN = eval(src.split('REN = ', 1)[1].split('\n', 1)[0])
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == '2026-12-24' for r in rows), '追記済み'
state = collections.OrderedDict(((r['campaign'], r['adset']), int(r['daily_budget'])) for r in rows if r['snapshot_date'] == '2026-12-23')
n0 = len(state)
for lab in ('2026-12-23a', '2026-12-23b'):
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
state[('コードレス毛玉クリーナーv3', 'コードレス毛玉クリーナーv3')] = 8000
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1224_raw.json'))['data']['data']['results']}
mine_c = {k[0] for k, v in state.items() if v > 0}
assert mine_c == enabled, enabled ^ mine_c
bq = {}
for l in open(D + 'budgets_1224.txt', encoding='utf-8'):
    p = l.strip().split(',')
    if len(p) >= 4 and p[2] == 'ACTIVE' and float(p[4] or 0) > 0: bq[p[1]] = int(p[3])
mine = {k[1]: v for k, v in state.items() if v > 0}
print('data_query との違い', sorted(set(bq.items()) ^ set(mine.items())))
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    [w.writerow(['2026-12-24', k[0], k[1], v]) for k, v in state.items()]
tot = sum(state.values()); assert tot == 130500, tot
print('2026-12-24', len(state), '行（もと', n0, '）・合計', tot, '・配信中', len(enabled), 'キャンペーン')
