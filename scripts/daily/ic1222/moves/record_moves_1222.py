# -*- coding: utf-8 -*-
"""12/22 06:03〜06:09 の変更（ユーザー「予算調整したわインソールはcだけいったんのこした」）を変更履歴と直読で確かめ、
budget-snapshots.csv に 2026-12-22a として足す。"""
import json, csv, os
D=os.path.dirname(os.path.abspath(__file__))+'/'; F=D+'../../../../data/budget-snapshots.csv'
h=json.load(open(D+'meta_history_1221_1222utc_raw.json'))['data']['data']['results']['platform_change_list']
bud=sorted((x['timestamp'][11:19],x['campaign_name'],x['change_values']['old_value']['old_value'],x['change_values']['new_value']['new_value']) for x in h if x['operation']=='UPDATE_AD_SET_BUDGET' and x['timestamp']>='2026-12-21T15:00')
for b in bud: print('UTC',*b)
exp=[('W固定スマホ車載ホルダー',4000,5000),('W固定スマホ車載ホルダー -sab',6500,8000),('ソーラー充電式トランクセンサーライト',12000,10000),('クリアビューレインガードフィルムv2 - コピー',8000,5500),('4-in-1マルチクリーナー',7500,6000),('伸縮ガラスクリーナー',8000,6000),('ワイド水切りワイパー',9500,7500)]
assert [(b[1],b[2],b[3]) for b in bud]==exp, bud
rows=list(csv.DictReader(open(F))); assert not any(r['snapshot_date']=='2026-12-22a' for r in rows), '追記済み'
add=[('W固定スマホ車載ホルダー','W固定スマホ車載ホルダー',5000),('W固定スマホ車載ホルダー','W固定スマホ車載ホルダー -sab',8000),
     ('ソーラー充電式トランクセンサーライト','ソーラー充電式トランクセンサーライト',10000),('クリアビューレインガードフィルムv2','クリアビューレインガードフィルムv2 - コピー',5500),
     ('4-in-1マルチクリーナー','4-in-1マルチクリーナー',6000),('伸縮ガラスクリーナー','伸縮ガラスクリーナー',6000),('ワイド水切りワイパー','ワイド水切りワイパー',7500),
     ('伸縮ガラスクリーナー','伸縮ガラスクリーナー sabu 3',0)]
st={(r['campaign'],r['adset']):int(r['daily_budget']) for r in rows if r['snapshot_date']=='2026-12-22'}
for a in add: assert (a[0],a[1]) in st, a
before=sum(st.values()); [st.__setitem__((a[0],a[1]),a[2]) for a in add]
with open(F,'a',newline='') as f:
    w=csv.writer(f,lineterminator='\n'); [w.writerow(['2026-12-22a',*a]) for a in add]
print('合計', before, '→', sum(st.values()), '・配信中の広告セット', sum(1 for v in st.values() if v>0))
