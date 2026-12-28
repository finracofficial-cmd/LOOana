# -*- coding: utf-8 -*-
"""12/28 10時台 ユーザー「全体的に売れてない…予算消化的にはふつう？」: 0〜9時台の消化の割合と売れ行きを、12/15〜12/27 の同じ時間と並べる。"""
import json,csv,collections,math
O='scripts/daily/ic1228/h10/'
t=json.load(open(O+'meta_hourly_1215_1228_raw.json'))['data']['data']
M=collections.defaultdict(dict)
for l in t.splitlines()[1:]:
    p=l.strip().split(','); M[p[0]][int(p[1][1:3])]=[0 if x in('','null') else float(x) for x in p[2:5]]
S=collections.defaultdict(dict)
for r in csv.DictReader(open('data/daily/daily_sessions_hour.csv')):
    S[r['date']][int(r['hour'])]=(int(r['visits']),int(r['cart']),int(r['buy']))
T={0:(49,2,0),1:(24,0,0),2:(32,1,0),3:(10,0,0),4:(14,1,1),5:(29,2,0),6:(68,3,1),7:(87,5,1),8:(90,2,1),9:(109,5,5)}  # 12/28 10:26 の Shopify 取得
sp=lambda d,a,b,i=0: sum(M[d].get(h,[0,0,0])[i] for h in range(a,b))
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(int(k)+1))
WE={'2026-12-19','2026-12-20','2026-12-26','2026-12-27'}
out=[]
tv=sum(v[0] for v in T.values()); tc=sum(v[1] for v in T.values()); tb=sum(v[2] for v in T.values()); ts=sp('2026-12-28',0,10)
out.append(f"今日 0〜9時台: 広告費 {ts:,.0f}（日予算 120,700 の {ts/120700:.1%}）・1人 {ts/sp('2026-12-28',0,10,2):.0f}円・CPM {ts/sp('2026-12-28',0,10,1)*1000:,.0f}円・来訪 {tv}・カート {tc}（{tc/tv:.1%}）・注文 {tb}（{tb/tv:.2%}）")
rows=[]
for d in sorted(M):
    if d=='2026-12-28' or d not in S: continue
    full=sp(d,0,24); a=sp(d,0,10); v=sum(S[d].get(h,(0,0,0))[0] for h in range(10)); c=sum(S[d].get(h,(0,0,0))[1] for h in range(10)); b=sum(S[d].get(h,(0,0,0))[2] for h in range(10))
    rows.append((d,a/full,v,c,b,a,a/sp(d,0,10,2)))
    out.append(f"{d}{'（土日）' if d in WE else ''} 消化 {a/full:.1%}・1人 {a/sp(d,0,10,2):.0f}円・来訪 {v}・カート {c/v:.1%}・注文 {b}（{b/v:.2%}）")
sh=sorted(r[1] for r in rows); n=len(rows)
out.append(f"過去{n}日 0〜9時台の消化の割合 {sh[0]:.1%}〜{sh[-1]:.1%}・真ん中 {sh[n//2]:.1%}")
V=sum(r[2] for r in rows);C=sum(r[3] for r in rows);B=sum(r[4] for r in rows)
out.append(f"過去の合計 カート {C/V:.2%}・注文/来訪 {B/V:.2%} → 今日の見込み カート {tv*C/V:.1f}→{tc}（この数以下 {le(tc,tv*C/V):.1%}）・注文 {tv*B/V:.1f}→{tb}（この数以下 {le(tb,tv*B/V):.1%}）・来訪×3% {tv*.03:.1f}")
out.append(f"今日より注文/来訪が低い日 {sum(r[4]/r[2]<tb/tv for r in rows)}/{n}・カート率が低い日 {sum(r[3]/r[2]<tc/tv for r in rows)}/{n}・来訪が少ない日 {sum(r[2]<tv for r in rows)}/{n}")
out.append(f"0〜8時台だけ: 来訪 {tv-109}・注文 {tb-5}（見込み {(tv-109)*B/V:.1f}・この数以下 {le(tb-5,(tv-109)*B/V):.1%}）／9時台: 109人で5件（見込み {109*B/V:.1f}）")
open(O+'pace_1028.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
