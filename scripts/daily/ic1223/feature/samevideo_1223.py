# -*- coding: utf-8 -*-
"""12/23 17時台 ユーザー「同じ広告を別のキャンペーンで出したら神がかる可能性もあるんじゃね」
同じ動画（Meta の動画素材IDが同じ、または記録で同じと確かめたもの）を、別のキャンペーン・広告セットで出した例を全部並べる。
比べる相手: 元が止まっていれば元の最後の14日（配信日）・一緒に走っていれば同じ日の元。店のほかの広告の同じ日の値段で相場の差も引く。"""
import csv, collections, statistics as st
D=collections.defaultdict(lambda:[0,0,0,0,0.]); T=collections.defaultdict(lambda:[0,0,0])
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad_video.csv',encoding='utf-8')):
    c,i,k=float(r['cost']),float(r['imp']),float(r['link_clicks']); a=D[(r['ad_id'],r['date'])]
    a[0]+=c;a[1]+=i;a[2]+=k;a[3]+=float(r['video_3s'] or 0);a[4]+=float(r['purchases'] or 0)
    t=T[r['date']]; t[0]+=c;t[1]+=i;t[2]+=k
days=lambda ad:sorted(d for (x,d),v in D.items() if x==ad and v[0]>=300)
def S(ad,ds):
    v=[sum(D[(ad,d)][j] for d in ds) for j in range(5)]
    o=[sum(T[d][j]-D[(ad,d)][j] for d in ds) for j in range(3)]
    return dict(cost=v[0],clk=v[2],cpc=v[0]/v[2] if v[2] else 0,ctr=v[2]/v[1],cpm=v[0]/v[1]*1000,cpa=v[0]/v[4] if v[4] else 0,pur=v[4],mk=o[0]/o[2])
PAIRS=[('形状記憶日傘 同時並行テスト','6964122434808','6967753087008','記録'),
('壁掛けディスペンサー コピー','6944948583408','6959738865208','素材ID'),('壁掛けディスペンサー 0427','6959738865208','6971031674808','素材ID'),
('壁掛けディスペンサー 0510全方位','6971031674808','6982360772208','素材ID'),('壁掛けディスペンサー 0520類似5%','6982360772208','6992055284408','素材ID'),
('壁掛けディスペンサー ０７２３','6992055284408','52546579181612','素材ID'),('壁掛けディスペンサー v2','6944948583408','52586740025212','素材ID'),
('ナノガラス脱毛パッド３ D（作り直し）','52573313685012','52579868564612','素材ID'),
('快適マジックインソール 2（1017.mp4）→ A-コピー','52577255539012','52583245258812','素材ID'),
('快適マジックインソール v3','52554797283212','52585861144012','記録'),('携帯電動シェーバー v2','52528278842812','52585641714812','記録'),
('携帯電動シェーバー v3','52585641714812','52593431594012','素材ID'),('ポータブルヒートシーラー v2 B','52575808823012','52586737008812','素材ID'),
('クリアビューレインガードフィルム v2','52583584030412','52587770019812','素材ID'),('クリアビューレインガードフィルム v2 コピー','52587770019812','52593672799012','素材ID'),
('姿勢サポートチェア v2','52551798092612','52588145826012','記録'),('2WAYシートボックス v2','52552623765812','52588310741012','記録'),
('伸縮ワックス洗車ブラシ v2','52579156021812','52591068825012','素材ID'),('防風あったか裏起毛パンツ v2','52584918997412','52592164822812','素材ID')]
out=[]; P=lambda s='':(print(s),out.append(s))
P('出し直し（同じ動画）｜始まり・配信日数｜元 → 新しいほう 1人呼ぶ値段（比）｜相場の差を引いた比｜CPM の比｜CTR の比｜1購入の広告費（Meta 計上）元 → 新｜新のクリック')
R=[]
for n,o,w,how in PAIRS:
    wd=days(w); od=days(o)
    if not wd or not od: P(f'{n}: データなし {len(od)} {len(wd)}'); continue
    nd=wd[:14]; pre=[d for d in od if d<nd[0]][-14:]; both=[d for d in nd if d in set(od)]
    par=len(both)>=max(3,len(nd)*.7); base=both if par else pre
    if not base: P(f'{n}: 元の期間なし'); continue
    a=S(o,base); b=S(w,both if par else nd)
    r=b['cpc']/a['cpc']; rm=r/(b['mk']/a['mk']); R.append((n,r,rm,b['clk'],len(wd),b,a,par,w,wd,b['ctr']/a['ctr'],b['cpm']/a['cpm']))
    P(f"{n}（{how}・{'並走' if par else '出し直し'}）｜{nd[0][5:]}・{len(wd)}日｜{a['cpc']:.0f} → {b['cpc']:.0f}円（×{r:.2f}）｜×{rm:.2f}｜×{b['cpm']/a['cpm']:.2f}｜×{b['ctr']/a['ctr']:.2f}｜{a['cpa']:,.0f} → {b['cpa']:,.0f}円（{b['pur']:.0f}件）｜{b['clk']:.0f}")
P(); P(f'{len(R)}例のうち、元より1割以上安く呼べた {sum(x[1]<=.9 for x in R)}・±1割 {sum(.9<x[1]<1.1 for x in R)}・1割以上高い {sum(x[1]>=1.1 for x in R)}｜真ん中 ×{st.median(x[1] for x in R):.2f}（相場の差を引くと ×{st.median(x[2] for x in R):.2f}・1割以上安い {sum(x[2]<=.9 for x in R)}・1割以上高い {sum(x[2]>=1.1 for x in R)}）')
P(f"3割以上安く呼べた: {[x[0] for x in R if x[1]<=.7]}／CTR が元の1.2倍以上: {[(x[0],round(x[10],2)) for x in R if x[10]>=1.2]}")
P(); P('■ 7日以上続いた例の、週ごとの1人呼ぶ値段・CTR')
for x in R:
    if x[4]>=10 and x[9][0]>='2026-04-05':
        ws=[x[9][i:i+7] for i in range(0,min(len(x[9]),42),7)]; ws=[w for w in ws if len(w)>=4]
        P(f"{x[0]}: 元 {x[6]['cpc']:.0f}円・{x[6]['ctr']:.2%} ｜ "+' → '.join(f"{S(x[8],w)['cpc']:.0f}円・{S(x[8],w)['ctr']:.2%}" for w in ws))
open('/home/user/LOOana/scripts/daily/ic1223/feature/samevideo_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
