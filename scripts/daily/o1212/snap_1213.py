# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-12-13 の全体スナップショットを足す（12/13 00:5x）。
もと＝2026-12-12 の全体＋途中の記録 a（12/12 02:25 防風あったか裏起毛パンツv2・むくみ取りかっさv2 を停止）＋ b（11:15 姿勢サポートチェアを停止）＋ c（15:09 ナノガラス爪やすりを停止）
＋ d（17:46 W固定スマホ車載ホルダー（主）8,000→6,400／17:48 快適マジックインソール v3 を停止／18:05 快適マジックインソール v4・18:17 伸縮ガラスクリーナー sabu2 を 8,000円で出稿）。
確かめ方: ①data_query（budgets_1213.txt・00:5x）: 配信中の広告セットと日予算が記録と同じ。止めたキャンペーンは CAMPAIGN_PAUSED で出る
②配信中のキャンペーンの一覧（campaigns_enabled_1213_raw.json）と同じであること
③変更履歴（meta_history_1212utc_0050_raw.json＝UTC 12/12 の全部＝12/12 09:00〜12/13 00:5x JST）: 予算の変更・停止・出稿が b〜d と同じ（a の 02:25 は UTC 12/11 の側＝ic1212/h09 の変更履歴で確認済み）"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'; LAB = '2026-12-13'
REN = {'伸縮ワックス洗車ブラシv2': '伸縮ワックス洗車ブラシ', 'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', '携帯電動シェーバーv2': '携帯電動シェーバー', '快適マジックインソール v3': '快適マジックインソール', '快適マジックインソール v4': '快適マジックインソール', 'ディスペンサーv3': '壁掛けディスペンサー', '防風あったか裏起毛パンツv2': '防風あったか裏起毛パンツ', 'むくみ取りかっさv2': 'むくみ取りかっさ'}
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == LAB for r in rows), '追記済み'
state = collections.OrderedDict()
for r in rows:
    if r['snapshot_date'] == '2026-12-12': state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
assert len(state) == 40 and sum(state.values()) == 172000, (len(state), sum(state.values()))
for lab, cnt in (('2026-12-12a', 2), ('2026-12-12b', 1), ('2026-12-12c', 1), ('2026-12-12d', 4)):
    n = 0
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget']); n += 1
    assert n == cnt, (lab, n)
assert len(state) == 42, len(state)
# ② 配信中の一覧
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1213_raw.json'))['data']['data']['results']}
assert {k[0] for k, v in state.items() if v > 0} == enabled, (enabled ^ {k[0] for k, v in state.items() if v > 0})
# ① data_query
seen = set()
for l in open(D + 'budgets_1213.txt'):
    if l[0] == '#': continue
    c, a, st, b, cost = l.strip().split(','); k = (REN.get(c, c), a); assert k in state, ('記録にない広告セット', k)
    if st == 'CAMPAIGN_PAUSED': assert state[k] == 0, ('止めたキャンペーンの記録が 0 でない', k); continue
    seen.add(k); assert st == 'ACTIVE', k
    assert state[k] == int(b), ('data_query と記録が違う', k, state[k], b)
assert {k for k, v in state.items() if v > 0} == seen, '予算のある広告セットと data_query の広告セットが違う'
# ③ 変更履歴（UTC 12/12）
h = json.load(open(D + 'meta_history_1212utc_0050_raw.json'))['data']['data']['results']['platform_change_list']
jst = lambda t: f"{(int(t[11:13]) + 9) % 24:02d}:{t[14:16]}"
BUD = [x for x in h if x['operation'] in ('UPDATE_AD_SET_BUDGET', 'UPDATE_CAMPAIGN_BUDGET', 'CREATE_AD_SET', 'CREATE_CAMPAIGN_GROUP', 'UPDATE_CAMPAIGN_RUN_STATUS')]
got = sorted((x['operation'], x['campaign_name']) for x in BUD)
assert got == sorted([('UPDATE_CAMPAIGN_RUN_STATUS', '姿勢サポートチェア'), ('UPDATE_CAMPAIGN_RUN_STATUS', 'ナノガラス爪やすり'), ('UPDATE_AD_SET_BUDGET', 'W固定スマホ車載ホルダー'), ('UPDATE_CAMPAIGN_RUN_STATUS', '快適マジックインソール v3'),
                      ('CREATE_CAMPAIGN_GROUP', '快適マジックインソール v4'), ('CREATE_AD_SET', '快適マジックインソール v4'), ('CREATE_AD_SET', '伸縮ガラスクリーナー sabu2')]), got
nv = sorted((x['campaign_name'], x['change_values']['new_value']['new_value']) for x in BUD if x['operation'] in ('UPDATE_AD_SET_BUDGET', 'CREATE_AD_SET'))
assert nv == [('W固定スマホ車載ホルダー', 6400), ('伸縮ガラスクリーナー sabu2', 8000), ('快適マジックインソール v4', 8000)], nv
assert all(x['change_values']['new_value'] == 'オフ' for x in BUD if x['operation'] == 'UPDATE_CAMPAIGN_RUN_STATUS')
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); [w.writerow([LAB, k[0], k[1], v]) for k, v in state.items()]
print(LAB, len(state), '行・合計', sum(state.values()), '・配信中', len(enabled), 'キャンペーン・12/12 09:00 のあとの予算の変更・停止・出稿', [f"{jst(x['timestamp'])} {x['operation']} {x['campaign_name']}" for x in BUD])
