# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-12-16 の全体スナップショットを足す（12/16 00時台）。
もと＝2026-12-15（全体・47行）に、12/15 の部分の記録 a（09:20 高級車用ヘッドレスト＆腰用サポート停止）を重ねたもの。
確かめ方: ①配信中のキャンペーンの一覧（campaigns_enabled_1216_raw.json・12/16 00:0x 直読）と同じ
②変更履歴（meta_history_1215utc_0005_raw.json＝UTC 12/15＝12/15 09:00〜12/16 00:05 JST）: 予算の変更なし・状態の変更は 09:20 の停止だけ
③data_query の日予算（budgets_1216_raw.json）とも同じ"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'; LAB = '2026-12-16'
src = open(D + '../o1213/snap_1214.py', encoding='utf-8').read(); REN = eval(src.split('REN = ', 1)[1].split('\n', 1)[0])   # 前の日と同じ名前の対応表をそのまま使う
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == LAB for r in rows), '追記済み'
state = collections.OrderedDict(((r['campaign'], r['adset']), int(r['daily_budget'])) for r in rows if r['snapshot_date'] == '2026-12-15')
assert len(state) == 47, len(state)
for lab in ('2026-12-15a',):
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1216_raw.json'))['data']['data']['results']}
assert {k[0] for k, v in state.items() if v > 0} == enabled, (enabled ^ {k[0] for k, v in state.items() if v > 0})
h = json.load(open(D + 'meta_history_1215utc_0005_raw.json'))['data']['data']['results']['platform_change_list']
BUD = [x for x in h if x['operation'] in ('UPDATE_AD_SET_BUDGET', 'UPDATE_CAMPAIGN_BUDGET', 'CREATE_AD_SET', 'CREATE_CAMPAIGN_GROUP', 'UPDATE_CAMPAIGN_RUN_STATUS', 'UPDATE_AD_SET_RUN_STATUS')]
assert [x['timestamp'] for x in BUD] == ['2026-12-15T00:20:41+0000'], [x['timestamp'] for x in BUD]
bq = json.load(open(D + 'budgets_1216_raw.json'))['data']['data'].split('\n')[1:]
for l in bq:
    p = l.strip().split(',')
    if p[2] == 'ACTIVE': assert state[(REN.get(p[0], p[0]) if (REN.get(p[0], p[0]), p[1]) in state else p[0], p[1])] == int(p[3]), p
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); [w.writerow([LAB, k[0], k[1], v]) for k, v in state.items()]
print(LAB, len(state), '行・合計', sum(state.values()), '・配信中', len(enabled), 'キャンペーン・最後の変更', max(x['timestamp'] for x in BUD))
for k, v in state.items():
    if v: print('  ', k, v)
