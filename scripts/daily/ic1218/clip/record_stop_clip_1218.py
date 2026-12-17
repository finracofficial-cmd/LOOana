# -*- coding: utf-8 -*-
"""12/18 08:34 360°マルチクリップ車載スマホホルダーのキャンペーンを停止（ユーザー「停止したよ」・iPhone の広告マネージャ）の記録。
確かめ方: 変更履歴（meta_history_1217_1218utc_0836_raw.json・操作した人の名前は「ユーザー」に置き換えて保存）＋ 配信中の一覧（campaigns_enabled_0836_raw.json）
通算は data/daily（11/16〜12/17）＋ Meta の通算（meta_clip_1116_1218_0838_raw.json・08:38 取得）。週ごとの数字は clip_1218.txt"""
import json, csv, os, datetime, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; R = D + '../../../../'
JST = datetime.timezone(datetime.timedelta(hours=9))
H = json.load(open(D + 'meta_history_1217_1218utc_0836_raw.json', encoding='utf-8'))['data']['data']['results']['platform_change_list']
ch = []
for x in H:
    t = datetime.datetime.strptime(x['timestamp'], '%Y-%m-%dT%H:%M:%S%z').astimezone(JST)
    if t < datetime.datetime(2026, 12, 18, 4, 25, tzinfo=JST): continue
    if x['operation'] == 'AD_ACCOUNT_BILLING_CHARGE': continue
    assert x['actor_name'] == 'ユーザー' and x['application_name'] == 'Ads Manager App for iOS', x
    ch.append((t.strftime('%H:%M'), x['campaign_name'], x['operation'], x['change_values'].get('old_value'), x['change_values'].get('new_value')))
assert ch == [('08:34', '360°マルチクリップ車載スマホホルダー', 'UPDATE_CAMPAIGN_RUN_STATUS', 'アクティブ', 'オフ')], ch
en = [c['name'] for c in json.load(open(D + 'campaigns_enabled_0836_raw.json'))['data']['data']['results']]
assert len(en) == 12 and '360°マルチクリップ車載スマホホルダー' not in en, en

# 予算の記録（部分・2026-12-18b）
F = R + 'data/budget-snapshots.csv'; LAB = '2026-12-18b'
rows = list(csv.DictReader(open(F)))
state = collections.OrderedDict(((r['campaign'], r['adset']), int(r['daily_budget'])) for r in rows if r['snapshot_date'] == '2026-12-18')
for r in rows:
    if r['snapshot_date'] == '2026-12-18a': state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
assert sum(state.values()) == 149000, sum(state.values())
K = ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー'); assert state[K] == 4000; state[K] = 0
total = sum(state.values()); assert total == 145000, total
if not any(r['snapshot_date'] == LAB for r in rows):
    with open(F, 'a', newline='') as f: csv.writer(f, lineterminator='\n').writerow([LAB, K[0], K[1], 0])

M = [l.strip().split(',') for l in json.load(open(D + 'meta_clip_1116_1218_0838_raw.json'))['data']['data'].split('\n')[1:]]
mc = sum(int(m[3]) for m in M); mi = sum(int(m[4]) for m in M); mk = sum(int(m[5]) for m in M); ml = sum(int(m[6]) for m in M); ma = sum(int(m[7]) for m in M); mp = sum(int(m[8]) for m in M)
B = [m for m in M if m[2] == 'B'][0]; C = [m for m in M if m[2] == 'C'][0]
ad17 = sum(int(r['cost']) for r in csv.DictReader(open(R + 'data/daily/daily_ad.csv')) if r['campaign'] == '360°マルチクリップ車載スマホホルダー')
out = ['# 12/18 08:34 360°マルチクリップ車載スマホホルダーのキャンペーンを停止（ユーザー「停止したよ」・iPhone の広告マネージャ）',
       '# 確かめ方: 変更履歴（08:36 取得・操作した人の名前は「ユーザー」に置き換えて保存）＋ 配信中の一覧（08:36・12キャンペーン）',
       '08:34 360°マルチクリップ車載スマホホルダー アクティブ → オフ（朝の一覧は 4,000 → 3,200・08:3x にこちらは「止めてよい（基準より強い案）」と答えていた）',
       f'日予算の合計 149,000 → {total:,}・配信中 {len(en)}キャンペーン（budget-snapshots {LAB}）',
       '',
       '# 通算（11/16〜12/18 08:34）',
       '  data/daily（11/16〜12/17）: 126個・広告費 274,352・粗利 371,391・倍率 1.35・利益 +97,039（週ごとは clip_1218.txt）',
       f'  Meta の通算（〜12/18 08:38）: 広告費 {mc:,}・表示 {mi:,}・クリック {mk:,}・1人呼ぶ値段 {mc/mk:.0f}円・クリック率 {mk/mi:.2%}・着いた数 {ml:,}・Meta のカート {ma}・Meta の購入 {mp}（12/18 の 0時〜停止までの広告費 {mc-ad17:,}＝確定前の差を含む）',
       f"  広告B: 広告費 {int(B[3]):,}・クリック {int(B[5]):,}・1人 {int(B[3])/int(B[5]):.0f}円／広告C（12/06〜）: 広告費 {int(C[3]):,}（全体の {int(C[3])/mc:.1%}）・クリック {int(C[5])}・1人 {int(C[3])/int(C[5]):.0f}円・Meta の購入 {C[8]}"]
open(D + 'record_stop_clip_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
