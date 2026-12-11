# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-12-12 の全体スナップショットを足す（12/12 00:1x）。
もと＝2026-12-11 の全体＋途中の記録 a（12/11 06:10〜06:12 快適マジックインソール v3・ナノガラス爪やすり 8,000→6,500／ディスペンサーv3 を停止）＋ b（10:35 防風あったか裏起毛パンツv2・10:47 むくみ取りかっさv2 を 5,000円で出稿）。
確かめ方: ①data_query（budgets_1212.txt・00:1x）: 配信中の広告セットと日予算が記録と同じ。快適マジックインソール v3・ナノガラス爪やすりは取り込みの遅れで変更の前の 8,000 のまま・ディスペンサーv3 はキャンペーンを止めても広告セットは ACTIVE のまま出る
②配信中のキャンペーンの一覧（campaigns_enabled_1212_raw.json）と同じであること
③変更履歴（meta_history_1211utc_0015_raw.json＝UTC 12/11 の全部＝12/11 09:00〜12/12 00:1x JST）: 出稿2本のほかに予算の変更・停止は無い（課金だけ）"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'; LAB = '2026-12-12'
REN = {'伸縮ワックス洗車ブラシv2': '伸縮ワックス洗車ブラシ', 'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', '携帯電動シェーバーv2': '携帯電動シェーバー', '快適マジックインソール v3': '快適マジックインソール', 'ディスペンサーv3': '壁掛けディスペンサー', '防風あったか裏起毛パンツv2': '防風あったか裏起毛パンツ', 'むくみ取りかっさv2': 'むくみ取りかっさ'}
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == LAB for r in rows), '追記済み'
state = collections.OrderedDict()
for r in rows:
    if r['snapshot_date'] == '2026-12-11': state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
assert len(state) == 38 and sum(state.values()) == 173000, (len(state), sum(state.values()))
PRE = {k: state[k] for k in state}
for lab, cnt in (('2026-12-11a', 3), ('2026-12-11b', 2)):
    n = 0
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget']); n += 1
    assert n == cnt, (lab, n)
assert len(state) == 40 and sum(state.values()) == 172000, (len(state), sum(state.values()))
# ② 配信中の一覧
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1212_raw.json'))['data']['data']['results']}
assert {k[0] for k, v in state.items() if v > 0} == enabled, (enabled ^ {k[0] for k, v in state.items() if v > 0})
# ① data_query
seen = set(); STALE = {('快適マジックインソール', '快適マジックインソール v3'), ('ナノガラス爪やすり', 'ナノガラス爪やすり')}; STOPPED = {('壁掛けディスペンサー', 'ディスペンサーv3')}   # STOPPED＝キャンペーンを止めたが広告セットは ACTIVE のまま出る
for l in open(D + 'budgets_1212.txt'):
    if l[0] == '#': continue
    c, a, st, b, cost = l.strip().split(','); k = (REN.get(c, c), a); assert k in state, ('記録にない広告セット', k)
    if st == 'CAMPAIGN_PAUSED': assert state[k] == 0, ('止めたキャンペーンの記録が 0 でない', k); continue
    if k in STOPPED: assert state[k] == 0 and k[0] not in enabled, k; continue
    seen.add(k); assert st == 'ACTIVE', k
    if k in STALE: assert int(b) == PRE[k] != state[k], ('遅れの値が変更の前と違う', k, b, PRE[k]); continue
    assert state[k] == int(b), ('data_query と記録が違う', k, state[k], b)
assert {k for k, v in state.items() if v > 0} == seen, '予算のある広告セットと data_query の広告セットが違う'
# ③ 変更履歴（UTC 12/11）
h = json.load(open(D + 'meta_history_1211utc_0015_raw.json'))['data']['data']['results']['platform_change_list']
jst = lambda t: f"{(int(t[11:13]) + 9) % 24:02d}:{t[14:16]}"
BUD = [x for x in h if x['operation'] in ('UPDATE_AD_SET_BUDGET', 'UPDATE_CAMPAIGN_BUDGET', 'CREATE_AD_SET', 'CREATE_CAMPAIGN_GROUP', 'UPDATE_CAMPAIGN_RUN_STATUS')]
got = sorted((x['operation'], x['campaign_name']) for x in BUD)
assert got == [('CREATE_AD_SET', 'むくみ取りかっさv2'), ('CREATE_AD_SET', '防風あったか裏起毛パンツv2'), ('CREATE_CAMPAIGN_GROUP', 'むくみ取りかっさv2'), ('CREATE_CAMPAIGN_GROUP', '防風あったか裏起毛パンツv2'), ('UPDATE_CAMPAIGN_RUN_STATUS', 'むくみ取りかっさv2')], got
nv = sorted((x['campaign_name'], x['change_values']['new_value']['new_value']) for x in BUD if x['operation'] in ('UPDATE_AD_SET_BUDGET', 'CREATE_AD_SET'))
assert nv == [('むくみ取りかっさv2', 5000), ('防風あったか裏起毛パンツv2', 5000)], nv
other = [f"{jst(x['timestamp'])} {x['operation']} {x['campaign_name']}（{'Meta' if x['actor_name'] == 'Meta' else 'ユーザー'}）" for x in h if x not in BUD and not x['operation'].endswith('RUN_STATUS')]
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); [w.writerow([LAB, k[0], k[1], v]) for k, v in state.items()]
print(LAB, len(state), '行・合計', sum(state.values()), '・配信中', len(enabled), 'キャンペーン・12/11 09:00 のあとの予算の変更・出稿', [f"{jst(x['timestamp'])} {x['operation']} {x['campaign_name']}" for x in BUD], '・そのほかの記録', other)
