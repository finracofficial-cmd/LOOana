# -*- coding: utf-8 -*-
"""12/22 14時台: タスクごとの大きさ（1日いくら）の目安。保存済みのファイルだけ。"""
import csv, collections, datetime as dt
R='/home/user/LOOana/'
src=open(R+'scripts/product_tabs.py',encoding='utf-8').read(); g={}; exec(src[src.index('COST = {'):src.index('PRICE = {')],g); COST=g['COST']
A=collections.defaultdict(lambda:[0.0,0,0]); T=collections.defaultdict(lambda:[0.0,0,0])
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv',encoding='utf-8')):
    for d,k in ((A,(r['date'],r['ad_id'])),(T,r['date'])):
        a=d[k]; a[0]+=float(r['cost']); a[1]+=int(float(r['imp'])); a[2]+=int(float(r['link_clicks']))
U=collections.defaultdict(lambda:[0,0.0])
for r in csv.DictReader(open(R+'data/daily/daily_utm_content.csv',encoding='utf-8')):
    u=U[(r['date'],r['utm_content'])]; u[0]+=int(r['orders']); u[1]+=float(r['gross'])-float(r['disc'])
def days(a,b):
    d=dt.date.fromisoformat(a); e=dt.date.fromisoformat(b)
    while d<=e: yield d.isoformat(); d+=dt.timedelta(1)
out=[]
def P(s): out.append(s); print(s)
P('■ アカウントの1人呼ぶ値段（広告費÷クリック）')
W={}
for lab,a,b in (('11/18〜24','2026-11-18','2026-11-24'),('12/01〜07','2026-12-01','2026-12-07'),('12/08〜14（12/14 除く）','2026-12-08','2026-12-13'),('12/15〜21','2026-12-15','2026-12-21')):
    s=[0.0,0,0]
    for d in days(a,b):
        for i in range(3): s[i]+=T[d][i]
    W[lab]=s[0]/s[2]; P(f"  {lab}: 見せる値段 {s[0]/s[1]*1000:,.0f}円・押す割合 {s[2]/s[1]:.2%}・1人 {s[0]/s[2]:.0f}円・広告費/日 {s[0]/len(list(days(a,b))):,.0f}円")
r7=1.353; b=143500; c0,c1=W['12/15〜21'],W['11/18〜24']
P(f"  1人の値段が 11/18〜24 に戻ると: 倍率 {r7} → {r7*c0/c1:.2f}・利益/日（日予算 {b:,} のまま） {b*(r7-1):,.0f} → {b*(r7*c0/c1-1):,.0f}円（差 {b*(r7*c0/c1-1)-b*(r7-1):+,.0f}）")
P(f"  1割下がると: 倍率 {r7/0.9:.2f}・差 {b*(r7/0.9-r7):+,.0f}円/日")
P('■ 広告セットの印つきだけの倍率（7日 12/15〜21・粗利率は商品の値）')
G={'快適マジックインソール v4-2（B＋C）':(['52592594340212','52593663466412'],1-677/3980*1.0),'電動スピンスクラバー':(['52593798792412'],1-2605/7980),'伸縮ガラスクリーナー sabu':(['52574893796212'],0.748)}
for k,(ids,m) in G.items():
    sp=sum(A[(d,i)][0] for d in days('2026-12-15','2026-12-21') for i in ids); cl=sum(A[(d,i)][2] for d in days('2026-12-15','2026-12-21') for i in ids)
    o=sum(U[(d,i)][0] for d in days('2026-12-15','2026-12-21') for i in ids); s=sum(U[(d,i)][1] for d in days('2026-12-15','2026-12-21') for i in ids)
    n=len([1 for d in days('2026-12-15','2026-12-21') if sum(A[(d,i)][0] for i in ids)>0])
    P(f"  {k}: 広告費 {sp:,.0f}・1人 {sp/max(1,cl):.0f}円・注文 {o}・売上 {s:,.0f}・倍率（粗利率 {m:.0%}）{s*m/max(1,sp):.2f}・利益/日 {(s*m-sp)/max(1,n):+,.0f}円（{n}日）")
P('■ 続ける線に届いた場合（倍率 1.25）の1日の利益と、いまとの差')
for k,b,now in (('快適マジックインソール v4-2',8000,None),('電動スピンスクラバー',8000,1.21),('伸縮ガラスクリーナー sabu',5000,1.00)):
    P(f"  {k}: 日予算 {b:,} → 1.25 なら +{b*.25:,.0f}円/日"+(f"（いま {now} なら {b*(now-1):+,.0f}・差 {b*(1.25-now):+,.0f}）" if now else ''))
open(R+'scripts/daily/ic1222/act/sizes_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
