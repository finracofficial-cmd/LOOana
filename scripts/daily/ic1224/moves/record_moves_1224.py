# -*- coding: utf-8 -*-
"""12/24 00:30〜00:52 の変更（ユーザー）を変更履歴で確かめ、budget-snapshots.csv に 2026-12-24a として足す。"""
import json, csv, os
D=os.path.dirname(os.path.abspath(__file__))+'/'; F=D+'../../../../data/budget-snapshots.csv'
h=json.load(open(D+'meta_history_1223utc_raw.json'))['data']['data']['results']['platform_change_list']
h=[x for x in h if x['timestamp']>='2026-12-23T15:00']
bud=sorted((x['timestamp'][11:19],x['campaign_name'],int(x['change_values']['old_value']['old_value'] if isinstance(x['change_values']['old_value'],dict) else x['change_values']['old_value']),int(x['change_values']['new_value']['new_value'] if isinstance(x['change_values']['new_value'],dict) else x['change_values']['new_value'])) for x in h if x['operation']=='UPDATE_AD_SET_BUDGET')
rows=list(csv.DictReader(open(F,encoding='utf-8'))); assert not any(r['snapshot_date']=='2026-12-24a' for r in rows),'追記済み'
st={(r['campaign'],r['adset']):int(r['daily_budget']) for r in rows if r['snapshot_date']=='2026-12-24'}
before=sum(st.values()); new={}
for t,n,o,w in bud:
    k=[k for k in st if k[1]==n or (k[1].replace(' ','')==n.replace(' ',''))]; assert len(k)==1 and st[k[0]]==o,(n,k,o,[st[x] for x in k]); st[k[0]]=w; new[k[0]]=w
with open(F,'a',newline='',encoding='utf-8') as f:
    w=csv.writer(f,lineterminator='\n'); [w.writerow(['2026-12-24a',*k,v]) for k,v in new.items()]
off=sorted((x['timestamp'][11:19],x['campaign_name'],x['campaign_id']) for x in h if x['operation']=='UPDATE_AD_RUN_STATUS_TO_BE_SET_AFTER_REVIEW')
NM={'52593667485212':'高見えレザードアポケットv2 の広告B','52585526941412':'ワイド水切りワイパー の広告B','52585638480212':'スマートノーズEMS美顔器v2 の広告A'}
out=['12/24 00:30〜00:52（日本時間）・ユーザー・変更履歴と配信の状態（adstatus）で確認']+[f"  {t} UTC {n} {o:,} → {w:,}（{w/o-1:+.0%}）" for t,n,o,w in bud]+[f"  {t} UTC 停止 {NM[i]}（{i}）" for t,_,i in off]+[f"合計 {before:,} → {sum(st.values()):,}・配信中 {sum(1 for v in st.values() if v)} 広告セット",'  直読で変わっていない: ワイド水切りワイパー 6,000・クリアビューレインガードフィルムv2 コピー 5,500・伸縮ガラスクリーナー sabu 4,000・カタログ全部（テスト） 15,000']
open(D+'record_moves_1224.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
