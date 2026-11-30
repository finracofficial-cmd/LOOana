# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-12-01 の全体スナップショットを足す（12/01 00:0x）。
もと＝2026-11-30 の全体＋途中の記録 a（04:32〜04:33 サンバイザー 12,000→16,000・マルチクリップ 10,000→8,000）・b（17:38 裏起毛タッチ防寒グローブV2 8,000 出稿）。
確かめ方: ①data_query（budgets_1201.txt・00:0x）: 配信中の広告セットは記録と同じ。ただし data_query の日予算は1日ほど古い値が出ることがあり、
  今回は サンバイザー 12,000・マルチクリップ 10,000（11/30 04:32〜04:33 の変更前）が出ている → この2つだけは「変更前の値」と合うことを確かめる
②配信中のキャンペーンの一覧（campaigns_enabled_1201_raw.json）と同じであること
③変更履歴: 11/30 03:05（o1129/meta_history_1129utc_0305_raw.json）のあと 12/01 00:05 まで、記録していない予算の変更・停止・出稿が無いこと。
  読んだのは UTC 11/29 の全部（11/30 11:08 取得・UTC 11/30 02:08 まで入っている）・UTC 11/30（12/01 00:05 取得）"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'; LAB = '2026-12-01'
REN = {'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', '携帯電動シェーバーv2': '携帯電動シェーバー', '快適マジックインソール v3': '快適マジックインソール'}
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == LAB for r in rows), '追記済み'
state = collections.OrderedDict()
for r in rows:
    if r['snapshot_date'] == '2026-11-30': state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
assert len(state) == 27 and sum(state.values()) == 196500, (len(state), sum(state.values()))
for lab, cnt in (('2026-11-30a', 2), ('2026-11-30b', 1)):
    n = 0
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget']); n += 1
    assert n == cnt, lab
assert len(state) == 28 and sum(state.values()) == 206500, (len(state), sum(state.values()))
H = lambda f: json.load(open(f))['data']['data']['results']['platform_change_list']
# ② 配信中の一覧
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1201_raw.json'))['data']['data']['results']}
assert {k[0] for k, v in state.items() if v > 0} == enabled, (enabled ^ {k[0] for k, v in state.items() if v > 0})
# ① data_query（1日古い値が出ている2つは、変更前の値と合えばよい）
STALE = {('2WAY防眩サンバイザー', '2WAY防眩サンバイザー'): 12000, ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー'): 10000}
seen = set()
for l in open(D + 'budgets_1201.txt'):
    if l[0] == '#': continue
    c, a, st, b, cost = l.strip().split(','); k = (REN.get(c, c), a); assert k in state, ('記録にない広告セット', k)
    if st == 'CAMPAIGN_PAUSED': assert state[k] == 0, ('止めたキャンペーンの記録が 0 でない', k); continue
    seen.add(k); assert st == 'ACTIVE' and (state[k] == int(b) or STALE.get(k) == int(b)), ('data_query と記録が違う', k, state[k], st, b)
assert {k for k, v in state.items() if v > 0} == seen, '予算のある広告セットと data_query の広告セットが違う'
# ③ 変更履歴
h0, h1, h2 = H(D + '../o1129/meta_history_1129utc_0305_raw.json'), H(D + 'meta_history_1129utc_1108_raw.json'), H(D + 'meta_history_1130utc_0005_raw.json')
assert all(h['timestamp'][:10] in ('2026-11-29', '2026-11-30') for h in h1) and all(h['timestamp'].startswith('2026-11-30') for h in h2)
assert {(h['timestamp'], h['operation']) for h in h0} <= {(h['timestamp'], h['operation']) for h in h1}   # 11/30 03:05 に見た UTC 11/29 は、今の UTC 11/29 の中に全部ある
allh = {(h['timestamp'], h['operation'], h['campaign_id']): h for x in (h1, h2) for h in x}
t0 = '2026-11-29T18:05'   # 11/30 03:05（前のスナップショットの確認の時刻）
later = [h for k, h in sorted(allh.items()) if h['timestamp'] > t0]
proc = lambda h: '処理待ち' in (h['change_values'].get('old_value'), h['change_values'].get('new_value'))   # 予算・出稿・再審査に伴う「処理待ち」の出入り
chg = [h for h in later if h['operation'] in ('UPDATE_AD_SET_BUDGET', 'UPDATE_CAMPAIGN_BUDGET', 'CREATE_AD_SET', 'CREATE_AD', 'CREATE_CAMPAIGN_GROUP') or (h['operation'].endswith('RUN_STATUS') and h['actor_name'] != 'Meta' and not proc(h))]
jst = lambda t: f"{(int(t[11:13]) + 9) % 24:02d}:{t[14:16]}"
desc = [f"{jst(h['timestamp'])} {h['operation']} {h['campaign_name']}" for h in chg]
known = {('UPDATE_AD_SET_BUDGET', '2WAY防眩サンバイザー'), ('UPDATE_AD_SET_BUDGET', '360°マルチクリップ車載スマホホルダー'),
         ('CREATE_CAMPAIGN_GROUP', '裏起毛タッチ防寒グローブV2'), ('CREATE_AD_SET', '裏起毛タッチ防寒グローブV2'), ('CREATE_AD', 'A')}
assert {(h['operation'], h['campaign_name']) for h in chg} == known and len(chg) == 5, desc
other = [f"{jst(h['timestamp'])} {h['operation']}（{h['actor_name'] if h['actor_name'] == 'Meta' else 'ユーザー'}）" for h in later if h not in chg and not (h['operation'].endswith('RUN_STATUS') and proc(h))]
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\r\n'); [w.writerow([LAB, k[0], k[1], v]) for k, v in state.items()]
print(LAB, len(state), '行・合計', sum(state.values()), '・配信中', len(enabled), 'キャンペーン・11/30 03:05 のあとの予算の変更／停止／出稿', desc, '・そのほかの記録', other, '・いちばん新しい記録', max(h['timestamp'] for h in h2))
