# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-12-14 の全体スナップショットを足す（12/14 00:1x）。
もと＝2026-12-13d（12/13 22:23 までの変更を入れた全体の記録・45行）。そのあとの変更は無いことを確かめる。
確かめ方: ①配信中のキャンペーンの一覧（campaigns_enabled_1214_raw.json）と同じであること
②変更履歴（meta_history_1213utc_0005_raw.json＝UTC 12/13＝12/13 09:00〜12/14 00:0x JST）: 予算の変更・停止・出稿が記録（12/13b〜d）と同じで、22:23 のあとに無い
③data_query（budgets_1214.txt）は日予算の取り込みが遅れている（クリアビューレインガードフィルムv2・360°マルチクリップ車載スマホホルダー が 01:38 の変更前の値）ので、配信中の広告セットの顔ぶれだけ照らす"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'; LAB = '2026-12-14'
REN = {'伸縮ワックス洗車ブラシv2': '伸縮ワックス洗車ブラシ', 'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', '携帯電動シェーバーv2': '携帯電動シェーバー', '快適マジックインソール v3': '快適マジックインソール', '快適マジックインソール v4': '快適マジックインソール', 'ディスペンサーv3': '壁掛けディスペンサー', '防風あったか裏起毛パンツv2': '防風あったか裏起毛パンツ', 'むくみ取りかっさv2': 'むくみ取りかっさ', 'クリア仕上げガラスクロス v2': 'クリア仕上げガラスクロス'}
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == LAB for r in rows), '追記済み'
state = collections.OrderedDict((( r['campaign'], r['adset']), int(r['daily_budget'])) for r in rows if r['snapshot_date'] == '2026-12-13d')
assert len(state) == 45 and sum(state.values()) == 155800, (len(state), sum(state.values()))
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1214_raw.json'))['data']['data']['results']}
assert {k[0] for k, v in state.items() if v > 0} == enabled, (enabled ^ {k[0] for k, v in state.items() if v > 0})
seen = set()
for l in open(D + 'budgets_1214.txt'):
    if l[0] == '#': continue
    c, a, st, b, cost = l.strip().split(','); k = (REN.get(c, c), a)
    if st == 'ACTIVE' and k in state and state[k] > 0: seen.add(k)
assert seen == {k for k, v in state.items() if v > 0}, ({k for k, v in state.items() if v > 0} - seen)
h = json.load(open(D + 'meta_history_1213utc_0005_raw.json'))['data']['data']['results']['platform_change_list']
BUD = [x for x in h if x['operation'] in ('UPDATE_AD_SET_BUDGET', 'UPDATE_CAMPAIGN_BUDGET', 'CREATE_AD_SET', 'CREATE_CAMPAIGN_GROUP', 'UPDATE_CAMPAIGN_RUN_STATUS', 'UPDATE_AD_SET_RUN_STATUS')]
assert max(x['timestamp'] for x in BUD) <= '2026-12-13T13:23:59', '22:23 のあとに予算・状態の変更がある'
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); [w.writerow([LAB, k[0], k[1], v]) for k, v in state.items()]
print(LAB, len(state), '行・合計', sum(state.values()), '・配信中', len(enabled), 'キャンペーン・最後の変更', max(x['timestamp'] for x in BUD))
