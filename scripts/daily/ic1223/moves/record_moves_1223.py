# -*- coding: utf-8 -*-
"""12/23 00:20〜00:26 の変更（12/23 朝の一覧の実行）を変更履歴で確かめ、budget-snapshots.csv に 2026-12-23a として足す。"""
import json, csv, os
D=os.path.dirname(os.path.abspath(__file__))+'/'; F=D+'../../../../data/budget-snapshots.csv'
h=json.load(open(D+'meta_history_1222_1223utc_raw.json'))['data']['data']['results']['platform_change_list']
bud=sorted((x['timestamp'][11:19],x['campaign_name'],x['change_values']['old_value']['old_value'],x['change_values']['new_value']['new_value']) for x in h if x['operation']=='UPDATE_AD_SET_BUDGET' and x['timestamp']>='2026-12-22T15:00')
exp=[('4-in-1マルチクリーナー',6000,7500),('油膜除去＆撥水ガラスクリーナー',8000,9500),('ワイド水切りワイパー',7500,6000),('ナノガラス脱毛パッド２',18000,15000),('ナノガラス脱毛パッド２冬テスト',6500,5000),('伸縮ガラスクリーナー',6000,5000),('伸縮ガラスクリーナー sabu',5000,4000)]
assert [(b[1],b[2],b[3]) for b in bud]==exp, bud
rows=list(csv.DictReader(open(F))); assert not any(r['snapshot_date']=='2026-12-23a' for r in rows), '追記済み'
st={(r['campaign'],r['adset']):int(r['daily_budget']) for r in rows if r['snapshot_date']=='2026-12-23'}
before=sum(st.values()); add=[]
for n,o,w in exp:
    k=[k for k in st if k[1]==n]; assert len(k)==1 and st[k[0]]==o, (n,k); st[k[0]]=w; add.append((*k[0],w))
with open(F,'a',newline='') as f:
    w=csv.writer(f,lineterminator='\n'); [w.writerow(['2026-12-23a',*a]) for a in add]
out=['12/23 00:20〜00:26（日本時間）・iPhone の広告マネージャ・ユーザー']+[f"  {b[0]} UTC {b[1]} {b[2]:,} → {b[3]:,}" for b in bud]+[f"合計 {before:,} → {sum(st.values()):,}・配信中の広告セット {sum(1 for v in st.values() if v>0)}・電動スピンスクラバー 広告A の停止は 00:30 の時点で履歴に無い"]
open(D+'record_moves_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
