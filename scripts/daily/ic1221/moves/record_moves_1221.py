# -*- coding: utf-8 -*-
"""12/21 00:16〜00:28 の予算の変更（ユーザー「広告は諸々変えたわ」・iPhone の広告マネージャ）を budget-snapshots に 2026-12-21a として足す。
確かめ方: 変更履歴（meta_history_1220_1221utc_raw.json・操作した人の名前は「ユーザー」に置き換え済み）の予算の変更8件と一致させる"""
import csv, json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../../data/budget-snapshots.csv'
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == '2026-12-21a' for r in rows), '追記済み'
base = {(r['campaign'], r['adset']): int(r['daily_budget']) for r in rows if r['snapshot_date'] == '2026-12-21'}
CH = [('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド２', 21000, 18000), ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド２冬テスト', 8000, 6500),
      ('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2', 13000, 11000), ('油膜除去＆撥水ガラスクリーナー', '油膜除去＆撥水ガラスクリーナー', 10000, 8000),
      ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー', 11000, 8000), ('ソーラー充電式トランクセンサーライト', 'ソーラー充電式トランクセンサーライト', 10000, 12000),
      ('クリアビューレインガードフィルムv2', 'クリアビューレインガードフィルムv2 - コピー', 5500, 8000), ('カタログ全部（テスト）', 'カタログ全部（テスト）', 13000, 15000)]
h = json.load(open(D + 'meta_history_1220_1221utc_raw.json'))['data']['data']['results']['platform_change_list']
bud = sorted((x['change_values']['old_value']['old_value'], x['change_values']['new_value']['new_value']) for x in h if x['operation'] == 'UPDATE_AD_SET_BUDGET')
assert bud == sorted((a, b) for _, _, a, b in CH), bud
for c, s, a, b in CH: assert base[(c, s)] == a, (c, s, base[(c, s)], a)
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); [w.writerow(['2026-12-21a', c, s, b]) for c, s, a, b in CH]
new = dict(base); new.update({(c, s): b for c, s, a, b in CH})
print('合計', sum(base.values()), '→', sum(new.values()))
