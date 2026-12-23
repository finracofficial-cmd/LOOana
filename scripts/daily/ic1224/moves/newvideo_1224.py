# -*- coding: utf-8 -*-
"""12/24 ユーザー「インソール・クリアビュー・ワイド水切りワイパーも新しい動画にした方がいい？」
同じ動画の週ごと（3秒まで見た・見た人が押す・CTR・1人呼ぶ値段・CVR）と、1人呼ぶ値段のサイト平均比（12/16 の決まり: ×1.2 以上なら新しい動画で下がりやすい）"""
import csv, collections, datetime
V=[r for r in csv.DictReader(open('data/daily/daily_ad_video.csv',encoding='utf-8'))]
U=collections.defaultdict(lambda:[0,0.0])
for r in csv.DictReader(open('data/daily/daily_utm_content.csv',encoding='utf-8')):
    u=U[(r['date'],r['utm_content'])]; u[0]+=int(float(r['orders'])); u[1]+=float(r['gross'])+(-abs(float(r['disc'])))
D=lambda a,b:[(datetime.date.fromisoformat(a)+datetime.timedelta(i)).isoformat() for i in range((datetime.date.fromisoformat(b)-datetime.date.fromisoformat(a)).days+1)]
def ag(pred,days):
    s=set(days); t=[0]*4
    for r in V:
        if r['date'] in s and pred(r):
            for i,k in enumerate(('cost','imp','link_clicks','video_3s')): t[i]+=float(r[k] or 0)
    return t
out=[]
P=lambda s: (out.append(s),print(s))
SA={}
for lab,a in (('14日','2026-12-10'),('7日','2026-12-17'),('3日','2026-12-21')):
    t=ag(lambda r:True,D(a,'2026-12-23')); SA[lab]=t[0]/t[2]; n=ag(lambda r:'カタログ' not in r['campaign'],D(a,'2026-12-23')); P(f"サイト平均 {lab}: 1人 {t[0]/t[2]:.0f}円（カタログを除くと {n[0]/n[2]:.0f}円）")
WK=[('2026-11-04','2026-11-10'),('2026-11-11','2026-11-17'),('2026-11-18','2026-11-24'),('2026-11-25','2026-12-01'),('2026-12-02','2026-12-08'),('2026-12-09','2026-12-15'),('2026-12-16','2026-12-22'),('2026-12-23','2026-12-23')]
G={'ワイド水切りワイパー A':lambda r:r['campaign'].startswith('ワイド水切り') and r['ad']=='A',
   'クリアビューレインガードフィルム（同じ動画・最初のキャンペーン〜v2 B〜コピー）':lambda r:'レインガード' in r['campaign'] and r['ad'] in('A','B') ,
   '快適マジックインソール v4-2 B':lambda r:r['ad_id']=='52592594340212','快適マジックインソール v4-2 C':lambda r:r['ad_id']=='52593663466412',
   '快適マジックインソール v4-2 D':lambda r:'インソール' in r['campaign'] and r['ad']=='D',
   '伸縮ガラスクリーナー sabu A':lambda r:r['adset']=='伸縮ガラスクリーナー sabu' and r['ad']=='A'}
for n,f in G.items():
    ids={(r['campaign'],r['adset'],r['ad'],r['ad_id']) for r in V if f(r) and r['date']>='2026-11-04'}; P(f"■ {n}  {[i[2]+':'+i[3]+'/'+i[1] for i in ids]}")
    for a,b in WK:
        t=ag(f,D(a,b))
        if t[2]<5: continue
        o=[0,0.0]
        for d in D(a,b):
            for i in ids:
                u=U.get((d,i[3])); 
                if u: o[0]+=u[0]; o[1]+=u[1]
        avg=ag(lambda r:True,D(a,b)); av=avg[0]/avg[2]
        P(f"  {a[5:]}〜{b[5:]}: {t[0]:,.0f}円・CPM {t[0]/t[1]*1000:,.0f}・3秒 {t[3]/t[1]:.0%}・見た人が押す {t[2]/t[3]:.1%}・CTR {t[2]/t[1]:.2%}・1人 {t[0]/t[2]:.0f}円（平均 {av:.0f} の ×{t[0]/t[2]/av:.2f}）・{t[2]:.0f}人→{o[0]}件（{o[0]/t[2]:.1%}）・売上÷広告費 {o[1]/t[0]:.2f}")
open('scripts/daily/ic1224/moves/newvideo_1224.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
