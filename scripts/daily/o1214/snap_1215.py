# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-12-15 の全体スナップショットを足す（12/15 08:3x）。
もと＝2026-12-14（全体・45行）に、12/14 の部分の記録 a〜d（00:13〜00:19 の5件・11:14 車用ヒートシートクッション停止・19:48 高見えレザードアポケットv2・19:59 高級車用ヘッドレスト＆腰用サポート）を重ねたもの。
確かめ方: ①配信中のキャンペーンの一覧（campaigns_enabled_1215_raw.json・12/15 00:1x 直読）と同じ
②変更履歴（meta_history_1214utc_0830_raw.json＝UTC 12/14＝12/14 09:00〜12/15 08:30 JST）: 予算・状態の変更が 19:59 の出稿のあとに無い"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'; LAB = '2026-12-15'
src = open(D + '../o1213/snap_1214.py', encoding='utf-8').read(); REN = eval(src.split('REN = ', 1)[1].split('\n', 1)[0])   # 前の日と同じ名前の対応表をそのまま使う
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == LAB for r in rows), '追記済み'
state = collections.OrderedDict(((r['campaign'], r['adset']), int(r['daily_budget'])) for r in rows if r['snapshot_date'] == '2026-12-14')
assert len(state) == 45
for lab in ('2026-12-14a', '2026-12-14b', '2026-12-14c', '2026-12-14d'):
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1215_raw.json'))['data']['data']['results']}
assert {k[0] for k, v in state.items() if v > 0} == enabled, (enabled ^ {k[0] for k, v in state.items() if v > 0})
h = json.load(open(D + 'meta_history_1214utc_0830_raw.json'))['data']['data']['results']['platform_change_list']
BUD = [x for x in h if x['operation'] in ('UPDATE_AD_SET_BUDGET', 'UPDATE_CAMPAIGN_BUDGET', 'CREATE_AD_SET', 'CREATE_CAMPAIGN_GROUP', 'UPDATE_CAMPAIGN_RUN_STATUS', 'UPDATE_AD_SET_RUN_STATUS')]
assert max(x['timestamp'] for x in BUD) <= '2026-12-14T11:00:00', '19:59 の出稿のあとに予算・状態の変更がある'
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); [w.writerow([LAB, k[0], k[1], v]) for k, v in state.items()]
print(LAB, len(state), '行・合計', sum(state.values()), '・配信中', len(enabled), 'キャンペーン・最後の変更', max(x['timestamp'] for x in BUD))
for k, v in state.items():
    if v: print('  ', k, v)
