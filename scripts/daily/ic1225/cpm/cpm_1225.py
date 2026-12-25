# -*- coding: utf-8 -*-
"""12/25 17時台 ユーザー「CPM の高騰具合は今どう？／商品別の CPM は？／CPM が高くても CTR・CVR が高ければ問題ない？」
7日＝12/18〜12/24（終日・daily_ad_video.csv と印つきの注文 daily_utm_content.csv）・今日＝12/25 17時ごろまで（Meta・途中）。
商品の倍率は 7日・商品の全部の注文（scripts/daily/ic1225/view/view_1224.txt の1段目）。"""
import csv, collections, re
import sys; sys.path.insert(0,'/home/user/LOOana/scripts')
src=open('/home/user/LOOana/scripts/start_here.py',encoding='utf-8').read()
i=src.index('ALIAS'); ALIAS={}
m=re.search(r'^ALIAS\s*=\s*(\{.*?^\}|\{.*?\})', src, re.S|re.M)
if m: ALIAS=eval(m.group(1))
B='/home/user/LOOana/'
days=[f'2026-12-{d}' for d in range(18,25)]
A=collections.defaultdict(lambda:[0,0,0]); AD={}
for r in csv.DictReader(open(B+'data/daily/daily_ad_video.csv',encoding='utf-8')):
    if r['date'] in days:
        k=r['campaign']; a=A[k]; a[0]+=float(r['cost']); a[1]+=int(float(r['imp'])); a[2]+=int(float(r['link_clicks']))
    AD[r['ad_id']]=r['campaign']
O=collections.Counter()
CID={'6966272711008':'カタログ全部（テスト）'}
for r in csv.DictReader(open(B+'data/daily/daily_utm_content.csv',encoding='utf-8')):
    if r['date'] in days:
        c=r['utm_content']; al=ALIAS.get(c,c); al=al if isinstance(al,str) else al[0]
        k=CID.get(r['utm_campaign']) or AD.get(al) or AD.get(c)
        if k: O[k]+=int(float(r['orders']))
T=collections.defaultdict(lambda:[0,0,0])
for l in open(B+'scripts/daily/ic1225/cpm/today_raw.txt',encoding='utf-8'):
    x=l.strip().split(',')
    if len(x)<5: continue
    t=T[x[0]]
    for j in range(3): t[j]+=int(x[2+j])
R={'ソーラー充電式トランクセンサーライト':1.79,'ナノガラス脱毛パッド':1.31,'油膜除去＆撥水ガラスクリーナー':1.69,'W固定スマホ車載ホルダー':1.31,'高見えレザードアポケットv2':1.39,'4-in-1マルチクリーナー':1.39,'快適マジックインソール v4':1.29,'スマートノーズEMS美顔器v2':1.13,'クリアビューレインガードフィルムv2':1.17,'伸縮ガラスクリーナー':0.99,'ワイド水切りワイパー':0.97,'カタログ全部（テスト）':1.48}
out=['商品（7日 12/18〜24）｜見せる値段CPM｜CTR｜1人呼ぶ値段｜CVR（印つきの注文÷クリック）｜商品の倍率｜今日 CPM・CTR・1人（17時ごろまで）']
rows=[]
for k,a in A.items():
    if a[0]<3000: continue
    rows.append((a[0]/a[1]*1000,k,a[2]/a[1]*100,a[0]/a[2],O[k]/a[2]*100,R.get(k),O[k]))
rows.sort(reverse=True)
for cpm,k,ctr,cpc,cvr,r,o in rows:
    t=T.get(k); s=f'{t[0]/t[1]*1000:,.0f}円・{t[2]/t[1]*100:.2f}%・{t[0]/t[2]:.0f}円（{t[2]}人）' if t and t[2] else '—'
    out.append(f'{k}｜{cpm:,.0f}円｜{ctr:.2f}%｜{cpc:.0f}円｜{cvr:.1f}%（{o}件）｜{r if r else "—"}｜{s}')
t=T['クリップ式ソーラーセンサーライト']; out.append(f'クリップ式ソーラーセンサーライト（12/24〜）今日｜{t[0]/t[1]*1000:,.0f}円｜{t[2]/t[1]*100:.2f}%｜{t[0]/t[2]:.0f}円')
tot=[sum(a[j] for a in A.values()) for j in range(3)]; td=[sum(a[j] for a in T.values()) for j in range(3)]
out.append(f'合計 7日 {tot[0]/tot[1]*1000:,.0f}円・{tot[2]/tot[1]*100:.2f}%・{tot[0]/tot[2]:.0f}円／今日 {td[0]/td[1]*1000:,.0f}円・{td[2]/td[1]*100:.2f}%・{td[0]/td[2]:.0f}円（広告費 {td[0]:,}）')
def corr(x,y):
    n=len(x); mx=sum(x)/n; my=sum(y)/n
    return sum((a-mx)*(b-my) for a,b in zip(x,y))/(sum((a-mx)**2 for a in x)*sum((b-my)**2 for b in y))**.5
rr=[r for r in rows if r[5]]
out.append(f'倍率との相関（{len(rr)}本）: CPM {corr([r[0] for r in rr],[r[5] for r in rr]):+.2f}・CTR {corr([r[2] for r in rr],[r[5] for r in rr]):+.2f}・1人 {corr([r[3] for r in rr],[r[5] for r in rr]):+.2f}・CPM と CTR {corr([r[0] for r in rr],[r[2] for r in rr]):+.2f}')
# 同じキャンペーンどうし: 今日 ÷ 7日（今日の表示の割合でそろえる）
ks=[k for k in T if k in A and T[k][1]>300]
w=sum(T[k][1] for k in ks); up=sum(T[k][0] for k in ks); base=sum(A[k][0]/A[k][1]*T[k][1] for k in ks); bc=sum(A[k][2]/A[k][1]*T[k][1] for k in ks)
out.append(f'同じキャンペーンどうし（{len(ks)}本）: 今日 ÷ 7日 見せる値段 ×{up/base:.2f}・押す割合 ×{sum(T[k][2] for k in ks)/bc:.2f}')
H=[('12-15',91650,31008,850),('12-16',95877,31594,837),('12-17',110584,36596,1049),('12-18',97945,33014,923),('12-19',104945,34130,1046),('12-20',113053,35100,1111),('12-21',98956,28509,859),('12-22',83388,26306,750),('12-23',80183,26988,832),('12-24',79062,23325,753),('12-25',89478,24838,714)]
out.append('0〜15時台どうし（アカウント）: '+'／'.join(f'{d} {c/i*1000:,.0f}円・{k/i*100:.2f}%・1人{c/k:.0f}円' for d,c,i,k in H))
open(B+'scripts/daily/ic1225/cpm/cpm_1225.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
