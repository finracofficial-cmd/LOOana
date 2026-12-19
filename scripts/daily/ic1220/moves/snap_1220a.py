# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-12-20a（12/20 00:27〜00:41 の予算の変更）を足す。
確かめ方: ①変更履歴（meta_history_1219_1220utc_0043_raw.json・名前は「ユーザー」に置き換え済み）の予算の変更が下の5件だけ
②12/20 00:4x に5キャンペーンの広告セットを直接読んで同じ日予算（伸縮ガラスクリーナー 主 11,000・sabu 5,000・sabu 3 4,000／スマートノーズEMS美顔器v2 13,000／4-in-1マルチクリーナー 7,500／カタログ全部（テスト） 13,000／ソーラー充電式トランクセンサーライト 10,000＝変わらず）"""
import csv, os, json
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../../data/budget-snapshots.csv'
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == '2026-12-20a' for r in rows), '追記済み'
base = {(r['campaign'], r['adset']): int(r['daily_budget']) for r in rows if r['snapshot_date'] == '2026-12-20'}
h = json.load(open(D + 'meta_history_1219_1220utc_0043_raw.json'))['data']['data']['results']['platform_change_list']
bud = sorted((x['timestamp'], x['campaign_name'], x['change_values']['old_value']['old_value'], x['change_values']['new_value']['new_value'])
             for x in h if x['operation'] == 'UPDATE_AD_SET_BUDGET' and x['timestamp'] >= '2026-12-19T15:00')
assert bud == [('2026-12-19T15:27:10+0000', 'スマートノーズEMS美顔器v2', 16000, 13000),
               ('2026-12-19T15:27:28+0000', '4-in-1マルチクリーナー', 9500, 7500),
               ('2026-12-19T15:27:44+0000', 'カタログ全部（テスト）', 11000, 13000),
               ('2026-12-19T15:40:45+0000', '伸縮ガラスクリーナー sabu', 8000, 5000),
               ('2026-12-19T15:41:01+0000', '伸縮ガラスクリーナー', 8000, 11000)], bud
NEW = {('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2'): 13000, ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー'): 7500,
       ('カタログ全部（テスト）', 'カタログ全部（テスト）'): 13000, ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu'): 5000,
       ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'): 11000}
for k in NEW: assert k in base, k
OLD = {k: base[k] for k in NEW}
assert OLD == {('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2'): 16000, ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー'): 9500,
               ('カタログ全部（テスト）', 'カタログ全部（テスト）'): 11000, ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu'): 8000,
               ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'): 8000}, OLD
assert base[('ソーラー充電式トランクセンサーライト', 'ソーラー充電式トランクセンサーライト')] == 10000
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); [w.writerow(['2026-12-20a', k[0], k[1], v]) for k, v in NEW.items()]
t0 = sum(base.values()); t1 = t0 + sum(NEW[k] - OLD[k] for k in NEW)
print('合計', t0, '→', t1)
