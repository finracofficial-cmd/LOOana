# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-12-03 の全体スナップショットを足す（12/03 00:1x）。
もと＝2026-12-02 の全体＋途中の記録 a（01:41 スマートノーズEMS美顔器v2 12,000→14,000）・b（07:56〜07:57 伸縮ガラスクリーナー 主 18,000→14,000・sabu 19,000→15,000）・c（19:22 ワイパーリフレッシュツール 8,000 出稿）。
確かめ方: ①data_query（budgets_1203.txt・00:0x）: 配信中の広告セットが記録と同じ。日予算は 伸縮ガラスクリーナー 2本とスマートノーズEMS美顔器v2 だけ 12/02 の変更前の値（1日古い値）が出る → その3行は変更前の値と一致することを確かめる
②配信中のキャンペーンの一覧（campaigns_enabled_1203_raw.json）と同じであること
③変更履歴（UTC 12/01 の最新20件〔ic1202/h14・12/02 15:3x の取得〕・UTC 12/02〔12/03 00:0x の取得〕）: 12/02 00:00 のあとの予算の変更・出稿が b・c と同じ。a（01:41）は 20件に入らなかったので、12/02 01:54 の直読（ic1202/moves/record_moves_1202.txt）で確かめた分を使う"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'; LAB = '2026-12-03'
REN = {'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', '携帯電動シェーバーv2': '携帯電動シェーバー', '快適マジックインソール v3': '快適マジックインソール'}
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == LAB for r in rows), '追記済み'
state = collections.OrderedDict()
for r in rows:
    if r['snapshot_date'] == '2026-12-02': state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
assert len(state) == 29 and sum(state.values()) == 202500, (len(state), sum(state.values()))
before = dict(state)
for lab, cnt in (('2026-12-02a', 1), ('2026-12-02b', 2), ('2026-12-02c', 1)):
    n = 0
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget']); n += 1
    assert n == cnt, lab
assert len(state) == 30 and sum(state.values()) == 204500, (len(state), sum(state.values()))
STALE = {('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'), ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu'), ('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2')}
# ② 配信中の一覧
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1203_raw.json'))['data']['data']['results']}
assert {k[0] for k, v in state.items() if v > 0} == enabled, (enabled ^ {k[0] for k, v in state.items() if v > 0})
# ① data_query
seen = set()
for l in open(D + 'budgets_1203.txt'):
    if l[0] == '#': continue
    c, a, st, b, cost = l.strip().split(','); k = (REN.get(c, c), a); assert k in state, ('記録にない広告セット', k)
    if st == 'CAMPAIGN_PAUSED': assert state[k] == 0, ('止めたキャンペーンの記録が 0 でない', k); continue
    seen.add(k); assert st == 'ACTIVE', k
    if k in STALE: assert before[k] == int(b) and state[k] != int(b), ('1日古い値のはずの行', k, before[k], state[k], b)
    else: assert state[k] == int(b), ('data_query と記録が違う', k, state[k], b)
assert {k for k, v in state.items() if v > 0} == seen, '予算のある広告セットと data_query の広告セットが違う'
# ③ 変更履歴
H = lambda f: json.load(open(f))['data']['data']['results']['platform_change_list']
h = H(D + '../ic1202/h14/meta_history_1201_1202utc_raw.json') + H(D + 'meta_history_1202utc_0003_raw.json')
h = list({(x['timestamp'], x['operation'], x['campaign_id']): x for x in h}.values())
t0 = '2026-12-01T15:00'   # 12/02 00:00
later = sorted([x for x in h if x['timestamp'] > t0], key=lambda x: x['timestamp'])
jst = lambda t: f"{(int(t[11:13]) + 9) % 24:02d}:{t[14:16]}"
BUD = [x for x in later if x['operation'] in ('UPDATE_AD_SET_BUDGET', 'UPDATE_CAMPAIGN_BUDGET', 'CREATE_AD_SET', 'CREATE_CAMPAIGN_GROUP') or (x['operation'] in ('UPDATE_CAMPAIGN_RUN_STATUS',))]
got = sorted((x['operation'], x['campaign_name']) for x in BUD)
assert got == sorted([('UPDATE_AD_SET_BUDGET', '伸縮ガラスクリーナー'), ('UPDATE_AD_SET_BUDGET', '伸縮ガラスクリーナー sabu'), ('CREATE_CAMPAIGN_GROUP', 'ワイパーリフレッシュツール'), ('CREATE_AD_SET', 'ワイパーリフレッシュツール')]), got
other = [f"{jst(x['timestamp'])} {x['operation']} {x['campaign_name']}（{'Meta' if x['actor_name'] == 'Meta' else 'ユーザー'}）" for x in later if x not in BUD and not x['operation'].endswith('RUN_STATUS')]
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\r\n'); [w.writerow([LAB, k[0], k[1], v]) for k, v in state.items()]
print(LAB, len(state), '行・合計', sum(state.values()), '・配信中', len(enabled), 'キャンペーン・12/02 00:00 のあとの予算の変更・出稿', [f"{jst(x['timestamp'])} {x['operation']} {x['campaign_name']}" for x in BUD], '・そのほかの記録', other, '・いちばん新しい記録', max(x['timestamp'] for x in h))
