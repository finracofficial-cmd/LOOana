# -*- coding: utf-8 -*-
# 12/22 17:52 ユーザー「こんな悪い原因と対策は？」: 今日の足りない注文と、11月からの利益の下がりを「人数・呼ぶ値段・買われ方」に分ける（保存済みファイルだけ）
import json,collections,statistics as st,math,csv,datetime,re
R='/home/user/LOOana/'; out=[]; P=lambda s='':out.append(s)
S=json.load(open(R+'scripts/daily/ic1222/h17/shop_h17_raw.json'))['data']; rw=lambda k:S[k]['tableData']['rows']; T='2026-12-22'; H=16
n=collections.Counter(); o=collections.Counter(); c=collections.Counter(); K=collections.Counter()
for r in rw('sh'):
    if int(r['hour_of_day'])<=H: n[r['day']]+=int(r['sessions']); c[r['day']]+=int(r['sessions_with_cart_additions']); K[r['day']]+=int(r['sessions_that_reached_checkout'])
for r in rw('oh'):
    if int(r['hour_of_day'])<=H: o[r['day']]+=int(r['orders'])
D=[d for d in sorted(n) if d<T and d!='2026-12-14']; an=sum(n[d] for d in D)/len(D); ao=sum(o[d] for d in D)/len(D); rt=ao/an
P(f"今日 0〜16時台: 注文 {ao:.1f}（20日の平均）→ {o[T]}（{o[T]-ao:+.1f}）＝ 来た人が {an:.0f}→{n[T]} に減った分 {(n[T]-an)*rt:+.1f} ＋ 買う割合 {rt:.2%}→{o[T]/n[T]:.2%} の分 {o[T]-n[T]*rt:+.1f}")
P(f"  カートに入れる {sum(c[d] for d in D)/sum(n[d] for d in D):.2%}→{c[T]/n[T]:.2%}・カートのあと買う（注文÷カート） {sum(o[d] for d in D)/sum(c[d] for d in D):.0%}→{o[T]/c[T]:.0%}")
# 11月からの下がり
g={}; exec(open(R+'scripts/noise_band.py',encoding='utf-8').read().split("if __name__")[0],g) if False else None
A=collections.defaultdict(lambda:[0.0,0,0])
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv')):
    a=A[r['date']]; a[0]+=float(r['cost']); a[1]+=int(float(r['imp'])); a[2]+=int(float(r['link_clicks']))
def win(a,b):
    ds=[d for d in A if a<=d<=b]; s=[sum(A[d][i] for d in ds) for i in range(3)]; return len(ds),s
PR={('2026-11-06','2026-11-12'):(120016,1.61),('2026-12-15','2026-12-21'):(56212,1.35)}
Z={}
for (a,b),(pf,rat) in PR.items():
    k,s=win(a,b); cpc=s[0]/s[2]; gpc=rat*cpc; Z[a]=(s[0]/k,cpc,s[0]/s[1]*1000,s[2]/s[1],gpc,pf,s[2]/k)
    P(f"{a[5:]}〜{b[5:]}（{k}日）: 広告費/日 {s[0]/k:,.0f}・1人呼ぶ値段 {cpc:.1f}円（1,000回 {s[0]/s[1]*1000:,.0f}円・押す {s[2]/s[1]:.2%}）・来た1人から残る粗利 {gpc:.0f}円（倍率×呼ぶ値段）・押した人/日 {s[2]/k:,.0f}・利益/日 {pf:,}")
x,y=Z['2026-11-06'],Z['2026-12-15']
lm=lambda p,q:(p-q)/math.log(p/q)
P(f"  倍率 ×{(y[4]/y[1])/(x[4]/x[1]):.2f} ＝ 残る粗利 ×{y[4]/x[4]:.2f} ÷ 呼ぶ値段 ×{y[1]/x[1]:.2f}（見せる値段 ×{y[2]/x[2]:.2f} ÷ 押す割合 ×{y[3]/x[3]:.2f}）")
# 利益 = 人数×(残る粗利−呼ぶ値段)
mx,my=x[4]-x[1],y[4]-y[1]; an_,bn=x[6],y[6]
P(f"  利益の差 {bn*my-an_*mx:+,.0f} ＝ 呼ぶ値段の分 {-(y[1]-x[1])*(an_+bn)/2:+,.0f}・残る粗利の分 {(y[4]-x[4])*(an_+bn)/2:+,.0f}・人数の分 {(bn-an_)*(mx+my)/2:+,.0f}（11月の1人の儲け {mx:.0f}円 → {my:.0f}円）")
open(R+'scripts/daily/ic1222/h17/cause_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
